# graphs-default

**Title**: mapping with triples in the default graph and a named graph

**Description**: The example `example-graphs-default` of the spec as a test case.

**Spec**: Mappings > Graphs > The default graph and named graphs (<https://w3id.org/yarrrml/spec#the-default-graph-and-named-graphs>), example `example-graphs-default`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `person`: the example leaves out its source, which the spec reads from that file.
- Added the prefix `ex` (`http://example.org/`), which the examples use without declaring it.
- `output.nq` is the Output tab of the spec as N-Quads.
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
