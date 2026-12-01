"""Extract the examples of the YARRRML spec as test cases.

Every tabbed example of standard.html (branch yarrrml-kgc of RMLio/yarrrml-spec) becomes a folder
spec-examples/<id>/ with:

  mapping.yml          the YARRRML tab, as in the spec
  mapping.ttl          the RML tab, with the prefix declarations that the spec leaves out
  <input paths>        the files of the Input tab, at the paths that the example uses
  output.ttl|.trig     the Output tab, with prefix declarations
  README.md            title, spec section, and what the example leaves implicit

Usage:
    python tools/spec_examples.py <path to yarrrml-spec checkout> spec-examples
"""
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from rdflib import Dataset, Graph

SPEC_URL = "https://w3id.org/yarrrml/spec"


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


def main(spec_dir, out_dir):
    spec_dir, out_dir = Path(spec_dir), Path(out_dir)
    soup = BeautifulSoup((spec_dir / "standard.html").read_text(encoding="utf-8"), "html.parser")
    prefixes = prefix_table(soup, "Predefined prefixes")
    prefixes.update(prefix_table(soup, "Prefixes of the examples"))
    anchors = section_anchors(soup)

    if out_dir.exists():
        for d in out_dir.iterdir():
            if d.is_dir():
                shutil.rmtree(d)
    out_dir.mkdir(exist_ok=True)

    rows, problems = [], []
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
        d.mkdir()

        yarrrml = text_of(y_pre)
        (d / "mapping.yml").write_text(yarrrml, encoding="utf-8")
        rml = text_of(panes["RML"].find("pre"))
        rml = declarations(rml, prefixes) + "\n" + rml
        (d / "mapping.ttl").write_text(rml, encoding="utf-8")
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
            (d / output).write_text(out, encoding="utf-8")
            try:
                (Dataset() if trig else Graph()).parse(data=out, format="trig" if trig else "turtle")
            except Exception as e:  # noqa: BLE001
                problems.append(f"{case}: output does not parse: {str(e).splitlines()[0][:100]}")

        complete = is_complete_yarrrml(yarrrml)
        has_sources = bool(re.search(r"^\s*(sources|source):", yarrrml, re.M))
        notes = []
        if not complete:
            notes.append("The YARRRML is not a complete document (no `mappings`, or `...`): "
                         "the example shows part of a document.")
        if complete and not has_sources and inputs:
            notes.append("The mapping leaves out its sources: it reads `data/person.csv`, "
                         "as if it had `sources: data/person.csv~csv`.")
        if "rml:logicalSource" not in rml and complete:
            notes.append("The RML shows only the part of the rules that the example is about "
                         "(e.g. no logical source): compare it as a part of the generated rules.")
        notes.append("Prefix declarations of `mapping.ttl` and the output are added; the spec leaves them out.")

        link = f"{SPEC_URL}#{anchor}" if anchor else SPEC_URL
        (d / "README.md").write_text(
            f"# {case}\n\n"
            f"**Title**: {title}\n\n"
            f"**Spec**: {section} (<{link}>), example `{ex_id}`\n\n"
            f"**Files**: `mapping.yml`, `mapping.ttl`"
            + "".join(f", `{i}`" for i in inputs) + (f", `{output}`" if output else "") + "\n\n"
            + "**Notes**:\n\n" + "".join(f"- {n}\n" for n in notes),
            encoding="utf-8")
        rows.append((section, anchor, case, title, complete, bool(inputs), bool(output)))

    sha = subprocess.run(["git", "-C", str(spec_dir), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    lines = ["| Spec section | Case | Title | Complete YARRRML | Input | Output |",
             "| --- | --- | --- | :-: | :-: | :-: |"]
    for section, anchor, case, title, complete, i, o in rows:
        yes = lambda b: "✓" if b else ""
        lines.append(f"| {section} | [{case}]({case}/) | {title} | {yes(complete)} | {yes(i)} | {yes(o)} |")
    (out_dir / "examples.md").write_text(
        f"# Spec examples\n\nExtracted from RMLio/yarrrml-spec `yarrrml-kgc` at commit `{sha}`.\n\n"
        + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} examples written to {out_dir}")
    print(f"complete YARRRML: {sum(r[4] for r in rows)}, with input: {sum(r[5] for r in rows)}, "
          f"with output: {sum(r[6] for r in rows)}")
    for p in problems:
        print("PROBLEM", p)


if __name__ == "__main__":
    main(*sys.argv[1:3])
