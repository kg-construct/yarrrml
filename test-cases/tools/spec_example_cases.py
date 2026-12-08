"""Complete a spec example into a test case that can be checked like the other cases.

The spec shows what an example is about, not always a complete document. tools/spec_examples.py keeps the spec's own
tabs in spec/ of the case folder, and this module writes the case next to them:

  mapping.yml   the YARRRML, completed with as little as possible (every addition is marked "# Not in the spec"):
                - the prefix ex, which the examples use without declaring it;
                - the source that a mapping leaves out when it is not the topic: data/person.csv as CSV,
                  as tools/generate-io.js of the spec reads it;
                - for a document without mappings (only sources, targets or authors), the mapping that the spec's
                  tools/generate-examples.js adds to use them;
                - what tools/spec-examples-completions.yml gives for an example (input files, a whole document).
  mapping.ttl   the RML of the spec with the rules of these additions, all shortcuts of the RML specs expanded;
                the spec's RML is thus a part of it
  output.nq     the output of the spec as N-Quads; without an Output tab, BURP's output of mapping.ttl
                (an example whose triples all go to targets has an empty default output)
  README.md     title, spec, **Error expected?**, **Warning expected?**, **Default Base IRI** (http://example.org/, as
                the spec runs its examples), and the notes that list what was added
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml
from rdflib import BNode, Dataset, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection

from rml_compare import RULES_BASE, expand_shortcuts

RML = Namespace("http://w3id.org/rml/")
RDF = Namespace("http://www.w3.org/1999/02/22-rdf-syntax-ns#")
# Prefixes of the examples that the spec uses without declaring them ("Prefixes of the examples").
EXAMPLE_PREFIXES = {"ex": "http://example.org/", "rmlfn": "https://w3id.org/rml/fnml/functions#"}
BASE_IRI = "http://example.org/"  # the base IRI with which the spec runs its examples (tools/generate-io.js)
IMPLIED_SOURCE = "data/person.csv"
ADDED = "# Not in the spec"
MAPPING_KEYS = ("mappings", "mapping", "m")
SOURCE_KEYS = ("sources", "source", "s")
DEFAULT_COLUMNS = {"id": ["1", "2"], "firstname": ["Alice", "Bob"], "name": ["Alice", "Bob"]}

# The order of the properties in the written rules; others follow alphabetically.
ORDER = [RDF.type] + [RML[p] for p in (
    "logicalSource", "viewOn", "source", "path", "root", "referenceFormulation", "iterator", "encoding", "null",
    "field", "fieldName", "leftJoin", "innerJoin", "parentLogicalView", "joinCondition", "structuralAnnotation",
    "onFields", "targetView", "targetFields", "baseIRI", "subjectMap", "predicateObjectMap", "predicateMap",
    "objectMap", "graphMap", "parentTriplesMap", "joinCondition", "childMap", "parentMap", "template", "reference",
    "constant", "functionExecution", "function", "functionMap", "input", "parameter", "parameterMap",
    "inputValueMap", "returnMap", "datatypeMap", "languageMap", "termType", "gather", "gatherAs", "strategy",
    "logicalTarget", "serialization", "target", "compression", "mode")]
RANK = {p: i for i, p in enumerate(ORDER)}


# ------------------------------------------------------------------ YARRRML

def _mappings(doc):
    for k in MAPPING_KEYS:
        if isinstance(doc.get(k), dict):
            return k, doc[k]
    return None, None


def _uses_references(value):
    return "$(" in yaml.safe_dump(value)


def _insert_under(text, key_line_re, line):
    """Insert line as the first child of the block whose key matches key_line_re (indented as that block's children)."""
    lines = text.split("\n")
    for i, l in enumerate(lines):
        m = re.match(key_line_re, l)
        if not m:
            continue
        indent = len(l) - len(l.lstrip())
        child = next((len(x) - len(x.lstrip()) for x in lines[i + 1:] if x.strip()), indent + 2)
        child = child if child > indent else indent + 2
        lines[i + 1:i + 1] = [" " * child + ADDED + ": " + line[1], " " * child + line[0]]
        return "\n".join(lines)
    raise ValueError(f"no line matching {key_line_re}")


def hidden_mapping(doc):
    """The mapping that the spec's tools/generate-examples.js adds to a document without mappings, and its kind."""
    if isinstance(doc.get("sources"), dict):
        names = list(doc["sources"])
        if all(isinstance(doc["sources"][n], dict) and "viewOn" in doc["sources"][n] for n in names):
            return None, None  # only views: completed by hand (tools/spec-examples-completions.yml)
        return "sources", ["mappings:", "  person:", f"    sources: {names[0]}", "    subjects: http://example.org/$(id)"]
    if isinstance(doc.get("targets"), dict):
        return "targets", ["mappings:", "  person:", "    sources: data.csv~csv", "    subjects:",
                           "      value: http://example.org/$(id)", f"      targets: {list(doc['targets'])[0]}"]
    if any(k in doc for k in ("authors", "author", "a")):
        return "authors", ["mappings:", "  person:", "    sources: data.csv~csv", "    subjects: http://example.org/$(id)"]
    return None, None


def complete_yarrrml(text, implied_source=True):
    """The completed YARRRML, the notes on what was added, and how (for the RML): a dict with keys
    implied (names of mappings that got data/person.csv), hidden (kind, document) or None.
    Every mapping without a source gets data/person.csv, as the spec runs its examples (a triples map without a logical
    source reads it), unless implied_source is false: an example about a mapping without a source."""
    notes, how = [], {"implied": [], "hidden": None}
    if re.search(r"(^|\s)\.\.\.(\s|$)", text):
        raise ValueError("the YARRRML has `...`: give the completed document in tools/spec-examples-completions.yml")
    doc = yaml.safe_load(text)
    key, mappings = _mappings(doc)
    if mappings is None:
        kind, lines = hidden_mapping(doc)
        if not kind:
            raise ValueError("a document without mappings: give the completed document in tools/spec-examples-completions.yml")
        text = text.rstrip("\n") + f"\n\n{ADDED}: a mapping that uses the example.\n" + "\n".join(lines) + "\n"
        how["hidden"] = (kind, doc)
        notes.append(f"Added a mapping `person` that uses the {kind} of the example, as the spec does to generate its "
                     f"RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.")
    else:
        for name, m in mappings.items():
            if implied_source and isinstance(m, dict) and not any(k in m for k in SOURCE_KEYS):
                text = _insert_under(text, rf"^\s+{re.escape(name)}:\s*$",
                                     (f"sources: {IMPLIED_SOURCE}~csv", "the source that the example leaves out."))
                how["implied"].append(name)
        # The spec: a processor SHOULD warn about a mapping without a source that uses references.
        how["warns"] = any(_uses_references(mappings[n]) for n in how["implied"])
        if how["implied"]:
            notes.append(f"Added `sources: {IMPLIED_SOURCE}~csv` to the mapping"
                         f"{'s' if len(how['implied']) > 1 else ''} {', '.join(f'`{n}`' for n in how['implied'])}: "
                         "the example leaves out its source, which the spec reads from that file.")
    for prefix, ns in EXAMPLE_PREFIXES.items():
        if re.search(r"(^|[\s\[,{(])" + prefix + ":", text) and not ((doc.get("prefixes") or {}).get(prefix)):
            block = f"  {ADDED}: the prefix that the examples use without declaring it.\n  {prefix}: {ns}\n"
            if re.search(r"^prefixes:\s*$", text, re.M):
                text = re.sub(r"^prefixes:\s*\n", lambda m: m.group(0) + block, text, count=1, flags=re.M)
            else:
                text = "prefixes:\n" + block + "\n" + text
            notes.append(f"Added the prefix `{prefix}` (`{ns}`), which the examples use without declaring it.")
    return text, notes, how


def implied_data(yarrrml):
    """data/person.csv for the references of the completed YARRRML (when the spec gives no input)."""
    cols = list(dict.fromkeys(re.findall(r"\$\(([A-Za-z0-9_]+)\)", yarrrml))) or ["id"]
    rows = [",".join(cols)] + [",".join(DEFAULT_COLUMNS.get(c, [f"{c}{i}" for i in (1, 2)])[i] for c in cols)
                               for i in range(2)]
    return "\n".join(rows) + "\n"


# ------------------------------------------------------------------ RML

def _file_source(g, path, formulation):
    ls, src = BNode(), BNode()
    g.add((ls, RML.source, src))
    g.add((src, RDF.type, RML.FilePath))
    g.add((src, RML.path, Literal(path)))
    g.add((src, RML.root, RML.MappingDirectory))
    g.add((ls, RML.referenceFormulation, RML[formulation]))
    return ls


def rule(name):
    return URIRef(f"{RULES_BASE}#{name}")


def complete_rml(spec_rml, how, extra_turtle=""):
    """The RML of the spec with the rules of the additions (how: from complete_yarrrml), shortcuts expanded."""
    g = Graph()
    g.parse(data=spec_rml, format="turtle", publicID=RULES_BASE)
    if how["implied"]:
        # The triples maps of the mappings that got the implied source: those without a logical source.
        for tm in set(g.subjects(RDF.type, RML.TriplesMap)) | set(g.subjects(RML.subjectMap, None)):
            if (tm, RML.logicalSource, None) not in g:
                g.add((tm, RML.logicalSource, _file_source(g, IMPLIED_SOURCE, "CSV")))
    if how["hidden"]:
        kind, doc = how["hidden"]
        tm, sm = rule("person"), BNode()
        g.add((tm, RDF.type, RML.TriplesMap))
        g.add((tm, RML.subjectMap, sm))
        g.add((sm, RML.template, Literal("http://example.org/{id}")))
        if kind == "sources":
            g.add((tm, RML.logicalSource, rule(list(doc["sources"])[0])))
        else:
            g.add((tm, RML.logicalSource, _file_source(g, "data.csv", "CSV")))
        if kind == "targets":
            g.add((sm, RML.logicalTarget, rule(list(doc["targets"])[0])))
    if extra_turtle:
        decl = "@prefix rml: <http://w3id.org/rml/> .\n@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n"
        g.parse(data=decl + extra_turtle, format="turtle", publicID=RULES_BASE)
    return expand_shortcuts(g)


def turtle(g: Graph, prefixes: dict, order=()):
    """The rules in the layout of the expected RML of the cases: named resources in the given order (then the rest),
    blank nodes nested, properties in a fixed order."""
    ns = {p: URIRef(u) for p, u in prefixes.items()}
    used = set()
    refs = {}
    for _, _, o in g:
        if isinstance(o, BNode):
            refs[o] = refs.get(o, 0) + 1

    def term(t):
        if isinstance(t, URIRef):
            s = str(t)
            if s.startswith(RULES_BASE):
                return "<" + s[len(RULES_BASE):] + ">"
            for p, u in sorted(ns.items(), key=lambda x: -len(x[1])):
                local = s[len(u):]
                if s.startswith(u) and re.fullmatch(r"[A-Za-z_][\w.-]*|", local) and not local.endswith("."):
                    used.add(p)
                    return f"{p}:{local}"
            return f"<{s}>"
        if isinstance(t, Literal):
            if t.datatype:
                return Literal(str(t)).n3() + "^^" + term(t.datatype)
            return t.n3()
        return f"_:{t}"

    def props(n):
        # a nested blank node sorts by its printed form: its label differs on every run
        return sorted(g.predicate_objects(n), key=lambda po: (RANK.get(po[0], len(RANK)), str(po[0]),
                                                              obj(po[1], "") if isinstance(po[1], BNode) else str(po[1])))

    def obj(o, ind):
        if isinstance(o, BNode) and refs.get(o, 0) == 1:
            if (o, RDF.first, None) in g:
                return "( " + " ".join(obj(x, ind) for x in Collection(g, o)) + " )"
            body = props(o)
            simple = len(body) == 1 and not isinstance(body[0][1], BNode)
            if simple:
                return f"[ {pred(body[0][0])} {obj(body[0][1], ind)} ]"
            return "[\n" + block(o, ind + "  ") + "\n" + ind + "]"
        return term(o)

    def pred(p):
        return "a" if p == RDF.type else term(p)

    def block(n, ind):
        groups = {}
        for p, o in props(n):
            groups.setdefault(p, []).append(o)
        return " ;\n".join(f"{ind}{pred(p)} " + ", ".join(obj(o, ind) for o in os) for p, os in groups.items())

    named = [s for s in dict.fromkeys(g.subjects()) if not isinstance(s, BNode) or refs.get(s, 0) != 1]
    named.sort(key=lambda s: (order.index(s) if s in order else len(order), str(s)))
    body = "\n\n".join(f"{term(s)} " + block(s, "  ").lstrip() + " ." for s in named)
    decl = "".join(f"@prefix {p}: <{prefixes[p]}> .\n" for p in prefixes if p in used)
    return decl + "\n" + body + "\n"


def subject_order(spec_rml):
    """The named resources in the order in which the spec's RML names them."""
    named = [rule(n) for n in re.findall(r"^<#([^>]+)>", spec_rml, re.M)]
    named += [URIRef(i) for i in re.findall(r"^<(https?://[^>]+)>", spec_rml, re.M)]
    return list(dict.fromkeys(named))


# ------------------------------------------------------------------ output

def output_as_nquads(path: Path):
    """The spec's output as N-Quads: triples of the default graph without a graph, blank nodes labelled b0, b1, ...
    in the order of the sorted lines, so that the file does not change from one run to the next."""
    ds = Dataset()
    ds.parse(path, format={".trig": "trig", ".nq": "nquads"}.get(path.suffix, "turtle"))
    default = ds.default_context.identifier
    quads = set()
    for s, p, o, c in ds.quads((None, None, None, None)):
        graph = None if c is None or c == default or str(c) == "urn:x-rdflib:default" else c
        quads.add((s, p, o) if graph is None else (s, p, o, graph))
    return label_blank_nodes(quads)


def label_blank_nodes(quads):
    """N-Quads lines, sorted, with the blank nodes labelled b0, b1, ... in order of appearance."""
    def line(q, names):
        return " ".join(("_:" + names.get(t, "?")) if isinstance(t, BNode) else t.n3() for t in q) + " .\n"
    names = {}
    for q in sorted(quads, key=lambda q: line(q, {})):
        for t in q:
            if isinstance(t, BNode) and t not in names:
                names[t] = f"b{len(names)}"
    return "".join(sorted({line(q, names) for q in quads}))


def burp_output(burp, case: Path):
    """BURP's output of the case's mapping.ttl, as N-Quads (None and the error when BURP fails)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for f in case.rglob("*"):
            rel = f.relative_to(case)
            if f.is_file() and rel.parts[0] != "spec" and rel.name not in ("mapping.yml", "README.md", "output.nq"):
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, tmp / rel)
        rules = (tmp / "mapping.ttl").read_text(encoding="utf-8")
        (tmp / "mapping.ttl").write_text(rules.replace("rml:FilePath", "rml:RelativePathSource"), encoding="utf-8")
        r = subprocess.run(["java", "-jar", burp, "-m", "mapping.ttl", "-b", BASE_IRI, "-o", "output.nq"],
                           cwd=tmp, capture_output=True, text=True, timeout=120)
        out = tmp / "output.nq"
        if r.returncode != 0 or not out.exists():
            msg = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and "SLF4J" not in l]
            return None, " | ".join(msg[-2:])
        return output_as_nquads(out), None
