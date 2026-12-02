# YARRRML test cases

Test suite for [YARRRML](https://w3id.org/yarrrml/spec), a human-friendly YAML-based syntax for declarative knowledge graph construction rules (RML).

## Structure

| Section | Question it answers | Organized by | Cases |
| --- | --- | --- | ---: |
| [yarrrml-compliance/](yarrrml-compliance/) | Does a processor accept every YARRRML key, short key and syntax form and translate it correctly? | Section of the YARRRML spec, branch [`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc); one feature with one value per case (atomic version) | 320 |
| [yarrrml-compliance-bis/](yarrrml-compliance-bis/) | The same, grouped per feature (generated from the atomic version) | Section of the YARRRML spec | 138 |
| [yarrrml-compliance-ter/](yarrrml-compliance-ter/) | The same, grouped per spec subsection (generated from the atomic version) | Section of the YARRRML spec | 88 |
| [spec-examples/](spec-examples/) | Does a processor give the rules that the spec shows for each of its examples? | The spec's examples, generated from `standard.html` and completed to checkable cases (the spec's own tabs kept in `spec/`) | 75 |
| [rml-coverage/](rml-coverage/) | Can YARRRML express everything the RML modules test? | RML module; one case per distinct normalized RML mapping | 311 (of 333; 15 not expressible in YARRRML: expressivity needed; 7 invalid RML: expressivity not needed) |

rml-star is deprecated and not covered.

The YARRRML compliance cases exist in three versions, to choose from: atomic, grouped per feature (bis), and grouped per
spec subsection (ter). [compliance-versions.md](compliance-versions.md) describes the principles of the three and compares them.

[test-cases.csv](test-cases.csv) lists all cases in one table (id, section, title, spec, what is expected, whether BURP checks the output).

## Versions

The test cases are based on:

- the YARRRML spec: [RMLio/yarrrml-spec](https://github.com/RMLio/yarrrml-spec), branch [`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc),
  commit [`9077797`](https://github.com/RMLio/yarrrml-spec/tree/907779794593ef6b85b043a34ad8145019a0cf7a) (2026-12-01);
- the test cases of the RML modules:

| RML module | Commit | Date |
| --- | --- | --- |
| rml-core | [`868f55a`](https://github.com/kg-construct/rml-core/tree/868f55a950209eebf8320ed08fba57a06a2116a6) | 2026-11-30 |
| rml-io | [`dee0087`](https://github.com/kg-construct/rml-io/tree/dee0087c4f80451a4b5c25296140753a7133a439) | 2026-11-30 |
| rml-io-registry | [`2a9bddf`](https://github.com/kg-construct/rml-io-registry/tree/2a9bddfa6af72e518e1eaeb3b316c7a70c77d9de) | 2026-10-20 |
| rml-cc | [`3490d90`](https://github.com/kg-construct/rml-cc/tree/3490d9010c2e047951cc5e1ca305b895fe7ca5bc) | 2026-11-30 |
| rml-fnml | [`78d3f9a`](https://github.com/kg-construct/rml-fnml/tree/78d3f9a751e90ee27e600d79df9d692cf1a7640b) | 2026-11-30 |
| rml-lv | [`1c5ee80`](https://github.com/kg-construct/rml-lv/tree/1c5ee809f30e855af95e4fc3326c3aff271df397) | 2026-11-30 |

The cases were checked with:

- [BURP](https://github.com/kg-construct/BURP) 0.1.2-SNAPSHOT, branch `kgc-2025-conformance`, commit [`5b68450`](https://github.com/kg-construct/BURP/tree/5b6845034557a3ac1923a96140f987c0b6ce285a) (2025-11-07);
- [YARRRML-Parser](https://gitlab.ilabt.imec.be/yarrrml/yarrrml-parser) 1.12.2, branch `fix/spec-alignment`, commit `f849818` (2026-11-04).

[tools/versions.json](tools/versions.json) records these versions; the web pages show the versions of the spec and of the RML test cases.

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
([tools/rml_compare.py](tools/rml_compare.py)): all shortcuts of the RML specs expanded (the constant shortcuts
`rml:subject`, `rml:predicate`, `rml:object`, `rml:graph`, `rml:datatype`, `rml:language` and the reference shortcuts
`rml:child`, `rml:parent` of RML Core; `rml:function`, `rml:parameter`, `rml:return`, `rml:inputValue` of RML-FNML; and
`rml:class` as a predicate-object map with `rdf:type`), defaults made explicit
(term types, RML-IO and RML-CC defaults), inferable `rdf:type`s dropped, and the two graphs are compared up to the names
of their blank nodes (graph isomorphism): the labels and the Turtle layout of blank nodes do not matter, and a blank node
shared by several rules (such as one logical source for two triples maps) equals a copy per rule.
The rules are named as the spec says (`<#person>`, `<#person_0>`, `<#person-source>`).

The expected output checks the expected RML: [BURP](https://github.com/kg-construct/BURP) runs `mapping.ttl` on the input
and must give `output.nq`. Relative IRIs resolve against `http://example.com/`, or the **Default Base IRI** in the README of
the case.

## Checking the cases

```sh
pip install -r tools/requirements.txt
python tools/check_cases.py --burp <burp.jar> [--parser <yarrrml-parser dir>] yarrrml-compliance spec-examples rml-coverage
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
| [tools/spec_examples.py](tools/spec_examples.py) | `spec-examples/` from `standard.html` of the spec: each example completed into a case by [tools/spec_example_cases.py](tools/spec_example_cases.py), with what an example needs beyond the automatic completion in [tools/spec-examples-completions.yml](tools/spec-examples-completions.yml) |
| [tools/rml_coverage.py](tools/rml_coverage.py) | `rml-coverage/manifest.csv`: the RML test cases, grouped after normalization |
| [tools/build_rml_coverage.py](tools/build_rml_coverage.py) | `rml-coverage/<module>/<case>/` from the RML test cases (YARRRML converted from their RML) |
| [tools/build_site.py](tools/build_site.py) | `docs/`: the web pages (editor's draft) |
| [tools/build_compliance_grouped.py](tools/build_compliance_grouped.py) | `yarrrml-compliance-bis/` and `yarrrml-compliance-ter/` (`--version bis` / `ter`): the grouped versions, from the atomic cases and their `groups.yml` |
| [tools/list_cases.py](tools/list_cases.py) | `test-cases.csv`: all cases in one table |
| [tools/snapshot.py](tools/snapshot.py) | `docs/YYYYMMDD/`: a static snapshot of the web pages |

The cases of `yarrrml-compliance/` (the atomic version) are the source: they are edited directly; the grouped versions are generated from them.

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
