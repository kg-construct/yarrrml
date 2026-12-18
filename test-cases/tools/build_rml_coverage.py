"""Build the RML coverage cases: one YARRRML case per representative RML test case (rml-coverage/manifest.csv).

    python tools/build_rml_coverage.py <dir-with-rml-module-clones>

For every representative RML test case, rml-coverage/<module>/<RML test case>/ gets:
  mapping.yml   YARRRML, converted from the RML mapping of the test case
  mapping.ttl   expected RML: the RML mapping of the test case, normalized (tools/rml_compare.py; a stated
                encoding or strategy stays, as the YARRRML states it too), with the
                rules named as YARRRML names them (<#TriplesMap1>, <#LogicalSource1>, ...)
  input files and expected output of the RML test case, unchanged
  README.md     title and description of the RML test case, link to it, error and warning expectations

The converter reads every triple of the RML mapping; a triple that it does not convert makes the case
"not expressible in YARRRML". A case that expects an error needs no YARRRML version, also when another case has the same
mapping: it is not in the "Also covers" of that case. Both get no case folder but a line with the reason in
rml-coverage/without-case.csv.
"""
import csv
import re
import shutil
import sys
from pathlib import Path

import yaml
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.compare import to_canonical_graph

sys.path.insert(0, str(Path(__file__).parent))
from rml_compare import RULES_BASE, canonical, parse_turtle  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RML = Namespace("http://w3id.org/rml/")
RDF = Namespace("http://www.w3.org/1999/02/22-rdf-syntax-ns#")
XSD = "http://www.w3.org/2001/XMLSchema#"
D2RQ = Namespace("http://www.wiwiss.fu-berlin.de/suhl/bizer/D2RQ/0.1#")
CSVW = Namespace("http://www.w3.org/ns/csvw#")
FORMATS = "http://www.w3.org/ns/formats/"
MODULE_SPEC = {"rml-core": "https://w3id.org/rml/core/spec", "rml-io": "https://w3id.org/rml/io/spec",
               "rml-io-registry": "https://w3id.org/rml/io-registry/", "rml-cc": "https://w3id.org/rml/cc/spec",
               "rml-fnml": "https://w3id.org/rml/fnml/spec", "rml-lv": "https://w3id.org/rml/lv/spec"}
# Default base IRI of the processor per module: rml-core states http://example.com/; the outputs of rml-cc use
# http://example.com/base/; the other modules do not state one (see todo.csv).
DEFAULT_BASE = {"rml-cc": "http://example.com/base/"}
RF = {RML.CSV: "csv", RML.JSONPath: "jsonpath", RML.XPath: "xpath", RML.SQL2008Query: "sql2008query",
      RML.SQL2008Table: "sql2008table", URIRef(FORMATS + "SPARQL_Results_CSV"): "sparqlcsv"}
SERIALIZATION = {"N-Quads": "nquads", "JSON-LD": "jsonld", "N3": "n3", "N-Triples": "ntriples", "LD_Patch": "ldpatch",
                 "microdata": "microdata", "OWL_XML": "owlxml", "OWL_Functional": "owlfunctional",
                 "OWL_Manchester": "owlmanchester", "POWDER": "powder", "POWDER-S": "powder-s", "PROV-N": "prov-n",
                 "PROV-XML": "prov-xml", "RDFa": "rdfa", "RDF_JSON": "rdfjson", "RDF_XML": "rdfxml", "RIF_XML": "rifxml",
                 "SPARQL_Results_XML": "sparqlxml", "SPARQL_Results_JSON": "sparqljson", "SPARQL_Results_CSV": "sparqlcsv",
                 "SPARQL_Results_TSV": "sparqltsv", "Turtle": "turtle", "TriG": "trig"}
DB_TYPES = {"mysql": "mysql", "postgresql": "postgresql", "sqlserver": "mssql"}
GATHER_AS = {RDF.List: "list", RDF.Bag: "bag", RDF.Seq: "seq", RDF.Alt: "alt"}
TERM_TYPE = {RML.IRI: "iri", RML.BlankNode: "blank", RML.Literal: "literal", RML.UnsafeIRI: "unsafeiri",
             RML.URI: "uri", RML.UnsafeURI: "unsafeuri"}
# Prefixes that YARRRML expands at the start of an expression: a value starting with one is escaped (\:).
PREDEFINED = set("as cc csvw ctag dc dc11 dcat dcterms dqv duv foaf gr grddl ical jsonld ldp ma oa odrl og org owl prov qb "
                 "rdf rdfa rdfs rev rif rr schema sd sioc skos skosxl sosa ssn time v vcard void wdr wdrs xhv xml xsd".split())
