/**
 * Checks standard.html, the input for the standardization of YARRRML, against the rules of STANDARD.md:
 * - leaves out the references that standard.html does not cite;
 * - fails when standard.html mentions what the rules leave out, uses a function other than those of rmlfn (rule 8),
 *   or when its elements are not balanced.
 * It needs no YARRRML-Parser: tools/generate-examples.js writes the RML rules of the examples.
 *
 * Usage: node tools/check-standard.js
 */

const fs = require('fs');
const path = require('path');

const SPEC_DIR = path.resolve(__dirname, '..');
const STANDARD = path.join(SPEC_DIR, 'standard.html');

// What standard.html must not mention: profiles, modules, other versions of RML, and implementations.
const FORBIDDEN = /\b(profiles?|R2RML|\[R2\]RML|RML[- ]Core|RML-IO|RML-FNML|RML-CC|RML-LV|RMLT|RML\.io|RMLMapper|FnML|DataIO|YARRRML[- ]Parser|reference implementation|Yatter|Morph-KGC|external references?)\b/gi;
const BALANCED = ['section', 'div', 'pre', 'table', 'dl', 'ul', 'p'];
// A function in YARRRML (function: f, or function: [f, return]) or in RML (rml:function f) is one of rmlfn,
// with or without its prefix (rule 8).
const FUNCTION = /(?:function:\s*\[?|rml:function\s+)([^\s,\]]+)/g;
const ALLOWED_FUNCTION = name => name.startsWith('rmlfn:') || !name.includes(':');

const bodyOf = html => html.slice(html.indexOf('<body>'));

function withoutUncited(html) {
  return html.replace(/^[ \t]*"([\w-]+)": \{\r?\n[\s\S]*?^[ \t]*\},\r?\n/gm,
    (entry, key) => (bodyOf(html).includes(`[[${key}]]`) ? entry : ''));
}

function check(html, problems) {
  // An IRI is not a mention (such as the namespace of the prefix rr).
  const text = bodyOf(html).replace(/<[^>]*>/g, ' ').replace(/https?:\/\/[^\s"'<>]+/g, ' ');
  const forbidden = [...new Set(text.match(FORBIDDEN) || [])];
  if (forbidden.length) {
    problems.push(`standard.html mentions ${forbidden.join(', ')}`);
  }

  const functions = [...new Set([...bodyOf(html).matchAll(FUNCTION)].map(m => m[1]).filter(name => !ALLOWED_FUNCTION(name)))];
  if (functions.length) {
    problems.push(`standard.html uses functions other than those of rmlfn: ${functions.join(', ')}`);
  }

  BALANCED.forEach(tag => {
    const opened = (html.match(new RegExp(`<${tag}[\\s>]`, 'g')) || []).length;
    const closed = (html.match(new RegExp(`</${tag}>`, 'g')) || []).length;
    if (opened !== closed) {
      problems.push(`standard.html has ${opened} <${tag}> and ${closed} </${tag}>`);
    }
  });
}

function main() {
  const problems = [];
  const html = withoutUncited(fs.readFileSync(STANDARD, 'utf8'));
  check(html, problems);
  if (problems.length) {
    console.error(`standard.html is not written:\n  ${problems.join('\n  ')}`);
    process.exit(1);
  }

  fs.writeFileSync(STANDARD, html);
  console.log('standard.html checked.');
}

main();
