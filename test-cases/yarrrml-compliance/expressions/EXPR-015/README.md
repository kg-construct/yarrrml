# EXPR-015

**Title**: Backslashes in a constant string of a template

**Description**: When an expression is a template in RML, the processor escapes every `\` of its constant strings: `x-\o/ $(name) \o/` gives the template `x-\\o/ {name} \\o/`.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
