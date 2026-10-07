/**
 * Completes and checks standard.html, the input for the standardization of YARRRML, after its text was derived
 * from dev.html with the rules of STANDARD.md:
 * - generates the RML rules of every example with YARRRML-Parser (the RML Core output), as tools/generate-examples.js does;
 * - leaves out the references that standard.html does not cite;
 * - fails when standard.html mentions what the rules leave out, when an example cannot be expressed in RML,
 *   or when its elements are not balanced;
 * - records the commit of dev.html that standard.html is derived from, for the next derivation.
 *
 * Usage: node tools/derive-standard.js [path to yarrrml-parser] (default: ../yarrrml-parser next to the spec)
 */

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { tabbedExamples, renderTabs, completeDocument, convert, specTurtle, RMLKGCGenerator, RMLCORE_PREFIXES } = require('./generate-examples.js');

const SPEC_DIR = path.resolve(__dirname, '..');
const STANDARD = path.join(SPEC_DIR, 'standard.html');

// What standard.html must not mention: profiles, modules, other versions of RML, and implementations.
const FORBIDDEN = /\b(profiles?|R2RML|\[R2\]RML|RML[- ]Core|RML-IO|RML-FNML|RML-CC|RML-LV|RMLT|RML\.io|RMLMapper|FnML|DataIO|YARRRML[- ]Parser|reference implementation|Yatter|Morph-KGC|external references?)\b/gi;
const BALANCED = ['section', 'div', 'pre', 'table', 'dl', 'ul', 'p'];
const BASE = /<!-- Derived from dev\.html of commit (\w+)\. -->/;

// The RML rules of an example, without the link of the authors to the triples maps (a choice of YARRRML-Parser).
function rulesOf(result) {
  return { ...result, quads: result.quads.filter(q => !q.predicate.value.endsWith('exampleResource')) };
}

function withRMLExamples(html, problems) {
  return tabbedExamples(html).reduce((h, example) => {
    const completed = completeDocument(example.yarrrml);
    if (!completed || !example.exampleID) {
      return h;
    }

    const { document, focus } = completed;
    const result = convert(RMLKGCGenerator, document, focus === 'Dataset');
    if (result.unsupported.length) {
      problems.push(`example ${example.exampleID} cannot be expressed in RML: ${result.unsupported.join(' ')}`);
      return h;
    }

    const rml = specTurtle(rulesOf(result), { focus, prefixes: RMLCORE_PREFIXES });
    return h.replace(example.block, () => renderTabs(example, [
      { label: 'YARRRML', id: example.exampleID, cls: 'nohighlight example', title: example.title, body: example.yarrrml },
      { label: 'RML', id: `${example.exampleID}-rml`, cls: 'example', title: `${example.title} (RML)`, body: rml },
    ]));
  }, html);
}

const bodyOf = html => html.slice(html.indexOf('<body>'));

function withoutUncited(html) {
  return html.replace(/^[ \t]*"([\w-]+)": \{\r?\n[\s\S]*?^[ \t]*\},\r?\n/gm,
    (entry, key) => (bodyOf(html).includes(`[[${key}]]`) ? entry : ''));
}

function check(html, problems) {
  const text = bodyOf(html).replace(/<[^>]*>/g, ' ');
  const forbidden = [...new Set(text.match(FORBIDDEN) || [])];
  if (forbidden.length) {
    problems.push(`standard.html mentions ${forbidden.join(', ')}`);
  }

  BALANCED.forEach(tag => {
    const opened = (html.match(new RegExp(`<${tag}[\\s>]`, 'g')) || []).length;
    const closed = (html.match(new RegExp(`</${tag}>`, 'g')) || []).length;
    if (opened !== closed) {
      problems.push(`standard.html has ${opened} <${tag}> and ${closed} </${tag}>`);
    }
  });
}

// The last commit of dev.html, which standard.html is now derived from.
function withBase(html) {
  const git = (...args) => execFileSync('git', args, { cwd: SPEC_DIR, encoding: 'utf8' }).trim();
  if (git('status', '--porcelain', '--', 'dev.html')) {
    console.warn('dev.html has uncommitted changes: the recorded base is its last commit, so the next derivation shows those changes again.');
  }
  const comment = `<!-- Derived from dev.html of commit ${git('log', '-1', '--format=%H', '--', 'dev.html')}. -->`;
  return BASE.test(html) ? html.replace(BASE, comment) : html.replace(/^(<!DOCTYPE html>\r?\n)/i, `$1${comment}\n`);
}

function main() {
  const problems = [];
  let html = withRMLExamples(withoutUncited(fs.readFileSync(STANDARD, 'utf8')), problems);
  check(html, problems);
  if (problems.length) {
    console.error(`standard.html is not written:\n  ${problems.join('\n  ')}`);
    process.exit(1);
  }

  html = withBase(html);
  fs.writeFileSync(STANDARD, html);
  console.log(`standard.html completed, derived from dev.html of commit ${html.match(BASE)[1]}.`);
}

main();
