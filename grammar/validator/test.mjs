#!/usr/bin/env node
// Tests the validator on
//   values       the examples of expressions of the specification (the table #expression-examples of ../../standard.html),
//                with the ANTLR grammar and with the EBNF of the specification (#expression-grammar);
//   ebnf         the ANTLR grammar and the EBNF accept the same strings: random strings, for every start symbol;
//   examples     the YARRRML examples of the specification (../../standard.html);
//   compliance   the YARRRML compliance cases (atomic version) of the YARRRML test cases;
//   spec         the spec examples of the YARRRML test cases;
//   rml          the RML coverage cases of the YARRRML test cases;
//   closed       every YAML mapping is closed: in every valid case of compliance, spec, and rml, each key that the
//                specification defines (not a name of a prefix, source, target, mapping, or field) is renamed in turn
//                to the key followed by X, and the schema must reject the document.
// A valid document must give no error. A case in ../test/layers.csv (every case that expects an error,
// and a case that expects a warning for a document that does not conform) has the layer that rejects it:
// with the layer yaml, schema, or expression, the validator must give an error of that layer;
// with the layer processor, the validator must give no error (the processor rejects it).
// A case in ../test/known-issues.csv disagrees with the specification: it is reported, but does not fail the test,
// until it gives the expected result, which fails the test so that the issue is removed from the CSV.
//
// Usage: node test.mjs [--set values,ebnf,examples,compliance,spec,rml,closed] [--filter regex] [--spec file.html] [-v]

import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { basename, dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import YAML from 'yaml';
import { FORMATS, forSchema, loadSchema, parseExpression, validate } from './validate.mjs';
import { ebnfMatcher, parseEbnf } from './ebnf.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const TEST_CASES = join(here, '..', 'test', 'yarrrml-test-cases');
const LAYERS_CSV = join(here, '..', 'test', 'layers.csv');
const KNOWN_ISSUES_CSV = join(here, '..', 'test', 'known-issues.csv');
const LAYERS = ['yaml', 'schema', 'expression', 'processor'];

// ------------------------------------------------------------ options

const args = process.argv.slice(2);
const option = name => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};
const sets = (option('--set') ?? 'values,ebnf,examples,compliance,spec,rml,closed').split(',');
const filter = option('--filter') ? new RegExp(option('--filter')) : null;
const specFile = option('--spec') ?? join(here, '..', '..', 'standard.html');
const verbose = args.includes('-v');

// ------------------------------------------------------------ cases

/** Examples of the specification that are not valid YARRRML on purpose. */
const EXPECTED_INVALID = new Set(['example-mappings-yarrrrml']); // person: ... is a placeholder

const unescapeHtml = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');

/** The productions of Turtle that the EBNF of the specification uses: PN_PREFIX. */
const TURTLE = `
[163s] PN_CHARS_BASE ::= [A-Z] | [a-z] | [#x00C0-#x00D6] | [#x00D8-#x00F6] | [#x00F8-#x02FF] | [#x0370-#x037D] | [#x037F-#x1FFF]
                       | [#x200C-#x200D] | [#x2070-#x218F] | [#x2C00-#x2FEF] | [#x3001-#xD7FF] | [#xF900-#xFDCF] | [#xFDF0-#xFFFD]
                       | [#x10000-#xEFFFF]
[164s] PN_CHARS_U    ::= PN_CHARS_BASE | '_'
[166s] PN_CHARS      ::= PN_CHARS_U | '-' | [0-9] | #x00B7 | [#x0300-#x036F] | [#x203F-#x2040]
[167s] PN_PREFIX     ::= PN_CHARS_BASE ((PN_CHARS | '.')* PN_CHARS)?
`;

/** The EBNF of the expressions of a specification, as a matcher. */
function specEbnf(file) {
  const page = readFileSync(file, 'utf8');
  const pre = page.match(/<pre\b[^>]*\bid="expression-grammar"[^>]*>([\s\S]*?)<\/pre>/);
  if (!pre) throw new Error(`${file} has no <pre id="expression-grammar">`);
  return ebnfMatcher(parseEbnf(unescapeHtml(pre[1].replace(/<[^>]+>/g, ''))), parseEbnf(TURTLE));
}

/** The examples of expressions of a specification: [start symbol, text, matches]. */
function specValues(file) {
  const page = readFileSync(file, 'utf8');
  const table = page.match(/<table\b[^>]*\bid="expression-examples"[^>]*>([\s\S]*?)<\/table>/);
  if (!table) throw new Error(`${file} has no <table id="expression-examples">`);
  const rows = [...table[1].matchAll(/<tr><td><code>(\w+)<\/code><\/td><td><code>([\s\S]*?)<\/code><\/td><td>(yes|no)<\/td><\/tr>/g)];
  if (!rows.length) throw new Error(`${file}: the table expression-examples has no rows`);
  return rows.map(([, rule, text, matches]) => [rule, unescapeHtml(text), matches === 'yes']);
}

