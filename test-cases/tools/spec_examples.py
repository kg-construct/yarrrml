"""Extract the examples of the YARRRML spec as test cases.

Every tabbed example of standard.html (branch yarrrml-kgc of RMLio/yarrrml-spec) becomes a folder
spec-examples/<id>/ with the spec's own tabs, for reference:

  spec/mapping.yml       the YARRRML tab, as in the spec
  spec/mapping.ttl       the RML tab, with the prefix declarations that the spec leaves out
  spec/output.ttl|.trig  the Output tab, with prefix declarations
  <input paths>          the files of the Input tab, at the paths that the example uses

and the test case made from them (tools/spec_example_cases.py): the completed mapping.yml, mapping.ttl (the spec's RML
and the rules of what was added, without RML shortcuts), output.nq, and README.md with the expectations and what was
added. tools/spec-examples-completions.yml gives what an example needs beyond the automatic completion.

Usage:
    python tools/spec_examples.py [--burp burp.jar] <path to yarrrml-spec checkout> spec-examples

BURP gives the output of the examples without an Output tab; without --burp they get no output.nq.
"""
import argparse
import csv
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from rdflib import Dataset, Graph

import spec_example_cases as cases

SPEC_URL = "https://w3id.org/yarrrml/spec"
TOOLS = Path(__file__).resolve().parent
COMPLETIONS = TOOLS / "spec-examples-completions.yml"
LIMITS = TOOLS / "burp-limitations.csv"
LIMIT_PREFIX = "spec example: "


def text_of(pre):
    lines = pre.get_text().split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return textwrap.dedent("\n".join(lines)) + "\n"


def prefix_table(soup, caption_start):
    """Prefix -> namespace from the spec table whose caption starts with caption_start."""
    for table in soup.find_all("table"):
        cap = table.find("caption")
        if cap and cap.get_text(" ", strip=True).startswith(caption_start):
            out = {}
            for row in table.find_all("tr"):
                cells = [c.get_text(" ", strip=True) for c in row.find_all("td")]
                if len(cells) >= 2:
                    out[cells[0]] = cells[1].split(" ")[0]
            return out
    raise SystemExit(f"table not found: {caption_start}")


def section_anchors(soup):
    """ReSpec ids: an explicit id, else the slug of the heading; repeated slugs get -0, -1, ..."""
    seen, ids = {}, {}
    for sec in soup.find_all("section"):
        h = sec.find(re.compile("^h[1-6]$"), recursive=False)
        if sec.get("id"):
            ids[id(sec)] = sec["id"]
        elif h:
            slug = re.sub(r"[^a-z0-9]+", "-", h.get_text(" ", strip=True).lower()).strip("-")
            n = seen.get(slug)
            seen[slug] = 0 if n is None else n + 1
            ids[id(sec)] = slug if n is None else f"{slug}-{n}"
    return ids


def section_path(aside, anchors):
    titles, anchor = [], None
    for sec in aside.find_parents("section"):
        h = sec.find(re.compile("^h[1-6]$"), recursive=False)
        if h:
            titles.insert(0, h.get_text(" ", strip=True))
            anchor = anchor or anchors.get(id(sec))
    return " > ".join(titles), anchor


def declarations(text, prefixes):
    used = [p for p in prefixes if re.search(rf"(^|[\s\[(,;^]){re.escape(p)}:", text, re.M)]
    return "".join(f"@prefix {p}: <{prefixes[p]}> .\n" for p in used)


def is_complete_yarrrml(text):
    if re.search(r"(^|\s)\.\.\.(\s|$)", text):
        return False
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError:
        return False
    return isinstance(doc, dict) and any(isinstance(doc.get(k), dict) for k in ("mappings", "mapping", "m"))


