# graphs-s

**Title**: mapping with graph for all triples

**Description**: The example `example-graphs-s` of the spec as a test case.

**Spec**: Mappings > Graphs > All triples (<https://w3id.org/yarrrml/spec#all-triples>), example `example-graphs-s`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- Added the prefix `ex` (`http://example.org/`), which the examples use without declaring it.
- Added the input `data/person.csv`: the spec gives no input for this example.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