/** Random strings from pieces of expressions, the same for every run. */
function randomStrings(count, seed) {
  const pieces = ['a', 'x', 'e', 'i', '1', '_', '-', '.', '/', ':', '$', '$(', '(', ')', '\\', '~', '~iri', '"', ',', '=',
    '<', '>', ' ', '\t', '\n', 'é', '#', 'http://', 'ex:', 'sp: ', 'fn(', 'p = ', '$(x)', '$(a\\)b)', '"a,b"', 'John ',
    '<a@b>', '(http://w/)', ', ', 'rml-fn:', 'q = '];
  // the random text alone, and in places of a function name and of an author
  const templates = ['{}', '{}', 'ex:{}', 'http://example.org/{}', 'John {} <a@b> ({})', 'John {} <a@b> (http://w/)'];
  const next = n => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
  const text = () => Array.from({ length: 1 + next(10) }, () => pieces[next(pieces.length)]).join('');
  return Array.from({ length: count }, () => templates[next(templates.length)].replace(/\{\}/g, text));
}

/** The YARRRML examples of a specification: its <pre> elements, without the RML and the data of the examples, and the EBNF. */
function specExamples(file) {
  const page = readFileSync(file, 'utf8');
  const cases = [];
  for (const [, id, body] of page.matchAll(/<pre id="([^"]+)"[^>]*>([\s\S]*?)<\/pre>/g)) {
    if (/-rml(core|io)?$/.test(id) || /-(input|output)(-\d+)?$/.test(id) || id === 'expression-grammar') continue;
    const text = unescapeHtml(body.replace(/<[^>]+>/g, ''));
    const lines = text.replace(/^\n+|\s+$/g, '').split('\n');
    const indent = Math.min(...lines.filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
    cases.push({ set: 'examples', id, text: lines.map(l => l.slice(indent)).join('\n') + '\n', expect: EXPECTED_INVALID.has(id) ? 'invalid' : 'valid' });
  }
  return cases;
}

/** The rows of a CSV file with a header, as [first column, second column]; the second column may be quoted. */
function csvRows(file) {
  const rows = [];
  for (const line of readFileSync(file, 'utf8').split('\n').slice(1)) {
    if (!line.trim()) continue;
    const comma = line.indexOf(',');
    const rest = line.slice(comma + 1);
    const quoted = rest.match(/^"((?:[^"]|"")*)"/);
    rows.push([line.slice(0, comma), quoted ? quoted[1].replace(/""/g, '"') : rest.split(',')[0]]);
  }
  return rows;
}

/** The layer that rejects a case (layers.csv). */
function caseLayers() {
  const layers = new Map();
  for (const [id, layer] of csvRows(LAYERS_CSV)) {
    if (!LAYERS.includes(layer)) throw new Error(`layers.csv: unknown layer ${layer} for ${id}`);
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
    const expect = layers.get(id) ?? (error ? 'no layer' : 'valid');
    cases.push({ set, id, file: relative(TEST_CASES, mapping), text: readFileSync(mapping, 'utf8'), expect });
  };
  walk(join(TEST_CASES, folder));
  return cases;
}

// ------------------------------------------------------------ run

const FOLDERS = { compliance: 'yarrrml-compliance', spec: 'spec-examples', rml: 'rml-coverage' };
const failures = [];
const summary = [];

const RULES = Object.values(FORMATS);
const matchEbnf = sets.includes('values') || sets.includes('ebnf') ? specEbnf(specFile) : null;

// values: every example matches (or not) with the ANTLR grammar and with the EBNF
if (sets.includes('values')) {
  let passed = 0;
  const values = specValues(specFile).filter(([rule, text]) => !filter || filter.test(text));
  for (const [rule, text, matches] of values) {
    if (!RULES.includes(rule)) throw new Error(`expression-examples: unknown start symbol ${rule}`);
    const errors = parseExpression(text, rule);
    const problems = [];
    if (matches && errors.length) problems.push(`the ANTLR grammar rejects it: ${errors.join('; ')}`);
    if (!matches && !errors.length) problems.push('the ANTLR grammar accepts it');
    if (matchEbnf(rule, text) !== matches) problems.push(`the EBNF ${matches ? 'rejects' : 'accepts'} it`);
    if (problems.length) failures.push({ set: 'values', id: `${rule} ${JSON.stringify(text)}`, problem: problems.join('; ') });
    else passed++;
  }
  summary.push(['values', passed, values.length]);
}