KNOWN_TYPES = {RML[t] for t in ("TriplesMap", "LogicalSource", "SubjectMap", "PredicateMap", "ObjectMap",
                                "PredicateObjectMap", "RefObjectMap", "GraphMap", "DatatypeMap", "LanguageMap", "TermMap",
                                "RelativePathSource", "FilePath", "Source", "XPathReferenceFormulation", "Namespace", "LogicalView", "ExpressionField", "IterableField",
                                "LogicalTarget", "Target", "Input", "FunctionExecution", "Execution", "Join",
                                "ExpressionMap", "GatherMap")} | {D2RQ.Database, CSVW.Table, CSVW.Dialect}


# RML test cases whose output BURP gets wrong also for the original RML mapping (checked with the same BURP):
# their YARRRML cases cannot be checked by BURP either.
BURP_KNOWN = {
    **{c: "BURP output differs from the RML test case also for the original RML" for c in (
        "RMLTC-CC-0010-Listb", "RMLTC0027a-JSON", "RMLFNMLTC0032-CSV", "RMLFNMLTC0081-CSV",
        "RMLSTC0003", "RMLSTC0012b", "RMLSTC0012c", "RMLSTC0012e", "RMLLVTC0010b")},
    **{c: "BURP needs a logical source in every triples map (RML Core does not)" for c in (
        "RMLTC0032a", "RMLTC0032d", "RMLFNMLTC0200")},
    "RMLTC0027b-JSON": "the output of the RML test case has an IRI with a space (rml:UnsafeIRI), which is not valid "
                       "N-Quads and which rdflib does not read",
}

# YARRRML warnings are independent of whether the original RML test case expects an error.
WARNING_CASES = {
    "RMLTTC0005b": "The target specifies UTF-16 for N-Quads, which is always UTF-8 (as in TGT-048).",
}


# RML test cases that need no YARRRML version (listed in without-case.csv with the reason, no case folder).
NO_YARRRML_NEEDED = {
    "RMLLVTC0008d": "The RML test case expects an error: the fields of the view form a cycle (a field contains a field that "
                    "contains the first one). YARRRML writes the nested fields of a view as a YAML tree, which cannot form a "
                    "cycle, so this error cannot occur in YARRRML: the case needs no YARRRML version.",
    "RMLLVTC0009a": "The RML test case expects an error: two fields of a view have the same name. YARRRML writes the fields "
                    "of a view as a YAML mapping, whose keys are their names, so this error cannot occur in YARRRML: the "
                    "case needs no YARRRML version.",
    "RMLTC0032b": "The RML test case expects an error: a triples map without a logical source has a template without "
                  "references, which RML Core does not count as constant-valued. YARRRML writes a template without "
                  "references as a constant, so this error cannot occur in YARRRML: the case needs no YARRRML version.",
}


# An RML test case that expects an error, with a mapping that YARRRML can write, gets no case either: the cases test the
# translation of YARRRML to RML, which these do not test beyond the other cases (the constructs of their YARRRML and RML
# are all in other cases, checked 2026-12-10, todo.csv #76).
ERROR_WHEN_RUNNING = ("no YARRRML version needed: the RML test case expects an error when running the rules. YARRRML "
                      "can write its mapping, but the error comes from running the rules, not from translating YARRRML "
                      "to RML, so the case would test no more than the other cases.")


class Unsupported(Exception):
    pass


def local_name(node):
    name = re.split(r"[#/]", str(node).rstrip("#/"))[-1]
    if not re.fullmatch(r"[A-Za-z0-9_.~-]+", name):
        raise Unsupported(f"name {name!r} of {node} is not a simple local name")
    return name


# ------------------------------------------------------------------ expressions

def escape_constant(text, at_start=True):
    if "$(" in text:
        raise Unsupported(f"constant {text!r} has '$(' (no YARRRML escape)")
    if "\\:" in text:
        raise Unsupported(f"constant {text!r} has '\\:', which YARRRML reads as an escape")
    m = re.match(r"([A-Za-z][\w.-]*):(?![ /])", text) if at_start else None
    if m and m.group(1) in PREDEFINED:
        text = text[:m.end() - 1] + "\\:" + text[m.end():]
    return text


def escape_reference(ref):
    return ref.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def template_expr(template):
    """RML template -> YARRRML expression. A YARRRML processor escapes every {, } and \\ of the constant strings and
    references of a template (spec: Expressions), so the template is read as RML reads it (\\\\, \\{ and \\} are a
    backslash and braces) and its text is written as YARRRML. An invalid template (another escape, a { in a
    reference, braces that do not match) cannot come from YARRRML."""
    def invalid(why):
        return Unsupported(f"invalid RML template \"{template}\": {why}")
    out, i, text, in_ref = [], 0, "", False
    while i < len(template):
        c = template[i]
        if c == "\\":
            if i + 1 >= len(template) or template[i + 1] not in "\\{}":
                raise invalid(f"{template[i:i + 2]} is not an escape of a template")
            text += template[i + 1]
            i += 2
            continue
        if c == "{":
            if in_ref:
                raise invalid("{ in a reference")
            if text:
                out.append(escape_constant(text, at_start=not out))
            text, in_ref = "", True
        elif c == "}":
            if not in_ref:
                raise invalid("} without {")
            out.append(f"$({escape_reference(text)})")
            text, in_ref = "", False
        else:
            text += c
        i += 1
    if in_ref:
        raise invalid("{ without }")
    if text:
        out.append(escape_constant(text, at_start=not out))
    return "".join(out)


