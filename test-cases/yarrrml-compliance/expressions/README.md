# Expressions

Spec: <https://w3id.org/kg-construct/yarrrml/spec#expressions>

- [x] constant only — EXPR-001
- [x] reference only `$(id)` — EXPR-002 (and BASE-001 as subject)
- [x] constant + reference — EXPR-003
- [x] several references — EXPR-004
- [x] function used as an expression: object — FN-001, subject — FN-005, predicate — FN-006, graph — FN-016, view field — VIEW-035
- [x] escape `\:` outside a reference — EXPR-005
- [x] escapes inside a reference: `\(`, `\)` — EXPR-008; `\:` — EXPR-009; `\\` — EXPR-010
- [x] YAML quoting before YARRRML: plain `foaf\:abc` — EXPR-005, double-quoted `"foaf\\:abc"` — EXPR-006, single-quoted `'foaf\:abc'` — EXPR-007
- [x] a template escapes `{`, `}` and `\` of its constant strings and references: braces in a constant string — EXPR-014,
  backslashes in a constant string — EXPR-015, backslash in a reference — EXPR-016, braces in a reference — EXPR-017
- [x] prefixed name at the start of an expression is expanded — EXPR-011
- [x] prefixed name not at the start is kept — EXPR-013
- [x] a reference is never expanded: `$(foaf:name)` — EXPR-012

Note: BURP cannot run EXPR-010 and EXPR-016 (its CSV reader drops the backslash of the column `a\b`), and gives two
backslashes for the escaped one of EXPR-015 (the expected output follows RML Core); the expected RML follows RML Core, where `rml:reference` has no escapes.
