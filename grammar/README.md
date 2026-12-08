# YARRRML grammar for ANTLR 4

An [ANTLR 4](https://www.antlr.org/) grammar for YARRRML, as specified in [standard.html](../standard.html).

> **Status:** tested with ANTLR 4.13.2 and Java 21.
> The grammars generate without warnings.
> The 78 YARRRML examples in `standard.html` parse without errors, and their scalars parse with the expression grammar.
> The placeholder `person: ...` is the one example that fails, as expected (see [Limitations](#limitations)).
>
> The document grammar is to be replaced by a JSON Schema ([schema/](schema/)), checked by the [validator](#validator);
> the expression grammar stays. See `TODO.md`, "Grammar".
> The value examples from the text of the specification parse too: prefixes, escaped colons, suffixes, one-line functions, and authors.

## Files

| File | What it parses |
| --- | --- |
| [YarrrmlLexer.g4](YarrrmlLexer.g4) | The tokens of a YARRRML document: brackets, YARRRML keys, and scalars. |
| [YarrrmlLexerBase.java](YarrrmlLexerBase.java) | The superclass of the lexer. It turns YAML indentation into tokens (see below). |
| [YarrrmlParser.g4](YarrrmlParser.g4) | The structure of a YARRRML document. The start rule is `document`. |
| [YarrrmlExpressionLexer.g4](YarrrmlExpressionLexer.g4) | The tokens inside a scalar value. |
| [YarrrmlExpressionParser.g4](YarrrmlExpressionParser.g4) | The content of a scalar value: expressions, suffixes, one-line functions, authors. |
| [test/](test/) | The test: it parses every YARRRML example of the specification (see [Testing](#testing)). |

## How it works

YARRRML has two levels, so there are two grammars.

### 1. The document: `YarrrmlLexer` and `YarrrmlParser`

YARRRML is written in YAML, which uses indentation for its structure.
[YarrrmlLexerBase.java](YarrrmlLexerBase.java) turns that indentation into the tokens of YAML's flow style:

| YAML block style | Tokens the parser gets |
| --- | --- |
| a block mapping (`key: value` lines) | `{` … `,` … `}` |
| a block sequence (`- item` lines) | `[` … `,` … `]` |
| a key without a value (`subjects:` and nothing below it) | `EMPTY` |

So the following two documents give the same tokens:

```yaml
mappings:
  person:
    subjects: ex:$(id)
    predicateobjects:
      - [foaf:name, $(name)]
```

```yaml
{mappings: {person: {subjects: ex:$(id), predicateobjects: [[foaf:name, $(name)]]}}}
```

Thanks to this, the parser describes every YARRRML construct once, in the flow form,
and its rules follow the sections of the specification:
base IRI, prefixes, data sources (with credentials, views, fields, joins, annotations, and Web of Things security),
targets, mappings, subjects, predicates and objects, graphs, datatypes, languages, RDF collections and containers,
functions, parameters, conditions, and authors.

Every key of YARRRML is a keyword token, and its short keys are separate tokens
that the parser groups (for example, `subjectsKey : SUBJECTS | SUBJECT | S`).
A keyword is also a valid scalar, so a source or mapping can still be named `source` or `a`.

### 2. Scalar values: `YarrrmlExpressionLexer` and `YarrrmlExpressionParser`

The document grammar does not look inside scalars.
Parse the text of a scalar (after YAML has read it: quotes removed, escapes resolved) with the start rule
that fits where the scalar is in the document:

| Start rule | For | Examples |
| --- | --- | --- |
| `expressionValue` | an expression | `foo-$(id)`, `ex:$(id)/test\:hello`, `$(simres:SimModelType)` |
| `termValue` | an expression with a term-type or language suffix | `$(colleague)~iri`, `en~lang` |
| `accessValue` | an access with a reference formulation or target type | `data/person.json~jsonpath` |
| `functionValue` | the value of the key `function` | `ex:toLowerCase`, `ex:toLowerCase(input = $(firstname))` |
| `authorValue` | an author in the short form, or a WebID | `John Doe <john@doe.com> (https://johndoe.com)` |

This grammar covers references `$(…)` with the escapes `\(`, `\)` and `\:`,
a candidate prefix at the start of an expression (a reference is never expanded),
absolute IRIs (`scheme://`: a colon followed by `//` never ends a prefix), the suffix after the last `~`,
one-line functions with quoted and nested parameter values, and the author short form.

## Limitations

- **Ambiguous short forms.** Some short forms can only be told apart with the names declared in the document,
  which a grammar does not know. For example, `sources: [a, b]` is either two source names
  or one source `[access~referenceFormulation, iterator]`. The same holds for YAML sequences of targets.
  The parser reads these as lists; the processor decides which one is meant.
- **Prefix expansion.** The grammar marks a candidate prefix (`ex:` in `ex:$(id)`).
  Whether it is expanded depends on the declared and predefined prefixes, so the processor decides.
- **Conformance checks.** The checks in "Conformance and errors" (undefined sources or targets,
  a key used together with its short key, a field without a value or nested fields, …) are left to the processor.
- **YAML subset.** Only the YAML that YARRRML documents use is supported:
  block and flow mappings and sequences, plain and quoted scalars, block scalars (`|` and `>`), and comments.
  Anchors, aliases, tags, plain scalars over several lines, and several documents in one file are not.
- **Extensions.** Keys of extensions defined in other specifications
  (HTTP request access, dynamic targets, IncRML) are not in the grammar.
- **Placeholder example.** The example `example-mappings-yarrrrml` in the specification writes `person: ...`
  as a placeholder, which is not a mapping, so it does not parse.
- **Java only.** The indentation handling is in a Java class.
  To generate the parser for another ANTLR target (Python, JavaScript, …),
  port `YarrrmlLexerBase.java` to that language,
  as is done for the Python grammars in [grammars-v4](https://github.com/antlr/grammars-v4).
  The expression grammar has no target-specific code.

## Requirements

- Java 11 or later.
- The ANTLR 4.13 tool and runtime. The "complete" jar contains both:
  [antlr-4.13.2-complete.jar](https://www.antlr.org/download/antlr-4.13.2-complete.jar).

## How to run

The commands below are run in this folder, with the ANTLR jar in it.

### Generate and compile

```sh
ANTLR=antlr-4.13.2-complete.jar

java -jar $ANTLR -o build -Xexact-output-dir \
  YarrrmlLexer.g4 YarrrmlParser.g4 YarrrmlExpressionLexer.g4 YarrrmlExpressionParser.g4
cp YarrrmlLexerBase.java build/
javac -cp $ANTLR -d build build/*.java
```

### Parse a YARRRML document

```sh
java -cp "$ANTLR:build" org.antlr.v4.gui.TestRig Yarrrml document -tree mapping.yarrrml
```

Use `-gui` instead of `-tree` to see the parse tree in a window,
or `-tokens` to see the tokens, including the `{ } [ ] , EMPTY` tokens that the lexer adds.

### Parse a scalar value

Pass the text of the scalar without a line break at the end (`printf`, not `echo`):
a suffix such as `~iri` is only a suffix at the very end of the text.

```sh
printf '%s' 'ex:$(id)~iri' \
  | java -cp "$ANTLR:build" org.antlr.v4.gui.TestRig YarrrmlExpression termValue -tree

printf '%s' 'grel:toUpperCase(valueParam = grel:string_trim(valueParam = $(name)))' \
  | java -cp "$ANTLR:build" org.antlr.v4.gui.TestRig YarrrmlExpression functionValue -tree
```

On Windows, use `;` instead of `:` in the class path.

### From Java

```java
CharStream input = CharStreams.fromFileName("mapping.yarrrml");
YarrrmlParser parser = new YarrrmlParser(new CommonTokenStream(new YarrrmlLexer(input)));
YarrrmlParser.DocumentContext document = parser.document();

YarrrmlExpressionParser expressions = new YarrrmlExpressionParser(new CommonTokenStream(
    new YarrrmlExpressionLexer(CharStreams.fromString("$(colleague)~iri"))));
YarrrmlExpressionParser.TermValueContext term = expressions.termValue();
```

## Testing

The test generates the parsers from the grammars (in `build/`) and parses every YARRRML example in the specification.
It needs Python 3 too.

```sh
ANTLR_JAR=antlr-4.13.2-complete.jar test/run.sh
```

It does the following:

1. [test/extract-examples.py](test/extract-examples.py) writes every YARRRML example in `../standard.html` to its own file in `build/examples`
   (not the RML of the examples, nor their data: ids ending in `-input` or `-output`).
   The examples are read from the specification at every run, so the test follows changes to the specification.
2. [test/RunTests.java](test/RunTests.java) parses every example with the document grammar.
   Then it parses every scalar in it with the expression grammar,
   with `functionValue` for the value of `function`, `authorValue` for an author, and `termValue` for the others.
3. It also parses a list of values from the text of the specification
   (the table of prefixes and escaped colons, suffixes, one-line functions, and authors).

The test fails (exit code 1) when an example or a value has a syntax error.
The placeholder example `example-mappings-yarrrrml` is an expected failure.
To add an expected failure, add its file name to `EXPECTED_FAILURES` in `RunTests.java`.
To add a value case, add it to `cases` in `RunTests.java`.

Options:

- `test/run.sh ../index.html` tests the examples of another specification file.
- `test/run.sh ../standard.html -v` prints the tokens of a document that fails, and the parse tree of every value case.

The generated code goes to `build/`, which git ignores, as it does `*.jar`.

## Validator

[validator/](validator/) validates YARRRML documents in three layers, and names the layer of every error:

| Layer | Checks |
| --- | --- |
| `yaml` | the document is one YAML 1.2 document (core schema, unique keys) |
| `schema` | what YAML reads conforms to [schema/yarrrml.schema.yml](schema/yarrrml.schema.yml) (JSON Schema 2020-12) |
| `expression` | the strings that the schema marks with a format parse with the expression grammar: `yarrrml-expression`, `yarrrml-term`, `yarrrml-access`, `yarrrml-function`, and `yarrrml-author`, for the start rules `expressionValue`, `termValue`, `accessValue`, `functionValue`, and `authorValue` |

What these cannot check, such as a source or a target that is not defined, is left to the processor.

The schema describes every key of the specification and its extensions (remote files, SPARQL endpoints, the Web of Things, and authors),
by the position of a YAML mapping: a subject, a predicate, an object, a graph, a datatype or language, a source, a view, a field, a join, an annotation, a target, a function, a parameter, or a condition.
Every YAML mapping is closed, except those whose keys are names (prefixes, sources, targets, mappings, and fields);
a key and its short keys are one pattern property (`^(subjects|subject|s)$`), of which a YAML mapping has at most one.
The keys of the extensions in other specifications (HTTP request access, dynamic targets, IncRML) are not in it yet.
The validator reports the errors of the schema without the alternatives that do not apply,
such as `must have one of the keys objects, object, o` or `uses more than one of the key subjects and its short keys`.

It needs Node 20 or later, Java, and the ANTLR jar (to generate the JavaScript parser of the expression grammar):

```sh
git submodule update --init      # the YARRRML test cases, in test/yarrrml-test-cases
cd validator
npm install
ANTLR_JAR=../antlr-4.13.2-complete.jar npm run build
node validate.mjs mapping.yml    # file:line:column: [layer] path message
npm test
```

`npm test` ([validator/test.mjs](validator/test.mjs)) runs the validator on six sets of cases:

| Set | Cases |
| --- | --- |
| `values` | the value cases of the expression grammar (the same as in `RunTests.java`) |
| `examples` | the YARRRML examples of `../standard.html` |
| `compliance` | the YARRRML compliance cases (atomic version) of the [YARRRML test cases](https://github.com/RMLio/yarrrml-test-cases) |
| `spec` | the spec examples of the YARRRML test cases |
| `rml` | the RML coverage cases of the YARRRML test cases |
| `closed` | every YAML mapping is closed: in every valid case of `compliance`, `spec`, and `rml`, each key that the specification defines is renamed in turn (`subjects` to `subjectsX`), and the schema must reject the document |

A valid document must give no error.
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

## Notes

Note that `antlr4-parse` from the `antlr4-tools` pip package interprets the grammar without compiling it,
so it does not run `YarrrmlLexerBase`. It works for the expression grammar, but not for the document grammar.
