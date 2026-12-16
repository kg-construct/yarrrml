# target-encoding-mode

**Title**: target with an encoding and a mode

**Description**: The example `example-target-encoding-mode` of the spec as a test case.

**Spec**: Targets > Examples (<https://w3id.org/kg-construct/yarrrml/spec#examples-0>), example `example-target-encoding-mode`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping `person` that uses the targets of the example, as the spec does to generate its RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.
- Added the input `data.csv`: the spec gives no input for this example.
- Every triple goes to a target: the default output is empty (the content of the targets is not checked).
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