def write_case(d: Path, case, spec_yarrrml, spec_rml, output, prefixes, conf, burp, problems):
    """The test case of an example (see tools/spec_example_cases.py): (notes, BURP limitation or None)."""
    notes = []
    if conf.get("yarrrml"):
        yarrrml, how = conf["yarrrml"], {"implied": [], "hidden": None}
    else:
        yarrrml, notes, how = cases.complete_yarrrml(spec_yarrrml, conf.get("implied_source", True))
    notes += conf.get("notes", [])
    (d / "mapping.yml").write_text(yarrrml, encoding="utf-8")
    for rel, text in (conf.get("data") or {}).items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        enc = "utf-16" if rel in (conf.get("utf16") or []) else "utf-8"
        f.write_bytes(text.encode(enc))
    if (how["implied"] or (how["hidden"] and how["hidden"][0] != "sources")) and not conf.get("data"):
        name = cases.IMPLIED_SOURCE if how["implied"] else "data.csv"
        if not (d / name).exists():
            (d / name).parent.mkdir(parents=True, exist_ok=True)
            (d / name).write_text(cases.implied_data(yarrrml), encoding="utf-8")
            notes.append(f"Added the input `{name}`: the spec gives no input for this example.")
    g = cases.complete_rml(spec_rml, how, conf.get("rml", ""))
    (d / "mapping.ttl").write_text(cases.turtle(g, prefixes, cases.subject_order(spec_rml)), encoding="utf-8")

    limit = conf.get("burp")
    if (None, cases.RML.logicalTarget, None) in g:
        # The triples go to the targets: the default output is empty; BURP does not write logical targets.
        (d / "output.nq").write_text("", encoding="utf-8")
        notes.append("Every triple goes to a target: the default output is empty (the content of the targets is not checked).")
        limit = limit or "BURP does not write logical targets (RML-IO)"
    elif output:
        (d / "output.nq").write_text(cases.output_as_nquads(d / "spec" / output), encoding="utf-8")
        notes.append("`output.nq` is the Output tab of the spec as N-Quads.")
    elif limit:
        notes.append("No output: " + limit + ".")
    elif burp:
        out, err = cases.burp_output(burp, d)
        if out is None:
            problems.append(f"{case}: BURP could not run the rules: {err}")
        else:
            (d / "output.nq").write_text(out, encoding="utf-8")
            notes.append("`output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.")
    if how.get("warns"):
        notes.append("The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.")
    if how["hidden"]:
        notes.append("The YARRRML of the spec on its own gives a warning: a document without mappings.")
    notes.append("The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.")
    return notes, limit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--burp")
    ap.add_argument("spec_dir")
    ap.add_argument("out_dir")
    a = ap.parse_args()
    spec_dir, out_dir = Path(a.spec_dir), Path(a.out_dir)
    soup = BeautifulSoup((spec_dir / "standard.html").read_text(encoding="utf-8"), "html.parser")
    prefixes = prefix_table(soup, "Predefined prefixes")
    prefixes.update(prefix_table(soup, "Prefixes of the examples"))
    prefixes = {"rml": "http://w3id.org/rml/", **prefixes}
    anchors = section_anchors(soup)
    completions = yaml.safe_load(COMPLETIONS.read_text(encoding="utf-8")) or {}

    if out_dir.exists():
        for d in out_dir.iterdir():
            if d.is_dir():
                shutil.rmtree(d)
    out_dir.mkdir(exist_ok=True)

    rows, problems, limits = [], [], []
    for aside in soup.select("aside.example"):
        tabs = aside.select("div.nanotabs > ul a")
        if not tabs:
            continue  # prose illustration, no YARRRML/RML pair
        panes = {a.get_text(strip=True): aside.find("div", id=a["href"][1:]) for a in tabs}
        y_pre = panes["YARRRML"].find("pre")
        ex_id = y_pre["id"]
        case = re.sub(r"-y+a?r+m+l(?=-|$)", "", ex_id.removeprefix("example-"))
        title = y_pre.get("title", "")
        section, anchor = section_path(aside, anchors)
        d = out_dir / case
        (d / "spec").mkdir(parents=True)

        yarrrml = text_of(y_pre)
        (d / "spec" / "mapping.yml").write_text(yarrrml, encoding="utf-8")
        rml = text_of(panes["RML"].find("pre"))
        rml = declarations(rml, prefixes) + "\n" + rml
        (d / "spec" / "mapping.ttl").write_text(rml, encoding="utf-8")
        try:
            Graph().parse(data=rml, format="turtle")
        except Exception as e:  # noqa: BLE001
            problems.append(f"{case}: RML does not parse: {str(e).splitlines()[0][:100]}")

        inputs = []
        if "Input" in panes:
            for p in panes["Input"].find_all("p", class_="input-file"):
                path = p.get_text(strip=True)
                f = d / path
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text_of(p.find_next_sibling("pre")), encoding="utf-8")
                inputs.append(path)
        output = None
        if "Output" in panes:
            out = text_of(panes["Output"].find("pre"))
            trig = bool(re.search(r"^\S.*\{\s*$", out, re.M))
            output = "output.trig" if trig else "output.ttl"
            out = declarations(out, prefixes) + "\n" + out
            (d / "spec" / output).write_text(out, encoding="utf-8")
            try:
                (Dataset() if trig else Graph()).parse(data=out, format="trig" if trig else "turtle")
            except Exception as e:  # noqa: BLE001
                problems.append(f"{case}: output does not parse: {str(e).splitlines()[0][:100]}")

        conf = completions.get(case) or {}
        # A mistake in the spec's example, corrected for the test case only: spec/ keeps the spec's own tabs.
        fixed = []
        for old, new, why in conf.get("fix", []):
            if old not in yarrrml + rml:
                problems.append(f"{case}: fix `{old}` not found: fixed in the spec?")
                continue
            yarrrml, rml = yarrrml.replace(old, new), rml.replace(old, new)
            fixed.append(f"Corrected `{old}` to `{new}` in the example of the spec: {why}.")
        complete = is_complete_yarrrml(yarrrml)
        try:
            notes, limit = write_case(d, case, yarrrml, rml, output, prefixes, conf, a.burp, problems)
            notes = fixed + notes
        except ValueError as e:
            problems.append(f"{case}: {e}")
            notes, limit = [], None
        if limit:
            limits.append((case, LIMIT_PREFIX + limit))

        link = f"{SPEC_URL}#{anchor}" if anchor else SPEC_URL
        (d / "README.md").write_text(
            f"# {case}\n\n"
            f"**Title**: {title}\n\n"
            f"**Description**: The example `{ex_id}` of the spec as a test case.\n\n"
            f"**Spec**: {section} (<{link}>), example `{ex_id}`\n\n"
            f"**Error expected?** No\n\n"
            f"**Warning expected?** No\n\n"
            f"**Default Base IRI**: {cases.BASE_IRI}\n\n"
            + "**Notes**:\n\n" + "".join(f"- {n}\n" for n in notes),
            encoding="utf-8")
        rows.append((section, anchor, case, title, complete, bool(inputs), bool(output)))

    unknown = set(completions) - {r[2] for r in rows}
    problems += [f"{c}: in {COMPLETIONS.name}, but no such example" for c in sorted(unknown)]
    old = [r for r in csv.DictReader(open(LIMITS, encoding="utf-8")) if not r["reason"].startswith(LIMIT_PREFIX)]
    with open(LIMITS, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "reason"])
        w.writerows(sorted([(r["case"], r["reason"]) for r in old] + limits, key=lambda r: (r[1], r[0])))  # stable order, whichever writer runs last

    sha = subprocess.run(["git", "-C", str(spec_dir), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    lines = ["| Spec section | Case | Title | Complete YARRRML in the spec | Input in the spec | Output in the spec |",
             "| --- | --- | --- | :-: | :-: | :-: |"]
    for section, anchor, case, title, complete, i, o in rows:
        yes = lambda b: "✓" if b else ""
        lines.append(f"| {section} | [{case}]({case}/) | {title} | {yes(complete)} | {yes(i)} | {yes(o)} |")
    (out_dir / "examples.md").write_text(
        f"# Spec examples\n\nExtracted from RMLio/yarrrml-spec `yarrrml-kgc` at commit `{sha}`.\n\n"
        + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} examples written to {out_dir}")
    print(f"complete YARRRML in the spec: {sum(r[4] for r in rows)}, with input: {sum(r[5] for r in rows)}, "
          f"with output: {sum(r[6] for r in rows)}; not checked by BURP: {len(limits)}")
    for p in problems:
        print("PROBLEM", p)


if __name__ == "__main__":
    main()
