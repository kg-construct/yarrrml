# Standardization input

`standard.html` is the input for the standardization of YARRRML, and the source of the spec in this repository.
Every edit of it follows the rules below.

## How to edit

1. Edit `standard.html`.
   For an example, only its YARRRML matters: the script writes its RML tab.
   A new example is a `div.nanotabs` with a YARRRML tab inside an `aside class="example"` with the title of the example; its other tabs may be left as they are.
2. Run `node tools/generate-examples.js [path to yarrrml-parser]` in the spec folder.
   It writes the RML tab of every example with YARRRML-Parser (its RML Core output); the examples are test cases in yarrrml-test-cases (`spec-examples`).
   Until YARRRML-Parser implements `PARSER-TODO.md`, the script refuses to run (see `tools/parser-pending.js`): write the RML tabs by hand instead, or run it with `--force` and check the examples whose rules were written by hand.
   The examples in `DECLARED_PREFIXES` (`tools/generate-examples.js`) are shown with their prefix declarations.
   The script writes the tabs of an example without its Input and Output tabs: run `node tools/generate-io.js` afterwards to add them again (see `examples/README.md`).
   It fails when an example cannot be expressed in RML.
3. Run `node tools/check-standard.js`.
   It leaves out the references that are no longer cited,
   and writes nothing when `standard.html` mentions what rule 3 leaves out, or when its elements are not balanced: fix `standard.html` and run it again.

## Rules

1. **Only RML.**
   The spec has one version of RML: the RML Core output of YARRRML-Parser (its RMLKGC generator), called RML, cited as `[[RML]]`, the RML of the W3C KG-Construct Community Group (https://w3id.org/rml/portal/).
   Every example has two tabs, YARRRML and RML.
   It keeps everything that this generator supports, also what RML Core itself does not define (such as conditions on mappings and objects), except where rule 7 says otherwise.
   It leaves out what the generator does not produce: XQuery, and the query formulations (SQL versions), which RML does not use.
   A key that RML ignores is also left out of the examples (such as `queryFormulation`); the reference formulation of a database (`sql2008query` or `sql2008table`) is kept.
   The query of a database is its `iterator`, so the key `query` (an alternative for it) and the section "Query formulation vs reference formulation" are left out.
2. **No profiles or modules (deprecated).**
   This rule kept the profiles (R2RML, RML.io, RMLT, D2RQ as a profile, ...) and modules (RML-IO, RML-FNML, RML-CC, RML-LV) of `dev.html` out of `standard.html`, when `standard.html` was derived from `dev.html`.
   `dev.html` has been removed and `standard.html` is the only source of the spec, so this rule no longer applies, and `tools/check-standard.js` no longer checks it.
   The spec still generates RML only (rule 1), and has no profiles; it can mention R2RML, for instance as the language that RML extends.
   The rule keeps its number, so that the other rules keep theirs.
3. **Purely a spec.**
   No mention of implementations (YARRRML-Parser, Yatter, Morph-KGC, the RMLMapper), and no features of a processor rather than of the language:
   external references, several documents, naming the rules after `base` when `ruleBase` is missing, and the deprecated target types `void` and `dcat`.
   The link of the dataset of the authors to the triples maps (`void:exampleResource`) is part of the language: without it, the authors are not linked to the rules in a knowledge graph (row 41 of `todo.csv` in yarrrml-test-cases).
   Respec has no links to versions of the spec at w3id.org/yarrrml/spec (`previousURI`, `canonicalURI`, "This Version", "Previous Version").
4. **Sources and targets follow the [RML IO Registry](https://kg-construct.github.io/rml-io-registry/).**
   Everything that the registry does not mark "RML-IO-Registry Community" is in the main part: JSONPath, XPath, CSV, CSVW, SQL, logical views, D2RQ, and file paths.
   Everything else is in the appendix "Extensions", at the end: remote files, SPARQL endpoints (sources and targets), the Web of Things, the reference formulations `css3` and `sparqlcsv`, and the extensions with their own specifications (HTTP request access, dynamic targets, IncRML and LDES targets).
   The authors (`authors`) are in the appendix "Extensions" too, as its last section before the extensions with their own specifications (decided by Ben).
5. **No short key `s` for `sources`.**
   `s` is only the short key of `subjects`.
6. **Left out because it does not help a standard** (decided by Ben):
   the list of database systems was left out (one row said that the type of a database is its system, such as `mysql`).
   It is back as a table of the database types with the JDBC driver of each (`d2rq:jdbcDriver`), so that the RML of a type is defined (row 18 of `todo.csv` in yarrrml-test-cases); to be confirmed by Ben.
   The serialization formats are all kept (issue 17).
7. **A join condition is always `equal`** (decided by Ben):
   no other function, and no functions on its values; any other join condition is an error (Conformance).
   A join condition is only a `[subject expression, object expression]` pair: there is no long form (`function: equal` with parameters) and no `from` (`s`, `o`) (issue 19).
8. **Only the functions of RML** (decided by Ben, issue 19):
   every function is one of the functions of RML-FNML, `http://w3id.org/rml/fn/` (prefix `rml-fn`): those of its [built-in set of functions](https://w3id.org/rml/fnml/spec#builtin-functions): the functions for conditions (such as `rml-fn:equals` and `rml-fn:notEquals`) and the other functions (such as `rml-fn:toUpperCase`), whose FnO descriptions are in `functions/rml-fn.ttl` of rml-fnml, at their namespace;
   a function, parameter, or output name without a prefix is a name of `rml-fn`;
   a condition with only `parameters` (`equal`, with `str1` and `str2`) is `rml-fn:equals` with `rml-fn:param` and `rml-fn:compared`, several conditions are several `rml:condition`, a condition on an object is an `rml:condition` on the object map, and a condition on a predicate-object combination is an `rml:condition` on every predicate map.
   There is no one-line syntax of functions (`ex:fn(p = v)`).

When a description seems irrelevant for a standardization effort, but no rule covers it, ask Ben before leaving it out, and add the decision to the rules.
