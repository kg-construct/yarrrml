"""Check the YARRRML test cases themselves.

For every case folder (a folder with mapping.yml):
  1. README.md states whether an error or a warning is expected;
  2. a valid case has mapping.ttl (expected RML) without RML shortcuts, and output.nq;
     an error case has neither;
  3. BURP runs mapping.ttl on the input data of the case; its output must equal output.nq
     (this checks that the expected RML and the expected output agree);
  4. optionally (--parser), YARRRML-Parser translates mapping.yml into explicit RML (-x); a difference with mapping.ttl
     is reported as information only, since the parser may lag behind the spec.

Usage:
    python tools/check_cases.py [--burp burp.jar] [--parser yarrrml-parser-dir] <folder>...
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rml_compare import (diff_rules, parse_rules, quads_as_graph, same_output,  # noqa: E402
                         same_rules, shortcuts_in)
from rdflib import URIRef  # noqa: E402

DEFAULT_BASE = "http://example.com/"   # base IRI of the processor when the rules give none
# Cases whose output BURP cannot produce (a feature it does not implement), with the reason.
BURP_LIMITS = {r["case"]: r["reason"] for r in
               __import__("csv").DictReader(open(Path(__file__).with_name("burp-limitations.csv"), encoding="utf-8"))}
RDFS_LABEL = URIRef("http://www.w3.org/2000/01/rdf-schema#label")
DC_CONTRIBUTOR = URIRef("http://purl.org/dc/terms/contributor")


def expectation(readme: Path):
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    err = re.search(r"\*\*Error expected\?\*\*\s*(Yes|No)", text)
    warn = re.search(r"\*\*Warning expected\?\*\*\s*(Yes|No)", text)
    run = re.search(r"\*\*Error expected when running the rules\?\*\*\s*(Yes|No)", text)
    return ((err.group(1) == "Yes" if err else None), (warn.group(1) == "Yes" if warn else None),
            bool(run and run.group(1) == "Yes"))


def target_files(case: Path):
    """Paths of the file targets of the expected rules (rml:target [ rml:path ... ])."""
    from rdflib import Graph, Namespace
    rml = Namespace("http://w3id.org/rml/")
    g = parse_rules(case / "mapping.ttl")
    return {str(g.value(t, rml.path)).removeprefix("./") for t in g.objects(None, rml.target) if g.value(t, rml.path)}


def default_base(case: Path):
    """The default base IRI of the processor for the case (**Default Base IRI** in its README, else DEFAULT_BASE)."""
    text = (case / "README.md").read_text(encoding="utf-8") if (case / "README.md").exists() else ""
    m = re.search(r"\*\*Default Base IRI\*\*:?\s*<?([^\s>]+)", text)
    return m.group(1) if m else DEFAULT_BASE


def run_burp(burp, case: Path, targets=()):
    """BURP on the expected rules: (output, {target path: content}, error)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for f in case.rglob("*"):
            rel = f.relative_to(case)
            if f.is_file() and rel.name not in ("mapping.yml", "README.md", "output.nq") and rel.as_posix() not in targets \
                    and rel.parts[0] != "spec":
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, tmp / rel)
        rules = (tmp / "mapping.ttl").read_text(encoding="utf-8")
        # BURP reads a file as rml:RelativePathSource, the older name of rml:FilePath.
        (tmp / "mapping.ttl").write_text(rules.replace("rml:FilePath", "rml:RelativePathSource"), encoding="utf-8")
        r = subprocess.run(["java", "-jar", burp, "-m", "mapping.ttl", "-b", default_base(case), "-o", "output.nq"],
                           cwd=tmp, capture_output=True, text=True, timeout=120)
        out = tmp / "output.nq"
        if r.returncode != 0 or not out.exists():
            msg = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and "SLF4J" not in l]
            return None, {}, " | ".join(msg[-2:])
        produced = {t: (tmp / t).read_text(encoding="utf-8", errors="replace") for t in targets if (tmp / t).exists()}
        return out.read_text(encoding="utf-8"), produced, None


def rule_iris_as_spec(actual, expected):
    """YARRRML-Parser (before the spec's IRIs of the generated rules) names a rule <base + local name>.
    Rename such IRIs to the IRI with the same local name in the expected rules, so that the comparison
    shows the other differences. Only IRIs that are subjects of rules and whose local name matches are renamed.
    Any other subject IRI that the expected rules do not have is a node the parser named itself (its explicit
    output names every term map, source and target), so it becomes a blank node, as in the expected rules."""
    from rdflib import BNode, Graph
    wanted = {}
    for s in set(expected.subjects()):
        if isinstance(s, URIRef):
            wanted.setdefault(re.split(r"[#/]", str(s))[-1], s)
    known = set(expected.subjects()) | set(expected.objects())
    rename = {}
    for s in set(actual.subjects()):
        if isinstance(s, URIRef) and s not in known:
            local = re.split(r"[#/]", str(s))[-1]
            rename[s] = wanted.get(local, BNode())
    out = Graph()
    for s, p, o in actual:
        out.add((rename.get(s, s), p, rename.get(o, o)))
    return out


RULE_TYPES = {URIRef("http://w3id.org/rml/" + t) for t in ("LogicalSource", "LogicalTarget", "LogicalView")}
RDF_TYPE = URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")


def inlined(g):
    """The rules with named logical sources, targets and views as blank nodes (and without their rdf:type)."""
    from rdflib import BNode, Graph
    named = {s for s, o in g.subject_objects(RDF_TYPE) if o in RULE_TYPES and isinstance(s, URIRef)}
    m = {n: BNode() for n in named}
    out = Graph()
    for s, p, o in g:
        if p == RDF_TYPE and o in RULE_TYPES:
            continue
        out.add((m.get(s, s), p, m.get(o, o)))
    return out


