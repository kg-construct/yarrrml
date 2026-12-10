/**
 * Adds an Input and an Output tab to the examples of standard.html (issue 23).
 *
 * examples/examples.json lists the examples that get these tabs, with the folder of examples/ that holds their input
 * files (null: an example without input, such as a mapping without a source). Several examples can share a folder.
 * For every example, the RML rules of its RML tab are run with BURP,
 * the reference implementation of RML Core, in a copy of that folder, and the generated triples are shown as Turtle
 * (TriG when there are named graphs), without prefix declarations.
 * - A triples map without a logical source reads data/person.csv of the folder, as if the mapping had
 *   `sources: data/person.csv~csv` ("an example leaves out the sources of a mapping when they are not its topic").
 * - A folder with output.ttl has a hand-written output, which is shown instead: for functions that BURP does not
 *   implement, such as those with the prefix rml-fn.
 * - BURP reads a file as rml:RelativePathSource, the older name of rml:FilePath, so the copy of the rules uses that name.
 *
 * The tabs are replaced every time the script runs. The Input tab has the input files under each other, each with its path.
 *
 * Usage: node tools/generate-io.js [path to burp.jar] (default: ../../BURP/target/burp.jar from the spec folder)
 */

const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const SPEC_DIR = path.resolve(__dirname, '..');
const EXAMPLES = path.join(SPEC_DIR, 'examples');
const BURP = path.resolve(process.argv[2] || path.join(SPEC_DIR, '..', '..', 'BURP', 'target', 'burp.jar'));
const BASE_IRI = 'http://example.org/';

const PREFIXES = {
  rml: 'http://w3id.org/rml/',
  ex: 'http://example.org/',
  foaf: 'http://xmlns.com/foaf/0.1/',
  rdf: 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
  rdfs: 'http://www.w3.org/2000/01/rdf-schema#',
  xsd: 'http://www.w3.org/2001/XMLSchema#',
  schema: 'http://schema.org/',
  'rml-fn': 'http://w3id.org/rml/fn/',
};
// The prefixes of the output: those of the examples, without those of the rules.
const OUTPUT_PREFIXES = Object.entries(PREFIXES).filter(([prefix]) => !['rml', 'rml-fn'].includes(prefix));
const RDF = PREFIXES.rdf;

const IMPLIED_SOURCE = 'data/person.csv';
const IMPLIED_LOGICAL_SOURCE = `rml:logicalSource [
    rml:source [ a rml:RelativePathSource ; rml:path "${IMPLIED_SOURCE}" ; rml:root rml:MappingDirectory ] ;
    rml:referenceFormulation rml:CSV
  ] ;`;

// Files can have Windows line endings (git with core.autocrlf); the script works with \n.
const readText = file => fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');

const unescapeHTML = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const escapeHTML = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function dedent(text) {
  const lines = text.replace(/\r/g, '').replace(/^(\s*\n)+/, '').replace(/\s+$/, '').split('\n');
  const indent = Math.min(...lines.filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
  return lines.map(l => l.slice(indent)).join('\n');
}

/* Input */

function filesOf(folder) {
  if (!folder) return [];
  const root = path.join(EXAMPLES, folder);
  const walk = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const full = path.join(dir, entry.name);
    return entry.isDirectory() ? walk(full) : [path.relative(root, full).split(path.sep).join('/')];
  });
  return walk(root).filter(file => file !== 'output.ttl').sort();
}

/* Rules */

// The rules of an example as BURP reads them: with prefixes, rml:RelativePathSource, and the implied source.
function runnableRules(rules, files) {
  const statements = rules.split(/\n\s*\n/).map(statement => {
    if (!/\ba rml:TriplesMap\b/.test(statement) || /rml:logicalSource/.test(statement) || !files.includes(IMPLIED_SOURCE)) {
      return statement;
    }
    return statement.replace(/\ba rml:TriplesMap\s*;/, `a rml:TriplesMap ;\n  ${IMPLIED_LOGICAL_SOURCE}`);
  });
  const declarations = Object.entries(PREFIXES).map(([prefix, ns]) => `@prefix ${prefix}: <${ns}> .`).join('\n');
  return `${declarations}\n\n${statements.join('\n\n')}\n`.replace(/\ba rml:FilePath\b/g, 'a rml:RelativePathSource');
}

