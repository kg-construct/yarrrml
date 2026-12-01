# po3-sc

**Title**: mapping with object that generates an IRI using shortcuts

**Spec**: Mappings > Predicates and objects (<https://w3id.org/yarrrml/spec#predicates-and-objects>), example `example-po3-sc`

**Files**: `mapping.yml`, `mapping.ttl`, `data/person.csv`, `output.ttl`

**Notes**:

- The mapping leaves out its sources: it reads `data/person.csv`, as if it had `sources: data/person.csv~csv`.
- The RML shows only the part of the rules that the example is about (e.g. no logical source): compare it as a part of the generated rules.
- Prefix declarations of `mapping.ttl` and the output are added; the spec leaves them out.