class Converter:
    def __init__(self, g: Graph, base_key_from_iri=True):
        self.g = g
        self.used = set()
        self.names = {}          # rule node -> local name (triples maps, named sources, views, targets)
        self.sources = {}        # root sources and views: key -> YARRRML
        self.targets = {}        # root targets: key -> YARRRML
        self.prefixes = {}

    # -- graph access that records what is converted
    def objs(self, s, p):
        out = list(self.g.objects(s, p))
        for o in out:
            self.used.add((s, p, o))
        return out

    def one(self, s, p):
        out = self.objs(s, p)
        if len(out) > 1:
            raise Unsupported(f"{len(out)} values of {p.n3(self.g.namespace_manager)}")
        return out[0] if out else None

    def mark_types(self, s):
        for o in self.g.objects(s, RDF.type):
            if o in KNOWN_TYPES:
                self.used.add((s, RDF.type, o))

    def name(self, node, fallback):
        if node not in self.names:
            key = local_name(node) if isinstance(node, URIRef) else fallback
            while key in self.names.values():
                key += "_"
            self.names[node] = key
        return self.names[node]

    # -- term maps
    def expression(self, tm, position):
        """The value of a term map: (expression or function dict, RML default term type)."""
        self.mark_types(tm)
        c, t, r, f = (self.one(tm, RML.constant), self.one(tm, RML.template), self.one(tm, RML.reference),
                      self.one(tm, RML.functionExecution))
        if sum(x is not None for x in (c, t, r, f)) > 1:
            raise Unsupported("term map with several expressions")
        if c is not None:
            if isinstance(c, URIRef):
                return escape_constant(str(c)), "iri", c
            if isinstance(c, Literal):
                return escape_constant(str(c)), "literal", c
            raise Unsupported("blank node constant")
        if t is not None:
            return template_expr(str(t)), "iri", None
        if r is not None:
            # RML: a reference is a literal by default in an object map, an input value map, and a gather member
            return f"$({escape_reference(str(r))})", ("literal" if position in ("object", "input", "member") else "iri"), None
        if f is not None:
            # RML-FNML: a function-valued expression map is a literal by default only as an object map
            return self.function(f, tm), ("literal" if position in ("object", "input", "member") else "iri"), None
        return None, "blank" if position in ("subject", "object") else None, None

    def function(self, fe, tm):
        self.mark_types(fe)
        fn = self.one(fe, RML.function)
        fmap = self.one(fe, RML.functionMap)
        if fmap is not None:
            fn = self.one(fmap, RML.constant)
            self.mark_types(fmap)
        if not isinstance(fn, URIRef):
            raise Unsupported("function that is not a constant IRI")
        params = []
        for inp in self.objs(fe, RML.input):
            self.mark_types(inp)
            p = self.one(inp, RML.parameter)
            pmap = self.one(inp, RML.parameterMap)
            if pmap is not None:
                p = self.one(pmap, RML.constant)
            v = self.one(inp, RML.inputValue)
            if v is not None:
                value = escape_constant(str(v))
                if isinstance(v, URIRef):
                    value = {"value": value, "type": "iri"}
            else:
                value = self.term(self.one(inp, RML.inputValueMap), "input")
            params.append({"parameter": str(p), "value": value})
        out = {"function": str(fn), "parameters": params}
        ret = self.one(tm, RML["return"])
        rmap = self.one(tm, RML.returnMap)
        if rmap is not None:
            ret = self.one(rmap, RML.constant)
        if ret is not None:
            out["return"] = str(ret)
        return out

    def term(self, tm, position, rdf_type_object=False):
        """A term map as a YARRRML value (string or YAML mapping)."""
        value, default, const = self.expression(tm, position)
        d = {}
        if isinstance(value, dict):
            d.update(value)
        elif value is not None:
            d["value"] = value
        tt = self.one(tm, RML.termType)
        effective = TERM_TYPE.get(tt, "?") if tt is not None else default
        if effective == "?":
            raise Unsupported(f"term type {tt}")
        if const is not None:
            effective = "iri" if isinstance(const, URIRef) else "literal"
            if isinstance(const, Literal) and (const.datatype or const.language):
                if const.datatype and str(const.datatype) != XSD + "string":
                    d["datatype"] = str(const.datatype)
                if const.language:
                    d["language"] = const.language
        yarrrml_default = {"subject": "iri", "predicate": "iri", "graph": "iri", "object": "literal",
                           "input": "literal", "member": "literal"}[position]
        if position == "object" and rdf_type_object:
            yarrrml_default = "iri"
        if effective == "blank" and value is None:
            d["type"] = "blank"
        elif effective is not None and effective != yarrrml_default:
            if (position in ("predicate", "graph") and effective != "unsafeiri") or (position == "subject" and effective == "literal"):
                raise Unsupported(f"{position} with term type {effective}")
            d["type"] = effective
        for p, key in ((RML.datatypeMap, "datatype"), (RML.languageMap, "language")):
            m = self.one(tm, p)
            if m is not None:
                v, _, c = self.expression(m, "dt")
                tt_m = self.one(m, RML.termType)
                if tt_m is not None and tt_m != (RML.IRI if key == "datatype" else RML.Literal):
                    raise Unsupported(f"{key} map with term type {tt_m}")
                dd = {"value": str(c) if c is not None else v}
                self.targets_of(m, dd)
                d[key] = dd if len(dd) > 1 else dd["value"]
        for p, key in ((RML.datatype, "datatype"), (RML.language, "language")):
            v = self.one(tm, p)
            if v is not None:
                d[key] = str(v)
        cond = self.one(tm, RML.condition)
        if cond is not None:
            self.mark_types(cond)
            d["condition"] = self.function(self.one(cond, RML.functionExecution), cond)
        g = self.one(tm, RML.gather)
        if g is not None:
            d.update(self.gather(tm, g))
            if value is None and effective == "blank":
                d.pop("type", None)
        self.targets_of(tm, d)
        return d["value"] if list(d) == ["value"] else d

    def gather(self, tm, lst):
        members = []
        for item in Collection(self.g, lst):
            members.append(self.ref_object(item) if (item, RML.parentTriplesMap, None) in self.g else self.term(item, "member"))
        for n in self.g.transitiveClosure(lambda n, _: [o for o in self.g.objects(n, RDF.rest)], lst):
            pass
        node = lst
        while node != RDF.nil:
            for p in (RDF.first, RDF.rest):
                for o in self.g.objects(node, p):
                    self.used.add((node, p, o))
            node = self.g.value(node, RDF.rest)
        out = {"gather": members}
        ga = self.one(tm, RML.gatherAs)
        if ga is not None:
            out["gatherAs"] = GATHER_AS[ga]
        st = self.one(tm, RML.strategy)
        if st is not None:
            out["strategy"] = {RML.append: "append", RML.cartesianProduct: "cartesianProduct"}[st]
        e = self.one(tm, RML.allowEmptyListAndContainer)
        if e is not None and e.toPython():
            out["empty"] = True
        return out

    def targets_of(self, tm, d):
        ts = [self.target(t) for t in self.objs(tm, RML.logicalTarget)]
        if ts and d is not None:
            d["targets"] = ts[0] if len(ts) == 1 else ts
        elif ts:
            raise Unsupported("target on a datatype or language map")

    # -- targets
    def target(self, lt):
        self.mark_types(lt)
        t = {}
        ser = self.one(lt, RML.serialization)
        if ser is not None:
            t["serialization"] = SERIALIZATION[str(ser)[len(FORMATS):]]
        comp = self.one(lt, RML.compression)
        node = self.one(lt, RML.target)
        self.mark_types(node)
        path = self.one(node, RML.path)
        if path is None:
            raise Unsupported("target that is not a file")
        t["access"] = str(path)
        root = self.one(node, RML.root)
        if root in (None, RML.CurrentWorkingDirectory):
            t["root"] = "cwd"
        elif root != RML.MappingDirectory:
            raise Unsupported(f"target root {root}")
        comp = comp or self.one(node, RML.compression)
        if comp is not None and comp != RML.none:
            t["compression"] = str(comp)[len(str(RML)):]
        enc = self.one(node, RML.encoding)
        if enc is not None:
            t["encoding"] = str(enc)[len(str(RML)):].lower()
        mode = self.one(node, RML.mode)
        if mode is not None:
            t["mode"] = str(mode)[len(str(RML)):].lower()
        if isinstance(lt, URIRef):
            key = self.name(lt, None)
            self.targets[key] = t
            return key
        return t

    # -- sources
    def source_description(self, src):
        self.mark_types(src)
        if (src, RDF.type, D2RQ.Database) in self.g:
            dsn = str(self.one(src, D2RQ.jdbcDSN))
            self.one(src, D2RQ.jdbcDriver)
            m = re.match(r"jdbc:(\w+):", dsn) or re.match(r"(CONNECTIONDSN)", dsn)
            kind = DB_TYPES.get(m.group(1)) if m and m.group(1) in DB_TYPES else None
            if kind is None:
                drv = str(self.g.value(src, D2RQ.jdbcDriver))
                kind = "mysql" if "mysql" in drv else "postgresql" if "postgresql" in drv else "mssql" if "sqlserver" in drv else None
            if kind is None:
                raise Unsupported(f"database {dsn}")
            d = {"access": dsn, "type": kind}
            user, pw = self.one(src, D2RQ.username), self.one(src, D2RQ.password)
            if user is not None or pw is not None:
                d["credentials"] = {k: str(v) for k, v in (("username", user), ("password", pw)) if v is not None}
            return d
        if (src, RDF.type, CSVW.Table) in self.g:
            d = {"access": str(self.one(src, CSVW.url))}
            dia = self.one(src, CSVW.dialect)
            if dia is not None:
                self.mark_types(dia)
                delim = self.one(dia, CSVW.delimiter)
                if delim is not None:
                    d["delimiter"] = str(delim)
            self.file_options(src, d)
            return d
        path = self.one(src, RML.path)
        if path is None:
            raise Unsupported("source that is not a file, a CSVW table or a database")
        d = {"access": str(path)}
        root = self.one(src, RML.root)
        if root in (None, RML.CurrentWorkingDirectory):
            d["root"] = "cwd"
        elif root != RML.MappingDirectory:
            raise Unsupported(f"source root {root}")
        self.file_options(src, d)
        return d

    def file_options(self, src, d):
        enc = self.one(src, RML.encoding)
        if enc is not None:
            d["encoding"] = str(enc)[len(str(RML)):].lower()
        comp = self.one(src, RML.compression)
        if comp is not None and comp != RML.none:
            d["compression"] = str(comp)[len(str(RML)):]
        nulls = [str(v) for v in self.objs(src, RML.null)]
        if nulls:
            d["nullValues"] = nulls[0] if len(nulls) == 1 else nulls

    def logical_source(self, ls, owner):
        """A logical source or view: the name of a root source/view, or an inline source."""
        if (ls, RDF.type, RML.LogicalView) in self.g or (ls, RML.viewOn, None) in self.g:
            return self.view(ls, owner)
        self.mark_types(ls)
        d = self.source_description(self.one(ls, RML.source))
        rf = self.one(ls, RML.referenceFormulation)
        if rf is not None and (rf, RDF.type, RML.XPathReferenceFormulation) in self.g:
            self.mark_types(rf)
            d["referenceFormulation"] = "xpath"
            d["namespaces"] = {}
            for ns in self.objs(rf, RML.namespace):
                self.mark_types(ns)
                d["namespaces"][str(self.one(ns, RML.namespacePrefix))] = str(self.one(ns, RML.namespaceURL))
        elif rf is not None:
            if rf not in RF:
                raise Unsupported(f"reference formulation {rf}")
            d["referenceFormulation"] = RF[rf]
        it = self.one(ls, RML.iterator)
        if it is not None:
            d["iterator"] = str(it)
        if isinstance(ls, URIRef):
            key = self.name(ls, None)
            self.sources[key] = d
            return key
        return d

    def field(self, f):
        self.mark_types(f)
        name = str(self.one(f, RML.fieldName))
        if not re.fullmatch(r"[A-Za-z0-9]+", name):
            raise Unsupported(f"field name {name!r} is not alphanumeric")
        d = {}
        value, _, const = self.expression(f, "object")
        if isinstance(value, dict):
            d.update(value)
        elif value is not None:
            d["value"] = value
        it = self.one(f, RML.iterator)
        if it is not None:
            d["iterator"] = str(it)
        rf = self.one(f, RML.referenceFormulation)
        if rf is not None:
            d["referenceFormulation"] = RF[rf]
        sub = [self.field(x) for x in self.objs(f, RML.field)]
        if sub:
            d["fields"] = dict(sub)
        return name, (d["value"] if list(d) == ["value"] else d)

    def view(self, lv, owner):
        if lv in self.names:
            return self.names[lv]
        key = self.name(lv, f"{owner}View")
        self.sources[key] = None  # reserve (cycles)
        self.mark_types(lv)
        d = {}
        on = self.one(lv, RML.viewOn)
        d["viewOn"] = self.logical_source(on, key)
        d["fields"] = dict(self.field(f) for f in self.objs(lv, RML.field))
        for p, k in ((RML.leftJoin, "leftJoin"), (RML.innerJoin, "innerJoin")):
            joins = []
            for j in self.objs(lv, p):
                self.mark_types(j)
                parent = self.logical_source(self.one(j, RML.parentLogicalView), f"{key}Parent")
                conds = [self.join_condition(c) for c in self.objs(j, RML.joinCondition)]
                joins.append({"parent": parent, "condition": conds[0] if len(conds) == 1 else conds,
                              "fields": dict(self.field(f) for f in self.objs(j, RML.field))})
            if joins:
                d[k] = joins
        self.sources[key] = d
        return key

    def join_condition(self, jc):
        self.mark_types(jc)
        out = []
        for short, long in ((RML.child, RML.childMap), (RML.parent, RML.parentMap)):
            v = self.one(jc, short)
            if v is not None:
                out.append(f"$({escape_reference(str(v))})")
            else:
                e, _, _ = self.expression(self.one(jc, long), "object")
                out.append(e)
        return out

    # -- triples maps
    def triples_map(self, tm):
        key = self.names[tm]
        self.mark_types(tm)
        m = {}
        ls = self.one(tm, RML.logicalSource)
        if ls is not None:
            m["sources"] = self.logical_source(ls, key)
        base = self.one(tm, RML.baseIRI)
        if base is not None:
            m["base"] = str(base)
        sm = self.one(tm, RML.subjectMap)
        s_const = self.one(tm, RML.subject)
        if sm is None and s_const is None:
            raise Unsupported("triples map without subject map")
        po = []
        if s_const is not None:
            m["subjects"] = str(s_const)
        else:
            classes = self.objs(sm, RML["class"])
            graphs = self.graphs(sm)
            subj = self.term(sm, "subject")
            # YARRRML writes the condition of the subject map as the condition of the mapping (spec, "Conditions").
            cond = subj.pop("condition", None) if isinstance(subj, dict) else None
            if isinstance(subj, dict) and list(subj) == ["value"]:
                subj = subj["value"]
            if subj != {"type": "blank"}:
                m["subjects"] = subj
            if cond is not None:
                m["condition"] = cond
            if graphs:
                m["graphs"] = graphs
            po += [{"predicates": "a", "objects": {"value": str(c), "type": "iri"} if not isinstance(c, URIRef)
                    else str(c)} for c in classes]
        for pom in self.objs(tm, RML.predicateObjectMap):
            po.append(self.pom(pom))
        if po:
            m["predicateobjects"] = po
        return m

    def graphs(self, node):
        out = [str(g) if g != RML.defaultGraph else "defaultGraph" for g in self.objs(node, RML.graph)]
        for gm in self.objs(node, RML.graphMap):
            value, _, const = self.expression(gm, "graph")
            tt = self.one(gm, RML.termType)
            if tt not in (None, RML.IRI):
                raise Unsupported(f"graph with term type {tt}")
            d = {"value": "defaultGraph" if const == RML.defaultGraph else value}
            self.targets_of(gm, d)
            out.append(d["value"] if list(d) == ["value"] else d)
        return out[0] if len(out) == 1 else out

    def ref_object(self, om):
        self.mark_types(om)
        parent = self.one(om, RML.parentTriplesMap)
        if parent not in self.names:
            raise Unsupported("parent triples map that is not a triples map of the mapping")
        d = {"mapping": self.names[parent]}
        conds = [self.join_condition(c) for c in self.objs(om, RML.joinCondition)]
        if conds:
            d["conditions"] = conds
        return d

    def pom(self, pom):
        self.mark_types(pom)
        preds = [str(p) for p in self.objs(pom, RML.predicate)] + [self.term(pm, "predicate") for pm in self.objs(pom, RML.predicateMap)]
        is_type = preds == [str(RDF.type)]
        objs = []
        for o in self.objs(pom, RML.object):
            if isinstance(o, URIRef):
                objs.append(escape_constant(str(o)) if is_type else {"value": escape_constant(str(o)), "type": "iri"})
            else:
                d = {"value": escape_constant(str(o))}
                if o.datatype and str(o.datatype) != XSD + "string":
                    d["datatype"] = str(o.datatype)
                if o.language:
                    d["language"] = o.language
                objs.append(d if len(d) > 1 else d["value"])
        for om in self.objs(pom, RML.objectMap):
            if (om, RML.parentTriplesMap, None) in self.g:
                objs.append(self.ref_object(om))
            else:
                objs.append(self.term(om, "object", rdf_type_object=is_type))
        d = {"predicates": preds[0] if len(preds) == 1 else preds, "objects": objs[0] if len(objs) == 1 else objs}
        g = self.graphs(pom)
        if g:
            d["graphs"] = g
        return d

    def convert(self):
        tms = sorted({s for s in self.g.subjects(RML.logicalSource)} | {s for s in self.g.subjects(RML.subjectMap)} |
                     {s for s in self.g.subjects(RDF.type, RML.TriplesMap)}, key=str)
        for tm in tms:
            self.name(tm, "TriplesMap")
        mappings = {self.names[tm]: self.triples_map(tm) for tm in tms}
        left = [t for t in self.g if t not in self.used]
        if left:
            raise Unsupported("not converted: " + "; ".join(
                " ".join(x.n3(self.g.namespace_manager) for x in t) for t in sorted(left)[:4]))
        doc = {}
        if self.sources:
            doc["sources"] = self.sources
        if self.targets:
            doc["targets"] = self.targets
        doc["mappings"] = mappings
        return doc


