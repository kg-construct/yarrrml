"""Generate the web pages of the test cases (docs/), from the case folders.

    python tools/build_site.py [--out docs]

Pages (ReSpec documents): index.html, yarrrml-compliance.html, spec-examples.html, rml-coverage.html.
Every case is a block with its id, title, metadata, and the tabs of the YARRRML spec:
YARRRML | RML | Input (one per file) | Output.
Case ids: YARRRMLTC-<folder> (yarrrml-compliance), YARRRMLTC-EX-<name> (spec-examples),
YARRRMLTC-RML-<RML test case> (rml-coverage).
"""
import argparse
import csv
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/kg-construct/yarrrml/tree/main/test-cases"
SPEC = "https://w3id.org/kg-construct/yarrrml/spec"
SPEC_LINK = f'the <a href="{SPEC}">YARRRML spec</a>'
RULES_FILES = {"mapping.yml", "mapping.ttl", "README.md"}
OUTPUT_FILES = ("output.nq", "output.ttl", "output.trig")
MAX_SHOWN = 200_000  # characters of a file shown inline

COMPLIANCE_SECTIONS = [
    ("expressions", "Expressions"), ("base-iri", "Base IRI"), ("prefixes-and-namespaces", "Prefixes and namespaces"),
    ("data-sources", "Data sources"), ("targets", "Targets"), ("mappings", "Mappings"), ("functions", "Functions"),
    ("conditions", "Conditions"), ("shortcuts", "Shortcuts"), ("conformance-and-errors", "Conformance and errors"),
    ("extensions", "Extensions"),
]
CASE_GROUPS = {  # case id prefix -> sub-heading, in page order
    "DS": "Keys and short forms", "VIEW": "Views", "MAP": "Mappings and their sources", "SUBJ": "Subjects",
    "PO": "Predicates and objects", "DT": "Datatypes", "LANG": "Languages", "JOIN": "Joins", "GRAPH": "Graphs",
    "COLL": "Collections and containers", "TERMT": "Targets of terms",
}

E = html.escape


def md(text):
    """Escaped text with `code` spans. Text of the cases is not ReSpec markup: `[[x]]` (a reference in ReSpec) and
    RFC 2119 keywords (quoted from the spec) are split by an empty comment, so ReSpec leaves them as they are."""
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", E(text))
    out = out.replace("[[", "[<!---->[").replace("{{", "{<!---->{")
    return re.sub(r"\b(MUST NOT|MUST|SHALL NOT|SHALL|SHOULD NOT|SHOULD|REQUIRED|RECOMMENDED|MAY|OPTIONAL)\b",
                  lambda m: m.group(1)[0] + "<!---->" + m.group(1)[1:], out)


# ------------------------------------------------------------------ reading cases

def readme_fields(path: Path):
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    def field(name):
        m = re.search(r"\*\*" + re.escape(name) + r"\*\*:?\s*(.+)", text)
        return m.group(1).strip() if m else ""
    notes = re.findall(r"^- (.+)$", text.split("**Notes**", 1)[1], re.M) if "**Notes**" in text else []
    return {"title": field("Title"), "description": field("Description"), "spec": field("Spec"),
            "error": field("Error expected?") == "Yes", "warning": field("Warning expected?") == "Yes", "notes": notes,
            "rml_case": field("RML test case").strip("<>"), "run_error": field("Error expected when running the rules?") == "Yes",
            "base": field("Default Base IRI")}


def file_text(path: Path):
    data = path.read_bytes()
    for enc in ("utf-8", "utf-16"):
        try:
            text = data.decode(enc).replace("\r\n", "\n")  # the same pages from a CRLF checkout
            if enc == "utf-16":
                return text, "UTF-16"
            return text, None
        except UnicodeDecodeError:
            continue
    return None, f"binary file, {len(data)} bytes"


def target_paths(d: Path):
    """Paths of the file targets in the expected rules: their files are expected output, not input."""
    rules = (d / "mapping.ttl").read_text(encoding="utf-8") if (d / "mapping.ttl").exists() else ""
    return {p.removeprefix("./") for p in re.findall(r'rml:target\s*\[[^\]]*?rml:path\s+"([^"]+)"', rules)}


