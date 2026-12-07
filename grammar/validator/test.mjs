#!/usr/bin/env node
// Tests the validator on
//   values       the value cases of the expression grammar (from the text of the specification);
//   examples     the YARRRML examples of the specification (../../standard.html);
//   compliance   the YARRRML compliance cases (atomic version) of the YARRRML test cases;
//   spec         the spec examples of the YARRRML test cases;
//   rml          the RML coverage cases of the YARRRML test cases.
// A valid document must give no error. A case that expects an error is looked up in ../test/error-layers.csv:
// with the layer yaml, schema, or expression, the validator must give an error of that layer;
// with the layer processor, the validator must give no error (the processor rejects it).
//
// Usage: node test.mjs [--set values,examples,compliance,spec,rml] [--filter regex] [--spec file.html] [-v]

import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { basename, dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadSchema, parseExpression, validate } from './validate.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const TEST_CASES = join(here, '..', 'test', 'yarrrml-test-cases');
const LAYERS_CSV = join(here, '..', 'test', 'error-layers.csv');
const LAYERS = ['yaml', 'schema', 'expression', 'processor'];

// ------------------------------------------------------------ options

const args = process.argv.slice(2);
const option = name => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};
const sets = (option('--set') ?? 'values,examples,compliance,spec,rml').split(',');
const filter = option('--filter') ? new RegExp(option('--filter')) : null;
const specFile = option('--spec') ?? join(here, '..', '..', 'standard.html');
const verbose = args.includes('-v');

// ------------------------------------------------------------ cases

/** Examples of the specification that are not valid YARRRML on purpose. */
const EXPECTED_INVALID = new Set(['example-mappings-yarrrrml']); // person: ... is a placeholder

/** Value cases of the expression grammar: [start rule, text]. */
const VALUES = [
  ['expressionValue', 'foo'], ['expressionValue', '$(id)'], ['expressionValue', 'foo-$(id)'],
  ['expressionValue', '$(\\(test\\))'], ['expressionValue', 'ex:$(id)'],
  ['expressionValue', 'ex:$(id)/test\\:hello'], ['expressionValue', '$(id)\\:\\:number'],
  ['expressionValue', '$(simres:SimModelType)'], ['expressionValue', '$(simres\\:LibraryName)'],
  ['expressionValue', 'x-$(simres:SimModelType)'], ['expressionValue', 'ex:a:b'],
  ['expressionValue', 'urn:isbn:$(id)'], ['expressionValue', 'sp: $(name)'],
  ['expressionValue', 'http://www.example.com/ex:a'], ['expressionValue', '$(item.#)'],
  ['expressionValue', '$(friends[*])'],
  ['termValue', '$(colleague)~iri'], ['termValue', 'en~lang'], ['termValue', 'ex:$(id)~blank'],
  ['accessValue', 'data/person.json~jsonpath'], ['accessValue', 'data/dump.ttl.gz'],
  ['accessValue', 'jdbc:mysql://localhost/example'],
  ['functionValue', 'ex:toLowerCase'], ['functionValue', 'ex:toLowerCase(ex:input = $(firstname))'],
  ['functionValue', 'ex:toLowerCase(input = $(firstname))'],
  ['functionValue', 'grel:string_split(p_string_sep = ",", s = $(list))'],
  ['functionValue', 'grel:toUpperCase(valueParam = grel:string_trim(valueParam = $(name)))'],
  ['functionValue', 'equal'],
  ['authorValue', 'John Doe <john@doe.com> (https://johndoe.com)'],
  ['authorValue', 'Jane Doe (https://janedoe.com)'], ['authorValue', 'http://example.org/alice#me'],
  ['authorValue', "José O'Brien <jose@example.org>"],
];

/** The YARRRML examples of a specification: its <pre> elements, without the RML and the data of the examples. */
function specExamples(file) {
  const page = readFileSync(file, 'utf8');
  const unescape = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
  const cases = [];
  for (const [, id, body] of page.matchAll(/<pre id="([^"]+)"[^>]*>([\s\S]*?)<\/pre>/g)) {
    if (/-rml(core|io)?$/.test(id) || /-(input|output)(-\d+)?$/.test(id)) continue;
    const text = unescape(body.replace(/<[^>]+>/g, ''));
    const lines = text.replace(/^\n+|\s+$/g, '').split('\n');
    const indent = Math.min(...lines.filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
    cases.push({ set: 'examples', id, text: lines.map(l => l.slice(indent)).join('\n') + '\n', expect: EXPECTED_INVALID.has(id) ? 'invalid' : 'valid' });
  }
  return cases;
}