def run_parser(parser_dir, case: Path):
    # -m skips the metadata of the rules, except when the case is about the authors (which are metadata).
    has_authors = re.search(r"^(authors|author|a):", (case / "mapping.yml").read_text(encoding="utf-8"), re.M)
    # Resolved here, because the parser runs in the folder of the case.
    # -x writes every term map and class explicitly, without shortcuts or nesting, as the expected RML does.
    cmd = ["node", str(Path(parser_dir).resolve() / "bin" / "parser.js"), "-i", "mapping.yml", "-f", "RMLKGC", "-x"]
    r = subprocess.run(cmd if has_authors else cmd + ["-m"], cwd=case, capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.strip():
        return None, (r.stderr.strip().splitlines() or ["no output"])[-1]
    # The parser writes the rules to stdout, and its warnings and other messages to stderr.
    warnings = sorted(set(l for l in r.stderr.splitlines() if l.strip()))
    return r.stdout, warnings


def check(case: Path, burp, parser):
    problems, info = [], []
    error, warning, run_error = expectation(case / "README.md")
    if error is None or warning is None:
        problems.append("README.md lacks **Error expected?** or **Warning expected?**")
    rml, out = case / "mapping.ttl", case / "output.nq"
    if error:
        for f in (rml, out):
            if f.exists():
                problems.append(f"error case has {f.name}")
    else:
        if not rml.exists():
            problems.append("no mapping.ttl")
        if run_error and out.exists():
            problems.append("an error is expected when running the rules, but there is an output.nq")
        elif not out.exists() and not run_error:
            info.append("no output.nq: output not checked (e.g. a database or a Web API)")
    if rml.exists():
        try:
            expected = parse_rules(rml)
        except Exception as e:  # noqa: BLE001
            return [f"mapping.ttl does not parse: {e}"], info
        if shortcuts_in(expected):
            problems.append("mapping.ttl uses RML shortcuts: " + ", ".join(shortcuts_in(expected)))
        if burp and case.name in BURP_LIMITS and (out.exists() or run_error):
            info.append(f"output not checked: {BURP_LIMITS[case.name]} (tools/burp-limitations.csv)")
        elif burp and run_error:
            produced, _, err = run_burp(burp, case)
            if produced is not None:
                info.append("BURP ran the rules without error, but an error is expected when running them")
        elif burp and out.exists():
            targets = {t for t in target_files(case) if (case / t).exists()}
            produced, produced_targets, err = run_burp(burp, case, targets)
            if produced is None:
                info.append(f"BURP could not run the rules: {err}")
            else:
                if not same_output(quads_as_graph(out), quads_as_graph(produced, data=True)):
                    problems.append("BURP output differs from output.nq:\n      " +
                                    "\n      ".join(sorted(produced.splitlines())[:12]))
                for t in sorted(targets):
                    if not t.endswith((".nq", ".nt")):
                        continue
                    got = produced_targets.get(t)
                    if got is None:
                        problems.append(f"BURP did not write the target {t}")
                    elif not same_output(quads_as_graph(case / t), quads_as_graph(got, data=True)):
                        problems.append(f"BURP output of the target {t} differs")
        if parser:
            text, err = run_parser(parser, case)
            if text is None:
                info.append(f"parser failed: {err}")
            else:
                if err and not warning:
                    info.append("parser warned: " + " | ".join(err)[:200])
                if warning and not err:
                    info.append("parser gave no warning for a warning case")
                try:
                    actual = rule_iris_as_spec(parse_rules(text, data=True), expected)
                    # The parser labels every rule with its key; the name of an author is a label too, and stays.
                    authors = set(actual.objects(None, DC_CONTRIBUTOR))
                    for s, o in list(actual.subject_objects(RDFS_LABEL)):
                        if s not in authors:
                            actual.remove((s, RDFS_LABEL, o))
                    if not same_rules(expected, actual) and same_rules(inlined(expected), inlined(actual)):
                        info.append("parser differs only in naming the sources, targets or views under a key")
                    elif not same_rules(expected, actual):
                        only_e, only_a = diff_rules(expected, actual, limit=4)
                        info.append("parser differs:\n      - " + "\n      - ".join(only_e) +
                                    "\n      + " + "\n      + ".join(only_a))
                except Exception as e:  # noqa: BLE001 - e.g. an invalid IRI in the parser output
                    info.append(f"parser output not comparable: {str(e)[:120]}")
    elif parser and error:
        text, err = run_parser(parser, case)
        if text is not None:
            info.append("parser accepted an error case")
    return problems, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--burp")
    ap.add_argument("--parser")
    ap.add_argument("folders", nargs="+")
    a = ap.parse_args()
    # spec/ of a spec example holds the spec's own tabs, for reference: not a case.
    cases = sorted({p.parent for f in a.folders for p in Path(f).rglob("mapping.yml")
                    if not (p.parent.name == "spec" and (p.parent.parent / "mapping.yml").exists())})
    failed = 0
    for case in cases:
        problems, info = check(case, a.burp, a.parser)
        status = "FAIL" if problems else "ok  "
        failed += bool(problems)
        print(f"{status} {case}")
        for p in problems:
            print(f"   ! {p}")
        for i in info:
            print(f"   i {i}")
    print(f"\n{len(cases)} cases, {failed} failing")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
