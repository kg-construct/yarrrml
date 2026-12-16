# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## Unreleased

### Added

- The section Grammar: when a document conforms (one YAML 1.2 document, valid against the JSON Schema of YARRRML, and expressions that match their syntax), how to read the schema, the syntax of expressions in EBNF with examples, and what is left to the processor.
- The limits of the short form of an author: what its name, email, and website may contain; the website is more flexible than the absolute IRIs of functions.
- The JSON Schema follows the spec: the term types `unsafeiri`, `uri`, and `unsafeuri`, the condition shortcut `[expression, expression]`, a join condition only as a `[child expression, parent expression]` pair, and a YAML null in `nullValues`.
- The JSON Schema of YARRRML has the `$id` `https://w3id.org/yarrrml/schema`; `publish.js` writes it as JSON (`yarrrml.schema.json`) in `dist`.

- Release instructions.
- Expressions: when an expression is a template in RML (a reference combined with constant strings or with other references), the processor escapes every `{`, `}`, and `\` of its constant strings and references, after the escapes of YARRRML, with examples (issue 47).
- Prefixed names: where they are expanded, names with an undeclared prefix, and the escapes `\:`, `\(`, `\)`, and `\`.
- Term types: the default by position (objects are literals, the objects of `rdf:type` are IRIs, also for functions and graphs), blank nodes with `type: blank`, the suffixes `~blank` and `~literal`, unsafe IRIs, URIs, and unsafe URIs with `type: unsafeiri`, `uri`, or `unsafeuri`, or the suffix `~unsafeiri`, `~uri`, or `~unsafeuri` (`rml:UnsafeIRI`, `rml:URI`, `rml:UnsafeURI`), and what a number or a boolean in YAML gives (the value that YAML reads, with `xsd:integer`, `xsd:double`, or `xsd:boolean`, in the short and the long form alike; a number with a fraction is an `xsd:double`, not an `xsd:decimal` as in Turtle).
- Text for the sections Datatypes, Languages, and Graphs, with examples of datatypes and language tags from the data.
- The complete table of short keys; a YAML mapping must not use a key together with its short key.
- What inverse predicates generate, with the conditions of the mapping, the predicate-object combination, and the object, and an example of inverse predicates on a join; with an object that refers to another mapping, a condition of the mapping or the predicate-object combination is an error, and so is a graph or an inverse predicate that is not a constant; the inverse triples are in the same graphs.
- Joins and conditions: a join condition is a `[child, parent]` pair, a join without a condition (a natural join), and conditions on mappings, predicate-object combinations, and objects.
- A condition with only `parameters` (the function `equal`) has a shortcut, a pair of expressions as for a join: `condition: [$(type), student]` is `equal` with `str1` and `str2`.
- Functions: the keys `function` and `parameters` in the place of `value`, an example of a function on a subject, the term type of a parameter value (as for objects), and `return`.  The examples use only the functions of RML-FNML (prefix `rml-fn`, `http://w3id.org/rml/fn/`). A function, parameter, or output name without a prefix is a name of `rml-fn`, so `toUpperCase` is `rml-fn:toUpperCase`. The one-line syntax of functions (`ex:fn(p = v)`) is left out: an IRI may contain parentheses, which makes it ambiguous. `[function, return]` shorthand. Without `return`, the first output of the FnO description of the function is used, and a parameter value with several values executes the function once per value.
- Conditions: the function of a condition must return a boolean; a condition with only `parameters` uses `equal` (`rml-fn:equals`, with `str1` as `rml-fn:param` and `str2` as `rml-fn:compared`), on a mapping, a predicate-object combination, or an object; several conditions are several conditions of the term map; a condition on a predicate-object combination is a condition of every predicate map, so it also holds for an object that refers to another mapping. New examples: several conditions, and a condition on an object.
- External references from outside the document.
- A section on conformance and errors.
- The YAML that YARRRML uses: YAML 1.2, with its plain scalars read with the core schema of YAML 1.2 (so `yes`, `no`, `on`, and `off` are strings), in the block or the flow style, quoted or not.
- A key that neither the spec nor an extension defines: a processor warns and ignores it.
- Conformance and errors: a YARRRML processor only checks the YARRRML document; whether the generated RML rules are valid and can be executed is checked by the RML processor (issue 45).
- Conformance and errors: an object that refers to a mapping that is not defined, and a mapping without content, are errors.
- Mappings without a source, when all their terms are constants or blank nodes without a value; the examples leave out sources that are not their topic.
- Sources: `access` as a list, `compression`, `nullValues`, and `root` (RML-IO), what a null value is without `nullValues`, that `NULL` in `nullValues` needs quotes (a YAML null there gives a warning), the values of `encoding`, `namespaces` (the XML namespaces of an XPath source), CSVW for another delimiter (which has no `root`), the reference formulations `css3` and `sparqlcsv`, the short forms without iterator, `security: none`, and examples of `encoding`, `null`, `delimiter`, `table`, and a Web API source described with the Web of Things.
- Databases: the SQL query as `iterator` (with `query` as an alternative key), how RML-IO writes a query (`rml:SQL2008Query`), and the SQL version identifiers of R2RML that the query formulations stand for.
- Targets on every term; the serialization format of a local file follows from the extension of its path (`dump.ttl.gz` is Turtle), N-Quads otherwise; the defaults of the short form of a target, the target type `sd` (the same as `sparql`), and `root`, `encoding`, and `mode` (RML-IO), with an example of `encoding` and `mode`; `root` has the same default as for sources: the folder of the YARRRML document.
- The last `~` of a compact source or target separates the access from the reference formulation or type.
- The profile RML-Core with its modules RML-IO, RML-FNML, RML-CC, and RML-LV, and RML-IO as a profile of the source keys, reference formulations, and source types that it supports.
- Collections and containers (RML-CC): `gather`, `gatherAs`, and `empty`, with `list`, `bag`, `seq`, and `alt` as its shortcut.
- Views (RML-LV), with sections on fields, joins, and annotations: a view on a source or view by name or inline (`viewOn`), fields with an expression and nested fields, alphanumeric field names, the index of a field (`.#`), `leftJoin` and `innerJoin`, structural annotations (`annotations`), and which keys are required (a view, a join, and a field without a value have fields).
- `ruleBase`, the base IRI of the generated rules, and `base` on a mapping.
- Several documents (informative): the last definition of a name is used.
- An overview of core YARRRML and its extensions, with what YARRRML-Parser implements, and in-memory sources (proposed by Yatter) as a feature at risk.
- Extensions: the short form of HTTP request headers; dynamic targets with `sources`, on predicates and objects, and in lists of targets; the IncRML LDES key `shape`, and how `mappingRemove` and `mappingAdd` are applied; the RML of the reference formulation `sparqlcsv`, `formats:SPARQL_Results_CSV`.

