# Prefixes and namespaces

Spec: <https://w3id.org/kg-construct/yarrrml/spec#prefixes-and-namespaces>

- [x] predefined prefixes (46, RDFa initial context of 9 May 2020), one predicate per prefix — PFX-001
- [x] custom `prefixes` at the root, in subject and predicate — PFX-002
- [x] custom prefix overrides a predefined one (`schema`) — PFX-003
- [x] relative namespace: prefixed name expands to a relative IRI, resolved against the base IRI — PFX-004
- [x] prefix names per `PN_PREFIX`: `my-vocab`, `v2.core` — PFX-005; non-ASCII letter (`café`) — PFX-006
- [x] prefix name ending in `.`: error — PFX-007; empty prefix name (`""`): error — PFX-013
- [x] `:name` is not a prefixed name: kept as it is — PFX-014
- [x] prefix key YAML reads as another type: quoted `"true"` — PFX-008
- [x] prefixes are not copied into the rules: template gets the full IRI — PFX-002
- [x] undeclared, non-predefined prefix: value kept as is — PFX-009
- [x] colon followed by a space never ends a prefix — PFX-010
- [x] other schemes kept: `urn:isbn:…`, `mailto:…` — PFX-011; declared prefix `urn` makes it a prefixed name — PFX-012
- [x] `\:` keeps the colon — see EXPR-005
