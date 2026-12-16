# datatype-map

**Title**: mapping with the datatype from the data

**Description**: The example `example-datatype-map` of the spec as a test case.

**Spec**: Mappings > Datatypes (<https://w3id.org/kg-construct/yarrrml/spec#datatypes>), example `example-datatype-map`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `measurement`: the example leaves out its source, which the spec reads from that file.
- Added the prefix `ex` (`http://example.org/`), which the examples use without declaring it.
- `output.nq` is the Output tab of the spec as N-Quads.
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
