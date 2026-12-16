# EXPR-009

**Title**: Escaped colon inside a reference

**Description**: `\:` inside a reference is a colon (not needed, since a reference is never expanded): `$(a\:b)` refers to `a:b`.

**Spec**: <https://w3id.org/rml/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
