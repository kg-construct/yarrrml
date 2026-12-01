# graphs-default

**Title**: mapping with triples in the default graph and a named graph

**Spec**: Mappings > Graphs > The default graph and named graphs (<https://w3id.org/yarrrml/spec#the-default-graph-and-named-graphs>), example `example-graphs-default`

**Files**: `mapping.yml`, `mapping.ttl`, `data/person.csv`, `output.trig`

**Notes**:

- The mapping leaves out its sources: it reads `data/person.csv`, as if it had `sources: data/person.csv~csv`.
- The RML shows only the part of the rules that the example is about (e.g. no logical source): compare it as a part of the generated rules.
- Prefix declarations of `mapping.ttl` and the output are added; the spec leaves them out.