def case_files(d: Path):
    inputs, outputs = [], []
    targets = target_paths(d)
    for f in sorted(p for p in d.rglob("*") if p.is_file()):
        rel = f.relative_to(d).as_posix()
        if rel in RULES_FILES or rel.startswith("spec/"):  # spec/: the spec's own tabs of a spec example
            continue
        (outputs if rel in OUTPUT_FILES or rel in targets else inputs).append(rel)
    outputs.sort(key=lambda r: (r not in OUTPUT_FILES, r))
    return inputs, outputs


def burp_limits():
    p = ROOT / "tools" / "burp-limitations.csv"
    return {r["case"]: r["reason"] for r in csv.DictReader(open(p, encoding="utf-8"))} if p.exists() else {}


# ------------------------------------------------------------------ rendering

def pre(text, cls=""):
    return f'<pre{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>{E(text)}</pre>'


def tabs(case_id, d: Path, inputs, outputs):
    items = []
    for name, label in (("mapping.yml", "YARRRML"), ("mapping.ttl", "RML")):
        if (d / name).exists():
            items.append((label, [(None, d / name)]))
    if inputs:
        items.append(("Input", [(rel, d / rel) for rel in inputs]))
    if outputs:
        many = len(outputs) > 1
        items.append(("Output", [((rel if rel not in OUTPUT_FILES else "default output") if many else None, d / rel)
                                 for rel in outputs]))
    if (d / "spec").is_dir() and (d / "mapping.yml").exists():
        items.append(("In the spec", [(f"spec/{f.name}", f) for f in sorted((d / "spec").iterdir(),
                                      key=lambda f: ("mapping.yml", "mapping.ttl").index(f.name) if f.name.startswith("mapping.") else 2)]))
    if not items:
        return ""
    head, panes = [], []
    for i, (label, files) in enumerate(items):
        tid = f"{case_id}-{label.lower()}"
        head.append(f'<li><a href="#{tid}"{" class=" + chr(34) + "selected" + chr(34) if i == 0 else ""}>{label}</a></li>')
        body = []
        for rel, path in files:
            if rel:
                body.append(f'<p class="input-file"><code>{E(rel)}</code></p>')
            text, note = file_text(path)
            link = f'{REPO}/{path.relative_to(ROOT).as_posix()}'
            if text is None:
                body.append(f'<p class="file-note">{E(note)}: <a href="{link}">download</a></p>')
                continue
            if note:
                body.append(f'<p class="file-note">{E(note)}</p>')
            if len(text) > MAX_SHOWN:
                text = text[:MAX_SHOWN] + "\n…"
            body.append(pre(text) if text.strip() else '<p class="file-note">(empty)</p>')
        panes.append(f'<div id="{tid}">' + "".join(body) + "</div>")
    return f'<div class="nanotabs"><ul>{"".join(head)}</ul>{"".join(panes)}</div>'


def badges(meta, d: Path, outputs, limits):
    """Notes on the output that BURP could not check (shown only when it is not checked)."""
    if meta.get("error"):
        return ""
    if d.name in limits:
        return f'<span class="badge unchecked" title="{E(limits[d.name])}">output not checked by BURP</span>'
    if not outputs:
        return '<span class="badge unchecked">no output (database, Web API or endpoint)</span>'
    return ""


def spec_link(spec_field):
    m = re.search(r"<(https?://[^>]+)>", spec_field)
    if not m:
        return E(spec_field)
    url = m.group(1)
    label = spec_field.replace(m.group(0), "").replace("()", "").strip(" ,") or url.split("#")[-1]
    return f'<a href="{E(url)}">{E(label if label != url else "#" + url.split("#")[-1])}</a>'