### Changed

- `standard.html` is the source of the spec: `dev.html` is removed, and with it the RML.io tabs of the examples. `tools/derive-standard.js` is replaced by `tools/check-standard.js`, which checks `standard.html` against the rules of `STANDARD.md`.
- Editor David Chaves-Fraga; authors Christophe Debruyne and David Chaves-Fraga.
- A mapping with several subjects gives one triples map per subject, as the examples of 1.4.0 showed; the text says so now.
- A short form such as `[predicate, object, datatype]` is explained as a sequence whose positions have a meaning.
- "Reference implementation" is now "Implementations", with YARRRML-Parser, Yatter, and Morph-KGC, the examples as conformance test cases, and the rule that a translation to YARRRML keeps the meaning.
- Every example with tabs is one example, with one number and one title for all its tabs (an `aside class="example"` around the tabs).
- The examples that generate triples have an Input and an Output tab (issue 23): the data that the mapping reads and the triples that it generates, computed by BURP from the RML rules (`tools/generate-io.js`, with the input files in `examples/`). A mapping without sources reads `data/person.csv`; the output of the functions with the prefix `rml-fn` is written by hand.
- Expressions (issue 2): an expression gives values, which it builds for every record from constant strings and the data of the record.
- An Introduction (issues 20 and 21): what YARRRML is for and how it relates to RML (and R2RML), with the main keys of a mapping, the RML concept that each becomes (with links to RML specifications), and an example (`example-overview`).
- The abstract introduces YARRRML as a way to write RML rules (issue 3): a subset of YAML that is interpreted as RML, with shortcuts that reduce the verbosity of RML. The section "Interpreting YARRRML as RML" gives the algorithm that determines the RML rules of a document.
- Examples with only YARRRML show the RML too (issue 22): the example of custom prefixes (`example-custom-prefixes`) is a mapping with its rules, the example of expressions gives the constant, reference, or template of each expression, and the examples of `access` and `root` give their RML. A table gives the prefixes of the generated rules that are not predefined, with `rml` for `http://w3id.org/rml/`.
- Mappings (issue 18): a list of the keys of a mapping (`sources`, `subjects`, `predicateobjects`, `graphs`, `conditions`, and `base`); a mapping without sources generates its triples once; without subjects, every record gets a new blank node, not one blank node for all records; a mapping that is referred to gives its subjects, IRIs or blank nodes, as objects; when mappings with several sources or subjects refer to each other, every triples map refers to every triples map of the other mapping (the Cartesian product), with an example (`example-ref-map-sources`); the keyword `defaultGraph` is the default graph (`rml:defaultGraph`), for triples in the default graph and in named graphs, with an example (`example-graphs-default`), and the triples of a predicate-object combination are in the graphs of the mapping and of the combination; `graphs: null` is not the default graph, but the same as `type: blank` without a value: a graph map without an expression, so every record gets a new blank node as graph name; new examples of graph names from the data, several graphs, and blank nodes as graph names (from a value, and with `null`), and the examples of a graph for all triples and of `defaultGraph` have IRIs as subjects; the possible values of `graphs` are listed once, and include a YAML mapping with a `value` or a function, `type: blank`, or both, and optionally `targets`; a graph name can be a blank node (`~blank` or `type: blank`), generated from a value, or new for every record without a value; a blank node with a constant value is an error, for all terms.
- Data sources and targets (issue 5): the description of every key, with its values and examples, is in the list of keys, instead of a subsection per key; the key `security` is in that list too.
- Targets (issue 17): the values of `serialization` are all the formats of the W3C Formats namespace, which the text now says; the input for the standard lists them all again, as in 1.4.0, and the compressions of a source are a table, as those of a target. The encoding of a target should be one that its serialization format allows, and `append` and `appendread` should only be used when the result is valid in that format; the example of `encoding` and `mode` writes N-Quads in UTF-8 instead of UTF-16, as N-Quads is always UTF-8.
- Data sources (issue 16): the reference formulation has a default, from the extension of a file (`.csv`, `.json`, `.xml`) or `sql2008query` for a database, so `~referenceFormulation` can be left out in a source at the root; the values of `access` must have the same reference formulation. The reference formulations `sql2008query` and `sql2008table` (`rml:SQL2008Query`, `rml:SQL2008Table`) make the SQL of a database explicit. The text says which keys a source needs, has an example of `root`, and a note on secrets in credentials; the example of a database uses a placeholder password. A compressed file holds exactly one file, also a `zip`, `targz`, or `tarxz` archive. Field names MUST be alphanumeric (only the ASCII letters and digits), and a field name that is not is an error instead of a warning.
- Prefixes and namespaces (issue 15): a colon followed by `//` never ends a prefix, so every `scheme://` IRI is kept as it is (not only `http`, `https`, and `file`), and an IRI with another scheme, such as a URN, is kept as it is unless its scheme is a declared prefix. The escapes are in one table, "Escapes", in Expressions. The examples use `http://example.org/` only.
- Base IRI (issue 14): `base` and `ruleBase` are absolute IRIs. `base` is written as `rml:baseIRI` on every triples map of a mapping, and how a relative IRI is combined with it is left to RML Core; without `base`, or in R2RML and RML, no `rml:baseIRI` is written and the default base IRI of RML Core is used. The generated rules have local names (the key of a mapping, source, target, or view; `_0`, `_1`, ... for the triples maps of a mapping with several sources or subjects; `_inverse_0`, ... for inverse predicates; `wot_0` and `propertyAffordance_0` for the Web of Things; `rules` for the authors), and two rules with the same local name are an error. The IRI of a rule is `#` and its local name, resolved against `ruleBase` (`http://example.org/rules/#person`, no longer `http://example.org/rules/person`), or left relative (`<#person>`) without `ruleBase`.
- The predefined prefixes are listed in the spec (issue 13): the prefixes of the initial context of RDFa 1.1 as published on 23 November 2026, fixed for this version. Compared with the context that YARRRML-Parser has used since 2018, `csvw`, `jsonld`, and `odrl` are added, `cat`, `cnt`, `earl`, `gldp`, `ht`, and `ptr` are no longer predefined, and `duv` is `https://www.w3.org/ns/duv#`. A custom prefix overrides a predefined prefix with the same name.
- A join condition is only a `[child expression, parent expression]` pair (issue 1): the first expression is on the data of this mapping (the child), the second on the data of the other mapping (the parent). The long form with `function: equal` and `from` (`s`, `subject`, `o`, or `object`) is left out. The section "Referring to other mappings" is now "Joins between mappings", and introduces a join with the terms child mapping and parent mapping.
- The key `table` of a database source is left out (issue 12): `iterator: SELECT * FROM t` gives the same rows, and YARRRML 1.4 had no such key.
- A number in YAML gets the datatype `xsd:integer` or `xsd:double` also in the short form, where the text said it had no datatype (issue 10); a note says why a number with a fraction is an `xsd:double` and not an `xsd:decimal`.
- The name of a prefix must not be empty (issue 30): a key `""` under `prefixes` is an error, and `:name` is not a prefixed name, unlike in Turtle.
- A prefixed name is only expanded at the start of an expression, never in a reference (issue 9): `$(dc:title)` is the namespaced XPath step or the column `dc:title` of the data, also when `dc` is a declared or predefined prefix; `\:` in a reference is still a colon, but a colon there needs no escape.
- The key for the values that are treated as missing is `nullValues`, with the short key `nullValue` (issue 8): YAML reads an unquoted key `null` as the null value, not as the text "null".
- Terminology (issue 7): the spec uses the terms of YAML, defined in the section Terminology: a YAML mapping (before: a collection) is a set of key-value pairs, a YAML sequence (before: an array, a list, or a sequence) is an ordered list of values, also in the datatypes of keys; the spec says RDF collection or RDF container where it means those. A key is named as "the key `sources` (at the root of the document)", and what it holds as "under the key `sources`"; the several sources of a mapping are a YAML sequence, not a YAML mapping.
- The `fields` of a view and of a join are a YAML mapping whose keys are the field names (issue 6), as are sources, targets, mappings, and prefixes: field names are unique by construction, a field has no `name` key, and `name: value` replaces the shortcut `[name, value]`.
- The root `base` is the base IRI of the mappings, which a mapping can override.
- The section "Template" is now "Expressions": a function is an expression, so it can be used wherever an expression can, and its parameter values are expressions.
- Editorial: examples of prefixed names, expressions, and `access` are in example boxes, the examples with two datatypes or two languages have one predicate, and tables of values have a caption and list the value first and the default first.
- The examples with a JSON source use JSONPath references, such as `$($.id)`.
- The section Authors is shorter, with one example of the three forms of an author, and comes just before Shortcuts.
- The rules of every example are generated by YARRRML-Parser (`tools/generate-examples.js`), in an RML tab; the examples are test cases in [yarrrml-test-cases](https://github.com/RMLio/yarrrml-test-cases) (`spec-examples`). An example with `ruleBase` shows the names that it gives the rules. An example with only views shows the views.

### Deprecated

- The target types `void` and `dcat`: a local file (`localfile`, the default) is a VoID data dump in RML and a file path in RML-IO. A note says that the `dcat:dataDump` of a `dcat` target in RML is not a DCAT term.

### Fixed

- The examples `logical-views-index`, `oto`, and `otts` name the sources, views, and targets that their YARRRML defines under a key (`<#people-json>`, `<#people-view>`, `<#person-target>`, `<#person-target1>`, `<#person-target2>`), as IRIs of the generated rules says.
- The example of a database source writes its SQL query as `iterator: |-`, without the final line feed that `|` keeps, as in its RML; a note below the example says so.
- The example of a function with several outputs uses the prefix `rml-fn:` for its parameter (`rml-fn:input`, was `rmlfn:input`).
- HTTP request access uses generic headers instead of `accept` and `contentType`.
- The examples of targets leave out the target type (a local file), as their RML in 1.4.0 was a VoID data dump.
- Examples use `mappings` instead of `mapping`, with a note that `mapping` and `m` are short keys.
- The compression `targzip` is called `targz`, as in RML-IO and YARRRML-Parser, which never supported `targzip`.
- The database types `mssqlserver`, `sapase`, and `sapsqlanywhere` are called `mssql`, `sybasease`, and `sybasesqlanywhere`, as in YARRRML-Parser, which never supported the old names.
- The RML of the examples names a source, view, or target that is defined under a key after its key (`<#person-source>`; issue 41), as "IRIs of the generated rules" says, also when a mapping refers to it: `example-views-fields`, `example-logical-views`, `example-ds3-yarrrml`, `example-ds4`, `example-ds5`, and `example-otc-yarrrrml` wrote it as a blank node, unlike `example-ds1` and `example-singletarget`.
- A subject can be a blank node with `~blank`, as an object or a graph can, not only with `type: blank` (issue 38): the table of term types, the section Subjects, and the key `subjects` say so. The key `graphs` mentions `~blank` too.
- The numbering of the triples maps for inverse predicates (`_inverse_0`, ...): one per object of a combination with inverse predicates (combinations without them are not counted), and `_0`, `_1`, ... when an object has several, one per source of the mapping, or, for an object that refers to another mapping, one per triples map of that mapping; as YARRRML-Parser does.
- A YAML sequence of strings under `sources` of a mapping or `targets` of a term is a sequence of sources or targets when every string is the name of one at the root or has a `~` (a short form), and otherwise one source or target in the short form; several short forms can also be nested.
- The local names of the sources of a source under a key whose `access` is a YAML sequence: the key, an underscore, and the number of the value (`person-source_0`, `person-source_1`).
- A YARRRML document is YAML 1.2 with its core schema. The lexical form of a YAML number is its text (`1.50` gives `"1.50"^^xsd:double`; issue 61), its datatype follows from how it is written (`1e3` is an `xsd:double`), and `.inf`, `-.inf`, and `.nan` give `"INF"`, `"-INF"`, and `"NaN"`.
- An inverse predicate with a subject, object, or graph that is a blank node, a collection, or a container without a value is an error (Conformance and errors).
- The dataset of the authors links to every triples map with `void:exampleResource`, as in 1.4.0, where the examples showed it without saying so.
- Conformance and errors: a join condition that is not a `[child expression, parent expression]` pair is an error, instead of a join condition other than `equal`, as join conditions no longer name a function.
- A view is on one source: a `viewOn` with a source that has several values of `access`, or with a YAML sequence of several sources, is an error (Views, Conformance and errors).
- The database types `mysql`, `postgresql`, `mssql`, `oracle`, and `db2`, with the JDBC driver of each (`d2rq:jdbcDriver`); another type gets no driver and a warning.
- ReSpec fixes and typos.

## [1.4.0] - 2025-02-26

### Added
- An extension explaining how to generate [IncRML](https://www.semantic-web-journal.net/system/files/swj3674.pdf), added in the `incrml` directory.
- HTTP access and dynamic targets.

## [1.3.0] - 2023-01-26

### Added
- Pronunciation
- Web of Things support
- Target support

### Fixed
- Add virtuoso, myssqlserver to type and sql2008 to queryformulation (see [issue 32](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/32))
- Example 27 (mapping with one data source using shortcuts)
- Example 74 (mapping with two datatypes)
- Some typo's
- Added shortcut for `predicateobjects` to list of shortcuts for keys.
- Link to D2RQ.

## [1.2.1] - 2020-08-27

### Fixed
- Clarify access type and query formulation (see [issue 30](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/30))

## [1.2.0] - 2020-07-31

### Added
- Explain "s" and "o" for conditions when linking (see [issue 27](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/27))
- Section about external references (see [issue 29](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/29))

### Fixed
- Example 30 is wrong (see [issue 28](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/28))

## [1.1.0] - 2020-01-22

### Added
- Reference to parser as reference implementation (see [issue 25](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/25))

### Fixed
- Link to previous version

### Removed
- Duplicate logos (see [issue 21](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/21))
- Test files (see [issue 22](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/22))

## [1.0.0] - 2020-01-22

### Added
- Release v1.0.0

[1.4.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.3.0...v1.4.0
[1.3.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.2.1...v1.3.0
[1.2.1]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.2.0...v1.2.1
[1.2.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.1.0...v1.2.0
[1.1.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.0.0...v1.1.0
[1.0.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/-/tags/v1.0.0
