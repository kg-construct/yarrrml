# mappings

**Title**: two mappings

**Description**: The example `example-mappings-yarrrrml` of the spec as a test case.

**Spec**: Mappings (<https://w3id.org/kg-construct/yarrrml/spec#mappings>), example `example-mappings-yarrrrml`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Replaced the `...` of the mappings `person` and `project` by a source and subjects: the YARRRML of the spec only shows that a document has two mappings.
- Added the inputs `data/person.csv` and `data/project.csv`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