function runBURP(rules, folder, files) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'yarrrml-io-'));
  try {
    files.forEach(file => {
      fs.mkdirSync(path.dirname(path.join(dir, file)), { recursive: true });
      fs.copyFileSync(path.join(EXAMPLES, folder, file), path.join(dir, file));
    });
    fs.writeFileSync(path.join(dir, 'mapping.ttl'), runnableRules(rules, files));
    execFileSync('java', ['-jar', BURP, '-m', 'mapping.ttl', '-b', BASE_IRI, '-o', 'output.nq'],
      { cwd: dir, stdio: ['ignore', 'pipe', 'pipe'] });
    return fs.readFileSync(path.join(dir, 'output.nq'), 'utf8');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

/* Output: N-Quads as Turtle or TriG */

const TERM = /<([^>]*)>|_:(\S+)|"((?:[^"\\]|\\.)*)"(?:@([\w-]+)|\^\^<([^>]*)>)?/g;

function parseNQuads(nquads) {
  // An RDF dataset is a set: a quad that BURP writes twice is one quad.
  return [...new Set(nquads.split('\n'))].filter(line => line.trim() && !line.startsWith('#')).map(line => {
    const terms = [...line.matchAll(TERM)].map(m => {
      if (m[1] !== undefined) return { type: 'iri', value: m[1] };
      if (m[2] !== undefined) return { type: 'blank', value: m[2] };
      return { type: 'literal', value: m[3], language: m[4], datatype: m[5] };
    });
    return { subject: terms[0], predicate: terms[1], object: terms[2], graph: terms[3] || null };
  });
}

const key = term => (term ? `${term.type}:${term.value}:${term.language || ''}:${term.datatype || ''}` : '');
const naturalCompare = (a, b) => a.localeCompare(b, 'en', { numeric: true });

function iri(value) {
  if (value === RDF + 'type') return 'a';
  for (const [prefix, ns] of OUTPUT_PREFIXES) {
    const local = value.slice(ns.length);
    if (value.startsWith(ns) && /^[A-Za-z_][\w-]*$/.test(local)) return `${prefix}:${local}`;
  }
  return `<${value}>`;
}

function formatGraph(quads, shared, labels) {
  const bySubject = new Map();
  quads.forEach(q => {
    if (!bySubject.has(key(q.subject))) bySubject.set(key(q.subject), { term: q.subject, quads: [] });
    bySubject.get(key(q.subject)).quads.push(q);
  });
  const references = new Map();
  quads.filter(q => q.object.type === 'blank').forEach(q => references.set(key(q.object), (references.get(key(q.object)) || 0) + 1));
  // A blank node that is the object of exactly one triple is written where it is used.
  // A blank node in several graphs always has a label, so that it is recognizably the same node.
  const inline = term => term.type === 'blank' && references.get(key(term)) === 1 && !shared.has(key(term));
  const label = term => {
    if (!labels.has(key(term))) labels.set(key(term), `_:b${labels.size}`);
    return labels.get(key(term));
  };

  const listItems = term => {
    const items = [];
    let node = term;
    while (node.type === 'blank') {
      const entry = bySubject.get(key(node));
      const ps = entry ? entry.quads : [];
      const first = ps.find(q => q.predicate.value === RDF + 'first');
      const rest = ps.find(q => q.predicate.value === RDF + 'rest');
      if (ps.length !== 2 || !first || !rest || (node !== term && !inline(node))) return null;
      items.push(first.object);
      node = rest.object;
    }
    return node.type === 'iri' && node.value === RDF + 'nil' ? items : null;
  };

  const format = (term, indent) => {
    if (term.type === 'iri') return iri(term.value);
    if (term.type === 'literal') {
      const text = `"${term.value}"`;
      if (term.language) return `${text}@${term.language}`;
      if (term.datatype && term.datatype !== PREFIXES.xsd + 'string') return `${text}^^${iri(term.datatype)}`;
      return text;
    }
    if (!inline(term)) return label(term);
    const items = listItems(term);
    if (items) return `( ${items.map(item => format(item, indent)).join(' ')} )`;
    const entry = bySubject.get(key(term));
    return entry ? `[ ${predicateObjects(entry.quads, indent, ' ; ')} ]` : '[]';
  };

  const predicateObjects = (subjectQuads, indent, separator) => {
    const byPredicate = new Map();
    subjectQuads.forEach(q => {
      if (!byPredicate.has(q.predicate.value)) byPredicate.set(q.predicate.value, []);
      byPredicate.get(q.predicate.value).push(q.object);
    });
    const predicates = [...byPredicate.keys()].sort((a, b) => (a === RDF + 'type' ? -1 : b === RDF + 'type' ? 1 : naturalCompare(iri(a), iri(b))));
    return predicates.map(p => `${iri(p)} ${byPredicate.get(p).map(o => format(o, indent)).sort(naturalCompare).join(', ')}`).join(separator);
  };

  const roots = [...bySubject.values()].filter(entry => !inline(entry.term));
  // IRIs first, in the order of their IRI, then blank nodes, in the order of what is said about them.
  const sortKey = entry => (entry.term.type === 'iri' ? `0 ${entry.term.value}` : `1 ${predicateObjects(entry.quads, '', ' ; ')}`);
  roots.sort((a, b) => naturalCompare(sortKey(a), sortKey(b)));
  const statements = roots.map(entry => {
    const labelled = references.has(key(entry.term)) || shared.has(key(entry.term));
    const subject = entry.term.type === 'blank' ? (labelled ? label(entry.term) : '[]') : iri(entry.term.value);
    return `${subject} ${predicateObjects(entry.quads, '  ', ' ;\n  ')} .`;
  });
  return statements.join('\n\n');
}

