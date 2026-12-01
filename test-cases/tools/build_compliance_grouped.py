"""Build a grouped version of the YARRRML compliance cases from the atomic ones.

    python tools/build_compliance_grouped.py [--version bis|ter]

bis: yarrrml-compliance-bis/ (groups.yml: the values of one feature per case);
ter: yarrrml-compliance-ter/ (groups.yml: the cases of one spec subsection or section per case, packed greedily).

yarrrml-compliance-bis/groups.yml lists groups of atomic cases (yarrrml-compliance/) that test the values of one
feature. Every group becomes one case: the YARRRML documents of its cases merged into one document, in which
every atomic case keeps its own mapping (and sources and targets), with a name that starts with the label of the
case (from its title). Their expected RML, input and output are merged in the same way. Cases in no group are
copied as they are. The atomic cases stay the source: this tool generates the grouped version, never edit it.
"""
import csv
import filecmp
import re
import shutil
import sys
from collections import Counter
from io import StringIO
from pathlib import Path
from urllib.parse import quote, unquote

from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap

ROOT = Path(__file__).resolve().parent.parent
ATOMIC = ROOT / "yarrrml-compliance"
BIS = ROOT / "yarrrml-compliance-bis"
SPEC = "https://w3id.org/yarrrml/spec"
TOP_KEYS = ("prefixes", "sources", "targets", "mappings")
REFERENCE_KEYS = {"sources": "sources", "source": "sources", "viewOn": "sources", "parent": "sources",
                  "targetView": "sources", "targets": "targets", "target": "targets", "t": "targets",
                  "mapping": "mappings"}
IUNRESERVED = "-._~"

yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 4096
yaml.indent(mapping=2, sequence=4, offset=2)


class NotMergeable(Exception):
    pass


def readme(d: Path):
    text = (d / "README.md").read_text(encoding="utf-8")
    def field(name):
        m = re.search(r"\*\*" + re.escape(name) + r"\*\*:?\s*(.+)", text)
        return m.group(1).strip() if m else ""
    return {"title": field("Title"), "description": field("Description"), "spec": field("Spec"),
            "error": field("Error expected?") == "Yes", "warning": field("Warning expected?") == "Yes"}


def slug(text, taken):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40].strip("-") or "case"
    base, n = s, 2
    while s in taken:
        s, n = f"{base}-{n}", n + 1
    taken.add(s)
    return s


def file_pattern(path):
    return re.compile(r"(?<![\w./~-])" + re.escape(path) + r"(?![\w.-])")


def target_paths(rml_text):
    return {p.removeprefix("./") for p in re.findall(r'rml:target\s*\[[^\]]*?rml:path\s+"([^"]+)"', rml_text)}


def rename_references(node, renames):
    """Rename the names of sources, views, targets and mappings where they are referred to."""
    if isinstance(node, dict):
        for k in list(node.keys()):
            v = node[k]
            kind = REFERENCE_KEYS.get(k)
            if kind:
                if isinstance(v, str) and v in renames[kind]:
                    node[k] = renames[kind][v]
                elif isinstance(v, list):
                    for i, x in enumerate(v):
                        if isinstance(x, str) and x in renames[kind]:
                            v[i] = renames[kind][x]
            rename_references(v, renames)
    elif isinstance(node, list):
        for x in node:
            rename_references(x, renames)


def renamed_map(m, label):
    out = CommentedMap()
    for k, v in m.items():
        out[f"{label}-{k}"] = v
    return out


def encode(name):
    """A local name as in an IRI: characters outside iunreserved percent-encoded as UTF-8; non-ASCII letters kept."""
    return "".join(c if c.isascii() and (c.isalnum() or c in IUNRESERVED) or not c.isascii() else quote(c, safe="")
                   for c in name)


