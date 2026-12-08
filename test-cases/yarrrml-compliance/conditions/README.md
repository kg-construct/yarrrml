# Conditions

Spec: <https://w3id.org/yarrrml/spec#conditions>

Conditions are `rml:condition` (RML-FNML); BURP does not implement it, so the output of these cases is not checked
(tools/burp-limitations.csv).

- [x] on a predicate-object combination (all objects) — COND-001
- [x] on one object — COND-002
- [x] on a mapping (subjects) — COND-003
- [x] several conditions: `rmlfn:and` with `rmlfn:booleans` — COND-004
- [x] condition with only parameters: `rmlfn:equal` with `rmlfn:str1`, `rmlfn:str2` — COND-005
- [x] shortcut `[a, b]` of an `equal` condition: on a mapping — COND-006, a predicate-object combination — COND-007,
  an object — COND-008; with a function in a YAML sequence of conditions — COND-009
- [x] short keys `conditions`, `c` — see [shortcuts](../shortcuts/)