/** The layer of every case of the test cases that expects an error. */
function errorLayers() {
  const layers = new Map();
  for (const line of readFileSync(LAYERS_CSV, 'utf8').split('\n').slice(1)) {
    if (!line.trim()) continue;
    const [id, layer] = line.split(',');
    if (!LAYERS.includes(layer)) throw new Error(`error-layers.csv: unknown layer ${layer} for ${id}`);
    layers.set(id, layer);
  }
  return layers;
}

/** The cases of a folder of the YARRRML test cases: every folder with a mapping.yml, except the spec's own tabs (spec/). */
function testCases(set, folder, layers) {
  const cases = [];
  const walk = dir => {
    for (const name of readdirSync(dir).sort()) {
      const path = join(dir, name);
      if (!statSync(path).isDirectory() || name === 'spec') continue;
      walk(path);
    }
    const mapping = join(dir, 'mapping.yml');
    if (!existsSync(mapping)) return;
    const readme = existsSync(join(dir, 'README.md')) ? readFileSync(join(dir, 'README.md'), 'utf8') : '';
    const id = basename(dir);
    const error = /^\*\*Error expected\?\*\*\s*Yes/mi.test(readme);
    const expect = error ? (layers.get(id) ?? 'no layer') : 'valid';
    cases.push({ set, id, file: relative(TEST_CASES, mapping), text: readFileSync(mapping, 'utf8'), expect });
  };
  walk(join(TEST_CASES, folder));
  return cases;
}

// ------------------------------------------------------------ run

const FOLDERS = { compliance: 'yarrrml-compliance', spec: 'spec-examples', rml: 'rml-coverage' };
const failures = [];
const summary = [];

if (sets.includes('values')) {
  let passed = 0;
  const values = VALUES.filter(([rule, text]) => !filter || filter.test(text));
  for (const [rule, text] of values) {
    const errors = parseExpression(text, rule);
    if (errors.length) failures.push({ set: 'values', id: `${rule} ${JSON.stringify(text)}`, problem: errors.join('; ') });
    else passed++;
  }
  summary.push(['values', passed, values.length]);
}

const validateSchema = loadSchema();
let cases = [];
if (sets.includes('examples')) cases.push(...specExamples(specFile));
const needTestCases = sets.some(s => FOLDERS[s]);
if (needTestCases && !existsSync(join(TEST_CASES, 'README.md'))) {
  console.error(`The YARRRML test cases are missing: run \`git submodule update --init\` (${TEST_CASES}).`);
  process.exit(2);
}
const layers = needTestCases ? errorLayers() : new Map();
for (const set of sets.filter(s => FOLDERS[s])) cases.push(...testCases(set, FOLDERS[set], layers));
if (filter) cases = cases.filter(c => filter.test(c.id));

const describe = errors => errors.map(e => `${e.line}:${e.col} [${e.layer}] ${e.path ? `${e.path} ` : ''}${e.message}`).join('\n      ');

for (const set of sets.filter(s => s !== 'values')) {
  const ofSet = cases.filter(c => c.set === set);
  let passed = 0;
  for (const c of ofSet) {
    const errors = validate(c.text, validateSchema);
    let problem = null;
    if (c.expect === 'valid') {
      if (errors.length) problem = `valid, but rejected:\n      ${describe(errors)}`;
    } else if (c.expect === 'invalid') {
      if (!errors.length) problem = 'invalid on purpose, but accepted';
    } else if (c.expect === 'no layer') {
      problem = 'expects an error, but has no layer in error-layers.csv';
    } else if (c.expect === 'processor') {
      if (errors.length) problem = `error for the processor, but the validator rejects it:\n      ${describe(errors)}`;
    } else if (!errors.some(e => e.layer === c.expect)) {
      problem = `expects a ${c.expect} error, but ${errors.length ? `got:\n      ${describe(errors)}` : 'accepted'}`;
    }
    if (problem) failures.push({ set, id: c.id, file: c.file, problem });
    else passed++;
  }
  summary.push([set, passed, ofSet.length]);
}

for (const f of failures) {
  console.log(`FAIL ${f.set} ${f.id}${f.file ? ` (${f.file})` : ''}: ${verbose ? f.problem : f.problem.split('\n')[0]}`);
}
console.log('');
for (const [set, passed, total] of summary) console.log(`${set.padEnd(11)} ${passed}/${total} passed`);
process.exit(failures.length ? 1 : 0);