def check_mergeable(cases):
    """Raise NotMergeable when the cases cannot be one document without changing what one of them means."""
    declared, uses = {}, {}
    for d in cases:
        m = readme(d)
        if m["error"] or m["warning"]:
            raise NotMergeable(f"{d.name} expects an error or a warning")
        yml = (d / "mapping.yml").read_text(encoding="utf-8")
        doc = yaml.load(yml)
        unknown = [k for k in doc if k not in TOP_KEYS]
        if unknown:
            raise NotMergeable(f"{d.name} has the root key(s) {unknown}")
        keys = {k for kind in ("sources", "targets", "mappings") for k in (doc.get(kind) or {})}
        rml = (d / "mapping.ttl").read_text(encoding="utf-8")
        for name in set(re.findall(r"<#([^>]+)>", rml)):
            base = re.sub(r"_(\d+|inverse_\d+)$", "", unquote(name))
            if base not in keys:
                raise NotMergeable(f"{d.name} has the rule <#{name}>, which is not named after a key of its document")
        own = dict(doc.get("prefixes") or {})
        for p, ns in own.items():
            if declared.get(p, ns) != ns:
                raise NotMergeable(f"prefix {p} differs")
            declared[p] = ns
        uses[d] = (own, {p for p in re.findall(r"(?<![\w$(\\-])([A-Za-z][\w.-]*):(?![ /])", yml)})
    # a prefix that one case declares must not change the prefixed names of another case
    for d, (own, used) in uses.items():
        for p in used:
            if p in declared and own.get(p) != declared[p]:
                raise NotMergeable(f"the prefix {p} that another case declares changes {d.name}")


