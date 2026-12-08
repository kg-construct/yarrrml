# subject-fn

**Title**: mapping with a function on the subject

**Description**: The example `example-subject-fn` of the spec as a test case.

**Spec**: Functions (<https://w3id.org/yarrrml/spec#functions>), example `example-subject-fn`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added `sources: data/person.csv~csv` to the mapping `type`: the example leaves out its source, which the spec reads from that file.
- Added the prefix `rmlfn` (`https://w3id.org/rml/fnml/functions#`), which the examples use without declaring it.
- Added the input `data/person.csv`: the spec gives no input for this example.
- No output: BURP does not implement the functions of RML (prefix rmlfn); the output of the spec is written by hand.
- The YARRRML of the spec on its own gives a warning: a mapping without a source that uses references.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
