# author

**Title**: authors

**Description**: The example `example-author-yarrrml` of the spec as a test case.

**Spec**: Extensions > Authors (<https://w3id.org/yarrrml/spec#authors>), example `example-author-yarrrml`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping `person` that uses the authors of the example, as the spec does to generate its RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.
- Added the input `data.csv`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- `mapping.ttl` links the dataset of the rules to the added mapping (`void:exampleResource <#person>`), as the text of the spec says.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
