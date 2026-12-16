# DS-039

**Title**: nullValues with a YAML null

**Description**: `nullValues: [NULL, "N/A"]`: `NULL` without quotes is the YAML null, which adds no null value, as a missing value is always a null value; so `N/A` is missing, while the string `NULL` gives a triple. A processor warns that the string `"NULL"` needs quotes.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#data-sources>

**Error expected?** No

**Warning expected?** Yes
