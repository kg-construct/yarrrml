# Spec examples

Every tabbed example of the YARRRML spec (RMLio/yarrrml-spec, branch
[`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc), `standard.html`) as a test case.
[examples.md](examples.md) lists them by spec section, with the spec commit they come from.

```
spec-examples/<case>/
  mapping.yml          YARRRML tab, as in the spec
  mapping.ttl          RML tab, with prefix declarations added
  data/...             Input tab, at the paths the example uses (when the spec has one)
  output.ttl|.trig     Output tab, with prefix declarations added (when the spec has one)
  README.md            title, spec section and anchor, notes
```

The folders are generated; do not edit them by hand. To rebuild after a change of the spec:

```sh
pip install -r tools/requirements.txt
python tools/spec_examples.py <yarrrml-spec checkout on yarrrml-kgc> spec-examples
```

## Comparing

The spec shows what an example is about, not always a complete document; each case's README says so:

- **Part of a document** (9 cases): the YARRRML has no `mappings` (only sources, targets, views or authors)
  or has `...`. A runner adds a mapping that uses them, as `tools/generate-examples.js` of the spec does.
- **Part of the rules** (41 cases): the RML leaves out what is not the topic, usually the logical source.
  Compare the expected RML as a subgraph of the generated rules, after normalization.
- **Implicit source**: a mapping without sources reads `data/person.csv`, as if it had `sources: data/person.csv~csv`.

Case names follow the spec's example ids without `example-`, as the parser's `test/spec-examples` does.
