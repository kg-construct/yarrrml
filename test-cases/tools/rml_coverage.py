"""Build the RML coverage manifest from the kg-construct RML module test cases.

Every RML test-case mapping is normalized (RML shortcuts expanded, defaults made
explicit) and then grouped:

  L1  identical normalized mapping: the cases differ only in RML shortcuts,
      in input data or in expected output. For YARRRML -> RML translation they
      are the same test, so one YARRRML case covers the whole group.
  L2  identical mapping *shape*: as L1, but literal values (paths, references,
      iterators, queries, template text) and constant IRIs are abstracted.
      A suggestion for further merging; review before relying on it.

Usage:
    python tools/rml_coverage.py <dir-with-rml-module-clones> rml-coverage/manifest.csv

<dir> must contain clones of kg-construct/rml-core, rml-io, rml-io-registry,
rml-cc, rml-fnml and rml-lv.
"""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_isomorphic

sys.path.insert(0, str(Path(__file__).parent))
from rml_compare import parse_turtle  # noqa: E402

RML = Namespace("http://w3id.org/rml/")
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDF_TYPE = URIRef(RDF_NS + "type")
# rml-star is deprecated and not covered.
MODULES = ["rml-core", "rml-io", "rml-io-registry", "rml-cc", "rml-fnml", "rml-lv"]
# Constant-valued shortcut properties and the term map property they expand to.
SHORTCUTS = {RML.subject: RML.subjectMap, RML.predicate: RML.predicateMap,
             RML.object: RML.objectMap, RML.graph: RML.graphMap,
             RML.datatype: RML.datatypeMap, RML.language: RML.languageMap}
VOCAB = (str(RML), RDF_NS, "http://www.w3.org/2001/XMLSchema#",
         "https://w3id.org/function/ontology#")


def normalize(g: Graph) -> Graph:
    g = Graph() + g
    # 1. Constant shortcuts -> explicit term maps with rml:constant.
    for s, p, o in list(g):
        if p in SHORTCUTS:
            g.remove((s, p, o))
            tm = BNode()
            g.add((s, SHORTCUTS[p], tm))
            g.add((tm, RML.constant, o))
    # 2. rml:class -> predicate-object map with rdf:type.
    for sm, _, c in list(g.triples((None, RML["class"], None))):
        g.remove((sm, RML["class"], c))
        for tmap in g.subjects(RML.subjectMap, sm):
            pom, pm, om = BNode(), BNode(), BNode()
            g.add((tmap, RML.predicateObjectMap, pom))
            g.add((pom, RML.predicateMap, pm))
            g.add((pm, RML.constant, RDF_TYPE))
            g.add((pom, RML.objectMap, om))
            g.add((om, RML.constant, c))
    # 3. The default graph is implicit.
    for gm in list(g.subjects(RML.constant, RML.defaultGraph)):
        for s, p in list(g.subject_predicates(gm)):
            if p == RML.graphMap:
                g.remove((s, p, gm))
        g.remove((gm, RML.constant, RML.defaultGraph))
    # 4. Explicit default term types for non-constant term maps.
    def has(n, p):
        return (n, p, None) in g
    for p, kind in ((RML.subjectMap, "iri"), (RML.graphMap, "iri"),
                    (RML.predicateMap, "iri"), (RML.objectMap, "object")):
        for tm in set(g.objects(None, p)):
            if has(tm, RML.termType) or has(tm, RML.constant) or has(tm, RML.parentTriplesMap):
                continue
            literal = kind == "object" and any(has(tm, q) for q in (
                RML.reference, RML.datatypeMap, RML.languageMap, RML.functionExecution))
            g.add((tm, RML.termType, RML.Literal if literal else RML.IRI))
    # 5. rdf:type on RML resources is inferable.
    for s, o in list(g.subject_objects(RDF_TYPE)):
        if str(o).startswith(str(RML)):
            g.remove((s, RDF_TYPE, o))
    # 6. Triples map / source IRIs are only names: turn them into blank nodes.
    names = {n: BNode() for n in g.all_nodes()
             if isinstance(n, URIRef) and not n.startswith(VOCAB) and (n, None, None) in g}
    out = Graph()
    for s, p, o in g:
        out.add((names.get(s, s), p, names.get(o, o)))
    return out


def shape(g: Graph) -> Graph:
    """Keep structure and vocabulary; abstract literal values and constant IRIs."""
    out = Graph()
    for s, p, o in g:
        if isinstance(o, Literal):
            o = Literal(re.sub(r"\{[^}]*\}", "{}", str(o)) if p == RML.template else p.n3())
        elif p == RML.constant and isinstance(o, URIRef) and not o.startswith(VOCAB):
            o = URIRef("urn:x:constant")
        out.add((s, p, o))
    return out


def digest(g: Graph) -> str:
    return format(to_isomorphic(g).graph_digest(), "x")[:12]


def readme_meta(d: Path):
    text = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
    title = re.search(r"\*\*Title\*\*:?\s*\"?([^\"\n]*)", text)
    err = re.search(r"\*\*Error expected\?\*\*\s*(\w+)", text)
    return (title.group(1).strip() if title else "",
            "" if not err else ("yes" if err.group(1).lower() == "yes" else "no"))


def collect(root: Path):
    rows = []
    for mod in MODULES:
        base = root / mod / "test-cases"
        for d in sorted(p for p in base.iterdir() if p.is_dir()):
            maps = sorted(d.glob("mapping*.ttl"))
            if not maps:  # docs/, section/
                continue
            title, error = readme_meta(d)
            row = dict(module=mod, rml_test_case=d.name, title=title, error_expected=error,
                       l1_group="", l2_group="", representative="", note="")
            g = Graph()
            try:
                for m in maps:
                    parse_turtle(g, m)
            except Exception as e:  # noqa: BLE001 - report and continue
                row["note"] = "mapping does not parse: " + str(e).splitlines()[0][:80]
                rows.append(row)
                continue
            n = normalize(g)
            row["l1_group"], row["l2_group"] = digest(n), digest(shape(n))
            rows.append(row)
    return rows


def pick_representatives(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["l1_group"] or r["rml_test_case"]].append(r)
    for members in groups.values():
        # Prefer a case without expected error, then the first by module order and ID.
        rep = sorted(members, key=lambda r: (r["error_expected"] == "yes",))[0]
        for r in members:
            r["representative"] = "yes" if r is rep else rep["rml_test_case"]


def main(root, out):
    root = Path(root)
    rows = collect(root)
    pick_representatives(rows)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(Path(out).with_name("sources.txt"), "w", encoding="utf-8") as f:
        for mod in MODULES:
            sha = subprocess.run(["git", "-C", str(root / mod), "rev-parse", "HEAD"],
                                 capture_output=True, text=True).stdout.strip()
            f.write(f"kg-construct/{mod} {sha}\n")
    ok = [r for r in rows if r["l1_group"]]
    print(f"{len(rows)} RML test cases ({len(rows) - len(ok)} unparsable)")
    print(f"L1: {len({r['l1_group'] for r in ok})} distinct normalized mappings")
    print(f"L2: {len({r['l2_group'] for r in ok})} distinct mapping shapes")


if __name__ == "__main__":
    main(*sys.argv[1:3])
