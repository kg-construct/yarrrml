# TODO for YARRRML-Parser

The review of the YARRRML spec ([RMLio/yarrrml-spec](https://github.com/RMLio/yarrrml-spec/issues)) changed nineteen things that [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) does differently.
Each item below gives the spec change, where the parser does it now, and what to change.
The code references are to YARRRML-Parser at commit `0efae17`.
Issue 7 (terminology) only changed the text of the spec and needs nothing in the parser.

The same changes probably apply to Yatter and Morph-KGC; their code has not been checked.

## 1. View fields are a YAML mapping keyed by field name (issue 6)

The `fields` of a view, of a nested field, and of a join are a YAML mapping whose keys are the field names.
A field has no `name` key, and `name: value` replaces the shortcut `[name, value]`; the value of the shortcut is a string or a function.

```yaml
fields:
  name: $($.name)
  item:
    iterator: $.items[*]
    fields:
      type: $($.type)
```

- [ ] Accept `fields` as a YAML mapping in `expandFields` (`lib/expander/sources-and-targets.js:224`), which now only accepts a YAML sequence of `[name, value]` pairs or of YAML mappings with a `name` key.
- [ ] Accept a function (`function` and `parameters`) as the shortcut value of a field.
- [ ] Decide on the old YAML sequence form: an error, or a deprecation warning.
- [ ] Update the test inputs with `fields:` (47 files, including the `mapping.yarrrml.yml` inputs of RML-LV).

## 2. The source key `null` is `nullValues` (issue 8)

YAML reads an unquoted key `null` as the null value, not as the text "null".
The key is now `nullValues`, with the short key `nullValue`; it still gives `rml:null`.

```yaml
sources:
  person-source:
    access: data/person.csv
    referenceFormulation: csv
    nullValues: ["", "NULL"]
```

- [ ] Read `nullValues` and `nullValue` instead of `null` in `lib/rmlkgc-generator.js:120` and `lib/rr-generator.js:46`.
  The parser works today because `js-yaml` reads the key `null` as the string `"null"`; other YAML libraries, such as the ones of Python, do not.
- [ ] Decide on the old key `null`: an error, or a deprecation warning.
- [ ] Update the test inputs with `null:` (3 files).

## 3. Prefixes are not expanded inside references (issue 9)

A prefixed name is only expanded at the start of an expression, never in a reference.
`$(dc:title)` is the XPath step or the column `dc:title`, also when `dc` is a declared or predefined prefix.
`\:` in a reference is still a colon, but a colon there needs no escape.

| YARRRML | RML |
|---|---|
| `$(simres:SimModelType)` | `rml:reference "simres:SimModelType"` |
| `x-$(simres:SimModelType)` | `rml:template "x-{simres:SimModelType}"` |
| `ex:$(id)` | `rml:template "http://example.org/{id}"` (unchanged) |

- [ ] Stop expanding the prefix of every reference in `lib/abstract-generator.js:582` (`parseTemplate` calls `expandPrefix(reference)`); keep the expansion at the start of the expression.
- [ ] Check a value with only a reference (`rml:reference`) as well as a template.
- [ ] Keep `\:` in a reference as a colon.
- [ ] Check the test inputs with `$(prefix:…)` (12 places) and update their expected output.

## 4. Numbers get a datatype in the short form too (issue 10)

A number in YAML gets `xsd:integer` (an integer) or `xsd:double` (a number with a fraction or an exponent), in the short form and in the long form alike, as a boolean gets `xsd:boolean`.
A number with a fraction is an `xsd:double`, as in JSON, and not an `xsd:decimal` as in Turtle.
A quoted number (`"1.50"`) is a string.

| YARRRML | RML |
|---|---|
| `[ex:age, 42]` | `rml:object "42"^^xsd:integer` |
| `[ex:height, 1.80]` | `rml:object "1.8"^^xsd:double` |
| `[ex:code, "1.50"]` | `rml:object "1.50"` |

- [ ] Stop turning a number of the short form into a string in `lib/expander/mappings.js:133` (`'' + po.objects`), which now gives `"42"` without a datatype.
- [ ] Give numbers their datatype in both forms, as `lib/rmlkgc-generator.js:473` does for booleans.
- [ ] Add tests: an integer, a double, and a quoted number.

## 5. The key `table` is not in the spec (issue 12)

The spec no longer has the key `table` for a database source; the records of a database are the rows of the SQL query in `iterator`.
YARRRML 1.4 had no such key either, but YARRRML-Parser has read it since 2019 (commit `ab6c47e`).

```yaml
sources:
  access: jdbc:mysql://localhost/example
  type: mysql
  iterator: SELECT * FROM DEPT   # instead of table: DEPT
```

- [ ] Decide whether the parser drops `table` too (an error, or a deprecation warning), or keeps it as an undocumented extension.
  It is read in `lib/logical-sources-and-targets.js:338` and `:424` (`rml:SQL2008Table`, `rr:tableName`) and in `lib/r2rml-generator.js:12` and `:67`.
- [ ] If it is dropped: update the test inputs with `table:`, such as `YARRRMLTC-IO-0001-DatabaseTable`, `test/rmlio/metadata/r2rml`, and `test/rmlio/example5/r2rml`.
- [ ] Remove `test/spec-examples/db-table`, which `tools/generate-examples.js` wrote from the spec example that is now gone.

## 6. The predefined prefixes are listed in the spec (issue 13)

The spec now lists its predefined prefixes in "Prefixes and namespaces": the 46 prefixes of the initial context of RDFa 1.1 as published on 23 November 2026.
YARRRML-Parser predefines the context of 2018 (`lib/rdfa-context.json`).
A custom prefix overrides a predefined prefix with the same name, as the parser already does (`{...rdfaVocs, ...prefixes}`).

| Change | Prefixes |
|---|---|
| Added | `csvw` (`http://www.w3.org/ns/csvw#`), `jsonld` (`http://www.w3.org/ns/json-ld#`), `odrl` (`http://www.w3.org/ns/odrl/2/`) |
| No longer predefined | `cat`, `cnt`, `earl`, `gldp`, `ht`, `ptr` |
| New namespace | `duv`: `https://www.w3.org/ns/duv#` (was `https://www.w3.org/TR/vocab-duv#`) |
| Not prefixes (RDFa terms) | `describedby`, `license`, `role` |

- [ ] Replace `lib/rdfa-context.json` with the list of the spec (the table "Predefined prefixes").
- [ ] Remove the RDFa terms `describedby`, `license`, and `role`, which the parser now treats as prefixes.
- [ ] Check the tests that use a removed prefix without declaring it, and the output prefixes of the generated rules (`lib/abstract-generator.js:46`, `lib/yarrrml-generator.js:20`).

## 7. Base IRIs and the IRIs of the rules (issue 14)

Without `base`, the generated rules have no `rml:baseIRI`, and the default base IRI of RML Core is used; YARRRML chooses no default.
The IRI of a rule is `#` and its local name: resolved against `ruleBase` (RFC 3986) with `ruleBase`, so `ruleBase: http://example.org/rules/` gives `<http://example.org/rules/#person>`, and a relative IRI (`<#person>`) without it.
YARRRML-Parser names the rules after `base` when `ruleBase` is missing, with a warning, and otherwise after a default IRI (`lib/abstract-generator.js:126-130`; the defaults are `http://mapping.example.com/` in `lib/abstract-generator.js:20` and `http://example.com/base/` in `lib/rmlkgc-generator.js:180`); with `ruleBase` it appends the key (`http://example.org/rules/person`).

- [ ] Without `ruleBase`, write relative IRIs for the rules (`<#person>`), not IRIs under `base` or a default.
- [ ] With `ruleBase`, resolve `#` and the local name against it (`http://example.org/rules/#person`); a fragment of `ruleBase` is replaced.
- [ ] Without `base`, write no `rml:baseIRI` and no default base IRI; in R2RML and RML, leave `base` out.
- [ ] Check that the local names follow the spec ("IRIs of the generated rules"): `_0` numbering over sources and then subjects, `_inverse_0` in the order of the predicate-object combinations, `wot_0` and `propertyAffordance_0` numbered over the document (YARRRML-Parser writes `wot_000`), `rules` for the authors, and percent-encoding of characters outside `iunreserved`.
- [ ] Report two rules with the same local name as an error (such as a mapping `person_0` next to a mapping `person` with two sources).
- [ ] In the readable output, keep the IRI of a source, view, or target that is defined under a key (`rml:logicalSource <#person-source>`), also when it is referred to once; only rules without a key (a source, view, or target written in a mapping, term maps, authors) are nested blank nodes. Now `nestGenerated` (`lib/pretty-turtle.js:21`, at commit `f849818`) nests every generated rule that is referred to once, except triples maps. The spec's `tools/generate-examples.js` (`specTurtle`) uses it with `keep` only for an example with only views: change it with the parser, or the next run writes these rules as blank nodes again.
- [ ] Update the tests whose expected output names the rules after `base`, `ruleBase` without `#`, or a default IRI.

## 8. A colon followed by `//` never ends a prefix (issue 15)

Any `scheme://` starts an absolute IRI, not only `http://`, `https://`, and `file://`.
YARRRML-Parser checks a fixed list of schemes in `expandPrefix` (`lib/abstract-generator.js:468`: `/^(https?|file):\/\//`).

- [ ] Replace the check with any scheme followed by `://` (`/^[A-Za-z][A-Za-z0-9+.-]*:\/\//`).
- [ ] Add a test: with a declared prefix `ftp`, `ftp://example.org/a` stays as it is.

## 9. Default reference formulation, and `sql2008query` and `sql2008table` (issue 16)

Without `referenceFormulation`, the reference formulation follows from the source: `.csv` gives `csv`, `.json` gives `jsonpath`, `.xml` gives `xpath`, and a database gives `sql2008query`.
In a source under the root key `sources`, the `~` and the reference formulation can be left out (`person-source: [data/person.json, $]`); in the sources of a mapping, a value without `~` is still a source name.
The values `sql2008query` (the iterator is an SQL query) and `sql2008table` (the iterator is a table name) give `rml:SQL2008Query` and `rml:SQL2008Table`.

```yaml
sources:
  person-source: [data/person.json, $]
  dept:
    access: jdbc:mysql://localhost/example
    type: mysql
    referenceFormulation: sql2008table
    iterator: DEPT
```

- [ ] Give the default reference formulation in `convertArraySourceInObject` (`lib/expander/sources-and-targets.js`), which now only warns "reference formulation not specified" without a `~`, and for a source written as a YAML mapping.
- [ ] Report an error for a source whose reference formulation is neither given nor follows from its extension, and for values of `access` with different reference formulations.
- [ ] Read `sql2008query` and `sql2008table` in `_formulationAndIterator` (`lib/logical-sources-and-targets.js:333`), which now takes the SQL from `query` or `table`: in RML Core and RML-IO `rml:SQL2008Query` or `rml:SQL2008Table` with the iterator, in RML of rml.io and R2RML `rml:query`/`rr:sqlQuery` or `rr:tableName`. This also settles item 5: `sql2008table` replaces `table`.
- [ ] Add tests: a source without `~` at the root, a database with each value, and a mismatch in `access`.

## 10. Graphs: the keyword `defaultGraph` and blank nodes (issue 18)

The value `defaultGraph` of `graphs` is the default graph: `rml:defaultGraph` in RML Core and RML-IO, `rr:defaultGraph` in RML of rml.io and R2RML.
The triples of a predicate-object combination are in the graphs of the mapping and of the combination, so `graphs: defaultGraph` on a mapping keeps them in the default graph when the combination has a named graph.
YARRRML-Parser has no such keyword: it makes a constant IRI of the text `defaultGraph`.
`graphs: null`, or `graphs` without a value, is not the default graph, but the same as `type: blank` without a value (see below).

```yaml
mappings:
  person:
    graphs: defaultGraph
    predicateobjects:
      - predicates: foaf:firstName
        objects: $(firstname)
        graphs: ex:names
```

- [ ] Give `rml:graph rml:defaultGraph` (`rr:graph rr:defaultGraph`) for the value `defaultGraph` in `generateGraphMap` (`lib/rmlkgc-generator.js`, and the generator of RML of rml.io), on a mapping and on a predicate-object combination, also in a YAML sequence of graphs.
- [ ] Add tests: `defaultGraph` on a mapping, on a predicate-object combination, and together with a named graph.

A graph name can be a blank node: `$(id)~blank`, `type: blank` with a `value` or a function, or `type: blank` without a value, also written `null` (a graph map with `rml:termType rml:BlankNode` and no expression: a new blank node for every record).
A blank node with a constant value, such as `value: abc` with `type: blank`, or `abc~blank`, is an error, for all terms.
What YARRRML-Parser does in these cases has not been checked yet.

- [ ] Check that graphs with `~blank`, `type: blank`, or `null` (also in a YAML sequence of graphs) give a graph map with `rml:termType rml:BlankNode`, with or without a value, and that graphs can have `targets`.
- [ ] Check that a blank node with a constant value gives an error, for all terms.
- [ ] Add tests: a graph name that is a blank node, with a reference, a template, and a function, and without a value (`type: blank`, `null`, and `graphs` without a value); the error for a constant value.

The other points of issue 18 need nothing in the parser: it already gives every triples map of a mapping a referencing object map to every triples map of the other mapping (`generateReferencingObjectMap`, `lib/rmlkgc-generator.js:553`), and a new blank node per record without subjects.

## 11. The functions of RML-FNML, conditions on objects, and join conditions (issues 19 and 1)

The spec uses only the functions of `https://w3id.org/rml/fnml/functions#` (prefix `rmlfn`), described in `../_analysis/rml-fnml-functions.ttl`, also for the functions that the parser adds itself.
A condition on a predicate-object combination or on an object is an `rml:condition` on the object map, as on the subject map, instead of a function around the object.

```turtle
rml:objectMap [
  rml:reference "firstname" ;
  rml:condition [
    rml:functionExecution [
      rml:function rmlfn:notEqual ;
      rml:input [ rml:parameter rmlfn:str1 ; rml:inputValueMap [ rml:reference "firstname" ] ],
                [ rml:parameter rmlfn:str2 ; rml:inputValue "unknown" ]
    ]
  ]
]
```

- [ ] Read a function, parameter, or output name without a prefix (no colon) as a name of `rmlfn`: `toUpperCase` is `rmlfn:toUpperCase`, `input` is `rmlfn:input`, and `[parseURL, domainOutput]` is `[rmlfn:parseURL, rmlfn:domainOutput]`. There is no separate YARRRML function `equal`: it is `rmlfn:equal`.
- [ ] Give `equal` as `rmlfn:equal`, with `rmlfn:str1` for `str1` and `rmlfn:str2` for `str2`, in `convertEqualToIDLabEqual` (`lib/abstract-generator.js:591`), which now gives `idlab-fn:equal` with `grel:valueParameter` and `grel:valueParameter2`; `str1` and `str2` without prefix are the names `rmlfn:str1` and `rmlfn:str2`.
- [ ] Leave out `rml:return idlab-fn:_boolOut` of a condition without a function in `_generateFNMLConditionOnSubjectMap` (`lib/rmlkgc-generator.js:745`): `rmlfn:booleanOutput` is the only output of `rmlfn:equal`.
- [ ] Give `equal` to every condition with only `parameters`: on a mapping, a predicate-object combination, and an object, also in a YAML sequence of conditions. Today only a single condition on a mapping gets it (`_generateFNMLConditionOnSubjectMap`); `combineConditions` (`lib/expander/functions.js:20`) nests one in a sequence without a function, and the generator fails ("Cannot read properties of undefined (reading 'startsWith')") on `example-cond-several`.
- [ ] Read a condition that is a YAML sequence of two expressions, such as `[$(type), student]`, as `equal` with `str1` and `str2`, on a mapping, a predicate-object combination, and an object, also as an item of a YAML sequence of conditions: `combineConditions` (`lib/expander/functions.js:20`) now reads `[$(type), student]` as a sequence of two conditions. A YAML sequence of conditions has YAML mappings or pairs as items. On an object that refers to another mapping, the pair stays a join condition.
- [ ] A join condition is only a `[child, parent]` pair (issue 1): the first value is on the data of this mapping (`rml:child`), the second on the data of the other mapping (`rml:parent`).
  The spec no longer has the long form (`function: equal` with `str1` and `str2`) nor `from` (the third value or the key `from`, with `s`, `subject`, `o`, or `object`).
  Reject them: they are errors (Conformance and errors), not deprecated forms (`lib/expander/functions.js:44`, `:54`, and `:71`, `lib/expander/mappings.js:213`).
- [ ] Write `[child, parent]` pairs, without `s` and `o`, when converting RML to YARRRML (`lib/yarrrml-generator.js:132-135`).
- [ ] Update the test inputs with `, s]` and `, o]` in join conditions.
- [ ] Combine several conditions with `rmlfn:and`, whose inputs are all the parameter `rmlfn:booleans`, in `combineConditions` (`lib/expander/functions.js:20`), which now uses `grel:boolean_and` and `grel:param_rep_b`.
- [ ] In the RML Core generator, write a condition on a predicate-object combination as an `rml:condition` on each of its object maps, and a condition on an object as an `rml:condition` on its object map.
  The expander now wraps the object in `idlab-fn:trueCondition` (`wrapConditionAsFunction`, `lib/expander/functions.js:203`, called at lines 187 and 232) for every generator: keep the combined condition on the object in the expander, and let each generator write it (the generator of RML of rml.io can keep `idlab-fn:trueCondition`).
- [ ] Add `rmlfn` to the prefixes of the generated rules (`lib/namespaces.js`).
- [ ] Update the tests whose expected RML Core has `idlab-fn:equal`, `grel:boolean_and`, or `idlab-fn:trueCondition` (27 files under `test` mention one of them, for all generators).

## 12. Subjects can be blank nodes with `~blank` (issue 38)

A subject can be a blank node with `~blank`, as an object or a graph can, and not only with `type: blank`: `subjects: $(id)~blank` is the same as `subjects: {value: $(id), type: blank}`.
What YARRRML-Parser does with `~blank` on a subject has not been checked yet.

- [ ] Check that a subject with `~blank` (also in a YAML sequence of subjects, and on the subject of a function) gives a subject map with `rml:termType rml:BlankNode`, and that a constant with `~blank` gives an error.
- [ ] Add tests: a subject with `~blank` with a reference and with a template; the error for a constant value.

## 13. Escape `{`, `}`, and `\` in templates (issue 47)

When an expression is a template in RML (`rml:template`), that is, when it combines a reference with constant strings or with other references, every `{`, `}`, and `\` of a constant string or a reference is preceded by `\`, after the escapes of YARRRML (such as `\\` and `\(` in a reference, and `\:`), as RML Core requires.
A single constant string, a single reference, or a function is not a template, so it is not escaped.
YARRRML-Parser (branch `fix/spec-alignment`, commit `f849818`) escapes `{` and `}`, but not `\`.

| YARRRML | Template now | Template in the spec |
| --- | --- | --- |
| `x-\o/ $(Title) \o/` | `x-\o/ {Title} \o/` | `x-\\o/ {Title} \\o/` |
| `x-$(a\\b)` | `x-{a\b}` | `x-{a\\b}` |

- [ ] Escape `\` as `\\` in the constant strings and references of a template, after the escapes of YARRRML, and before `{` and `}` are escaped.
- [ ] Leave a constant (`rml:constant`) and a reference (`rml:reference`) unescaped: `$(a\\b)` gives the reference `a\b`.
- [ ] Add tests: braces and backslashes in a constant string and in a reference of a template, and a reference with a backslash on its own.

## 14. Database types and their JDBC drivers (todo row 18)

Items 14 to 19 come from the rows of `todo.csv` in yarrrml-test-cases (spec branch `yarrrml-kgc-todo-proposals`).
The table of values of `type` lists `mysql`, `postgresql`, `mssql`, `oracle`, and `db2`, with the JDBC driver that a processor writes as `d2rq:jdbcDriver`.
Another value is a database type too: no `d2rq:jdbcDriver`, and a warning.
YARRRML-Parser (`f849818`) has the same drivers in `jdbcDrivers` (`lib/formulations.json:68`), except for `db2`, and writes no driver for another type, without a warning (`lib/logical-sources-and-targets.js:436`).

- [ ] Give `db2` the driver `com.ibm.db2.jcc.DB2Driver` instead of `com.ibm.as400.access.AS400JDBCDriver`, which is the driver for Db2 on IBM i only.
- [ ] Warn about a database type that is not in `jdbcDrivers`.
- [ ] Add tests: a source of each type, with its driver; another type, with the warning and no driver.

## 15. A YAML sequence in `sources` or `targets` is a list of names or one short form (todo row 19)

Under `sources` of a mapping or `targets` of a term, a YAML sequence of strings is a sequence of names when every string is the name of a source or target at the root; otherwise it is one source or target in the short form.
Several sources or targets in the short form are nested: `sources: [[a.json~jsonpath, $], [b.json~jsonpath, $]]`.
YARRRML-Parser (`f849818`) decides by `~` instead: a pair of strings is one source when only the first has `~` (`lib/expander/sources-and-targets.js:32`), and it reads `targets: [dump.ttl, turtle]` as two target names.

- [ ] Read a YAML sequence of strings under `sources` of a mapping as names when every string is the name of a source at the root, and as one source in the short form otherwise.
- [ ] Do the same for `targets` of a term (`expandTermTargets`, `lib/expander/sources-and-targets.js:413`), with the names of the targets at the root.
- [ ] Add tests: a sequence of two source names; a flat target in the short form (`targets: [dump.ttl, turtle]`, no target named `dump.ttl`); several sources and targets in the short form, nested.

## 16. The local names of a named source with several `access` values (todo row 20)

A source under a key whose `access` is a YAML sequence gives one source per value: these have the key, an underscore, and the number of the value, counted from `0` (`person-source_0`, `person-source_1`).
What YARRRML-Parser does here has not been checked yet.

- [ ] Check the local names of the sources of a source under a key with several `access` values, and give them `_0`, `_1`, ...
- [ ] Add a test: `sources: {people: {access: [a.csv, b.csv], referenceFormulation: csv}}` gives `<#people_0>` and `<#people_1>`.

## 17. Inverse predicates with blank-node subjects without a value (todo row 26)

An inverse predicate in a mapping whose subjects are blank nodes without a value, such as a mapping without `subjects`, is an error.
YARRRML-Parser (`f849818`) gives this error for `type: blank` without a value (`subjectAsObject`, `lib/expander/inverse-predicates.js:128`).

- [ ] Check that a mapping without `subjects`, or with `subjects: null`, and inverse predicates gives the same error.
- [ ] Add a test: inverse predicates in a mapping without `subjects`.

## 18. The dataset of the rules links to every triples map (todo row 41)

When there are authors, the dataset of the rules links to every triples map with `void:exampleResource`.
YARRRML-Parser (`f849818`) does so already (`addMappingIRI`, `lib/abstract-generator.js:501`).

- [ ] Check that the dataset links to every triples map, also to those of a mapping with several sources or subjects and to those for inverse predicates.
- [ ] Generate the dataset when the document has authors, and only then: the spec has no option for it. YARRRML-Parser now generates it, also without authors, only with the option `includeMetadata` (`lib/abstract-generator.js:133`).
- [ ] Check that a string author that is an absolute IRI is read as a WebID, and any other string as the short form.
- [ ] Add a test: authors with a mapping with two sources and inverse predicates.

## 19. A join condition that is not a pair is an error (todo row 69)

A join condition that is not a `[child expression, parent expression]` pair, such as a function or three expressions, is an error (Conformance and errors).
This replaces "a join condition other than `equal`".
The long form (`function: equal` with `str1` and `str2`) and `from` (a third value or the key `from`) of 1.4.0 are errors too: the spec does not mention them, and the parser does not read them (item 11).

- [ ] Reject a join condition with a function (also `function: equal`), with `from`, or with more or fewer than two expressions.
- [ ] Add tests: a join condition with `function: equal`, one with another function, one with three expressions, and one with the key `from`.

The proposals of todo rows 1 (the numbering of `_inverse_N`) and 25 (the lexical form of an `xsd:double`) follow YARRRML-Parser and need nothing in the parser.

## After the changes

- [ ] Run `npm install` in YARRRML-Parser: its dependencies are missing on this machine.
- [ ] In the spec folder, set `PARSER_PENDING` to `false` in `tools/parser-pending.js`, which disables the scripts until then.
- [ ] Run `node tools/generate-examples.js ../../yarrrml-parser` to regenerate the RML of the examples, then `node tools/generate-io.js` to restore their Input and Output tabs, and check them; the RML of `example-ref-map-sources` and `example-graphs-default` (issue 18), `example-base-inverse` (todo row 1), `example-author-yarrrml` (todo row 41), `example-custom-prefixes` (issue 22), `example-overview` (issues 20 and 21), and `example-cond`, `example-cond2`, `example-cond-several`, `example-cond-object`, `example-fn-sc`, and `example-fn-return-sc` (issue 19) was written by hand.
- [ ] Note the breaking changes (`fields`, `nullValues`, references, numbers, predefined prefixes, rule IRIs without `ruleBase`, the long form and `from` of a join condition, and `table` if it is dropped) in the CHANGELOG of YARRRML-Parser.
  Release 1.5.0 of the spec was planned without breaking changes, so these may belong to a later version.
