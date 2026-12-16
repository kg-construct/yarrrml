# EXPR-017

**Title**: Braces in a reference of a template

**Description**: When an expression is a template in RML, the processor escapes every `{` and `}` of its references: `x-$({n})` refers to `{n}` and gives the template `x-{\{n\}}`.

**Spec**: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

**Error expected?** No

**Warning expected?** No
