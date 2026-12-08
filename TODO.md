# TODO

## Now

- simplify language: `triples maps` are RML-specific concepts (and there are more like that) --> the text should only use yarrrml-specific concepts (in this case it would be `mappings`), and relevant RML-specific stuff should move to a note

## Grammar (branch `yarrrml-kgc-grammar-v2`)

The decisions are in `standard.html` (Terminology, Conformance and errors, Grammar):
YAML 1.2 with the core schema; the structure of a document as a JSON Schema (2020-12, written in YAML) with closed YAML mappings, which lists the keys of the extensions;
the syntax of expressions in EBNF, with the ANTLR expression grammar as its implementation; checks across the document left to the processor.
The validator runs in Node with the packages `yaml` (YAML 1.2) and `ajv`, and needs Node 20 or later (`yaml` 2 does not run on Node 12).

2. Done: test harness: the YARRRML test cases ([RMLio/yarrrml-test-cases](https://github.com/RMLio/yarrrml-test-cases)) at a pinned commit;
   the extractors of the spec examples skip the data of the examples (ids ending in `-input` or `-output`) and also read an example without a class (the placeholder);
   `grammar/test/layers.csv` with, for every case that expects an error, the layer that catches it (`schema`, `expression`, or `processor`);
   a validator script: YAML parser, then the schema, then the expression grammar on the strings that the schema marks with a format (`yarrrml-term`, `yarrrml-access`, `yarrrml-function`, …).
3. Done: the schema (`grammar/schema/yarrrml.schema.yml`) accepts every valid case and spec example, rejects every case of layer `schema` and the placeholder example, and every YAML mapping in it is closed (test set `closed`).
   Six test cases disagree with the spec (`grammar/test/known-issues.csv`), to report to the test cases: `NULL` unquoted is the YAML null in YAML 1.2 (DS-020, DS-021, DS-022), `type: null` (RMLTC0027b-JSON, RMLTC-CC-0007-NES), and a condition on a subject (RMLFNMLTC0032-CSV).
   The test cases have no case for a key that the spec does not define (a warning since the decision on YAML mappings); to suggest to the test cases.
   Still to add: the keys of the extensions in other specifications (HTTP request access, dynamic targets, IncRML).
4. Done: the ANTLR document grammar (`YarrrmlLexer`, `YarrrmlParser`, `YarrrmlLexerBase.java`) and its Java test (`run.sh`, `RunTests.java`, `extract-examples.py`) are removed; `npm test` in `grammar/validator` tests the schema and the expression grammar.
5. The Grammar section of the spec: the schema, the EBNF of expressions, and the list of checks left to the processor; publish the schema at a w3id URL and register it at schemastore.org (`*.yarrrml.yml`).

## Release 1.5.0

- Release 1.5.0 ([RELEASE.md](RELEASE.md)). 1.5.0 has no breaking changes: the renamed values (`targz`, the database types) are the names that YARRRML-Parser always supported.
- After the release, decide whether to send `../yatter-divergences.md` to Yatter, `../morph-kgc-divergences.md` to Morph-KGC, and `../yarrrml-cc-divergences.md` to the authors of YARRRML-CC, and post the comments of `../kg-construct-issue-comments.md` on the issues of `kg-construct/yarrrml`.

## Later

- A primer: extend the getting-started tutorial with databases and how a processor runs, and move there the section "Query formulation vs reference formulation" and the overview "Core YARRRML and its extensions", so the spec itself remains pure. Nothing leaves `standard.html` until the primer exists.
- A long form of a join condition, ready for functions, once RML Core supports functions on joins (`../yarrrml-parser/TODO.md`, "Later", has the related item).
- How the extensions relate to the RML IO Registry and to older versions of RML.
- RML-IO features that YARRRML cannot express: `rml:root` as an absolute path (a literal), XPath namespaces (`rml:namespace`), CSVW properties other than the delimiter, and remote files as a DCAT distribution (YARRRML-Parser now writes a URL as a plain `rml:source` literal, which is not RML-IO).
- WoT over MQTT and Kafka, aligned with the source examples of RML-IO (issue #10 of `kg-construct/yarrrml`), together with the parser (`../yarrrml-parser/TODO.md`, "Later").
- Upstream, to raise separately:
  - The structural annotations of `kg-construct/rml-lv` have two sets of class names: the spec text (`spec/section/annotations.md`) has `rml:IriSafeAnnotation`, `rml:NotNullAnnotation`, and `rml:InclusionAnnotation`, the ontology has `rml:IRISafeAnnotation`, `rml:NonNullableAnnotation`, and `rml:InclusionDependencyAnnotation`, and the shapes only define `rml:InclusionAnnotation`. YARRRML and YARRRML-Parser follow the spec text. There are no test cases for annotations upstream yet; YARRRML-Parser has `YARRRMLTC-LV-0002-StructuralAnnotations`.
  - The SQL page of `kg-construct/rml-io-registry` says the iterator "is always row-based over a table", while RML-IO says the iterator holds the SQL query or the table name. Both can be read together (the query or table gives the rows), but the registry could say so.
  - The database example of `kg-construct/rml-io` (`spec/section/source-vocabulary.md`) uses the JDBC driver `com.mysql.jdbc.Driver`. With JDBC 4 the example could drop `d2rq:jdbcDriver`, or use `com.mysql.cj.jdbc.Driver`, which replaced the old class in Connector/J 8.