# ------------------------------------------------------------------ expected RML

def expected_rules(g: Graph, names):
    """The RML of the test case with the rules named as in YARRRML, files as rml:FilePath with an explicit root."""
    rename = {n: URIRef(RULES_BASE + "#" + k) for n, k in names.items()}
    # YARRRML names only triples maps, logical sources, views and targets: any other named node of the rules
    # (a source description, a function execution, a term map, ...) is a blank node in what YARRRML gives.
    structural = (str(RML), str(D2RQ), str(CSVW), "https://www.w3.org/2019/wot/")
    for node in set(g.subjects()):
        if isinstance(node, URIRef) and node not in rename and any(
                str(p).startswith(structural) for p in g.predicates(node)):
            rename[node] = BNode()
    out = Graph()
    for p, ns in g.namespaces():
        out.bind(p, ns)
    # YARRRML gives a template without references as a constant: an IRI, unless its term type is Literal.
    constant_templates = {s for s, o in g.subject_objects(RML.template) if not re.search(r"(?<!\\)\{", str(o))}
    for s0, p, o in g:
        if s0 in constant_templates and p in (RML.template, RML.termType):
            if p == RML.template:
                text = re.sub(r"\\([{}\\])", r"\1", str(o))
                literal_type = (s0, RML.termType, RML.Literal) in g
                out.add((rename.get(s0, s0), RML.constant, Literal(text) if literal_type else URIRef(text)))
            continue
        s, o = rename.get(s0, s0), rename.get(o, o)
        if p == RDF.type and o == RML.RelativePathSource:
            o = RML.FilePath
        # rml:Execution is not in RML-FNML: RMLFNMLTC0051-CSV means rml:FunctionExecution, which the normalization drops.
        if p == RDF.type and o == RML.Execution:
            o = RML.FunctionExecution
        # YARRRML gives an expression with only a reference as rml:reference, never as the template "{ref}";
        # a template is an IRI by default, so the reference keeps that term type.
        if p == RML.template and re.fullmatch(r"\{[^{}\\]*\}", str(o)):
            p, o = RML.reference, Literal(str(o)[1:-1])
            if (s0, RML.termType, None) not in g:
                out.add((s, RML.termType, RML.IRI))
        out.add((s, p, o))
    for src in set(out.subjects(RDF.type, RML.FilePath)):
        if (src, RML.root, None) not in out:
            out.add((src, RML.root, RML.CurrentWorkingDirectory))
    # Canonical blank node labels, so that the serialization has the same order in every build.
    norm = Graph()
    for triple in to_canonical_graph(canonical(out, keep_stated_defaults=True)):
        norm.add(triple)
    for p, ns in out.namespaces():
        norm.bind(p, ns, override=True)
    norm.bind("rml", RML, override=True)
    text = norm.serialize(format="turtle")
    return text.replace(f"<{RULES_BASE}#", "<#")


