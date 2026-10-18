# TODO

## Release 1.5.0

- Release 1.5.0 ([RELEASE.md](RELEASE.md)). 1.5.0 has no breaking changes: the renamed values (`targz`, the database types) are the names that YARRRML-Parser always supported.
- After the release, decide whether to send `../yatter-divergences.md` to Yatter, `../morph-kgc-divergences.md` to Morph-KGC, and `../yarrrml-cc-divergences.md` to the authors of YARRRML-CC, and post the comments of `../kg-construct-issue-comments.md` on the issues of `kg-construct/yarrrml`.

## Later

- A primer: extend the getting-started tutorial with databases and how a processor runs, and move there the section "Query formulation vs reference formulation" and the overview "Core YARRRML and its extensions", so the spec itself remains pure. Nothing leaves `dev.html` until the primer exists.
- A long form of a join condition, ready for functions, once RML Core supports functions on joins (`../yarrrml-parser/TODO.md`, "Later", has the related item).
- How the extensions relate to the RML IO Registry and to older versions of RML.
- RML-IO features that YARRRML cannot express: `rml:root` as an absolute path (a literal), XPath namespaces (`rml:namespace`), CSVW properties other than the delimiter, and remote files as a DCAT distribution (YARRRML-Parser now writes a URL as a plain `rml:source` literal, which is not RML-IO).
- WoT over MQTT and Kafka, aligned with the source examples of RML-IO (issue #10 of `kg-construct/yarrrml`), together with the parser (`../yarrrml-parser/TODO.md`, "Later").
- Upstream, to raise separately:
  - The structural annotations of `kg-construct/rml-lv` have two sets of class names: the spec text (`spec/section/annotations.md`) has `rml:IriSafeAnnotation`, `rml:NotNullAnnotation`, and `rml:InclusionAnnotation`, the ontology has `rml:IRISafeAnnotation`, `rml:NonNullableAnnotation`, and `rml:InclusionDependencyAnnotation`, and the shapes only define `rml:InclusionAnnotation`. YARRRML and YARRRML-Parser follow the spec text. There are no test cases for annotations upstream yet; YARRRML-Parser has `YARRRMLTC-LV-0002-StructuralAnnotations`.
  - The SQL page of `kg-construct/rml-io-registry` says the iterator "is always row-based over a table", while RML-IO says the iterator holds the SQL query or the table name. Both can be read together (the query or table gives the rows), but the registry could say so.
  - The database example of `kg-construct/rml-io` (`spec/section/source-vocabulary.md`) uses the JDBC driver `com.mysql.jdbc.Driver`. With JDBC 4 the example could drop `d2rq:jdbcDriver`, or use `com.mysql.cj.jdbc.Driver`, which replaced the old class in Connector/J 8.
  - The test cases RMLTTC0005a/b (encoding) and RMLTTC0006b-e (compression) of `kg-construct/rml-io` put these terms on the `rml:LogicalTarget`. Since kg-construct/rml-io#44 they belong on the `rml:Target`, as the text, the ontology, the shapes, and the examples of RML-IO have them. Suggest moving them in the test cases: YARRRML-Parser has corrected versions of RMLTTC0005a/b in `test/pending-rml-kgc/rml-io/test-cases`.
