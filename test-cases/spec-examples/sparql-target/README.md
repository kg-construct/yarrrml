# sparql-target

**Title**: mapping with SPARQL endpoint as target

**Description**: The example `example-sparql-target-yarrrrml` of the spec as a test case.

**Spec**: Extensions > SPARQL endpoints (<https://w3id.org/kg-construct/yarrrml/spec#sparql-endpoints>), example `example-sparql-target-yarrrrml`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- Added the input `data/person.csv`: the spec gives no input for this example.
- Every triple goes to a target: the default output is empty (the content of the targets is not checked).
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
