# logical-views-annotations

**Title**: views with annotations

**Description**: The example `example-logical-views-annotations` of the spec as a test case.

**Spec**: Data sources > Views > Annotations (<https://w3id.org/kg-construct/yarrrml/spec#view-annotations>), example `example-logical-views-annotations`

**Error expected?** No

**Warning expected?** No

**Default Base IRI**: http://example.org/

**Notes**:

- Added a mapping per view (`person` on `people-view`, `item` on `items-view`): the YARRRML of the spec has only the views. The spec's own tools use one mapping on both views with `$(id)`, which `people-view` does not have.
- Added the inputs `people.csv` and `items.csv`: the spec gives no input for this example.
- The YARRRML of the spec on its own gives a warning: a document without mappings.
- `output.nq` is BURP's output of `mapping.ttl`: the spec has no Output tab for this example.
- The spec's own tabs are in `spec/`; `mapping.ttl` holds the spec's RML with the shortcuts expanded.
