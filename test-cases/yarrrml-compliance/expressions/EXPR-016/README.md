# EXPR-016

**Title**: Backslash in a reference of a template

**Description**: When an expression is a template in RML, the processor escapes every `\` of its references, after the escapes of YARRRML: `x-$(a\\b)` refers to `a\b` and gives the template `x-{a\\b}`.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
