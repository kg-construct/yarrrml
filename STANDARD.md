# Standardization input

`standard.html` is the input for the standardization of YARRRML.
It is derived from the spec (`dev.html`) with the rules below, by an agent (or a person) that follows this document as its prompt.
`tools/derive-standard.js` then generates the RML rules of the examples and checks the result.

## How to derive

1. Find the base: the last commit of `standard.html`, `git log -1 --format=%H -- standard.html`.
   Commit `dev.html` and `standard.html` together, so that this commit holds the `dev.html` that `standard.html` is derived from.
2. Show what changed since: `git diff <hash> -- dev.html` (this includes the uncommitted changes of `dev.html`).
   Nothing changed: stop.
3. Apply those changes to `standard.html`, following the rules below:
   carry a change over as it is, change it as the rules say, leave it out, or move it to the appendix "Extensions".
   Change nothing else in `standard.html`: it may hold edits that are not in `dev.html`.
   For an example, only its YARRRML matters: the script writes its RML tab.
   A new example is a `div.nanotabs` with a YARRRML tab inside an `aside class="example"` with the title of the example, as in `dev.html`; its other tabs may be left as they are.
4. Run `node tools/derive-standard.js [path to yarrrml-parser]` in the spec folder.
   It writes the RML tab of every example with YARRRML-Parser (the RML Core output, as `tools/generate-examples.js` does),
   and leaves out the references that are no longer cited.
   Until YARRRML-Parser implements `PARSER-TODO.md`, the script refuses to run (see `tools/parser-pending.js`): apply the changes to the RML tabs by hand instead, or run it with `--force` and check the examples whose rules were written by hand.
   The examples in `DECLARED_PREFIXES` (`tools/generate-examples.js`) are shown with their prefix declarations.
   The script writes the tabs of an example without its Input and Output tabs: run `node tools/generate-io.js` afterwards to add them again (see `examples/README.md`).
   It writes nothing when `standard.html` mentions what rules 2 and 3 leave out, when an example cannot be expressed in RML,
   or when its elements are not balanced: fix `standard.html` and run it again.
5. Report what was carried over, changed, left out, or moved, and every change of `dev.html` that no rule covers.

When `standard.html` has no commit yet, derive `standard.html` from the whole of `dev.html` the same way.

An edit made directly in `standard.html`, such as one from a review, also goes into `dev.html` when it holds for YARRRML in general, with the same wording; the next derive then finds it in the diff of `dev.html` and already in `standard.html`.
Commit `standard.html` only after a derive: when a commit changes `standard.html` without one, take as base the last commit whose `standard.html` was derived from its `dev.html`.

## Rules

1. **Only RML.**
   The derivative has one version of RML: the RML Core output of YARRRML-Parser (its RMLKGC generator), called RML, cited as `[[RML]]`, the RML of the W3C KG-Construct Community Group (https://w3id.org/rml/portal/).
   Every example has two tabs, YARRRML and RML.
   It keeps everything that this generator supports, also what RML Core itself does not define (such as conditions on mappings and objects), except where rule 7 says otherwise.
   It leaves out what the generator does not produce: XQuery, and the query formulations (SQL versions), which RML does not use.
   A key that RML ignores is also left out of the examples (such as `queryFormulation`); the reference formulation of a database (`sql2008query` or `sql2008table`) is kept.
   The query of a database is its `iterator`, so the key `query` (an alternative for it) and the section "Query formulation vs reference formulation" are left out.
2. **No profiles or modules.**
   No mention of profiles (R2RML, RML.io, RMLT, D2RQ as a profile, ...), modules (RML-IO, RML-FNML, RML-CC, RML-LV), or the vocabularies of other versions of RML.
   Where `dev.html` says what a feature needs ("it needs RML-IO", "Required profiles"), the derivative says nothing;
   where it compares RML versions, the derivative compares with RML only.
3. **Purely a spec.**
   No mention of implementations (YARRRML-Parser, Yatter, Morph-KGC, the RMLMapper), and no features of a processor rather than of the language:
   external references, several documents, naming the rules after `base` when `ruleBase` is missing, the link of the authors to the triples maps (`void:exampleResource`), and the deprecated target types `void` and `dcat`.
   Respec has no links to versions of the spec at w3id.org/yarrrml/spec (`previousURI`, `canonicalURI`, "This Version", "Previous Version").
4. **Sources and targets follow the [RML IO Registry](https://kg-construct.github.io/rml-io-registry/).**
   Everything that the registry does not mark "RML-IO-Registry Community" is in the main part: JSONPath, XPath, CSV, CSVW, SQL, logical views, D2RQ, and file paths.
   Everything else is in the appendix "Extensions", at the end: remote files, SPARQL endpoints (sources and targets), the Web of Things, the reference formulations `css3` and `sparqlcsv`, and the extensions with their own specifications (HTTP request access, dynamic targets, IncRML and LDES targets).
   The authors (`authors`) are in the appendix "Extensions" too, as its last section before the extensions with their own specifications (decided by Ben).
5. **No short key `s` for `sources`.**
   `s` is only the short key of `subjects`.
6. **Left out because it does not help a standard** (decided by Ben):
   the list of database systems (one row says that the type of a database is its system, such as `mysql`).
   The serialization formats are all kept, as in `dev.html` (issue 17).
7. **A join condition is always `equal`** (decided by Ben):
   no other function, and no functions on its values; any other join condition is an error (Conformance).

When a description seems irrelevant for a standardization effort, but no rule covers it, ask Ben before leaving it out, and add the decision to the rules.
