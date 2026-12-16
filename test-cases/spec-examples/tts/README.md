# tts

**Title**: mapping with two targets for subject using shortcuts

**Description**: The example `example-tts-yarrrrml` of the spec as a test case.

**Spec**: Mappings > Targets (<https://w3id.org/kg-construct/yarrrml/spec#mapping-targets>), example `example-tts-yarrrrml`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- Added the input `data/person.csv`: the spec gives no input for this example.
- Every triple goes to a target: the default output is empty (the content of the targets is not checked).
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