function toTurtle(nquads) {
  const quads = parseNQuads(nquads);
  const graphOf = q => key(q.graph);
  const graphs = new Map();
  quads.forEach(q => {
    if (!graphs.has(graphOf(q))) graphs.set(graphOf(q), { name: q.graph, quads: [] });
    graphs.get(graphOf(q)).quads.push(q);
  });
  const graphsOfBlank = new Map();
  quads.forEach(q => [q.subject, q.object].filter(t => t.type === 'blank').forEach(t => {
    if (!graphsOfBlank.has(key(t))) graphsOfBlank.set(key(t), new Set());
    graphsOfBlank.get(key(t)).add(graphOf(q));
  }));
  const shared = new Set([...graphsOfBlank].filter(([, gs]) => gs.size > 1).map(([k]) => k));
  // A blank node that is the name of a graph always has a label.
  graphs.forEach(({ name }, k) => { if (name && name.type === 'blank') shared.add(k); });
  // The default graph first, then IRIs, in the order of their IRI, then blank nodes, in the order of their triples:
  // the identifiers that BURP generates differ in every run.
  const sortKey = ({ name, quads: graphQuads }) => {
    if (!name) return '';
    return name.type === 'iri' ? `0 ${name.value}` : `1 ${formatGraph(graphQuads, shared, new Map())}`;
  };
  const sorted = [...graphs.values()].sort((a, b) => naturalCompare(sortKey(a), sortKey(b)));
  const labels = new Map();
  return sorted.map(({ name, quads: graphQuads }) => {
    if (name && name.type === 'blank' && !labels.has(key(name))) labels.set(key(name), `_:b${labels.size}`);
    const graph = name && (name.type === 'blank' ? labels.get(key(name)) : iri(name.value));
    const body = formatGraph(graphQuads, shared, labels);
    return graph ? `${graph} {\n${body.split('\n').map(l => (l ? '  ' + l : l)).join('\n')}\n}` : body;
  }).join('\n\n');
}

/* Tabs */

