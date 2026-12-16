# namespaces

**Title**: XML namespaces

**Description**: The example `example-namespaces` of the spec as a test case.

**Spec**: Data sources > Keys (<https://w3id.org/kg-construct/yarrrml/spec#keys>), example `example-namespaces`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping `person` that uses the sources of the example, as the spec does to generate its RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.
- Added the prefix `ex` (`http://example.org/`), which the examples use without declaring it.
- Added the input `friends.xml`: the spec gives no input for this example. The third `Character` is not in the namespace, so the iterator `//ex:Character` skips it.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
