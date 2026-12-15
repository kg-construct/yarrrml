#!/usr/bin/env node
// Validates YARRRML documents in three layers:
//   yaml        the document is one YAML 1.2 document (core schema, unique keys);
//   schema      what YAML reads conforms to the JSON Schema of YARRRML (../schema/yarrrml.schema.yml);
//   expression  the strings that the schema marks with a yarrrml-* format parse with the expression grammar.
// What these cannot check (names defined elsewhere in the document, …) is left to the processor.
//
// Usage: node validate.mjs file.yml … (run `npm run build` first)

import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import YAML, { LineCounter, isAlias, isMap, isScalar, isSeq } from 'yaml';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import antlr4 from 'antlr4';

const here = dirname(fileURLToPath(import.meta.url));
export const SCHEMA_FILE = join(here, '..', 'schema', 'yarrrml.schema.yml');

// ------------------------------------------------------------ the expression grammar

let ExpressionLexer, ExpressionParser;
try {
  ExpressionLexer = (await import('./build/YarrrmlExpressionLexer.js')).default;
  ExpressionParser = (await import('./build/YarrrmlExpressionParser.js')).default;
} catch {
  console.error('The expression parser is not generated: run `npm run build` in grammar/validator.');
  process.exit(2);
}

/** The formats of the schema, and the start rule of the expression grammar that checks each. */
export const FORMATS = {
  'yarrrml-expression': 'expressionValue',
  'yarrrml-term': 'termValue',
  'yarrrml-access': 'accessValue',
  'yarrrml-function': 'functionValue',
  'yarrrml-author': 'authorValue',
};

class CollectErrors extends antlr4.error.ErrorListener {
  constructor() { super(); this.errors = []; }
  syntaxError(recognizer, symbol, line, column, message) { this.errors.push(`${column}: ${message}`); }
}

/** Parses text with a start rule of the expression grammar; returns the syntax errors (none: it parses). */
export function parseExpression(text, rule) {
  const errors = new CollectErrors();
  const lexer = new ExpressionLexer(antlr4.CharStreams.fromString(text));
  lexer.removeErrorListeners();
  lexer.addErrorListener(errors);
  const parser = new ExpressionParser(new antlr4.CommonTokenStream(lexer));
  parser.removeErrorListeners();
  parser.addErrorListener(errors);
  parser[rule]();
  return errors.errors;
}

// ------------------------------------------------------------ the schema

/** The message of the expression grammar for a string that fails a format, by format and string. */
const formatMessages = new Map();

