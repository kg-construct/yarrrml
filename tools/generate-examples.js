/**
 * Generates the rules of the YARRRML examples in dev.html with YARRRML-Parser.
 *
 * Every tabbed example (a div.nanotabs whose first tab is the YARRRML) gets two tabs with the generated rules:
 * RML Core (the RMLKGC output of the parser) and RML of rml.io (the RML output), each named after the profiles it uses.
 * Every example also becomes a test case of the parser, in <parser>/test/spec-examples/<example id>, so that a change
 * of the parser that changes an example fails its tests.
 *
 * Usage: node tools/generate-examples.js [--force] [path to yarrrml-parser] (default: ../yarrrml-parser next to the spec)
 * The script is disabled until YARRRML-Parser implements PARSER-TODO.md (see tools/parser-pending.js); --force runs it anyway.
 * Examples that are not YARRRML documents (such as `person: ...`) keep their tabs as they are.
 * An example without mappings (only sources, targets, or authors) is converted with a mapping that uses them,
 * and its tabs show only the rules of those sources, targets, or authors. An example with only views uses all of them,
 * and shows the views.
 * The rules of the examples in DECLARED_PREFIXES are shown with the declarations of the prefixes they use.
 */

const fs = require('fs');
const path = require('path');

const { refuseWhilePending } = require('./parser-pending.js');

if (require.main === module) {
  refuseWhilePending('tools/generate-examples.js');
}

const ARGS = process.argv.slice(2).filter(arg => arg !== '--force');
const SPEC = path.resolve(__dirname, '..', 'dev.html');
const PARSER = path.resolve(ARGS[0] || path.resolve(__dirname, '..', '..', 'yarrrml-parser'));
const FIXTURES = path.join(PARSER, 'test', 'spec-examples');

const RMLGenerator = require(path.join(PARSER, 'lib', 'rml-generator.js'));
const RMLKGCGenerator = require(path.join(PARSER, 'lib', 'rmlkgc-generator.js'));
const namespaces = require(path.join(PARSER, 'lib', 'namespaces.js')).asMap();
const Logger = require(path.join(PARSER, 'lib', 'logger.js'));
const { prettyTurtle } = require(path.join(PARSER, 'lib', 'pretty-turtle.js'));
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

// The examples whose rules are shown with their prefix declarations, because the prefixes are their topic
// ("Prefixes and namespaces"); the rules of the other examples are shown without them.
const DECLARED_PREFIXES = new Set(['example-custom-prefixes']);

