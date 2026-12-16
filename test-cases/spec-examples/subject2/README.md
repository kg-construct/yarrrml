# subject2

**Title**: mapping with two subjects

**Description**: The example `example-subject2` of the spec as a test case.

**Spec**: Mappings > Subjects (<https://w3id.org/kg-construct/yarrrml/spec#subjects>), example `example-subject2`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- Added the input `data/person.csv`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