def case_block(case_id, d: Path, meta, limits, level, extra=""):
    inputs, outputs = case_files(d)
    rows = [f'<dt>Specification</dt><dd>{spec_link(meta["spec"])}</dd>'] if meta.get("spec") else []
    if meta.get("description"):
        rows.insert(0, f'<dt>Description</dt><dd>{md(meta["description"])}</dd>')
    if meta.get("title"):
        rows.insert(0, f'<dt>Title</dt><dd>{md(meta["title"])}</dd>')
    for n in meta.get("notes", []):
        if "Prefix declarations" not in n:
            rows.append(f"<dt>Note</dt><dd>{md(n)}</dd>")
    if extra:
        rows.append(extra)
    if meta.get("rml_case"):
        rows.append(f'<dt>RML test case</dt><dd><a href="{E(meta["rml_case"])}">{E(meta["rml_case"].rsplit("/", 1)[-1])}</a></dd>')
    if meta.get("base"):
        rows.append(f'<dt>Default base IRI</dt><dd><code>{E(meta["base"])}</code></dd>')
    rows.append(f'<dt>Error expected?</dt><dd>{"Yes" if meta.get("error") else "No"}</dd>')
    if "rml-coverage" in d.parts:
        rows.append(f'<dt>Error expected when running the rules?</dt><dd>{"Yes" if meta.get("run_error") else "No"}</dd>')
    if meta.get("warning"):
        rows.append("<dt>Warning expected?</dt><dd>Yes</dd>")
    b = badges(meta, d, outputs, limits)
    return (f'<section class="case" id="{case_id}"><h{level}>{case_id}</h{level}>'
            + (f"<p>{b}</p>" if b else "") + f'<dl class="case-meta">{"".join(rows)}</dl>'
            f'{tabs(case_id, d, inputs, outputs)}</section>')


STYLE = """
.nanotabs { text-align:left; width:100%; margin:1em 0 2em; }
.nanotabs > ul { display:flow-root; margin:0; padding:0; }
.nanotabs li { float:left; list-style:none; margin:0; }
.nanotabs li a { display:block; padding:4px 6px; background:#DDD; color:#333; font:bold 11pt Verdana, sans-serif; text-decoration:none; border:0; }
.nanotabs li a:hover { background:#EEE; color:#000; }
.nanotabs li a.selected { background:#555; color:#FFF; }
.nanotabs > div { clear:left; }
.nanotabs > div:not(:first-of-type) { display:none; }
.nanotabs > div > pre { margin-top:0; max-height:32em; overflow:auto; }
.nanotabs .input-file { margin:.8em 0 .2em; }
dl.case-meta { display:grid; grid-template-columns:max-content 1fr; gap:.1em 1em; margin:.4em 0; }
dl.case-meta dt { font-weight:bold; } dl.case-meta dd { margin:0; }
.badge { display:inline-block; font-size:80%; padding:1px 6px; border-radius:3px; margin-right:.3em; }
.badge.error { background:#fde2e1; color:#8a1f11; } .badge.warning { background:#fff3cd; color:#7a5d00; }
.badge.checked { background:#dff3e3; color:#1e6b33; } .badge.unchecked { background:#eee; color:#555; }
.file-note { font-style:italic; color:#555; }
"""
# Tabs as in the YARRRML spec (nanotabs markup). CSS shows the first pane of every .nanotabs; one click handler on
# the document switches tabs, so it works in the live ReSpec page and in an exported snapshot alike.
SCRIPT = """
document.addEventListener('click', function (e) {
  var a = e.target.closest('.nanotabs > ul a');
  if (!a) return;
  e.preventDefault();
  var box = a.closest('.nanotabs');
  box.querySelectorAll(':scope > ul a').forEach(function (l) {
    var on = l === a;
    l.classList.toggle('selected', on);
    var pane = box.querySelector(':scope > div[id="' + l.getAttribute('href').slice(1) + '"]');
    if (pane) pane.style.display = on ? 'block' : 'none';
  });
});
"""


def versions():
    p = ROOT / "tools" / "versions.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def commit_link(v):
    return (f'<a href="{E(v["repository"])}/tree/{E(v["commit"])}"><code>{E(v["commit"][:7])}</code></a> '
            f'({E(v.get("date", ""))})')


def rml_versions_table():
    rows = "".join(f'<tr><td>{E(m["module"])}</td><td>{commit_link(m)}</td></tr>' for m in versions().get("rml_test_cases", []))
    return f'<table class="simple"><thead><tr><th>RML module</th><th>Test cases at commit</th></tr></thead><tbody>{rows}</tbody></table>'


