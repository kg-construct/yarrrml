# graphs-po

**Title**: mapping with graph for all triples with a specific predicate and object

**Spec**: Mappings > Graphs > All triples with a specific predicate and object (<https://w3id.org/yarrrml/spec#all-triples-with-a-specific-predicate-and-object>), example `example-graphs-po`

**Files**: `mapping.yml`, `mapping.ttl`, `data/person.csv`, `output.trig`

**Notes**:

- The mapping leaves out its sources: it reads `data/person.csv`, as if it had `sources: data/person.csv~csv`.
- The RML shows only the part of the rules that the example is about (e.g. no logical source): compare it as a part of the generated rules.
- Prefix declarations of `mapping.ttl` and the output are added; the spec leaves them out.
