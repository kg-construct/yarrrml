# ds1-sc

**Title**: one data source using shortcuts

**Description**: The example `example-ds1-sc` of the spec as a test case.

**Spec**: Data sources > Examples (<https://w3id.org/yarrrml/spec#examples>), example `example-ds1-sc`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping `person` that uses the sources of the example, as the spec does to generate its RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.
- Added the input `data/person.json`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