def header_config():
    p = ROOT / "tools" / "site-header.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def respec_people(people):
    out = []
    for p in people or []:
        out.append({k: v for k, v in (("name", p.get("name")), ("url", p.get("url")), ("company", p.get("company")),
                                     ("companyURL", p.get("companyURL")), ("orcid", p.get("orcid"))) if v})
    return out


def respec_config(subtitle, short_name):
    c = header_config()
    cfg = {"specStatus": c.get("status_respec", "unofficial"), "shortName": short_name,
           "editors": respec_people(c.get("editors")), "formerEditors": respec_people(c.get("formerEditors")),
           "authors": respec_people(c.get("authors")), "github": c.get("github", "kg-construct/yarrrml"),
           "publishDate": date.today().isoformat()}
    if c.get("maxTocLevel"):
        cfg["maxTocLevel"] = c["maxTocLevel"]
    cfg["latestVersion"] = c.get("latestPublished") or None  # null: no "Latest published version" row
    for key, rkey in (("latestPublished", "latestVersion"), ("editorsDraft", "edDraftURI"), ("previousVersion", "prevVersion")):
        if c.get(key):
            cfg[rkey] = c[key]
    return {k: v for k, v in cfg.items() if v not in ("", []) and (v is not None or k == "latestVersion")}


def page(title, subtitle, short_name, abstract, body):
    """A ReSpec document: header, sidebar table of contents, and the sections in body."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{E(title)}</title>
<script src="https://www.w3.org/Tools/respec/respec-w3c" class="remove" defer></script>
<script class="remove">var respecConfig = {json.dumps(respec_config(subtitle, short_name), indent=2)};</script>
<style>{STYLE}</style>
</head>
<body>
<section id="abstract"><p>{abstract}</p></section>
<section id="sotd"></section>
{body}
<script>{SCRIPT}</script>
</body>
</html>
"""


# ------------------------------------------------------------------ pages

def compliance_page(limits):
    base = ROOT / "yarrrml-compliance"
    body, counts = [], {}
    for folder, title in COMPLIANCE_SECTIONS:
        cases = sorted(d for d in (base / folder).iterdir() if d.is_dir())
        counts[folder] = len(cases)
        groups = {}
        for d in cases:
            groups.setdefault(d.name.split("-")[0], []).append(d)
        grouped = len(groups) > 1 and all(p in CASE_GROUPS for p in groups if p not in ("BASE",))
        parts = [f'<section id="{folder}"><h2>{E(title)}</h2>'
                 f'<p>Spec: <a href="{SPEC}#{folder}">{title}</a>. '
                 f'Checklist: <a href="{REPO}/yarrrml-compliance/{folder}/README.md">{folder}/README.md</a>. {len(cases)} cases.</p>']
        for prefix, ds in groups.items():
            if grouped and prefix in CASE_GROUPS:
                parts.append(f'<section id="{folder}-{prefix.lower()}"><h3>{E(CASE_GROUPS[prefix])}</h3>')
                parts += [case_block(f"YARRRMLTC-{d.name}", d, readme_fields(d / "README.md"), limits, 4) for d in ds]
                parts.append("</section>")
            else:
                parts += [case_block(f"YARRRMLTC-{d.name}", d, readme_fields(d / "README.md"), limits, 3) for d in ds]
        parts.append("</section>")
        body.append("".join(parts))
    return page("YARRRML: Test Cases – Compliance", "Compliance", "yarrrml-test-cases-compliance",
                f"Test cases for every key, short key and syntax form of {SPEC_LINK}, "
                "one section per section of the spec, each case testing one feature with one value.",
                "".join(body)), counts


