# Changelog

The changes of the YARRRML test cases.
A version is a dated snapshot of the web pages (`docs/<date>/`); `## Unreleased` holds what changed since the last one.

## Unreleased

### Changed

- An RML test case that expects an error is never in the "Also covers" of a case, and is in `rml-coverage/without-case.csv` also when another case has its mapping: RMLTC0019b-JSON, RMLSTC0010a and RMLIOREGTC0005h (64 RML test cases expect an error, 279 are covered by the 260 cases).

## 20261217

Snapshot: [docs/20261217/](docs/20261217/).

### Changed

- RMLTTC0005b expects a warning: its target specifies UTF-16 for N-Quads, which is always UTF-8 (as in TGT-048).
- `tools/rml_compare.py` lowercases language tags when comparing rules and RDF output, as RDF 1.1 allows.
- `tools/spec_examples.py` reads `../spec/dev.html`.
- The test cases link to the spec at `https://w3id.org/kg-construct/yarrrml/spec`.
- `tools/rml_compare.py` drops `rml:Source`, `rml:Target`, `rml:LogicalTarget` and `rml:LogicalView` when it compares rules, as the structure of the rules implies them (`rml:source`, `rml:target`, `rml:logicalTarget`, `rml:viewOn`): a processor that does not write them gives the same rules. The expected RML (`mapping.ttl`) keeps them.
- `tools/rml_compare.py` writes a plain constant with a constant language map as the language-tagged constant when it compares rules (`rml:constant "train"; rml:language "en"` as `rml:constant "train"@en`), as RML Core generates the same term for both: RMLTC0032a and RMLTC0032d expect the first form, RMLTC0028c-JSON the second, so a processor that writes one form passes all three. The expected RML (`mapping.ttl`) keeps the form it states.

## 20261216

Snapshot: [docs/20261216/](docs/20261216/).

The test cases follow the spec at `yarrrml-kgc` `138cbc1`.

### Added

- VIEW-036, VIEW-037 and VIEW-038: a view is on one source, so a view on a source with several values of `access` (named or inline), and a `viewOn` with a YAML sequence of several sources, are errors (spec pull requests 81 and 83).
- Compliance cases for the errors and warnings of spec pull requests 77, 79 and 80: MAP-007 (an object that refers to an undefined mapping), MAP-008 and MAP-009 (a mapping without content), PO-035, PO-036 and GRAPH-017 (an inverse predicate with an object, a collection or a graph without a value), PO-037 and GRAPH-016 (an inverse predicate or a graph that is not a constant, on a join), and CONF-004 (a key that the spec does not define gives a warning, issue 8).
- GRAPH-018 and GRAPH-019: the inverse triples are in the graphs of the mapping and of the predicate-object combination, also on a join (spec pull request 80).
- CONF-005: `yes`, `no`, `on` and `off` are strings, as YAML 1.2 reads them (spec pull request 77).
- Spec example EX-namespaces (the XML namespaces of an XPath source, spec pull request 70), with the input `friends.xml`.
- RML coverage cases RMLSTC0003 (the reference formulation `sparqlcsv`, spec pull request 71), RMLSTC0007d and RMLIOREGTC0003d (the XML namespaces of an XPath source, key `namespaces`, spec pull request 70): RML coverage has 260 cases, 12 RML test cases not expressible in YARRRML.

### Changed

