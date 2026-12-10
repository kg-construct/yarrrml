# RML coverage

YARRRML test cases that together cover every test case of the RML modules
([rml-core](https://github.com/kg-construct/rml-core),
[rml-io](https://github.com/kg-construct/rml-io),
[rml-io-registry](https://github.com/kg-construct/rml-io-registry),
[rml-cc](https://github.com/kg-construct/rml-cc),
[rml-fnml](https://github.com/kg-construct/rml-fnml) and
[rml-lv](https://github.com/kg-construct/rml-lv)).
Each case is a YARRRML document whose translation must equal the RML test case's mapping in normalized RML.

## Removing duplicates

Many RML test cases share the same mapping: they differ only in RML shortcuts
(`rml:predicate` vs `rml:predicateMap [ rml:constant ]`), in input data or in expected output.
For YARRRML -> RML translation these are one test.
[tools/rml_coverage.py](../tools/rml_coverage.py) normalizes every RML mapping and groups them:

- **Normalization**: constant shortcuts expanded (`rml:subject`, `rml:predicate`, `rml:object`, `rml:graph`,
  `rml:datatype`, `rml:language`); `rml:class` -> `rdf:type` predicate-object map;
  `rml:defaultGraph` dropped; default term types made explicit; `rdf:type rml:*` dropped;
  triples map and source IRIs replaced by blank nodes.
- **L1 group**: isomorphic normalized mappings. One YARRRML case per L1 group (`representative = yes`).
- **L2 group**: same mapping shape once literal values (paths, references, iterators, queries, template text)
  and constant IRIs are abstracted. A suggestion for further merging only; review before using it.

| Module | RML test cases | L1 (distinct mappings) | L2 (distinct shapes) |
| --- | ---: | ---: | ---: |
| rml-core | 82 | 78 | 69 |
| rml-io | 73 | 66 | 56 |
| rml-io-registry | 102 | 100 | 36 |
| rml-cc | 35 | 28 | 23 |
| rml-fnml | 22 | 22 | 20 |
| rml-lv | 41 | 40 | 33 |
| **total** | 355 | 330 | 233 |

Three cases (`RMLTC0023b-JSON`, `RMLTC0023c-JSON`, `RMLTC0023e-JSON`) have a mapping that is not valid Turtle: a string
with an escape that Turtle does not have (`\a`, `\}`). rdflib accepts `\a` (as the control character BEL), so the tools
check the escapes themselves, as a strict Turtle parser does. Each is kept as its own representative.

[manifest.csv](manifest.csv) lists every RML test case with its groups and representative;
[sources.txt](sources.txt) records the commits it was built from. To rebuild:

```sh
pip install -r tools/requirements.txt
python tools/rml_coverage.py <dir-with-module-clones> rml-coverage/manifest.csv
```

## Cases

For every representative RML test case (`representative = yes` in the manifest),
[tools/build_rml_coverage.py](../tools/build_rml_coverage.py) writes a case:

```
rml-coverage/<module>/<RML test case ID>/
  mapping.yml     YARRRML, converted from the RML mapping of the test case
  mapping.ttl     expected RML: the RML mapping of the test case, normalized, with the rules named as YARRRML names them
  <input files>   the input of the RML test case
  output.nq       the expected output of the RML test case (default.nq of the RML test case); dump*.nq for its targets
  README.md       title and description of the RML test case, link to it, the other RML test cases it covers,
                  Default Base IRI
```

The converter reads every triple of the RML mapping: a mapping with a triple that it cannot convert is not expressible
in YARRRML, and gets no case but a line in [without-case.csv](without-case.csv) with the reason; so does an RML test
case that expects an error (see below).
The expected RML is what YARRRML gives for that mapping: triples maps, logical sources, views and targets named after their
key (`<#TriplesMap1>`), other named nodes as blank nodes, `rml:FilePath` with an explicit root, a template with only a
reference as `rml:reference` with the term type of the template, a template without references as `rml:constant`,
and a stated `rml:encoding` or `rml:strategy` kept, as the YARRRML states it too.
BURP checks that the expected RML gives the output of the RML test case.

```sh
python tools/build_rml_coverage.py <dir-with-module-clones>
```

| Module | Representative RML test cases | Cases | Not expressible in YARRRML: expressivity needed | Error expected: no YARRRML version needed |
| --- | ---: | ---: | ---: | ---: |
| rml-core | 78 | 62 | 0 | 16 |
| rml-io | 66 | 63 | 2 | 1 |
| rml-io-registry | 99 | 57 | 13 | 29 |
| rml-cc | 28 | 28 | 0 | 0 |
| rml-fnml | 22 | 17 | 0 | 5 |
| rml-lv | 40 | 30 | 0 | 10 |
| **total** | 333 | 257 | 15 | 61 |

Counted in RML test cases instead: of the 293 RML test cases that expect no error, 278 have a case (95%);
the other 15 are not expressible in YARRRML.

[without-case.csv](without-case.csv) lists every representative RML test case without a YARRRML case (76), with the reason.
Its column `expressivity_needed` separates two kinds:

- **Expressivity needed** (`yes`, 15): valid RML that YARRRML cannot express, so YARRRML lacks this expressivity
  (todo.csv #47): XPath namespaces, the reference formulation `SPARQL_Results_CSV`, CSVW options other than the delimiter,
  and sources that are not files, CSVW tables or databases (DCAT, HTTP API, Kafka, MQTT, SPARQL).
- **Expressivity not needed** (`no`, 61): RML test cases that expect an error. They need no YARRRML version:
  - 13 expect an error for RML that YARRRML cannot write (a literal subject or graph, two or no subject maps, a mapping
    that is not valid Turtle, a template with an unescaped `{` in a reference, a cycle of nested fields, two fields with
    the same name, a template without references in a triples map without a logical source): the error cannot occur in YARRRML.
  - 48 expect an error when running the rules (a missing column or value, an invalid path, query or table, an unknown
    function, a cycle of views, fields with the same name after a join). YARRRML can write their mapping, but the error
    comes from running the rules, not from translating YARRRML to RML. Every construct of their YARRRML and RML is in
    other cases (todo.csv #76), so they would test nothing more.

## Default base IRI

The expected outputs come from the RML test cases, which use their own default base IRI: `http://example.com/` (rml-core),
`http://example.com/base/` (rml-cc). Each case states it as **Default Base IRI**. RML Core itself has `http://example.org/`
as default base IRI (see todo.csv).

rml-star is deprecated and not covered.
