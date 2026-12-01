# YARRRML test cases

Test suite for [YARRRML](https://w3id.org/yarrrml/spec), a human-friendly YAML-based syntax for declarative knowledge graph construction rules (RML).

## Structure

| Section | Question it answers | Organized by | Cases |
| --- | --- | --- | ---: |
| [yarrrml-compliance/](yarrrml-compliance/) | Does a processor accept every YARRRML key, short key and syntax form and translate it correctly? | Section of the YARRRML spec, branch [`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc) | 320 |
| [spec-examples/](spec-examples/) | Does a processor give the rules that the spec shows for each of its examples? | The spec's examples, generated from `standard.html` | 75 |
| [rml-coverage/](rml-coverage/) | Can YARRRML express everything the RML modules test? | RML module; one case per distinct normalized RML mapping | 311 |

rml-star is deprecated and not covered.

[test-cases.csv](test-cases.csv) lists all cases in one table (id, section, title, spec, what is expected, whether BURP checks the output).

## Test cases

Every case is a folder:

```
<section>/<…>/<case>/
  mapping.yml     the YARRRML document
  mapping.ttl     the expected RML (namespace http://w3id.org/rml/, without RML shortcuts)
  <input files>   the data that the rules read
  output.nq       the expected RDF (N-Quads); a file per logical target next to it (e.g. dump.nq)
  README.md       title, description, spec, Error expected?, Warning expected?
```

- **Error expected? Yes**: the processor must reject the YARRRML document; the case has no `mapping.ttl` and no output.
- **Warning expected? Yes**: the processor gives the rules and a warning.
- **Error expected when running the rules? Yes** (RML coverage): the YARRRML and the rules are valid, but running the rules
  on the data fails, as in the RML test case.

A processor passes a case when the RML that it generates from `mapping.yml` equals `mapping.ttl` after normalization
([tools/rml_compare.py](tools/rml_compare.py)): RML shortcuts expanded (also those of RML-FNML), defaults made explicit
(term types, RML-IO and RML-CC defaults), inferable `rdf:type`s dropped, and blank nodes compared as graphs.
The rules are named as the spec says (`<#person>`, `<#person_0>`, `<#person-source>`).

The expected output checks the expected RML: [BURP](https://github.com/kg-construct/BURP) runs `mapping.ttl` on the input
and must give `output.nq`. Relative IRIs resolve against `http://example.com/`, or the **Default Base IRI** in the README of
the case.

## Checking the cases

```sh
pip install -r tools/requirements.txt
python tools/check_cases.py --burp <burp.jar> [--parser <yarrrml-parser dir>] yarrrml-compliance rml-coverage
```

For every case, [tools/check_cases.py](tools/check_cases.py) checks the README fields, that `mapping.ttl` has no RML shortcuts,
and that BURP gives the expected output (and fails when an error is expected when running the rules).
BURP does not check the cases listed in [tools/burp-limitations.csv](tools/burp-limitations.csv):
cases with a feature that BURP does not implement or gets wrong (with the reason), databases, and logical targets.
With `--parser`, it also reports where [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) gives other rules
(information only: the parser may lag behind the spec).

## Generating

| Tool | Generates |
| --- | --- |
| [tools/spec_examples.py](tools/spec_examples.py) | `spec-examples/` from `standard.html` of the spec |
| [tools/rml_coverage.py](tools/rml_coverage.py) | `rml-coverage/manifest.csv`: the RML test cases, grouped after normalization |
| [tools/build_rml_coverage.py](tools/build_rml_coverage.py) | `rml-coverage/<module>/<case>/` from the RML test cases (YARRRML converted from their RML) |
| [tools/build_site.py](tools/build_site.py) | `docs/`: the web pages (editor's draft) |
| [tools/list_cases.py](tools/list_cases.py) | `test-cases.csv`: all cases in one table |
| [tools/snapshot.py](tools/snapshot.py) | `docs/YYYYMMDD/`: a static snapshot of the web pages |

The cases of `yarrrml-compliance/` are written by hand.

## Web pages

[docs/](docs/) holds the test cases as [ReSpec](https://respec.org) documents: an index page and one page per section,
with every case in the tabs of the spec (YARRRML, RML, Input, Output).

- `python tools/build_site.py` regenerates the pages from the case folders;
  the header (editors, links) is in [tools/site-header.json](tools/site-header.json).
- `python tools/snapshot.py --browser <chrome-headless-shell>` exports a static snapshot of every page with
  ReSpec's exporter into `docs/YYYYMMDD/`, as the RML modules publish their test cases.

## Issues found

[todo.csv](todo.csv) lists what the test cases revealed (`component`): in the YARRRML spec (`spec`), in YARRRML-Parser (`parser`),
in the RML specs and test cases (`upstream`), and in BURP (`burp`).

## Prior work

- [YARRRML Parser tests](https://github.com/RMLio/yarrrml-parser/tree/development/test)
- [YATTER tests](https://github.com/citiususc/yatter/tree/copilot-driven-update/test)

## Contact

Questions and corrections: please open an issue in this repository.