- The test cases are in [kg-construct/yarrrml](https://github.com/kg-construct/yarrrml), next to the spec (`../spec`), and link to the spec at `https://w3id.org/rml/yarrrml/spec`; `tools/spec_examples.py` reads `../spec/index.html`.
- EX-ds1 and EX-ds1-sc use the JSONPath reference `$($.id)` in the mapping that is added to the example, as their source is JSON (`tools/spec-examples-completions.yml`).
- The web pages name their authors: Els de Vleeschauwer, Ben De Meester, David Chaves-Fraga, and Christophe Debruyne (`tools/site-header.json`).
- The expected rules of the spec examples are the rules that YARRRML-Parser generates for the spec: the order of the triples, and without the classes that the range or the domain of a link implies (`rml:LogicalSource`, `rml:LogicalView`, `rml:LogicalTarget`), nor `rml:Source`. The YARRRML, inputs, and outputs are the same.
- RMLFNMLTC0051-CSV no longer expects `a rml:Execution` on its nested function execution: the class is not in RML-FNML, and the RML coverage converter now reads it as `rml:FunctionExecution`, which the normalization drops (issue 19).
- RMLTC0027a-JSON writes `type: uri` on its subject, for the `rml:URI` of its RML: the RML coverage converter wrote `rml:URI` as the default `iri` and now writes `rml:URI` as `uri` and `rml:UnsafeURI` as `unsafeuri` (issue 17).
- EX-db writes its SQL query with `|-`, without a final line feed, as in its RML (issue 15, spec pull request 66).
- EX-logical-views-index, EX-oto and EX-otts name the source, view and targets that their YARRRML defines under a key: `<#people-json>`, `<#people-view>`, `<#person-target>`, `<#person-target1>`, `<#person-target2>` (issue 16, spec pull request 68).
- The cases are checked with YARRRML-Parser `a6cbf96`, which passes the cases of rows 59–61, 64, 65, and 78–82 of `todo.csv`.
- BURP does not check the output of RMLSTC0003 (`tools/burp-limitations.csv`): for the original RML too, it gives the age as a plain literal instead of `xsd:integer`.
- The cases are checked with YARRRML-Parser `b72e29d`. Rows 83–86 of `todo.csv` list what it does not do yet of the spec at `4b2f855`.

## 20261210

Snapshot: [docs/20261210/](docs/20261210/).

The test cases follow the spec at `yarrrml-kgc` `d076db5`.

### Added

- Triples maps of inverse predicates numbered per object, with one per source and subject (BASE-020…BASE-026).
- A source under a key with several `access` values: `<#person-source_0>`, `<#person-source_1>` (BASE-027).
- The database types `mssql`, `oracle`, and `db2` with their JDBC driver, and a type that is not in the table: no `d2rq:jdbcDriver`, a warning (DS-040…DS-043).
- An inverse predicate in a mapping without subjects is an error (PO-028).
- The term types `unsafeiri`, `uri`, and `unsafeuri`, with `type` and as suffix (PO-029…PO-034).
- The serialization format of a target from the extension of its path (TGT-050…TGT-054).
- A YAML sequence of strings in `targets` of a term: one target in the short form, or several targets when the strings have a `~` (TERMT-011, TERMT-012).
- The spec example `base-inverse`, with input.
- `tools/spec-examples-completions.yml`: `fix`, to correct a mistake in an example of the spec for its test case.
- A YAML number with an exponent, a trailing dot, or `.inf` (PO-025, PO-026, PO-027).
- `nullValues` with a YAML null (`NULL` without quotes) adds no null value and gives a warning (DS-039).
- A warning for an encoding that the serialization format of a target does not allow (TGT-048).
- A warning for `mode: append` with JSON-LD (TGT-049).
- A condition on a predicate-object combination with an object that refers to another mapping (COND-010).
- A condition on a predicate-object combination with inverse predicates and an object that refers to another mapping is an error (COND-011).
- `todo.csv`: rows 70–82.
- `CHANGELOG.md`.

### Changed

- The spec examples with a JSON source use JSONPath references (spec pull request 63); `subject-fn` uses `rml-fn:toUpperCaseURL`; `author` has the mapping of the spec, with input.
- `fn-return` and `fn-return-sc` use `rml-fn:input` (spec pull request 65).
- COLL-011 and EXT-003…EXT-006 use JSONPath references, as the spec examples with a JSON source.
- `todo.csv`: rows 1, 18, 19, 20, 26, 69, and 77 are done, row 76 is closed.
- The lexical form of a YAML number is its text (spec PR #62): `1.50` gives `"1.50"^^xsd:double` (PO-016), and with `datatype: xsd:decimal` `"1.50"^^xsd:decimal` (PO-020).
- The `void:Dataset` of the rules links to every triples map with `void:exampleResource` (EXT-007…EXT-014, spec example `author`; todo.csv row 41).
- `tools/build_site.py` writes the web pages with LF line ends, also on Windows.
- `nullValues: "NULL"` and `nullValue: "NULL"` are quoted, as YAML reads `NULL` without quotes as its null value (DS-020, DS-021, DS-022).
- A function, parameter, or output name without a prefix is a name of the functions of RML-FNML, `rml-fn` (`http://w3id.org/rml/fn/`) (FN-010, FN-017).
- A condition with only parameters, and the shortcut `[a, b]`, is `rml-fn:equals` with `rml-fn:param` and `rml-fn:compared`, without an explicit return (COND-005…COND-009).
- Several conditions are several `rml:condition` of the term map, which all have to hold (COND-004, COND-009).
- A condition on a predicate-object combination is an `rml:condition` of every predicate map (COND-001, COND-007).
- The spec examples `cond`, `cond2`, `cond-several`, `cond-object`, `fn`, `fn-sc`, `fn-datatype`, `fn-recursive`, `fn-return`, `fn-return-sc`, and `subject-fn` follow the spec branch `yarrrml-kgc-rml-fn` (`e16273a`): `rml-fn`, and `notEquals` with `param` and `compared`.
- The source of TGT-042 has the default root, the folder of the YARRRML document.
- RML coverage writes `rml:UnsafeIRI` as `type: unsafeiri` (RMLTC0027b-JSON).
- RML coverage writes no `type` for a gather map without a term type (RMLTC-CC-0007-NES).
- RML coverage writes the condition of a subject map as the condition of the mapping (RMLFNMLTC0032-CSV).
- The expected RML of RML coverage has a template without references as `rml:constant`.
- The expected RML of RML coverage has a template with only a reference as `rml:reference` with the term type of the template (RMLFNMLTC0201).
- The expected RML of RML coverage keeps a stated `rml:encoding` or `rml:strategy`, as the YARRRML states it too.
- RML coverage is built from rml-core `304871a` and rml-fnml `40e8f84` (`rml-coverage/sources.txt`).
- A build of RML coverage gives the same files every time: triples in canonical order, `_:b` for a blank node in `without-case.csv`, and `tools/burp-limitations.csv` sorted by reason and case.
- RML coverage: 257 cases, 15 RML test cases not expressible in YARRRML, 61 that expect an error.
- `rml-coverage/not-expressible.csv` is `rml-coverage/without-case.csv`: it lists every RML test case without a YARRRML case, also the ones that need none.
- `tools/check_cases.py` resolves `--parser`, and reads the warnings of the parser on stderr.
- `tools/check_cases.py` compares the explicit output of YARRRML-Parser (`-x`): every term map and class written, without shortcuts or nesting.
- `tools/check_cases.py` compares a node that the parser names itself as a blank node, and keeps the names of the authors in the comparison.
- `tools/rml_compare.py` gives a function, parameter, or return map the term type of a predicate map: none for a constant, `rml:IRI` otherwise.
- `todo.csv`: row 36 is done: the explicit output of YARRRML-Parser gives the parameter value `rml:Literal` (FN-003, FN-005, FN-006).
- `tools/rml_compare.py` reads a mapping with CRLF line ends with the literals that it has with LF line ends.
- BURP does not check RMLTC0027b-JSON: its output has an IRI with a space, which is not valid N-Quads.
- `todo.csv`: the parser rows that YARRRML-Parser handles are done or closed, with the step of its plan; the decisions of rows 1, 2, 20, 26, 34, 35, and 58.

### Removed

- The 48 RML coverage cases that expected an error when running the rules: their translation tests no more than the other cases. They are in `rml-coverage/without-case.csv` (no YARRRML version needed); RML coverage has 257 cases (todo.csv #76).
- The RML coverage cases RMLTC0032b and RMLLVTC0009a: the error that they expect cannot occur in YARRRML (`rml-coverage/without-case.csv`).