def merge_group(group, out_dir: Path):
    cases = [ATOMIC / group["section"] / c for c in group["cases"]]
    check_mergeable(cases)
    metas = [readme(d) for d in cases]
    taken = set()
    labels = [slug(m["title"], taken) for m in metas]

    # Files: the most common content of a path keeps the path; the other variants and every target file get
    # a folder named after their label.
    files = {}
    case_targets = {d: target_paths((d / "mapping.ttl").read_text(encoding="utf-8")) for d in cases}
    shared_targets = {t for t, n in Counter(t for ts in case_targets.values() for t in ts).items() if n > 1}
    for d in cases:
        rml = (d / "mapping.ttl").read_text(encoding="utf-8")
        targets = target_paths(rml)
        for f in d.rglob("*"):
            rel = f.relative_to(d).as_posix()
            if f.is_file() and rel not in ("mapping.yml", "mapping.ttl", "README.md", "output.nq"):
                files.setdefault(rel, []).append((d, f, rel in targets))
    keep = {}
    for rel, occ in files.items():
        if any(t for _, _, t in occ):
            continue
        contents = Counter(f.read_bytes() for _, f, _ in occ)
        keep[rel] = contents.most_common(1)[0][0]

    out_dir.mkdir(parents=True)
    merged = CommentedMap()
    prefixes, rml_prefixes, rml_bodies, out_lines = CommentedMap(), {}, [], []
    variant_lines = []
    for i, (d, meta, label) in enumerate(zip(cases, metas, labels)):
        yml = (d / "mapping.yml").read_text(encoding="utf-8")
        rml = (d / "mapping.ttl").read_text(encoding="utf-8")
        moved = []
        # target paths used by several cases: one folder per case, also when there is no expected target file
        for rel in sorted(case_targets[d] & shared_targets):
            if rel not in files or not any(od == d for od, _, _ in files[rel]):
                new = f"{label}/{rel}"
                moved.append(rel)
                yml = file_pattern(rel).sub(new, yml)
                rml = file_pattern(rel).sub(new, rml)
        for rel, occ in files.items():
            for od, f, is_target in occ:
                if od != d:
                    continue
                if not is_target and keep.get(rel) == f.read_bytes():
                    dst = out_dir / rel
                    if not dst.exists():
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(f, dst)
                    continue
                new = f"{label}/{rel}"
                moved.append(rel)
                yml = file_pattern(rel).sub(new, yml)
                rml = file_pattern(rel).sub(new, rml)
                if not is_target:
                    (out_dir / new).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(f, out_dir / new)
        # target files are expected output: renamed, with their blank nodes made unique
        for rel, occ in files.items():
            for od, f, is_target in occ:
                if od == d and is_target:
                    (out_dir / label / rel).parent.mkdir(parents=True, exist_ok=True)
                    data = f.read_bytes()
                    try:
                        text = data.decode("utf-8")
                        (out_dir / label / rel).write_text(text.replace("_:", f"_:v{i}"), encoding="utf-8")
                    except UnicodeDecodeError:
                        (out_dir / label / rel).write_bytes(data)

        doc = yaml.load(yml)
        unknown = [k for k in doc if k not in TOP_KEYS]
        if unknown:
            raise NotMergeable(f"{d.name} has the root key(s) {unknown}")
        renames = {kind: {k: f"{label}-{k}" for k in (doc.get(kind) or {})} for kind in ("sources", "targets", "mappings")}
        rename_references(doc, renames)
        for k, v in (doc.get("prefixes") or {}).items():
            if k in prefixes and prefixes[k] != v:
                raise NotMergeable(f"prefix {k} differs")
            prefixes[k] = v
        for kind in ("sources", "targets", "mappings"):
            if doc.get(kind):
                merged.setdefault(kind, CommentedMap()).update(renamed_map(doc[kind], label))

        # expected RML: prefixes, rules renamed after the label, blank-node labels made unique
        body = []
        for line in rml.splitlines():
            m = re.match(r"@prefix\s+([\w-]*):\s*<([^>]+)>\s*\.", line)
            if m:
                if rml_prefixes.get(m.group(1), m.group(2)) != m.group(2):
                    raise NotMergeable(f"RML prefix {m.group(1)} differs")
                rml_prefixes[m.group(1)] = m.group(2)
            else:
                body.append(line)
        body = "\n".join(body).strip("\n")
        for kind in ("mappings", "sources", "targets"):
            for old in sorted(renames[kind], key=len, reverse=True):
                body = re.sub(r"<#" + re.escape(encode(old)) + r"(?=[>_])", "<#" + encode(f"{label}-{old}"), body)
        body = re.sub(r"_:(\w+)", rf"_:v{i}\1", body)
        rml_bodies.append(f"# {d.name}: {meta['title']}\n{body}\n")
        if (d / "output.nq").exists():
            out_lines += [l.replace("_:", f"_:v{i}") for l in (d / "output.nq").read_text(encoding="utf-8").splitlines() if l.strip()]
        variant_lines.append(f"- `{label}` ({d.name}): {meta['title']}"
                             + (f" — files in `{label}/`" if moved else ""))

    doc = CommentedMap()
    if prefixes:
        doc["prefixes"] = prefixes
    for kind in ("sources", "targets", "mappings"):
        if kind in merged:
            doc[kind] = merged[kind]
    buf = StringIO()
    yaml.dump(doc, buf)
    (out_dir / "mapping.yml").write_text(buf.getvalue(), encoding="utf-8")
    (out_dir / "mapping.ttl").write_text(
        "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in rml_prefixes.items()) + "\n" + "\n".join(rml_bodies), encoding="utf-8")
    if out_lines:
        (out_dir / "output.nq").write_text("\n".join(dict.fromkeys(out_lines)) + "\n", encoding="utf-8")
    spec = metas[0]["spec"]
    (out_dir / "README.md").write_text(
        f"# {group['id']}\n\n**Title**: {group['title']}\n\n"
        f"**Description**: The atomic cases {', '.join(d.name for d in cases)} in one document: every case keeps its own "
        f"mapping, sources and targets, named after its label.\n\n**Spec**: {spec}\n\n"
        f"**Error expected?** No\n\n**Warning expected?** No\n\n**Cases**:\n\n" + "\n".join(variant_lines) + "\n",
        encoding="utf-8")
    return [d.name for d in cases]


def mergeable(cases):
    try:
        check_mergeable(cases)
        return True
    except NotMergeable:
        return False


def expand_greedy(groups, limits):
    """Groups with greedy: true are packed: the cases that BURP checks, those it cannot check and those without output
    are packed apart; a case that cannot be merged with a pack starts a new pack."""
    out = []
    for g in groups:
        if not g.get("greedy"):
            out.append(g)
            continue
        classes = {}
        for c in g["cases"]:
            d = ATOMIC / g["section"] / c
            if readme(d)["error"] or readme(d)["warning"] or not mergeable([d]):
                continue
            kind = "not-checked" if c in limits else "no-output" if not (d / "output.nq").exists() else ""
            packs = classes.setdefault(kind, [])
            for pack in packs:
                if mergeable([ATOMIC / g["section"] / x for x in pack + [c]]):
                    pack.append(c)
                    break
            else:
                packs.append([c])
        for kind, packs in classes.items():
            for i, pack in enumerate(packs):
                if len(pack) < 2:
                    continue
                suffix = (f"-{kind.upper()}" if kind else "") + (f"-{i + 1}" if len(packs) > 1 else "")
                note = {"not-checked": " (not checked by BURP)", "no-output": " (no output)"}.get(kind, "")
                out.append({"section": g["section"], "id": g["id"] + suffix, "title": g["title"] + note, "cases": pack})
    return out


def main():
    global BIS
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else "bis"
    BIS = ROOT / f"yarrrml-compliance-{version}"
    groups = yaml.load((BIS / "groups.yml").read_text(encoding="utf-8"))
    for d in BIS.iterdir():
        if d.is_dir():
            shutil.rmtree(d)
    limits = {r["case"]: r["reason"] for r in csv.DictReader(open(ROOT / "tools" / "burp-limitations.csv", encoding="utf-8"))}
    groups = expand_greedy(groups, limits)
    grouped, new_limits, n_groups, failed = {}, [], 0, []
    for g in groups:
        try:
            members = merge_group(g, BIS / g["section"] / g["id"])
        except NotMergeable as e:
            failed.append(f"{g['id']}: {e}")
            shutil.rmtree(BIS / g["section"] / g["id"], ignore_errors=True)
            continue
        n_groups += 1
        for c in members:
            grouped[c] = g["id"]
        reasons = sorted({limits[c] for c in members if c in limits})
        if reasons:
            new_limits.append((g["id"], f"contains [{version}] " + ", ".join(c for c in members if c in limits) + ": " + "; ".join(reasons)))
    n_copied = 0
    for section in sorted(p for p in ATOMIC.iterdir() if p.is_dir()):
        for d in sorted(p for p in section.iterdir() if p.is_dir()):
            if d.name not in grouped:
                shutil.copytree(d, BIS / section.name / d.name)
                n_copied += 1
    titles = {d.name: readme(d)["title"] for d in ATOMIC.glob("*/*") if d.is_dir()}
    for section in sorted(p for p in BIS.iterdir() if p.is_dir()):
        lines = [f"# {section.name} (version {version})", "",
                 f"Generated by `tools/build_compliance_grouped.py --version {version}` from [yarrrml-compliance/{section.name}](../../yarrrml-compliance/{section.name}/); "
                 "do not edit. The checklist of the section is in the atomic version.", "",
                 "| Case | Title | Atomic cases |", "| --- | --- | --- |"]
        for d in sorted(p for p in section.iterdir() if p.is_dir()):
            members = [a for a, g in grouped.items() if g == d.name]
            lines.append(f"| [{d.name}]({d.name}/) | {readme(d)['title']} | {', '.join(members) if members else d.name + ' (as it is)'} |")
        (section / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(BIS / "grouping.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["atomic_case", "case_in_grouped_version"])
        for section in sorted(p for p in ATOMIC.iterdir() if p.is_dir()):
            for d in sorted(p for p in section.iterdir() if p.is_dir()):
                w.writerow([d.name, grouped.get(d.name, d.name)])
    lim_path = ROOT / "tools" / "burp-limitations.csv"
    own = {g["id"] for g in groups}
    rows = [r for r in csv.DictReader(open(lim_path, encoding="utf-8"))
            if not (r["reason"].startswith("contains ") and (r["case"] in own or r["reason"].startswith(f"contains [{version}]")))]
    with open(lim_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "reason"])
        w.writerows([(r["case"], r["reason"]) for r in rows] + new_limits)
    print(f"{n_groups} grouped cases (from {len(grouped)} atomic cases) + {n_copied} copied = {n_groups + n_copied} cases")
    for f in failed:
        print("NOT MERGED", f)


if __name__ == "__main__":
    main()