# ------------------------------------------------------------------ cases

def expressivity_needed(error_expected):
    """Whether YARRRML needs the expressivity of an RML test case it cannot express. An RML test case that expects an
    error tests invalid RML: YARRRML need not be able to write that RML, so the error cannot occur in YARRRML.
    Valid RML that YARRRML cannot express is expressivity that YARRRML lacks (todo.csv #47)."""
    return "no" if error_expected == "yes" else "yes"


def readme_meta(d: Path):
    text = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
    def f(name):
        m = re.search(r"\*\*" + re.escape(name) + r"\*\*:?\s*\"?([^\"\n]*)", text)
        return m.group(1).strip() if m else ""
    return f("Title"), f("Description")


class Dumper(yaml.SafeDumper):
    pass


def main(src_root):
    src_root = Path(src_root)
    rows = list(csv.DictReader(open(ROOT / "rml-coverage" / "manifest.csv", encoding="utf-8")))
    covered = {}
    for r in rows:
        if r["representative"] != "yes" and r["error_expected"] == "no":
            covered.setdefault(r["representative"], []).append(r["rml_test_case"])
    # Cases without an expected error, per mapping shape (L2 group): they cover the translation of an error case.
    same_shape = {}
    for r in rows:
        if r["representative"] == "yes" and r["error_expected"] == "no" and r["rml_test_case"] not in NO_YARRRML_NEEDED:
            same_shape.setdefault(r["l2_group"], []).append(r["rml_test_case"])
    without_case, limits, n = [], [], 0
    for r in rows:
        if r["representative"] != "yes":
            continue
        mod, case = r["module"], r["rml_test_case"]
        src = src_root / mod / "test-cases" / case
        dst = ROOT / "rml-coverage" / mod / case
        if dst.exists():
            shutil.rmtree(dst)
        if case in NO_YARRRML_NEEDED:
            without_case.append((mod, case, r["title"], "no YARRRML version needed: " + NO_YARRRML_NEEDED[case]))
            continue
        g = Graph()
        try:
            for m in sorted(src.glob("mapping*.ttl")):
                parse_turtle(g, m)
            conv = Converter(g)
            doc = conv.convert()
        except Unsupported as e:
            # The labels of blank nodes differ in every build, so the reason names a blank node as _:b.
            without_case.append((mod, case, r["title"], re.sub(r"(_:)?n[0-9a-f]{32}b\d+", "_:b", str(e))))
            continue
        except Exception as e:  # noqa: BLE001
            without_case.append((mod, case, r["title"], f"mapping does not parse: {str(e).splitlines()[0][:100]}"))
            continue
        if r["error_expected"] == "yes":
            # The YARRRML translates to this RML like any other: the error comes when the rules run (on the data, the
            # source or the functions), and translating YARRRML to RML does not run them.
            same = same_shape.get(r["l2_group"], [])
            without_case.append((mod, case, r["title"], ERROR_WHEN_RUNNING + (
                f" Cases with the same mapping shape: {', '.join(same)}." if same else "")))
            continue
        dst.mkdir(parents=True)
        (dst / "mapping.yml").write_text(yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=1000),
                                         encoding="utf-8")
        (dst / "mapping.ttl").write_text(expected_rules(g, conv.names), encoding="utf-8")
        for f in src.rglob("*"):
            rel = f.relative_to(src)
            if f.is_file() and rel.name != "README.md" and not rel.name.startswith("mapping"):
                name = "output.nq" if rel.name in ("output.nq", "default.nq", "output.nt") else rel.as_posix()
                (dst / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, dst / name)
        title, desc = readme_meta(src)
        error = r["error_expected"] == "yes"
        also = covered.get(case, [])
        warning = WARNING_CASES.get(case)
        (dst / "README.md").write_text(
            f"# {case}\n\n**Title**: {title}\n\n**Description**: {desc}\n\n"
            f"**Spec**: <{MODULE_SPEC[mod]}>\n\n"
            f"**Default Base IRI**: {DEFAULT_BASE.get(mod, 'http://example.com/')}\n\n"
            f"**RML test case**: <https://github.com/kg-construct/{mod}/tree/main/test-cases/{case}>\n\n"
            + (f"**Also covers**: {', '.join(also)}\n\n" if also else "")
            + f"**Error expected?** No\n\n**Warning expected?** {'Yes' if warning else 'No'}\n\n"
            + f"**Error expected when running the rules?** {'Yes' if error else 'No'}\n"
            + (f"\n**Notes**\n\n- {warning}\n" if warning else ""), encoding="utf-8")
        rules = (dst / "mapping.ttl").read_text(encoding="utf-8")
        if case in BURP_KNOWN:
            limits.append((case, "known: " + BURP_KNOWN[case]))
        elif "d2rq" in rules:
            limits.append((case, "database: BURP does not run it here"))
        elif "logicalTarget" in rules:
            limits.append((case, "logical target: BURP does not write logical targets"))
        n += 1
    # A case that expects an error and has the mapping of a representative: the reason of the representative if that has
    # no case either, else the error comes when running the rules (as above).
    reasons = {case: reason for _, case, _, reason in without_case}
    for r in rows:
        if r["representative"] != "yes" and r["error_expected"] == "yes":
            same = same_shape.get(r["l2_group"], [])
            without_case.append((r["module"], r["rml_test_case"], r["title"], reasons.get(r["representative"], ERROR_WHEN_RUNNING + (
                f" Cases with the same mapping shape: {', '.join(same)}." if same else ""))))
    order = {r["rml_test_case"]: i for i, r in enumerate(rows)}
    without_case.sort(key=lambda x: order[x[1]])
    with open(ROOT / "rml-coverage" / "without-case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["module", "rml_test_case", "title", "error_expected", "expressivity_needed", "reason"])
        errors = {r["rml_test_case"]: r["error_expected"] for r in rows}
        w.writerows([(mod, case, title, errors[case], expressivity_needed(errors[case]), reason)
                     for mod, case, title, reason in without_case])
    lim_path = ROOT / "tools" / "burp-limitations.csv"
    old = [l for l in csv.DictReader(open(lim_path, encoding="utf-8")) if not l["reason"].startswith(("database:", "logical target:", "known:"))]
    with open(lim_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "reason"])
        w.writerows(sorted([(l["case"], l["reason"]) for l in old] + limits, key=lambda r: (r[1], r[0])))  # stable order, whichever writer runs last
    print(f"{n} cases written, {len(without_case)} without a case (rml-coverage/without-case.csv)")


if __name__ == "__main__":
    main(sys.argv[1])
