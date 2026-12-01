# Functions

Spec: <https://w3id.org/yarrrml/spec#functions>

The cases use GREL functions (`grel:` declared in each document), so BURP can run them.

- [x] `function` + `parameters` on objects — FN-001; subjects — FN-005; predicates — FN-006; graphs — FN-016; view fields — VIEW-035
- [x] parameter as `[parameter, value]` — FN-002; short keys `fn`/`f`, `pms`, `pm`, `v` — see [shortcuts](../shortcuts/)
- [x] parameter values are expressions: reference — FN-001, template (a literal) — FN-003, constant — FN-004
- [x] datatype on a function result — FN-007
- [x] nested functions (long form) — FN-008
- [x] one-line syntax `fn(p = v)` — FN-009; parameters without prefix — FN-010
- [x] one-line: quoted value with commas/equal signs — FN-011; nested call — FN-012; quoted call kept as text — FN-013
- [x] `return` — FN-014; `[functionIRI, returnIRI]` — FN-015; default first output — FN-001
