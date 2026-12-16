# Functions

Spec: <https://w3id.org/kg-construct/yarrrml/spec#functions>

The cases use GREL functions (`grel:` declared in each document), so BURP can run them; FN-010 and FN-017 use the
functions of RML-FNML (`rml-fn`), the names without a prefix, which BURP does not implement.

- [x] `function` + `parameters` on objects — FN-001; subjects — FN-005; predicates — FN-006; graphs — FN-016; view fields — VIEW-035
- [x] parameter as `[parameter, value]` — FN-002; short keys `fn`/`f`, `pms`, `pm`, `v` — see [shortcuts](../shortcuts/)
- [x] parameter values are expressions: reference — FN-001, template (a literal) — FN-003, constant — FN-004
- [x] datatype on a function result — FN-007
- [x] nested functions (long form) — FN-008
- [x] function and parameter names without a prefix are `rml-fn` — FN-010; output name — FN-017
- [x] `return` — FN-014; `[functionIRI, returnIRI]` — FN-015; default first output — FN-001
- the one-line syntax `fn(p = v)` is left out of the spec (an IRI may contain parentheses): no cases
