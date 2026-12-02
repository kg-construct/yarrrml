"""List all test cases in one CSV (test-cases.csv), from the case folders.

    python tools/list_cases.py [--out test-cases.csv]

One row per case: its global id (as on the web pages), section, group, folder, title, description, spec,
what is expected (error, warning, error when running the rules), the default base IRI, the RML test case
(RML coverage), and whether BURP checks the expected output.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_site import (COMPLIANCE_SECTIONS, ROOT, burp_limits, case_files, readme_fields)  # noqa: E402

COLUMNS = ["id", "section", "group", "folder", "title", "description", "spec", "error_expected", "warning_expected",
           "error_expected_when_running_rules", "default_base_iri", "rml_test_case", "also_covers", "burp_checks_output",
           "burp_note", "notes"]


def yes(b):
    return "yes" if b else "no"


def row(case_id, section, group, d: Path, limits):
    meta = readme_fields(d / "README.md")
    readme = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
    also = re.search(r"\*\*Also covers\*\*:?\s*(.+)", readme)
    _, outputs = case_files(d)
    spec_url = re.search(r"<(https?://[^>]+)>", meta.get("spec", ""))
    if section == "spec-examples":
        checks, note = "no", "spec example: the output is the one of the spec"
    elif meta["error"]:
        checks, note = "no", "error expected: no output"
    elif d.name in limits:
        checks, note = "no", limits[d.name]
    elif meta.get("run_error"):
        checks, note = "yes", "BURP must fail when running the rules"
    elif not outputs:
        checks, note = "no", "no expected output"
    else:
        checks, note = "yes", ""
    return {
        "id": case_id, "section": section, "group": group, "folder": d.relative_to(ROOT).as_posix(),
        "title": meta.get("title", ""), "description": meta.get("description", ""),
        "spec": spec_url.group(1) if spec_url else meta.get("spec", ""),
        "error_expected": "" if section == "spec-examples" else yes(meta["error"]),
        "warning_expected": "" if section == "spec-examples" else yes(meta["warning"]),
        "error_expected_when_running_rules": yes(meta.get("run_error")) if section == "rml-coverage" else "",
        "default_base_iri": meta.get("base", ""), "rml_test_case": meta.get("rml_case", ""),
        "also_covers": also.group(1).strip() if also else "",
        "burp_checks_output": checks, "burp_note": note,
        "notes": " | ".join(n for n in meta.get("notes", []) if "Prefix declarations" not in n),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "test-cases.csv"))
    out = Path(ap.parse_args().out)
    limits = burp_limits()
    rows = []
    for folder, title in COMPLIANCE_SECTIONS:
        for d in sorted(p for p in (ROOT / "yarrrml-compliance" / folder).iterdir() if p.is_dir()):
            rows.append(row(f"YARRRMLTC-{d.name}", "yarrrml-compliance", folder, d, limits))
    for version in ("bis", "ter"):
        for folder, title in COMPLIANCE_SECTIONS:
            for d in sorted(p for p in (ROOT / f"yarrrml-compliance-{version}" / folder).iterdir() if p.is_dir()):
                rows.append(row(f"YARRRMLTC-{version.upper()}-{d.name}", f"yarrrml-compliance-{version}", folder, d, limits))
    text = (ROOT / "spec-examples" / "examples.md").read_text(encoding="utf-8")
    for section, name in re.findall(r"\| ([^|]+) \| \[([^\]]+)\]\(", text):
        rows.append(row(f"YARRRMLTC-EX-{name}", "spec-examples", section.strip(), ROOT / "spec-examples" / name, limits))
    manifest = list(csv.DictReader(open(ROOT / "rml-coverage" / "manifest.csv", encoding="utf-8")))
    for r in manifest:
        d = ROOT / "rml-coverage" / r["module"] / r["rml_test_case"]
        if r["representative"] == "yes" and (d / "mapping.yml").exists():
            rows.append(row(f"YARRRMLTC-RML-{r['rml_test_case']}", "rml-coverage", r["module"], d, limits))
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{out}: {len(rows)} cases")


if __name__ == "__main__":
    main()
