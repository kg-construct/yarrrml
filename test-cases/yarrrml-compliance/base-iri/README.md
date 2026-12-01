# Base IRI

Spec: <https://w3id.org/yarrrml/spec#base-iri>

### Base IRI of the mappings (`#base-iri-mappings`)
- [x] `base` at the root — BASE-001
- [x] `base` on a mapping overrides the root `base` — BASE-002
- [x] no `base`: default base IRI of RML — BASE-003
- [x] relative IRI as value of `base`: error — BASE-004 (root), BASE-005 (mapping)

### IRIs of the generated rules (`#base-iri-rules`)
- [x] triples map local name = mapping key (`<#person>`) — BASE-003 (and every case)
- [x] several sources: `person_0`, `person_1` — BASE-007
- [x] several subjects: `person_0`, `person_1` — BASE-008
- [x] sources × subjects numbered sources first, then subjects per source — BASE-009
- [x] inverse predicates: `person_inverse_0` — BASE-010
- [ ] inverse predicates on several predicate-object combinations: numbering is ambiguous in the spec (do combinations without inverse predicates count?)
- [x] source under a key: `<#person-source>` — BASE-011
- [x] target under a key: `<#person-target>` — BASE-012
- [x] view under a key: `<#person-view>` — BASE-013
- [x] characters outside `iunreserved` percent-encoded as UTF-8 — BASE-014
- [x] non-ASCII letter (`ucschar`) not encoded — BASE-015
- [x] two rules with the same local name: error — BASE-016
- [x] `ruleBase`: `<#x>` resolved against it — BASE-017
- [x] fragment of `ruleBase` replaced (`…/rules#all` -> `…/rules#person`) — BASE-018
- [x] no `ruleBase`: rules written with relative IRIs, no `@base` — BASE-003
- [x] relative IRI as value of `ruleBase`: error — BASE-006
- [x] `base` and `ruleBase` do not affect each other — BASE-019
