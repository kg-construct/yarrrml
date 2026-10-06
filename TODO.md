# TODO

## Release 1.5.0

- Release 1.5.0 ([RELEASE.md](RELEASE.md)). 1.5.0 has no breaking changes: the renamed values (`targz`, the database types) are the names that YARRRML-Parser always supported.
- After the release, decide whether to send `../yatter-divergences.md` to Yatter, `../morph-kgc-divergences.md` to Morph-KGC, and `../yarrrml-cc-divergences.md` to the authors of YARRRML-CC, and post the comments of `../kg-construct-issue-comments.md` on the issues of `kg-construct/yarrrml`.

## Later

- I would expect the yarrrml core vs extensions overview to be a separate page, so the spec itself remains pure.
- WoT over MQTT and Kafka, aligned with the source examples of RML-IO (issue #10 of `kg-construct/yarrrml`), together with the parser (`../yarrrml-parser/TODO.md`, "Later").
- Upstream, to raise separately:
  - The SQL page of `kg-construct/rml-io-registry` says the iterator "is always row-based over a table", while RML-IO says the iterator holds the SQL query or the table name. Both can be read together (the query or table gives the rows), but the registry could say so.
  - The database example of `kg-construct/rml-io` (`spec/section/source-vocabulary.md`) uses the JDBC driver `com.mysql.jdbc.Driver`. With JDBC 4 the example could drop `d2rq:jdbcDriver`, or use `com.mysql.cj.jdbc.Driver`, which replaced the old class in Connector/J 8.
