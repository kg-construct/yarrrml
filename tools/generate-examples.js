/**
 * Generates the rules of the YARRRML examples in dev.html with YARRRML-Parser.
 *
 * Every tabbed example (a div.nanotabs whose first tab is the YARRRML) gets two tabs with the generated rules:
 * RML Core (the RMLKGC output of the parser) and RML of rml.io (the RML output), each named after the profiles it uses.
 * Every example also becomes a test case of the parser, in <parser>/test/spec-examples/<example id>, so that a change
 * of the parser that changes an example fails its tests.
 *
 * Usage: node tools/generate-examples.js [path to yarrrml-parser] (default: ../yarrrml-parser next to the spec)
 * Examples that are not YARRRML documents (such as `person: ...`) keep their tabs as they are.
 * An example without mappings (only sources, targets, or authors) is converted with a mapping that uses them,
 * and its tabs show only the rules of those sources, targets, or authors.
 */

const fs = require('fs');
const path = require('path');

const SPEC = path.resolve(__dirname, '..', 'dev.html');
const PARSER = path.resolve(process.argv[2] || path.resolve(__dirname, '..', '..', 'yarrrml-parser'));
const FIXTURES = path.join(PARSER, 'test', 'spec-examples');

const RMLGenerator = require(path.join(PARSER, 'lib', 'rml-generator.js'));
const RMLKGCGenerator = require(path.join(PARSER, 'lib', 'rmlkgc-generator.js'));
const namespaces = require(path.join(PARSER, 'lib', 'namespaces.js')).asMap();
const Logger = require(path.join(PARSER, 'lib', 'logger.js'));
const { prettyTurtle } = require(path.join(PARSER, 'lib', 'tools.js'));
const N3 = require(path.join(PARSER, 'node_modules', 'n3'));
const YAML = require(path.join(PARSER, 'node_modules', 'yaml'));

// The prefix that the examples use without declaring it (see "Graphs").
const EXAMPLE_PREFIXES = { ex: 'http://example.org/' };

const RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#';
const RDFS_LABEL = 'http://www.w3.org/2000/01/rdf-schema#label';

// The prefixes of the shown rules: rml is RML Core in the RML Core tab, and the rml.io namespace in the RML.io tab.
const COMMON_PREFIXES = {
  ...namespaces,
  rr: 'http://www.w3.org/ns/r2rml#', ql: 'http://semweb.mmlab.be/ns/ql#', xsd: 'http://www.w3.org/2001/XMLSchema#',
  formats: 'http://www.w3.org/ns/formats/', csvw: 'http://www.w3.org/ns/csvw#',
  ...EXAMPLE_PREFIXES,
};
const RMLCORE_PREFIXES = { ...COMMON_PREFIXES, rml: 'http://w3id.org/rml/' };
const RMLIO_PREFIXES = { ...COMMON_PREFIXES, rml: 'http://semweb.mmlab.be/ns/rml#' };