// The declarations of the prefixes that the rules use, in the order of their first use (strings and IRIs left out).
function withDeclarations(turtle, prefixes) {
  const code = turtle.replace(/"(?:[^"\\]|\\.)*"/g, '""').replace(/<[^>\s]*>/g, '<>');
  const used = [...new Set([...code.matchAll(/(?<![\w:#/-])([A-Za-z][\w-]*):(?=[A-Za-z_])/g)].map(m => m[1]))]
    .filter(prefix => prefixes[prefix]);
  const declarations = used.map(prefix => `@prefix ${prefix}: <${prefixes[prefix]}> .`).join('\n');
  return declarations ? `${declarations}\n\n${turtle}` : turtle;
}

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
      const names = Object.keys(parsed.sources);
      const onlyViews = names.every(name => parsed.sources[name] && parsed.sources[name].viewOn !== undefined);
      focus = onlyViews ? 'LogicalView' : 'LogicalSource';
      hiddenMapping = [
        'mappings:', '  person:', `    sources: ${onlyViews ? `[${names.join(', ')}]` : names[0]}`, '    subjects: http://example.org/$(id)',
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
 * The quads as the spec shows them: the readable form that the parser writes (compact), without the labels of the rules,
 * which only repeat their names, and with the names of the rules relative to the spec.
 */
function forSpec({ generator, quads, baseIRI }, focus) {
  const { namedNode, quad } = N3.DataFactory;
  const named = new Set(quads.filter(q => q.predicate.value === RDF + 'type' && /(TriplesMap|LogicalSource|LogicalTarget)$/.test(q.object.value))
    .map(q => termKey(q.subject)));
  // The labels of the rules only repeat their names, which the spec shows as <#name>.
  quads = quads.filter(q => !(q.predicate.value === RDFS_LABEL && named.has(termKey(q.subject))));
  // The part of the rules to show is selected on the explicit rules, whose classes compact leaves out.
  if (focus) {
    quads = focusOn(quads, focus);
  }
  quads = generator.compact(quads);

  // The generators name the rules; the spec shows those names relative to the spec (<#person>),
  // unless the example names them itself (ruleBase).
  if (namesItsRules({ generator, baseIRI })) {
    return quads;
  }
  const rename = t => (t.termType === 'NamedNode' && t.value.startsWith(baseIRI) ?
    namedNode(`${SPEC_BASE}#${t.value.slice(baseIRI.length)}`) : t);
  return quads.map(q => quad(rename(q.subject), q.predicate, rename(q.object), q.graph));
}

// The rules of the spec are relative to the spec (<#person>).
const SPEC_BASE = 'http://example.com/spec';
const namesItsRules = ({ generator, baseIRI }) => baseIRI !== generator.constructor.defaultBaseIRI;

function specTurtle(result, { focus, prefixes, declare = false }) {
  // Triples maps first, then the rest, in the order of the parser.
  const quads = forSpec(result, focus);
  const isTriplesMapQuad = q => quads.some(t => t.subject.equals(q.subject) && t.predicate.value === RDF + 'type' && /TriplesMap$/.test(t.object.value));
  const ordered = [...quads.filter(isTriplesMapQuad), ...quads.filter(q => !isTriplesMapQuad(q))];
  const generated = namesItsRules(result) ? result.baseIRI : `${SPEC_BASE}#`;
  // The views that an example with only views shows are each written on their own, as triples maps are.
  const keep = focus === 'LogicalView' ? /(TriplesMap|LogicalView)$/ : undefined;
  const turtle = prettyTurtle(ordered, { prefixes, base: SPEC_BASE, generated, keep, declarations: false }).trim();
  return declare ? withDeclarations(turtle, prefixes) : turtle;
}

/* Generation */

function convert(Generator, yarrrml, includeMetadata) {
  const generator = new Generator({ includeMetadata });
  const quads = generator.convert(yarrrml);
  const warnings = Logger.getAll().filter(l => l.level === 'WARN').map(l => l.message);
  // The parser warns, with the name of the format, about what the format does not define: such an example has no tab for it.
  const unsupported = warnings.filter(w => w.startsWith(`${Generator.formatName}:`));
  return { generator, quads, baseIRI: generator.getBaseIRI(), warnings, unsupported };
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
  const label = modules.length ? `RML-Core (+${modules.join('/')})` : 'RML-Core';
  return [label, ...sourceProfiles(turtle)].join(' and ');
}

function rmlioProfiles(turtle) {
  const extra = [];
  if (/fnml:/.test(turtle)) extra.push('FNML');
  if (/rmlt:/.test(turtle)) extra.push('RMLT');
  extra.push(...sourceProfiles(turtle));
  return extra.length ? `RML.io (${extra.join('/')})` : 'RML.io';
}

// The vocabularies that both formats use to describe sources: D2RQ for databases, and the Web of Things.
function sourceProfiles(turtle) {
  const profiles = [];
  if (/d2rq:/.test(turtle)) profiles.push('D2RQ');
  if (/td:|wotsec:|hctl:/.test(turtle)) profiles.push('WOT');
  return profiles;
}

// A tab holds one or more pre elements (the Input tab has one per input file, each with its path).
const TABS = /<div id="(tabs-[\w-]+)" class="nanotabs">([\s\S]*?)<\/ul>\s*((?:<div id="[^"]+">[\s\S]*?<\/pre>\s*<\/div>\s*)+)<\/div>/g;
const TAB = /<div id="([^"]+)">\s*<pre ([^>]*)>([\s\S]*?)<\/pre>\s*<\/div>/g;

/**
 * The tabbed examples of a spec: the block of each, and the YARRRML of its first tab.
 * @returns {{block, tabsID, indent, base, exampleID, title, yarrrml}[]}
 */
function tabbedExamples(html) {
  return [...html.matchAll(TABS)].map(match => {
    const [block, tabsID] = match;
    const [, firstTabID, firstPreAttributes, yarrrmlHTML] = [...match[3].matchAll(TAB)][0];
    return {
      block,
      tabsID,
      indent: (html.slice(0, match.index).match(/[ \t]*$/) || [''])[0],
      base: firstTabID.replace(/-\d+$/, ''),
      exampleID: (firstPreAttributes.match(/id="([^"]+)"/) || [])[1],
      title: (firstPreAttributes.match(/title="([^"]*)"/) || [])[1] || '',
      yarrrml: dedent(unescapeHTML(yarrrmlHTML)),
    };
  });
}

// The block of a tabbed example with the given tabs ({label, id, cls, title, body}), the first one selected.
function renderTabs({ tabsID, base, indent }, tabs) {
  const i1 = indent + '  ';
  const i2 = i1 + '  ';
  // The tabs are one example (an aside.example around the tabs, with the title of the example), so their pre elements are not examples themselves.
  const pre = (id, cls, t, body) => `${i2}<pre id="${id}"${cls ? ` class="${cls}"` : ''} title="${escapeHTML(t)}">\n${indentBlock(escapeHTML(body), i2 + '  ')}\n${i2}</pre>`;
  return [
    `<div id="${tabsID}" class="nanotabs">`,
    `${i1}<ul>`,
    ...tabs.map((tab, i) => `${i1}  <li><a href="#${base}-${i + 1}"${i === 0 ? ' class="selected"' : ''}>${tab.label}</a></li>`),
    `${i1}</ul>`,
    ...tabs.flatMap((tab, i) => [`${i1}<div id="${base}-${i + 1}">`, pre(tab.id, tab.cls, tab.title, tab.body), `${i1}</div>`]),
    `${indent}</div>`,
  ].join('\n');
}

async function main() {
  let html = fs.readFileSync(SPEC, 'utf8');
  const report = { generated: [], kept: [], failed: [] };
  const replacements = [];

  for (const example of tabbedExamples(html)) {
    const { block, tabsID, exampleID, title, yarrrml } = example;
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
    const declare = DECLARED_PREFIXES.has(exampleID);
    const coreTurtle = specTurtle(core, { focus, prefixes: RMLCORE_PREFIXES, declare });
    const rmlioTurtle = specTurtle(rmlio, { focus, prefixes: RMLIO_PREFIXES, declare });
    if ([[core, coreTurtle], [rmlio, rmlioTurtle]].some(([result, turtle]) => !turtle && !result.unsupported.length)) {
      report.failed.push(`${exampleID}: the generated rules to show are empty`);
      continue;
    }

    // The test case of the parser.
    const fixture = path.join(FIXTURES, exampleID.replace(/^example-/, '').replace(/-y+a?r+m+l(?=-|$)/, ''));
    fs.mkdirSync(fixture, { recursive: true });
    fs.writeFileSync(path.join(fixture, 'mapping.yarrrml.yml'), document);
    // A format that cannot express the example has no tab, and so no expected rules.
    for (const [file, result] of [['mapping.ttl', core], ['mapping.rml.ttl', rmlio]]) {
      if (result.unsupported.length) {
        fs.rmSync(path.join(fixture, file), { force: true });
      } else {
        fs.writeFileSync(path.join(fixture, file), await fixtureTurtle(result));
      }
    }
    fs.writeFileSync(path.join(fixture, 'options.json'), JSON.stringify({ includeMetadata, comparison: 'strict' }) + '\n');

    const coreLabel = rmlCoreProfiles(coreTurtle);
    const rmlioLabel = rmlioProfiles(rmlioTurtle);
    const tabs = [
      { label: 'YARRRML', id: exampleID, cls: 'nohighlight', title, body: yarrrml },
      !core.unsupported.length && { label: coreLabel, id: `${exampleID}-rmlcore`, cls: '', title: `${title} (${coreLabel})`, body: coreTurtle },
      !rmlio.unsupported.length && { label: rmlioLabel, id: `${exampleID}-rmlio`, cls: '', title: `${title} (${rmlioLabel})`, body: rmlioTurtle },
    ].filter(Boolean);

    replacements.push([block, renderTabs(example, tabs)]);
    report.generated.push({
      exampleID,
      core: core.unsupported.length ? 'no RML-Core tab' : coreLabel,
      rmlio: rmlio.unsupported.length ? 'no RML.io tab' : rmlioLabel,
      warnings: [...new Set([...core.warnings, ...rmlio.warnings])],
    });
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

// tools/derive-standard.js generates the examples of the standardization input with the same steps.
module.exports = {
  tabbedExamples, renderTabs, completeDocument, convert, specTurtle, RMLKGCGenerator, RMLCORE_PREFIXES, DECLARED_PREFIXES,
};

if (require.main === module) {
  main().catch(error => {
    console.error(error);
    process.exit(1);
  });
}
