# YARRRML grammar

The grammar of YARRRML, as specified in [standard.html](../standard.html), in two parts:

1. **The structure of a document**: a JSON Schema ([schema/yarrrml.schema.yml](schema/yarrrml.schema.yml)),
   which applies to what a YAML 1.2 parser reads, whatever the style of the YAML (block or flow, quoted or not).
   It is published as JSON at <https://w3id.org/yarrrml/schema> (its `$id`).
2. **The syntax of expressions**: an EBNF in the section Grammar of the specification (normative),
   for the strings that are expressions, such as `ex:$(id)~iri` or `ex:toLowerCase(input = $(firstname))`.
   An ANTLR 4 grammar ([YarrrmlExpressionLexer.g4](YarrrmlExpressionLexer.g4),
   [YarrrmlExpressionParser.g4](YarrrmlExpressionParser.g4)) implements it (informative):
   its entry rules have the names of the start symbols of the EBNF, and accept the same strings.

The [validator](#validator) checks a document with both, and its test runs on the examples of the specification
and the [YARRRML test cases](https://github.com/RMLio/yarrrml-test-cases).

> **Status:** every YARRRML example of `standard.html` and every valid test case is accepted,
> except the test cases in [test/known-issues.csv](test/known-issues.csv), which disagree with the specification;
> every test case whose error the schema or the expression grammar can find is rejected.

## Files

| File | What it is |
| --- | --- |
| [schema/yarrrml.schema.yml](schema/yarrrml.schema.yml) | The structure of a YARRRML document, as a JSON Schema 2020-12 written in YAML. [../tools/build-schema.js](../tools/build-schema.js) writes it as JSON (`yarrrml.schema.json`); `publish.js` does so for `dist`. |
| [YarrrmlExpressionLexer.g4](YarrrmlExpressionLexer.g4) | The tokens of an expression. |
| [YarrrmlExpressionParser.g4](YarrrmlExpressionParser.g4) | The syntax of an expression: references, prefixes, suffixes, functions on one line, authors. |
| [validator/](validator/) | The validator (Node), and its test. |
| [validator/ebnf.mjs](validator/ebnf.mjs) | A matcher for the EBNF of the specification, with which the test checks the ANTLR grammar against it. |
| [test/layers.csv](test/layers.csv) | For every test case that expects an error, the layer that finds it. |
| [test/known-issues.csv](test/known-issues.csv) | The test cases that disagree with the specification. |
| [test/yarrrml-test-cases/](test/yarrrml-test-cases/) | The YARRRML test cases, a git submodule. |

## The structure of a document: the schema

A YARRRML document is a YAML 1.2 document, read with the core schema of YAML 1.2 (see Terminology in the specification).
The schema describes what the YAML parser reads: YAML mappings, YAML sequences, and scalars
(strings, numbers, booleans, and null).

- **Every key, by position.** Which keys a YAML mapping has depends on where it is: the root, a source, a view, a field,
  a join, an annotation, a target, a mapping, a subject, a predicate, an object, a graph, a datatype or language,
  a function, a parameter, or a condition. The schema has the keys of the specification and of its extensions
  (remote files, SPARQL endpoints, the Web of Things, and authors).
- **Closed YAML mappings.** A key that the specification does not define does not conform,
  except in the YAML mappings whose keys are names: prefixes, sources, targets, mappings, and fields.
- **Short keys.** A key and its short keys are one pattern property, such as `^(subjects|subject|s)$`,
  and a YAML mapping has at most one of them (the definitions `one-of-…`).
- **Short forms.** A short form of a value is one alternative of an `anyOf`, such as `[access~referenceFormulation, iterator]` for a source.
- **Required keys and values.** The keys that are required or that require other keys (`required`, `dependentRequired`),
  and the values that are allowed (`enum`, `const`, `pattern`), such as the compressions, the term types, a prefix name, or a field name.
- **Expressions.** A string that is an expression has a format, which the validator checks with the expression grammar:

| Format | For | Start rule |
| --- | --- | --- |
| `yarrrml-expression` | an expression, such as the `value` of a term | `expressionValue` |
| `yarrrml-term` | an expression with a suffix, such as a term in the short form | `termValue` |
| `yarrrml-access` | an access with a reference formulation or a target type, such as a source in the short form | `accessValue` |
| `yarrrml-function` | the value of the key `function` | `functionValue` |
| `yarrrml-author` | an author in the short form, or a WebID | `authorValue` |

## The syntax of expressions: the EBNF and the expression grammar

The section Grammar of [standard.html](../standard.html) gives the syntax of expressions in EBNF (`<pre id="expression-grammar">`),
with a table of examples (`<table id="expression-examples">`).
The ANTLR grammar implements it: the test checks that both give the result of every example,
and that both accept the same random strings (see [Test](#test)).
A change of the syntax is made in both.

The expression grammar parses the text of a scalar after YAML has read it (quotes removed, escapes resolved),
with the start rule that fits where the scalar is in the document (see the table above):

| Start rule | Examples |
| --- | --- |
| `expressionValue` | `foo-$(id)`, `ex:$(id)/test\:hello`, `$(simres:SimModelType)` |
| `termValue` | `$(colleague)~iri`, `en~lang` |
| `accessValue` | `data/person.json~jsonpath` |
| `functionValue` | `ex:toLowerCase`, `ex:toLowerCase(input = $(firstname))` |
| `authorValue` | `John Doe <john@doe.com> (https://johndoe.com)` |

It covers references `$(…)` with the escapes `\(`, `\)` and `\:`,
a candidate prefix at the start of an expression (a reference is never expanded),
absolute IRIs (`scheme://`: a colon followed by `//` never ends a prefix), the suffix after the last `~`
(in a `termValue` or an `accessValue`; in an `expressionValue`, it is text),
functions on one line with quoted and nested parameter values (a quoted value can contain references), and the short form of an author.
It has no code for a specific target, so ANTLR generates it for any target language (the validator uses JavaScript).

## What is left to the processor

- **Names.** Whether a source, a target, a view, a mapping, or a field that a document refers to is defined in the document.
  For the same reason, some short forms can only be told apart by the processor:
  `sources: [a, b]` is either two source names or one source `[access~referenceFormulation, iterator]`,
  and the same holds for a YAML sequence of targets. The schema accepts both.
- **Prefix expansion.** The expression grammar marks a candidate prefix (`ex:` in `ex:$(id)`);
  whether it is expanded depends on the declared and predefined prefixes.
- **Other checks of "Conformance and errors"** that depend on more than one place in the document or on the data,
  such as a reference formulation that follows from the extension of a file, a blank node with a constant value,
  or an inverse predicate with a literal object. [test/layers.csv](test/layers.csv) gives the layer of every case of the test cases that expects an error.
- **Extensions in other specifications.** The keys of HTTP request access, dynamic targets, and IncRML are not in the schema yet.

## Validator

[validator/](validator/) validates YARRRML documents in three layers, and names the layer of every error:

| Layer | Checks |
| --- | --- |
| `yaml` | the document is one YAML 1.2 document (core schema, unique keys) |
| `schema` | what YAML reads conforms to the schema |
| `expression` | the strings that the schema marks with a format parse with the expression grammar |

It reports the errors of the schema without the alternatives that do not apply, with the line and column of the value,
such as `must have one of the keys objects, object, o` or `uses more than one of the key subjects and its short keys`.

It needs Node 20 or later, Java, and the ANTLR tool, to generate the JavaScript parser of the expression grammar:
[antlr-4.13.2-complete.jar](https://www.antlr.org/download/antlr-4.13.2-complete.jar), in this folder (git ignores it).

```sh
git submodule update --init      # the YARRRML test cases, in test/yarrrml-test-cases
cd validator
npm install
npm run build                    # or: ANTLR_JAR=path/to/antlr-4.13.2-complete.jar npm run build
node validate.mjs mapping.yml    # file:line:column: [layer] path message
npm test
```

### Test

`npm test` ([validator/test.mjs](validator/test.mjs)) runs the validator on seven sets of cases:

| Set | Cases |
| --- | --- |
| `values` | the examples of expressions of the specification (`#expression-examples`), with the ANTLR grammar and with the EBNF (`#expression-grammar`) |
| `ebnf` | random strings, alone and in a function or an author, for every start symbol: the ANTLR grammar and the EBNF must agree on each |
| `examples` | the YARRRML examples of `../standard.html` (not the RML of the examples, nor their data: ids ending in `-input` or `-output`) |
| `compliance` | the YARRRML compliance cases (atomic version) of the YARRRML test cases |
| `spec` | the spec examples of the YARRRML test cases |
| `rml` | the RML coverage cases of the YARRRML test cases |
| `closed` | every YAML mapping is closed: in every valid case of `compliance`, `spec`, and `rml`, each key that the specification defines is renamed in turn (`subjects` to `subjectsX`), and the schema must reject the document |

A valid document must give no error.
The placeholder example `example-mappings-yarrrrml` (`person: ...`) is invalid on purpose.
A case that expects an error ("Error expected? Yes" in its README) has a layer in [test/layers.csv](test/layers.csv):
with `yaml`, `schema`, or `expression`, the validator must give an error of that layer;
with `processor`, the validator must accept it, as the processor rejects it.
A new case that expects an error and is not in the CSV fails until it gets a layer.
A case that expects only a warning is in the CSV too when its document does not conform,
such as a key together with its short key, which a document MUST NOT have and a processor only warns about.

A case in [test/known-issues.csv](test/known-issues.csv) disagrees with the specification, so the case should change:
it is reported (`KNOWN`) but does not fail the test,
and when it gives the expected result, the test fails until the case is removed from the CSV.

Options: `--set compliance,spec` runs some sets, `--filter '^DS-'` the cases whose id matches,
`--spec file.html` the examples of another specification file, and `-v` prints all errors of a failing case.

The test cases are a submodule at a fixed commit: to test against newer test cases,
run `git -C test/yarrrml-test-cases pull` and commit the new commit of the submodule.
