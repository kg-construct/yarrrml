# EXPR-014

**Title**: Braces in a constant string of a template

**Description**: When an expression is a template in RML, the processor escapes every `{` and `}` of its constant strings: `x-{$(name)}` gives the template `x-\{{name}\}`.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