// ebnf: the ANTLR grammar and the EBNF agree on random strings
if (sets.includes('ebnf')) {
  let agreed = 0, tried = 0;
  for (const rule of RULES) {
    for (const text of randomStrings(3000, 42 + tried)) {
      tried++;
      const antlr = parseExpression(text, rule).length === 0;
      if (antlr === matchEbnf(rule, text)) agreed++;
      else failures.push({ set: 'ebnf', id: `${rule} ${JSON.stringify(text)}`, problem: `the ANTLR grammar ${antlr ? 'accepts' : 'rejects'} it, the EBNF does not` });
    }
  }
  summary.push(['ebnf', agreed, tried]);
}

const validateSchema = loadSchema();
let cases = [];
if (sets.includes('examples')) cases.push(...specExamples(specFile));
const needTestCases = sets.some(s => FOLDERS[s] || s === 'closed');
if (needTestCases && !existsSync(join(TEST_CASES, 'README.md'))) {
  console.error(`The YARRRML test cases are missing: run \`git submodule update --init\` (${TEST_CASES}).`);
  process.exit(2);
}
const layers = needTestCases ? caseLayers() : new Map();
const knownIssues = new Map(needTestCases ? csvRows(KNOWN_ISSUES_CSV) : []);
const known = [];
for (const set of sets.filter(s => FOLDERS[s])) cases.push(...testCases(set, FOLDERS[set], layers));
const closedCases = sets.includes('closed')
  ? Object.entries(FOLDERS).flatMap(([set, folder]) => testCases(set, folder, layers)).filter(c => c.expect === 'valid')
  : [];
if (filter) cases = cases.filter(c => filter.test(c.id));

const describe = errors => errors.map(e => `${e.line}:${e.col} [${e.layer}] ${e.path ? `${e.path} ` : ''}${e.message}`).join('\n      ');

for (const set of sets.filter(s => !['values', 'ebnf', 'closed'].includes(s))) {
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
      problem = 'expects an error, but has no layer in layers.csv';
    } else if (c.expect === 'processor') {
      if (errors.length) problem = `error for the processor, but the validator rejects it:\n      ${describe(errors)}`;
    } else if (!errors.some(e => e.layer === c.expect)) {
      problem = `expects a ${c.expect} error, but ${errors.length ? `got:\n      ${describe(errors)}` : 'accepted'}`;
    }
    if (knownIssues.has(c.id)) {
      if (problem) known.push({ set, id: c.id, issue: knownIssues.get(c.id) });
      else failures.push({ set, id: c.id, file: c.file, problem: 'gives the expected result: remove it from known-issues.csv' });
      continue;
    }
    if (problem) failures.push({ set, id: c.id, file: c.file, problem });
    else passed++;
  }
  summary.push([set, passed, ofSet.length, known.filter(k => k.set === set).length]);
}

// closed: rename every key that the specification defines, in turn; the schema must reject every document
if (sets.includes('closed')) {
  const NAME_MAPS = new Set(['prefixes', 'sources', 'source', 'targets', 'target', 't', 'mappings', 'mapping', 'm']);
  let tried = 0, rejected = 0;
  for (const c of closedCases.filter(c => !filter || filter.test(c.id))) {
    const data = forSchema(YAML.parse(c.text, { version: '1.2' }));
    if (!validateSchema(data)) continue; // a known issue
    const visit = (node, path, nameMap) => {
      if (Array.isArray(node)) return node.forEach(v => visit(v, path, false));
      if (node === null || typeof node !== 'object') return;
      for (const key of Object.keys(node)) {
        if (!nameMap) {
          const original = Object.entries(node);
          for (const k of Object.keys(node)) delete node[k];
          for (const [k, v] of original) node[k === key ? `${key}X` : k] = v;
          tried++;
          if (validateSchema(data)) failures.push({ set: 'closed', id: c.id, file: c.file, problem: `accepts the unknown key ${[...path, `${key}X`].join('/')}` });
          else rejected++;
          for (const k of Object.keys(node)) delete node[k];
          for (const [k, v] of original) node[k] = v;
        }
        // the keys of these YAML mappings are names: at the root (prefixes, sources, targets, mappings), and fields
        const names = !nameMap && ((path.length === 0 && NAME_MAPS.has(key)) || key === 'fields');
        visit(node[key], [...path, key], names);
      }
    };
    visit(data, [], false);
  }
  summary.push(['closed', rejected, tried]);
}

for (const k of known) console.log(`KNOWN ${k.set} ${k.id}: ${k.issue}`);
for (const f of failures) {
  console.log(`FAIL ${f.set} ${f.id}${f.file ? ` (${f.file})` : ''}: ${verbose ? f.problem : f.problem.split('\n')[0]}`);
}
console.log('');
for (const [set, passed, total, issues] of summary) {
  const what = { closed: 'renamed keys rejected', ebnf: 'random strings on which the grammars agree' }[set] ?? 'passed';
  console.log(`${set.padEnd(11)} ${passed}/${total} ${what}${issues ? `, ${issues} known issues` : ''}`);
}
process.exit(failures.length ? 1 : 0);