def spec_examples_page(limits):
    base = ROOT / "spec-examples"
    text = (base / "examples.md").read_text(encoding="utf-8")
    order = re.findall(r"\| ([^|]+) \| \[([^\]]+)\]\(", text)
    body, current = [], None
    for section, name in order:
        section = section.strip()
        if section != current:
            if current is not None:
                body.append("</section>")
            anchor = "ex-" + re.sub(r"[^a-z0-9]+", "-", section.lower()).strip("-")
            body.append(f'<section id="{anchor}"><h2>{E(section)}</h2>')
            current = section
        body.append(case_block(f"YARRRMLTC-EX-{name}", base / name, readme_fields(base / name / "README.md"), limits, 3))
    body.append("</section>")
    abstract = (f"Every example of {SPEC_LINK} as a test case. The spec shows what an example is about, not always a "
                "complete document: each case completes it with as little as possible (marked “Not in the spec” in the "
                "YARRRML, listed in its notes), gives the expected RML without RML shortcuts and the expected output as "
                "N-Quads. The tab “In the spec” shows the example as the spec has it.")
    return page("YARRRML: Test Cases – Spec Examples", "Spec Examples", "yarrrml-test-cases-spec-examples",
                abstract, "".join(body)), len(order)


def rml_coverage_page(limits):
    base = ROOT / "rml-coverage"
    rows = list(csv.DictReader(open(base / "manifest.csv", encoding="utf-8")))
    modules = list(dict.fromkeys(r["module"] for r in rows))
    errors = {r["rml_test_case"]: r["error_expected"] for r in rows}
    covered = {}  # over all modules: a representative can be in another module
    for r in rows:
        if r["representative"] != "yes":
            covered.setdefault(r["representative"], []).append(r["rml_test_case"])
    body, n_cases, covers = [], 0, []
    ne_path = base / "without-case.csv"
    without_case = list(csv.DictReader(open(ne_path, encoding="utf-8"))) if ne_path.exists() else []
    for mod in modules:
        mrows = [r for r in rows if r["module"] == mod]
        reps = [r for r in mrows if r["representative"] == "yes"]
        n_mod = sum((base / mod / r["rml_test_case"] / "mapping.yml").exists() for r in reps)
        missing = [x for x in without_case if x["module"] == mod]
        needed = [x for x in missing if x["expressivity_needed"] == "yes"]
        unneeded = [x for x in missing if x["expressivity_needed"] != "yes"]
        parts = [f'<section id="{mod}"><h2>{mod}</h2><p>{len(mrows)} <a href="https://github.com/kg-construct/{mod}/tree/main/test-cases">'
                 f'RML test cases</a>, {len(reps)} after removing duplicates: {n_mod} in YARRRML'
                 + (f', {len(needed)} not expressible (expressivity that YARRRML lacks)' if needed else "")
                 + (f', {len(unneeded)} that expect an error (no YARRRML version needed)' if unneeded else "")
                 + '.</p>']
        done = 0
        for r in reps:
            d = base / mod / r["rml_test_case"]
            if (d / "mapping.yml").exists():
                done += 1
                also = covered.get(r["rml_test_case"], [])
                covers += [r["rml_test_case"]] + also
                extra = f'<dt>Also covers</dt><dd>{E(", ".join(also))}</dd>' if also else ""
                parts.append(case_block(f"YARRRMLTC-RML-{r['rml_test_case']}", d, readme_fields(d / "README.md"), limits, 3, extra))
        def items(xs):
            return "".join(f'<li><a href="https://github.com/kg-construct/{mod}/tree/main/test-cases/{E(x["rml_test_case"])}">'
                           f'{E(x["rml_test_case"])}</a> ({E(x["title"])}): {E(x["reason"])}</li>' for x in xs)
        if needed:
            parts.append(f'<section id="{mod}-not-expressible"><h3>Not expressible in YARRRML: expressivity needed</h3>'
                         f'<p>Valid RML that YARRRML cannot express: YARRRML lacks this expressivity (todo.csv #47).</p>'
                         f'<ul>{items(needed)}</ul></section>')
        if unneeded:
            parts.append(f'<section id="{mod}-not-needed"><h3>Error expected: no YARRRML version needed</h3>'
                         f'<p>RML test cases that expect an error. Either the error cannot occur in YARRRML, or it comes only when '
                         f'the rules run, which translating YARRRML to RML does not test: these cases need no YARRRML version.</p>'
                         f'<ul>{items(unneeded)}</ul></section>')
        parts.append("</section>")
        n_cases += done
        body.append("".join(parts))
    return (page("YARRRML: Test Cases – RML Coverage", "RML Coverage", "yarrrml-test-cases-rml-coverage",
                 "YARRRML cases (" + SPEC_LINK + ") for the test cases of the RML modules, one per distinct RML mapping "
                 "after normalization. The RML test cases are those of the following commits.</p>" + rml_versions_table() + "<p>",
                 "".join(body)), n_cases, len(rows), sum(errors[c] == "yes" for c in covers), len(covers))


