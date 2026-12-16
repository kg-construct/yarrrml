# csv-keys

**Title**: a CSV file with an encoding, a delimiter, and null values

**Description**: The example `example-csv-keys` of the spec as a test case.

**Spec**: Data sources > Examples (<https://w3id.org/kg-construct/yarrrml/spec#examples>), example `example-csv-keys`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping `person` that uses the sources of the example, as the spec does to generate its RML (`tools/generate-examples.js`): the YARRRML of the spec has no mappings.
- Added the input `data/person.csv` (UTF-16, `;` as delimiter, a value `NULL`): the spec gives no input for this example.
- No output: BURP downloads the relative csvw:url of a CSVW table.
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