const unescapeHTML = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const escapeHTML = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function dedent(text) {
  // Blank lines around the text and carriage returns are not part of the example.
  const lines = text.replace(/\r/g, '').replace(/^(\s*\n)+/, '').replace(/\s+$/, '').split('\n');
  const indent = Math.min(...lines.filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
  return lines.map(l => l.slice(indent)).join('\n');
}

const indentBlock = (text, indent) => text.split('\n').map(l => (l ? indent + l : l)).join('\n');

/**
 * The YARRRML of an example as a complete document: the prefixes that the examples use without declaring them are added,
 * and an example without mappings gets a mapping that uses its sources, targets, or authors.
 * @returns {{document: string, focus: string|null}|null} The document and the type of the nodes to show (null: all),
 *   or null when the example is not a YARRRML document.
 */
function completeDocument(yarrrml) {
  let parsed;
  try {
    parsed = YAML.parse(yarrrml);
  } catch (e) {
    return null;
  }

  if (!parsed || typeof parsed !== 'object' || /(^|\s)\.\.\.(\s|$)/.test(yarrrml)) {
    return null;
  }

  let focus = null;
  let hiddenMapping = '';
  if (!['mappings', 'mapping', 'm'].some(key => parsed[key] && typeof parsed[key] === 'object')) {
    if (parsed.sources && typeof parsed.sources === 'object') {
      focus = 'LogicalSource';
      hiddenMapping = [
        'mappings:', '  person:', `    sources: ${Object.keys(parsed.sources)[0]}`, '    subjects: http://example.org/$(id)',
      ].join('\n');
    } else if (parsed.targets && typeof parsed.targets === 'object') {
      focus = 'LogicalTarget';
      hiddenMapping = [
        'mappings:', '  person:', '    sources: data.csv~csv', '    subjects:',
        '      value: http://example.org/$(id)', `      targets: ${Object.keys(parsed.targets)[0]}`,
      ].join('\n');
    } else if (parsed.authors || parsed.author || parsed.a) {
      focus = 'Dataset';
      hiddenMapping = ['mappings:', '  person:', '    sources: data.csv~csv', '    subjects: http://example.org/$(id)'].join('\n');
    } else {
      return null;
    }
  }

  let document = hiddenMapping ?
    `${yarrrml}\n\n# Not in the spec: a mapping that uses the example.\n${hiddenMapping}\n` :
    `${yarrrml}\n`;

  const missing = Object.keys(EXAMPLE_PREFIXES)
    .filter(prefix => new RegExp(`(^|[\\s\\[,{(])${prefix}:`).test(yarrrml) && !(parsed.prefixes && parsed.prefixes[prefix]));
  if (missing.length > 0) {
    const lines = missing.map(prefix => `  ${prefix}: ${EXAMPLE_PREFIXES[prefix]}`).join('\n');
    document = parsed.prefixes ?
      document.replace(/^prefixes:\n/m, `prefixes:\n${lines}\n`) :
      `prefixes:\n${lines}\n\n${document}`;
  }

  return { document, focus };
}

/* The rules as shown in the spec: the Turtle printer of the parser, on the quads with readable names. */

const termKey = t => `${t.termType}:${t.value}`;

// The quads of the nodes of one type (such as LogicalSource), and of everything they refer to.
// void:exampleResource is kept, but the triples maps it refers to are not followed.
function focusOn(quads, type) {
  const followed = quads.filter(q => !q.predicate.value.endsWith('exampleResource'));
  const keep = new Set(followed.filter(q => q.predicate.value === RDF + 'type' && q.object.value.endsWith(type)).map(q => termKey(q.subject)));
  let size = -1;
  while (keep.size !== size) {
    size = keep.size;
    followed.filter(q => keep.has(termKey(q.subject)) && q.object.termType !== 'Literal').forEach(q => keep.add(termKey(q.object)));
  }
  return quads.filter(q => keep.has(termKey(q.subject)));
}

/**
 * The quads as the spec shows them, which is only a matter of presentation:
 * the labels of the rules are left out (they only name the rules), generated rules that are referred to once are
 * blank nodes, so that the printer nests them, and the other generated rules get the name of their mapping or source.
 */
function forSpec({ quads, labels, baseIRI }, focus) {
  const { namedNode, blankNode, quad } = N3.DataFactory;
  const labelOf = new Map(labels);
  const named = new Set(quads.filter(q => q.predicate.value === RDF + 'type' && /(TriplesMap|LogicalSource|LogicalTarget)$/.test(q.object.value))
    .map(q => termKey(q.subject)));
  quads = quads.filter(q => !(q.predicate.value === RDFS_LABEL && named.has(termKey(q.subject))));
  if (focus) {
    quads = focusOn(quads, focus);
  }

  const references = new Map();
  quads.forEach(q => references.set(termKey(q.object), (references.get(termKey(q.object)) || 0) + 1));
  const subjects = new Set(quads.map(q => termKey(q.subject)));
  const isTriplesMap = t => quads.some(q => q.subject.equals(t) && q.predicate.value === RDF + 'type' && /TriplesMap$/.test(q.object.value));

  const renamed = new Map();
  const used = new Set();
  const rename = t => {
    if (t.termType !== 'NamedNode' || !t.value.startsWith(baseIRI)) {
      return t;
    }
    if (!renamed.has(termKey(t))) {
      if (!isTriplesMap(t) && references.get(termKey(t)) === 1 && subjects.has(termKey(t))) {
        renamed.set(termKey(t), blankNode());
      } else {
        const label = labelOf.get(termKey(t)) || t.value.slice(baseIRI.length).replace(/^map_/, '').replace(/_\d{3}$/, '') || 'rules';
        let name = label;
        for (let i = 2; used.has(name); i++) {
          name = `${label}-${i}`;
        }
        used.add(name);
        renamed.set(termKey(t), namedNode(`${SPEC_BASE}#${name}`));
      }
    }
    return renamed.get(termKey(t));
  };

  return quads.map(q => quad(rename(q.subject), q.predicate, rename(q.object), q.graph));
}

// The rules of the spec are relative to the spec (<#person>).
const SPEC_BASE = 'http://example.com/spec';

function specTurtle(result, { focus, prefixes }) {
  // Triples maps first, then the rest, in the order of the parser.
  const quads = forSpec(result, focus);
  const isTriplesMapQuad = q => quads.some(t => t.subject.equals(q.subject) && t.predicate.value === RDF + 'type' && /TriplesMap$/.test(t.object.value));
  const ordered = [...quads.filter(isTriplesMapQuad), ...quads.filter(q => !isTriplesMapQuad(q))];
  return prettyTurtle(ordered, { prefixes, base: SPEC_BASE, declarations: false }).trim();
}

/* Generation */

function convert(Generator, yarrrml, includeMetadata) {
  const generator = new Generator({ includeMetadata });
  const quads = generator.convert(yarrrml);
  const labels = quads.filter(q => q.predicate.value === RDFS_LABEL).map(q => [termKey(q.subject), q.object.value]);
  const warnings = Logger.getAll().filter(l => l.level === 'WARN').map(l => l.message);
  return { generator, quads, labels, baseIRI: generator.getBaseIRI(), warnings };
}

// The test case files are written as the parser writes its output.
const fixtureTurtle = ({ generator, quads }) => generator.toTurtle(quads);

// The profiles of an example, from the vocabularies its rules use.
function rmlCoreProfiles(turtle) {
  const modules = [];
  if (/rml:(source|logicalTarget|target|path|iterator|query)\b|rml:(LogicalSource|LogicalTarget)\b/.test(turtle)) modules.push('IO');
  if (/rml:(functionExecution|function)\b/.test(turtle)) modules.push('FNML');
  if (/rml:(gather|gatherAs)\b/.test(turtle)) modules.push('CC');
  if (/rml:(LogicalView|viewOn)\b/.test(turtle)) modules.push('LV');
  return modules.length ? `RML-Core (+${modules.join('/')})` : 'RML-Core';
}

function rmlioProfiles(turtle) {
  const extra = [];
  if (/fnml:/.test(turtle)) extra.push('FNML');
  if (/rmlt:/.test(turtle)) extra.push('RMLT');
  if (/d2rq:/.test(turtle)) extra.push('D2RQ');
  if (/td:|wotsec:|hctl:/.test(turtle)) extra.push('WOT');
  return extra.length ? `RML.io (${extra.join('/')})` : 'RML.io';
}

const TABS = /<div id="(tabs-[\w-]+)" class="nanotabs">([\s\S]*?)<\/ul>\s*((?:<div id="[^"]+">\s*<pre[\s\S]*?<\/pre>\s*<\/div>\s*)+)<\/div>/g;
const TAB = /<div id="([^"]+)">\s*<pre ([^>]*)>([\s\S]*?)<\/pre>\s*<\/div>/g;

