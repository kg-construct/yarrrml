# YARRRML tutorial: one example for all RML modules

This tutorial walks through a single YARRRML document, [mapping.yml](mapping.yml), that uses every RML module YARRRML supports: RML-Core, RML-IO, RML-FNML, RML-CC, and RML-LV.
It is the rolling example of the YARRRML paper. For every key, shortcut, and default, see the [YARRRML specification](https://w3id.org/kg-construct/yarrrml/spec).

## Files

| File | What it is |
| --- | --- |
| [mapping.yml](mapping.yml) | The YARRRML document |
| [people.csv](people.csv), [guests.csv](guests.csv), [projects.json](projects.json) | The input data |
| [mapping.ttl](mapping.ttl) | The RML rules that `mapping.yml` is interpreted as |
| [people.nq](people.nq) | The expected RDF of the people (N-Quads) |
| [output.trig](output.trig) | The expected RDF of the projects and memberships (TriG) |

## From YARRRML to RDF

YARRRML is a YAML representation of RML rules.
A YARRRML translator turns a YARRRML document into RML, and an RML processor runs the RML rules on the data to generate RDF:

```
mapping.yml --(YARRRML translator)--> mapping.ttl --(RML processor + input data)--> RDF
```

Prerequisites: [Node.js](https://nodejs.org) for `npx`, and Java 21 or later for the RML processor [BURP](https://github.com/kg-construct/BURP).
Download `burp.jar` from the [BURP releases](https://github.com/kg-construct/BURP/releases).

Copy this folder first: the rules write `people.nq` in the folder where they run, and that would overwrite the expected file.
In the copy:

```sh
npx @rmlio/yarrrml-parser -f RMLKGC -i mapping.yml -o generated.ttl
java -jar burp.jar -m generated.ttl -o result.trig
```

The first command translates the YARRRML document to RML ([YARRRML-Parser](https://github.com/RMLio/yarrrml-parser)).
The second runs the RML rules: `people.nq` gets the people, and `result.trig` gets the other triples.
The relative file paths in the rules resolve against the folder of the rules.

BURP (0.1.4) does not support the default function `rml-fn:toUpperCase` yet, so it stops at the function of this example (see [Functions](#functions-rml-fnml)).
With another function for that one object, BURP generates the RDF of [people.nq](people.nq) and [output.trig](output.trig).
Other processors that support the RML modules above can run `generated.ttl` too.
[Morph-KGC](https://github.com/morph-kgc/morph-kgc) also reads YARRRML directly, but does not support logical views and logical targets yet.

## RML in a few words

- A **triples map** generates triples for each record of a **logical source**: where the data is (e.g., a file), how references are read (the **reference formulation**, e.g., JSONPath), and what one record is (the **iterator**, e.g., every project in a JSON array).
- In a triples map, a **subject map** generates the subject of each record, and **predicate-object maps** generate its predicates and objects. Both can use references to the record's data, such as `$(id)`.
- A **logical view** (RML-LV) is a flattened view over a source or another view, with named fields; views can be joined before any triple is generated.
- A **logical target** (RML-IO) says where and how generated triples are written.
- A **function execution** (RML-FNML) transforms data values; a **gather map** (RML-CC) generates RDF lists and containers.

## The example

The example generates:
- the people of `people.csv` and `guests.csv`, written to `people.nq`;
- the project in `projects.json`, with an upper-case acronym and an RDF list of keywords;
- the memberships of people in the project, in the named graph `ex:memberships`.

Line numbers below refer to [mapping.yml](mapping.yml).

### Sources and views (RML-IO, RML-LV)

The root key `sources` declares sources and views by name (lines 3–26), so that mappings and other views refer to them.
A source can also be described where it is used (line 31).
The short form `[access~referenceFormulation, iterator]` gives the (local or remote) path, the reference formulation, and the iterator.
The reference formulation can be inferred from the file extension (line 4), and every row of a CSV file is the default iterator (line 6).

A view is a source with the key `viewOn` (lines 5–26), on a source or another view, by name (line 14) or inline (line 6).
Its `fields` map names to expressions:

- The view `people` (lines 5–12) renames the column `birthdate` of `people.csv` to `born`, as it is called in `guests.csv`, so that one mapping covers both files.
  Its `annotations` (lines 11–12) declare that `id` is a primary key, which processors can use to optimize execution; they do not change the generated RDF.
- The view `members` (lines 13–26) is on the source `projects`. Its field `member` iterates over the members of each project (lines 17–21).
  Its `leftJoin` (lines 22–26) adds the `name` of each member from the view `people`, when `$(member.person)` equals `$(id)`: JSON and CSV data are joined before any triple is generated.

Mappings refer to fields by name, to nested fields with dots, and to the position within an iteration (starting at 0) with `#`, e.g., `$(member.#)` (line 54).

### Subjects, predicates, and objects (RML-Core)

Each mapping under the root key `mappings` becomes one RML triples map per source and subject.
`person` (lines 28–38) is written once for two sources, the view `people` and the file `guests.csv`, and becomes two triples maps.

- In `ex:$(id)`, the reference `$(id)` takes a value of the current record, and the prefix `ex:` is expanded. YARRRML predefines common prefixes, such as `schema:` and `xsd:`.
- Predicates and objects can be short sequences `[predicate, object]`, optionally with a datatype (line 38) or a language tag (line 44).
- Objects are literals by default, except when the predicate is `a` (`rdf:type`); the suffix `~iri` generates IRIs (line 58).
- The key `g` puts the triples of a mapping in a named graph (line 55).
- A join (lines 61–64) takes the subjects of the parent mapping `project` as objects when `$(project)` (of `membership`) equals `$($.id)` (of `project`).

### Targets (RML-IO)

Targets are written like sources and are attached to a term (lines 32–34): the triples of the subjects of `person` go to `people.nq`, in N-Quads by default, and the other triples go to the default output of the processor.

### Functions (RML-FNML)

The object of `schema:alternateName` (lines 45–48) is the result of the function `toUpperCase` on the acronym of the project.
A function or parameter name without a prefix is one of the default functions of RML-FNML (`rml-fn:toUpperCase`, `rml-fn:input`), and each parameter is a `[parameter, value]` pair.
Functions can be used anywhere an expression is allowed, and can be nested.

### Collections and containers (RML-CC)

The object of `schema:keywords` (lines 49–51) is an RDF list with all keywords of the project.
The shortcut uses the kind as key: `list`, `bag`, `seq`, or `alt`.

## The result

[mapping.ttl](mapping.ttl) gives the RML rules that `mapping.yml` is interpreted as, following the specification.
The mapping `person`, with two sources, becomes the triples maps `<#person_0>` and `<#person_1>`; the sources and views declared under `sources` keep their names.
A YARRRML translator may write the same rules in a different but equivalent form, e.g., with one named target shared by both triples maps.

[people.nq](people.nq) and [output.trig](output.trig) give the RDF that these rules generate from the input data.
