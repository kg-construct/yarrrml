# Conditions

Spec: <https://w3id.org/kg-construct/yarrrml/spec#conditions>

Conditions are `rml:condition` (RML-FNML); BURP does not implement it, so the output of these cases is not checked
(tools/burp-limitations.csv).

- [x] on a predicate-object combination (all objects): `rml:condition` of every predicate map — COND-001
- [x] on a predicate-object combination with an object that refers to another mapping — COND-010
- [x] on a predicate-object combination with inverse predicates and an object that refers to another mapping: error — COND-011
- [x] on one object — COND-002
- [x] on a mapping (subjects) — COND-003
- [x] several conditions: several `rml:condition`, which all have to hold — COND-004
- [x] condition with only parameters: `equal`, `rml-fn:equals` with `rml-fn:param` and `rml-fn:compared`, no explicit return — COND-005
- [x] shortcut `[a, b]` of an `equal` condition: on a mapping — COND-006, a predicate-object combination — COND-007,
  an object — COND-008; with a function in a YAML sequence of conditions — COND-009
- [x] short keys `conditions`, `c` — see [shortcuts](../shortcuts/)