async function main() {
  let html = fs.readFileSync(SPEC, 'utf8');
  const report = { generated: [], kept: [], failed: [] };
  const replacements = [];

  for (const match of html.matchAll(TABS)) {
    const [block, tabsID] = match;
    const indent = (html.slice(0, match.index).match(/[ \t]*$/) || [''])[0];
    const [, firstTabID, firstPreAttributes, yarrrmlHTML] = [...match[3].matchAll(TAB)][0];
    const exampleID = (firstPreAttributes.match(/id="([^"]+)"/) || [])[1];
    const title = (firstPreAttributes.match(/title="([^"]*)"/) || [])[1] || '';
    const yarrrml = dedent(unescapeHTML(yarrrmlHTML));
    const completed = completeDocument(yarrrml);

    if (!completed || !exampleID) {
      report.kept.push(exampleID || tabsID);
      continue;
    }

    const { document, focus } = completed;
    const includeMetadata = focus === 'Dataset';
    let core;
    let rmlio;
    try {
      core = convert(RMLKGCGenerator, document, includeMetadata);
      rmlio = convert(RMLGenerator, document, includeMetadata);
    } catch (error) {
      report.failed.push(`${exampleID}: ${error.message}`);
      continue;
    }
    const coreTurtle = specTurtle(core, { focus, prefixes: RMLCORE_PREFIXES });
    const rmlioTurtle = specTurtle(rmlio, { focus, prefixes: RMLIO_PREFIXES });

    // The test case of the parser.
    const fixture = path.join(FIXTURES, exampleID.replace(/^example-/, '').replace(/-y+a?r+m+l(?=-|$)/, ''));
    fs.mkdirSync(fixture, { recursive: true });
    fs.writeFileSync(path.join(fixture, 'mapping.yarrrml.yml'), document);
    fs.writeFileSync(path.join(fixture, 'mapping.ttl'), await fixtureTurtle(core));
    fs.writeFileSync(path.join(fixture, 'mapping.rml.ttl'), await fixtureTurtle(rmlio));
    fs.writeFileSync(path.join(fixture, 'options.json'), JSON.stringify({ includeMetadata, comparison: 'strict' }) + '\n');

    const base = firstTabID.replace(/-\d+$/, '');
    const i1 = indent + '  ';
    const i2 = i1 + '  ';
    const pre = (id, cls, t, body) => `${i2}<pre id="${id}" class="${cls}" title="${escapeHTML(t)}">\n${indentBlock(escapeHTML(body), i2 + '  ')}\n${i2}</pre>`;
    const coreLabel = rmlCoreProfiles(coreTurtle);
    const rmlioLabel = rmlioProfiles(rmlioTurtle);
    const replacement = [
      `<div id="${tabsID}" class="nanotabs">`,
      `${i1}<ul>`,
      `${i1}  <li><a href="#${base}-1" class="selected">YARRRML</a></li>`,
      `${i1}  <li><a href="#${base}-2">${coreLabel}</a></li>`,
      `${i1}  <li><a href="#${base}-3">${rmlioLabel}</a></li>`,
      `${i1}</ul>`,
      `${i1}<div id="${base}-1">`,
      pre(exampleID, 'nohighlight example', title, yarrrml),
      `${i1}</div>`,
      `${i1}<div id="${base}-2">`,
      pre(`${exampleID}-rmlcore`, 'example', `${title} (${coreLabel})`, coreTurtle),
      `${i1}</div>`,
      `${i1}<div id="${base}-3">`,
      pre(`${exampleID}-rmlio`, 'example', `${title} (${rmlioLabel})`, rmlioTurtle),
      `${i1}</div>`,
      `${indent}</div>`,
    ].join('\n');

    replacements.push([block, replacement]);
    report.generated.push({ exampleID, core: coreLabel, rmlio: rmlioLabel, warnings: [...new Set([...core.warnings, ...rmlio.warnings])] });
  }

  replacements.forEach(([block, replacement]) => {
    html = html.replace(block, () => replacement);
  });
  fs.writeFileSync(SPEC, html);

  report.generated.forEach(g => console.log(`${g.exampleID}: ${g.core} | ${g.rmlio}${g.warnings.length ? '\n    ' + g.warnings.join('\n    ') : ''}`));
  console.log(`\n${report.generated.length} examples generated; kept as they are: ${report.kept.join(', ') || 'none'}`);
  if (report.failed.length) {
    console.log(`\nNot converted (the tabs are kept):\n  ${report.failed.join('\n  ')}`);
    process.exitCode = 1;
  }
}

main().catch(error => {
  console.error(error);
  process.exit(1);
});
