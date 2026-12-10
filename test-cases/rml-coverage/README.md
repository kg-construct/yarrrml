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
| rml-core | 82 | 76 | 67 |
| rml-io | 73 | 66 | 56 |
| rml-io-registry | 102 | 100 | 36 |
| rml-cc | 35 | 28 | 23 |
| rml-fnml | 22 | 22 | 20 |
| rml-lv | 41 | 40 | 33 |
| **total** | 355 | 331 | 234 |

A group can hold RML test cases of several modules: the total counts it once.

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

Counted in RML test cases (a case also covers the RML test cases of its L1 group):

| Module | RML test cases | Cases | Covered by a case | Not expressible: expressivity needed | Error expected, cannot occur in YARRRML | Error expected when running the rules | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rml-core | 82 | 62 | 66 | 0 | 11 | 5 | 100% |
| rml-io | 73 | 63 | 70 | 2 | 0 | 1 | 97% |
| rml-io-registry | 102 | 57 | 59 | 13 | 0 | 30 | 82% |
| rml-cc | 35 | 28 | 35 | 0 | 0 | 0 | 100% |
| rml-fnml | 22 | 17 | 17 | 0 | 0 | 5 | 100% |
| rml-lv | 41 | 30 | 31 | 0 | 2 | 8 | 100% |
| **total** | 355 | 257 | 278 | 15 | 13 | 49 | 95% |

Coverage: the RML test cases covered by a case, of those that expect no error (covered + not expressible).
The RML test cases that expect an error need no YARRRML version (see below).

[without-case.csv](without-case.csv) lists every representative RML test case without a YARRRML case (76: 15 + 13 + 48), with the reason.
Its column `expressivity_needed` separates two kinds:

- **Expressivity needed** (`yes`, 15): valid RML that YARRRML cannot express, so YARRRML lacks this expressivity
  (todo.csv #47): XPath namespaces, the reference formulation `SPARQL_Results_CSV`, CSVW options other than the delimiter,
  and sources that are not files, CSVW tables or databases (DCAT, HTTP API, Kafka, MQTT, SPARQL).
- **Expressivity not needed** (`no`, 61): RML test cases that expect an error. They need no YARRRML version:
  - 13 expect an error for RML that YARRRML cannot write (a literal subject or graph, two or no subject maps, a mapping
    that is not valid Turtle, a template with an unescaped `{` in a reference, a cycle of nested fields, two fields with
    the same name, a template without references in a triples map without a logical source): the error cannot occur in YARRRML.
  - 48 expect an error when running the rules (49 RML test cases) (a missing column or value, an invalid path, query or table, an unknown
    function, a cycle of views, fields with the same name after a join). YARRRML can write their mapping, but the error
    comes from running the rules, not from translating YARRRML to RML. Every construct of their YARRRML and RML is in
    other cases (todo.csv #76), so they would test nothing more.

## Default base IRI

The expected outputs come from the RML test cases, which use their own default base IRI: `http://example.com/` (rml-core),
`http://example.com/base/` (rml-cc). Each case states it as **Default Base IRI**. RML Core itself has `http://example.org/`
as default base IRI (see todo.csv).

rml-star is deprecated and not covered.