export function loadSchema(file = SCHEMA_FILE) {
  const ajv = new Ajv2020({ allErrors: true, verbose: true, strict: true, strictTypes: false, strictTuples: false, strictRequired: false });
  addFormats(ajv, ['uri', 'uri-reference', 'email']);
  // ajv-formats has no IRI formats: an IRI reference has none of the characters that RFC 3987 excludes,
  // and an IRI (absolute) also starts with a scheme.
  const iriReference = /^[^\u0000-\u0020<>"{}|\\^`\u007f-\u009f]*$/u;
  ajv.addFormat('iri-reference', { type: 'string', validate: text => iriReference.test(text) });
  ajv.addFormat('iri', { type: 'string', validate: text => /^[A-Za-z][A-Za-z0-9+.\-]*:/.test(text) && iriReference.test(text) });
  for (const [format, rule] of Object.entries(FORMATS)) {
    ajv.addFormat(format, {
      type: 'string',
      validate: text => {
        const errors = parseExpression(text, rule);
        if (errors.length) formatMessages.set(`${format}\u0000${text}`, errors.join('; '));
        return errors.length === 0;
      },
    });
  }
  return ajv.compile(YAML.parse(readFileSync(file, 'utf8')));
}

// ------------------------------------------------------------ validation

/** The node at a JSON pointer (as ajv gives it) in a YAML document, or the deepest node on the way. */
function nodeAt(doc, pointer) {
  let node = doc.contents;
  const segments = pointer === '' ? [] : pointer.slice(1).split('/').map(s => s.replace(/~1/g, '/').replace(/~0/g, '~'));
  for (const segment of segments) {
    if (isAlias(node)) node = node.resolve(doc);
    let next;
    if (isSeq(node)) next = node.items[Number(segment)];
    else if (isMap(node)) {
      const pair = node.items.find(p => String(isScalar(p.key) ? p.key.value : p.key) === segment);
      next = pair && (pair.value ?? pair.key);
    }
    if (!next) break;
    node = next;
  }
  return node;
}

function position(lineCounter, node) {
  const offset = node?.range?.[0] ?? 0;
  return lineCounter.linePos(offset);
}

/**
 * The errors of ajv that say what is wrong, without the noise of the alternatives (anyOf) that the value does not match:
 * - the summaries of anyOf, oneOf, if/then/else, and allOf are left out,
 *   except a oneOf of required keys that more than one key matches (such as two annotation keys);
 * - the required keys of one anyOf or oneOf (a key and its short keys, or the annotation keys) give one error;
 * - an error that the value has another type (one alternative) is left out when another error is about the same value
 *   or about a value in it (the alternative with the right type says what is wrong);
 * - an error of a definition one-of-… (a key together with its short key) is said as such.
 */
const YAML_TERMS = { object: 'a YAML mapping', array: 'a YAML sequence' };

function relevantErrors(errors) {
  const requiredKeys = alternatives => (Array.isArray(alternatives) && alternatives.every(a => a?.required?.length === 1)
    ? alternatives.map(a => a.required[0]) : null);
  const out = [];
  const groups = new Map(); // instance path and anyOf/oneOf of required keys → the error that stands for the group
  // a oneOf of required keys that more than one key matches: its alternatives that fail say nothing more
  const tooMany = new Set(errors.filter(e => e.keyword === 'oneOf' && e.params.passingSchemas && requiredKeys(e.schema))
    .map(e => `${e.instancePath}\u0000${e.schemaPath}`));
  for (const e of errors) {
    if (e.keyword === 'oneOf' && e.params.passingSchemas && requiredKeys(e.schema)) {
      out.push({ ...e, message: `must have exactly one of the keys ${requiredKeys(e.schema).join(', ')}` });
      continue;
    }
    if (['anyOf', 'oneOf', 'if', 'allOf'].includes(e.keyword)) continue;
    const alternative = e.keyword === 'required' && e.schemaPath.match(/^(.*\/(anyOf|oneOf))\/\d+\/required$/);
    if (alternative) {
      const key = `${e.instancePath}\u0000${alternative[1]}`;
      if (tooMany.has(key)) continue;
      if (groups.has(key)) {
        groups.get(key).keys.push(e.params.missingProperty);
      } else {
        const grouped = { ...e, keys: [e.params.missingProperty], exactly: alternative[2] === 'oneOf' };
        groups.set(key, grouped);
        out.push(grouped);
      }
      continue;
    }
    const group = e.keyword === 'not' && e.schemaPath.match(/\/one-of-([A-Za-z]+)\/not$/);
    out.push(group ? { ...e, message: `uses more than one of the key ${group[1]} and its short keys` } : e);
  }
  for (const e of groups.values()) {
    e.message = e.keys.length > 1
      ? `must have ${e.exactly ? 'exactly ' : ''}one of the keys ${e.keys.join(', ')}`
      : `must have the key ${e.keys[0]}`;
  }
  // A type error is one alternative that the value does not match: it is left out when another error says more
  // about the same value or a value in it, and the type errors of one value give one error.
  const specific = out.filter(e => e.keyword !== 'type');
  const types = new Map();
  const seen = new Set();
  return out
    .filter(e => e.keyword !== 'type'
      || !(specific.some(o => o.instancePath === e.instancePath)
        || out.some(o => o.instancePath.startsWith(`${e.instancePath}/`))))
    .filter(e => {
      if (e.keyword !== 'type') return true;
      if (types.has(e.instancePath)) {
        const first = types.get(e.instancePath);
        first.message = `${first.message} or ${String(e.params.type).replace(/,/g, ' or ')}`;
        return false;
      }
      e.message = `must be ${String(e.params.type).replace(/,/g, ' or ')}`;
      types.set(e.instancePath, e);
      return true;
    })
    .map(e => (e.keyword === 'type' ? { ...e, message: e.message.replace(/\b(object|array)\b/g, t => YAML_TERMS[t]) } : e))
    .filter(e => {
      const key = `${e.instancePath}\u0000${e.message}\u0000${e.params?.additionalProperty ?? ''}`;
      return seen.has(key) ? false : seen.add(key);
    });
}

/**
 * Validates the text of a YARRRML document.
 * Returns the errors: { layer: 'yaml' | 'schema' | 'expression', message, path, line, col }.
 */
/**
 * What YAML reads, as the schema sees it: YAML 1.2 has the numbers .inf, -.inf, and .nan, which JSON has not
 * (a JSON Schema validator does not take them as numbers), so they become 0: for the schema, only their type counts.
 */
export function forSchema(data) {
  if (typeof data === 'number') return Number.isFinite(data) ? data : 0;
  if (Array.isArray(data)) return data.map(forSchema);
  if (data !== null && typeof data === 'object') return Object.fromEntries(Object.entries(data).map(([k, v]) => [k, forSchema(v)]));
  return data;
}

export function validate(text, validateSchema) {
  const lineCounter = new LineCounter();
  const docs = YAML.parseAllDocuments(text, {
    version: '1.2', schema: 'core', uniqueKeys: true, merge: false, prettyErrors: true, lineCounter,
  });
  const errors = [];
  if (!Array.isArray(docs)) return errors; // an empty stream: no document
  if (docs.length !== 1) {
    errors.push({ layer: 'yaml', message: `a YARRRML document is one YAML document, not ${docs.length}`, path: '', line: 1, col: 1 });
  }
  for (const doc of docs) {
    for (const e of doc.errors) {
      const { line, col } = e.linePos?.[0] ?? { line: 0, col: 0 };
      errors.push({ layer: 'yaml', message: `${e.code}: ${e.message.split('\n')[0].replace(/ at line \d+, column \d+:?$/, '')}`, path: '', line, col });
    }
  }
  if (errors.length) return errors;

  const doc = docs[0];
  let data;
  try {
    data = forSchema(doc.toJS({ maxAliasCount: 1000 }));
  } catch (e) {
    return [{ layer: 'yaml', message: e.message, path: '', line: 1, col: 1 }];
  }
  if (!validateSchema(data)) {
    for (const e of relevantErrors(validateSchema.errors)) {
      const node = nodeAt(doc, e.instancePath);
      const { line, col } = position(lineCounter, node);
      if (e.keyword === 'format' && FORMATS[e.params.format]) {
        const value = e.instancePath.split('/').reduce((v, s) => (s === '' ? v : v?.[s.replace(/~1/g, '/').replace(/~0/g, '~')]), data);
        const why = formatMessages.get(`${e.params.format}\u0000${value}`) ?? '';
        errors.push({ layer: 'expression', message: `not a ${e.params.format}: ${JSON.stringify(value)} (${why})`, path: e.instancePath, line, col });
      } else {
        const extra = e.params?.additionalProperty ?? e.params?.unevaluatedProperty;
        errors.push({ layer: 'schema', message: `${e.message}${extra ? `: ${extra}` : ''}`, path: e.instancePath, line, col });
      }
    }
  }
  return errors;
}

// ------------------------------------------------------------ command line

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const files = process.argv.slice(2);
  if (!files.length) {
    console.error('Usage: node validate.mjs file.yml …');
    process.exit(2);
  }
  const validateSchema = loadSchema();
  let failed = 0;
  for (const file of files) {
    const errors = validate(readFileSync(file, 'utf8'), validateSchema);
    if (!errors.length) {
      console.log(`${file}: valid`);
      continue;
    }
    failed++;
    for (const e of errors) console.log(`${file}:${e.line}:${e.col}: [${e.layer}] ${e.path ? `${e.path} ` : ''}${e.message}`);
  }
  process.exit(failed ? 1 : 0);
}
