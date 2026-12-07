"""Writes every YARRRML example of a specification (HTML) to its own file in a folder.

Usage: python3 extract-examples.py ../../standard.html build/examples
The RML examples (ids ending in -rml, -rmlcore or -rmlio) and the data of the examples
(ids ending in -input or -output, with an optional number) are skipped.
"""
import html
import os
import re
import sys
import textwrap

spec, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
with open(spec, encoding="utf-8") as f:
    page = f.read()

count = 0
for match in re.finditer(r'<pre id="([^"]+)"[^>]*>(.*?)</pre>', page, re.S):
    example_id, body = match.groups()
    if re.search(r"-rml(core|io)?$", example_id) or re.search(r"-(input|output)(-\d+)?$", example_id):
        continue
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
    body = textwrap.dedent(body).strip("\n") + "\n"
    with open(os.path.join(out, example_id + ".yarrrml"), "w", encoding="utf-8") as f:
        f.write(body)
    count += 1
print(f"{count} examples extracted from {spec}")
