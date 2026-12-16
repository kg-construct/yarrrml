# base-inverse

**Title**: names of the triples maps for inverse predicates

**Description**: The example `example-base-inverse` of the spec as a test case.

**Spec**: Base IRI > IRIs of the generated rules (<https://w3id.org/kg-construct/yarrrml/spec#base-iri-rules>), example `example-base-inverse`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added the prefix `ex` (`http://example.org/`), which the examples use without declaring it.
- Added the inputs `data/person.csv`, `data/project.csv` and `data/old-project.csv`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
