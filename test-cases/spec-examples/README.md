# Spec examples

Every tabbed example of the YARRRML spec (RMLio/yarrrml-spec, branch
[`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc), `standard.html`) as a test case that is checked
like the other cases. [examples.md](examples.md) lists them by spec section, with the spec commit they come from.

```
spec-examples/<case>/
  mapping.yml          the YARRRML of the spec, completed (every addition marked "# Not in the spec")
  mapping.ttl          expected RML: the RML of the spec and the rules of the additions, without RML shortcuts
  data/..., *.csv      input: the Input tab of the spec, or added when the spec has none
  output.nq            expected output, N-Quads
  README.md            title, spec section and anchor, **Error expected?**, **Warning expected?**,
                       **Default Base IRI**, notes (what was added, where the output comes from)
  spec/                the example as the spec has it, for reference:
    mapping.yml          YARRRML tab
    mapping.ttl          RML tab, with prefix declarations added
    output.ttl|.trig     Output tab, with prefix declarations added (when the spec has one)
```

The folders are generated; do not edit them. To rebuild after a change of the spec:

```sh
pip install -r tools/requirements.txt
python tools/spec_examples.py --burp <burp.jar> <yarrrml-spec checkout on yarrrml-kgc> spec-examples
```

## From example to test case

The spec shows what an example is about, not always a complete document. [tools/spec_example_cases.py](../tools/spec_example_cases.py)
completes each example with as little as possible, following the conventions with which the spec's own tools generate
the RML (`tools/generate-examples.js`) and the output (`tools/generate-io.js`) of its examples:

- **Prefixes `ex` and `rmlfn`**: the examples use them without declaring them; they are added as `http://example.org/`
  and `https://w3id.org/rml/fnml/functions#` ("Prefixes of the examples").
- **Implicit source**: a mapping without sources reads `data/person.csv`, so it gets `sources: data/person.csv~csv`
  and its triples map the logical source of that file. Only `mapping-without-source` keeps no source: it is its topic.
- **Part of a document**: a document with only sources, targets or authors gets the mapping `person` that uses them,
  as the spec's tools add it.
- **By hand**, in [tools/spec-examples-completions.yml](../tools/spec-examples-completions.yml): the examples with `...`
  (`mappings`), with only views (`logical-views-annotations`), the input of the examples for which the spec gives none,
  and why BURP cannot check an output.

The expected RML is the RML of the spec plus the rules of what was added, with all shortcuts of the RML specs expanded
(as in the other cases): the spec's RML is a part of it. The YARRRML of the spec is in `spec/`, the additions are marked
in `mapping.yml` and listed in the README.

No example is invalid: every case expects no error and no warning. Where the YARRRML of the spec on its own would give a
warning (a document without mappings, a mapping without a source that uses references), the README says so.

## Expected output

The base IRI is `http://example.org/` (**Default Base IRI**), with which the spec runs its examples.

| Output | Cases |
| --- | ---: |
| The Output tab of the spec, as N-Quads | 49 |
| BURP's output of `mapping.ttl` (the spec has no Output tab) | 16 |
| Empty: every triple goes to a target (the targets are not checked) | 11 |
| None: a database, a Web API, a CSVW table BURP cannot read, a function BURP does not implement (no Output tab) | 4 |

BURP checks the output of 52 cases. It does not check 28 (listed in [tools/burp-limitations.csv](../tools/burp-limitations.csv)
with the reason, starting with `spec example:`): logical targets, the functions of RML (prefix `rmlfn`, which BURP does not
implement; the spec writes their output by hand), conditions, two graph maps on one subject map, a mapping without a source, the views of `logical-views`,
a CSVW table, a database and a Web API.

Case names follow the spec's example ids without `example-`, as the parser's `test/spec-examples` does.