def index_page(counts, n_examples, n_rml, n_rml_total, n_covered_errors, n_covered):
    ne_path = ROOT / "rml-coverage" / "without-case.csv"
    ne = list(csv.DictReader(open(ne_path, encoding="utf-8"))) if ne_path.exists() else []
    n_needed = sum(x["expressivity_needed"] == "yes" for x in ne)
    rows = (f'<tr><td><a href="yarrrml-compliance.html">YARRRML compliance</a></td><td>Every key, short key and syntax form of the spec, '
            f'per section of the spec; one feature with one value per case</td><td>{sum(counts.values())}</td></tr>'
            f'<tr><td><a href="spec-examples.html">Spec examples</a></td><td>The examples of the spec</td><td>{n_examples}</td></tr>'
            f'<tr><td><a href="rml-coverage.html">RML coverage</a></td><td>The test cases of the RML modules in YARRRML</td>'
            f'<td>{n_rml} (of {n_rml_total} RML test cases: {n_covered} covered by the cases'
            + (f', {n_covered_errors} of which expect an error' if n_covered_errors else "")
            + f'; {n_needed} not expressible in YARRRML; {len(ne) - n_needed} that expect an error, which need no YARRRML version'
            + (f'; {rest} neither covered nor listed as without a case' if (rest := n_rml_total - n_covered - len(ne)) else "") + ')</td></tr>')
    body = f"""
<section id="sections"><h2>Sections</h2>
<table class="simple"><thead><tr><th>Section</th><th>What it tests</th><th>Cases</th></tr></thead><tbody>{rows}</tbody></table></section>
<section id="versions"><h2>Versions</h2>
<p>The test cases are based on {SPEC_LINK}, and on the test cases of the RML modules at the following commits.</p>
{rml_versions_table()}
</section>
<section id="test-cases"><h2>Test cases</h2>
<p>Every case is a folder with the YARRRML document <code>mapping.yml</code>, the expected RML <code>mapping.ttl</code>
(namespace <code>http://w3id.org/rml/</code>, without RML shortcuts), the input data, and the expected RDF <code>output.nq</code>.
A case where the processor must reject the document has only <code>mapping.yml</code>.</p>
<p>A processor passes a case when the RML it generates equals <code>mapping.ttl</code> after normalization
(all shortcuts of the RML specs expanded, defaults made explicit, and the graphs compared up to the names of their blank nodes,
so that the labels and the layout of blank nodes do not matter), or when it rejects a document that expects an error.
The expected output checks the expected RML: <a href="https://github.com/kg-construct/BURP">BURP</a> runs <code>mapping.ttl</code>
on the input and must give <code>output.nq</code>.</p>
</section>"""
    c = header_config()
    return page(c.get("title", "YARRRML: Test Cases"), "", "yarrrml-test-cases",
                f'This document lists the test cases of <a href="{SPEC}">YARRRML</a>, '
                "to determine the conformance of tools that interpret YARRRML as RML.", body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    limits = burp_limits()
    compliance, counts = compliance_page(limits)
    examples, n_examples = spec_examples_page(limits)
    rml, *rml_counts = rml_coverage_page(limits)
    for name, text in (("yarrrml-compliance.html", compliance),
                       ("spec-examples.html", examples), ("rml-coverage.html", rml),
                       ("index.html", index_page(counts, n_examples, *rml_counts))):
        # LF only: on Windows, write_text would add a CR before every LF, also after the CR of a case file in a CRLF checkout
        (out / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"{out / name}: {len(text) // 1024} KiB")


if __name__ == "__main__":
    main()
