# override-prefix

**Title**: overriding a predefined prefix

**Description**: The example `example-override-prefix` of the spec as a test case.

**Spec**: Prefixes and namespaces (<https://w3id.org/kg-construct/yarrrml/spec#prefixes-and-namespaces>), example `example-override-prefix`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- `output.nq` is the Output tab of the spec as N-Quads.
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
