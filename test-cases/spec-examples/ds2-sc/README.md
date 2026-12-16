# ds2-sc

**Title**: mapping with two data sources using shortcuts

**Description**: The example `example-ds2-sc-yarrrml` of the spec as a test case.

**Spec**: Mappings > Data sources (<https://w3id.org/kg-construct/yarrrml/spec#mapping-sources>), example `example-ds2-sc-yarrrml`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added the inputs `data/person.json` and `data/person2.json`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
