# EXPR-005

**Title**: Escaped colon outside a reference (plain YAML string)

**Description**: `\:` outside a reference is a colon that never ends a prefix: `foaf\:abc` is the literal `foaf:abc`, not a prefixed name.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