const TABS = /<div id="(tabs-[\w-]+)" class="nanotabs">([\s\S]*?)<\/ul>\s*((?:<div id="[^"]+">[\s\S]*?<\/pre>\s*<\/div>\s*)+)<\/div>/g;

function withIOTabs(html, file, manifest, cache, report) {
  const rmlSuffix = '-rml';
  return html.replace(TABS, block => {
    const exampleID = (block.match(/<pre id="([^"]+)"/) || [])[1];
    if (!exampleID || !(exampleID in manifest)) return block;
    const rulesMatch = block.match(new RegExp(`<pre id="${exampleID}${rmlSuffix}"[^>]*>([\\s\\S]*?)</pre>`));
    if (!rulesMatch) {
      report.push(`${file} ${exampleID}: no ${rmlSuffix} tab`);
      return block;
    }
    const folder = manifest[exampleID];
    const files = filesOf(folder);
    const rules = dedent(unescapeHTML(rulesMatch[1]));

    let output;
    const handWritten = folder && path.join(EXAMPLES, folder, 'output.ttl');
    if (handWritten && fs.existsSync(handWritten)) {
      output = readText(handWritten).trim();
    } else {
      const cacheKey = `${folder}\n${rules}`;
      if (!cache.has(cacheKey)) {
        try {
          cache.set(cacheKey, toTurtle(runBURP(rules, folder, files)));
        } catch (error) {
          // BURP writes its errors to stdout; stderr has only logger warnings (SLF4J).
          const lines = `${error.stdout || ''}\n${error.stderr || error.message}`.split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('SLF4J'));
          report.push(`${file} ${exampleID}: BURP failed: ${lines.slice(0, 3).join(' ')}`);
          return block;
        }
      }
      output = cache.get(cacheKey);
    }

    const base = block.match(/<div id="(tab[\w-]*?)-1">/)[1];
    const title = (block.match(/<pre id="[^"]+"[^>]*title="([^"]*)"/) || [])[1] || '';
    const indent = (block.match(/\n([ \t]*)<ul>/) || [, '  '])[1];
    const preIndent = indent + '  ';
    const contentIndent = preIndent + '  ';
    // The tabs are one example (an aside.example around the tabs), so their pre elements are not examples themselves.
    const pre = (id, cls, t, body) => `${preIndent}<pre id="${id}"${cls ? ` class="${cls}"` : ''} title="${t}">\n` +
      `${escapeHTML(body).split('\n').map(l => (l ? contentIndent + l : l)).join('\n')}\n${preIndent}</pre>`;

    const inputs = files.map((f, i) => `${preIndent}<p class="input-file"><code>${escapeHTML(f)}</code></p>\n` +
      pre(`${exampleID}-input-${i + 1}`, 'nohighlight', `${title} (input: ${f})`, readText(path.join(EXAMPLES, folder, f)).trim()));
    const tabs = [
      files.length && { id: `${base}-input`, label: 'Input', content: inputs.join('\n') },
      { id: `${base}-output`, label: 'Output', content: pre(`${exampleID}-output`, '', `${title} (output)`, output || '# no triples') },
    ].filter(Boolean);

    // Earlier Input and Output tabs are replaced.
    let result = block
      .replace(new RegExp(`\\n[ \\t]*<li><a href="#${base}-(?:input(?:-\\d+)?|output)">[^<]*</a></li>`, 'g'), '')
      .replace(new RegExp(`\\n[ \\t]*<div id="${base}-(?:input(?:-\\d+)?|output)">[\\s\\S]*?</pre>\\s*</div>`, 'g'), '');
    result = result.replace(/\n([ \t]*)<\/ul>/, (m, ulIndent) => `${tabs.map(t => `\n${ulIndent}  <li><a href="#${t.id}">${t.label}</a></li>`).join('')}\n${ulIndent}</ul>`);
    result = result.replace(/\n([ \t]*)<\/div>$/, (m, closeIndent) => `${tabs.map(t => `\n${indent}<div id="${t.id}">\n${t.content}\n${indent}</div>`).join('')}\n${closeIndent}</div>`);
    report.push(`${file} ${exampleID}: ${files.length} input${files.length === 1 ? '' : 's'}, ${handWritten && fs.existsSync(handWritten) ? 'hand-written output' : 'output by BURP'}`);
    return result;
  });
}

function main() {
  if (!fs.existsSync(BURP)) {
    console.error(`BURP not found at ${BURP}: pass the path to burp.jar.`);
    process.exit(1);
  }
  const manifest = JSON.parse(fs.readFileSync(path.join(EXAMPLES, 'examples.json'), 'utf8'));
  const cache = new Map();
  const report = [];
  const file = 'standard.html';
  const full = path.join(SPEC_DIR, file);
  const eol = fs.readFileSync(full, 'utf8').includes('\r\n') ? '\r\n' : '\n';
  fs.writeFileSync(full, withIOTabs(readText(full), file, manifest, cache, report).replace(/\n/g, eol));
  report.forEach(line => console.log(line));
  // An example that BURP failed on, or without an RML tab, is in the report; the rest of the manifest is not in standard.html.
  const found = new Set(report.map(l => l.split(' ')[1].replace(/:$/, '')));
  const missing = Object.keys(manifest).filter(id => !found.has(id));
  if (missing.length) console.log(`\nNot found in standard.html: ${missing.join(', ')}`);
}

module.exports = { toTurtle };

if (require.main === module) {
  main();
}
