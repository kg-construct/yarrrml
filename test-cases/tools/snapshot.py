"""Export the ReSpec pages of docs/ as static snapshots in docs/YYYYMMDD/ (as the RML modules publish them).

    python tools/snapshot.py --browser <chrome, msedge or chrome-headless-shell> [--date YYYYMMDD]

Every page is rendered in a headless browser and exported with ReSpec's own exporter (document.respec.toHTML(),
the same as "Export" in the ReSpec menu): the rendered document without the ReSpec script.
"""
import argparse
import html
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "yarrrml-compliance.html", "spec-examples.html", "rml-coverage.html"]
EXPORT = """<script>
document.addEventListener('DOMContentLoaded', function () {
  (document.respec ? document.respec.ready : Promise.reject('no ReSpec')).then(function () {
    return document.respec.toHTML();
  }).then(function (out) {
    var t = document.createElement('textarea');
    t.id = 'snapshot-export';
    t.textContent = out;
    document.body.appendChild(t);
  });
});
</script>"""


def export(browser, page: Path):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / page.name
        src.write_text(page.read_text(encoding="utf-8").replace("</head>", EXPORT + "</head>", 1), encoding="utf-8")
        r = subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--virtual-time-budget=120000", "--dump-dom",
                            src.as_uri()], capture_output=True, text=True, timeout=600)
    m = re.search(r'<textarea id="snapshot-export">(.*?)</textarea>', r.stdout, re.S)
    if not m:
        raise SystemExit(f"{page.name}: ReSpec did not export (is the browser online?)")
    return html.unescape(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", required=True)
    ap.add_argument("--date", default=date.today().strftime("%Y%m%d"))
    a = ap.parse_args()
    out = ROOT / "docs" / a.date
    out.mkdir(parents=True, exist_ok=True)
    for name in PAGES:
        for _ in range(5):  # ReSpec's highlighter sometimes times out in the headless browser: the code is then not highlighted
            text = export(a.browser, ROOT / "docs" / name)
            if 'aria-busy="true"' not in text:
                break
        else:
            raise SystemExit(f"{name}: ReSpec did not highlight the code")
        if "respec-w3c" in text and 'class="remove"' in text:
            raise SystemExit(f"{name}: export still has the ReSpec script")
        (out / name).write_text(text, encoding="utf-8")
        print(f"{out / name}: {len(text) // 1024} KiB")


if __name__ == "__main__":
    main()
