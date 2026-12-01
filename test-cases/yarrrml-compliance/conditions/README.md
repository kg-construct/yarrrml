# Conditions

Spec: <https://w3id.org/yarrrml/spec#conditions>

Conditions are `rml:condition` (RML-FNML); BURP does not implement it, so the output of these cases is not checked
(tools/burp-limitations.csv).

- [x] on a predicate-object combination (all objects) — COND-001
- [x] on one object — COND-002
- [x] on a mapping (subjects) — COND-003
- [x] several conditions: `grel:boolean_and` with `grel:param_rep_b` — COND-004
- [x] condition on a mapping with only parameters: `equal` — COND-005 (IRIs not given by the spec, see todo.csv)
- [x] short keys `conditions`, `c` — see [shortcuts](../shortcuts/)
