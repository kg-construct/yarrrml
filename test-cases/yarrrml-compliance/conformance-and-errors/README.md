# Conformance and errors

Spec: <https://w3id.org/kg-construct/yarrrml/spec#conformance-and-errors>

Error and warning cases live next to the feature they break; this list maps every error and warning of the spec to its case.
A YARRRML processor only checks the YARRRML document: whether the generated RML rules are valid is checked by the RML
processor, so no case expects a YARRRML error for invalid RML.

Errors (processor SHOULD reject):
- [x] undefined source — DS-032 / target — TERMT-010; object that refers to an undefined mapping — MAP-007
- [x] mapping without content — MAP-008 (`person:`), MAP-009 (`person: {}`)
- [x] target without a valid type — TGT-003
- [x] required key without a value (target `access`) — CONF-001; missing `access` — DS-003, TGT-004
- [x] unknown compression — DS-030, TGT-032
- [x] join condition that is not a `[child, parent]` pair — JOIN-010, JOIN-001 (long form), JOIN-009 (three expressions)
- [x] inverse predicate with a literal object — PO-022
- [x] inverse predicate with a subject, object, or graph that is a blank node, a collection, or a container without a value — PO-028 (subject), PO-035 (object), PO-036 (collection), GRAPH-017 (graph)
- [x] condition on a mapping or a predicate-object combination with inverse predicates and an object that refers to another mapping — COND-011; a graph or an inverse predicate there that is not a constant — GRAPH-016, PO-037
- [x] annotation errors — VIEW-026…VIEW-034
- [x] view without fields — VIEW-004; view on a source with several values of `access` — VIEW-036 (named), VIEW-037 (inline); `viewOn` with a YAML sequence of several sources — VIEW-038; join without fields — VIEW-017; field with neither value nor nested fields — VIEW-012; join field without value — VIEW-019 or with nested fields — VIEW-018
- [x] reference formulation neither given nor derivable — DS-014, DS-015; `access` values with different reference formulations — DS-005
- [x] non-alphanumeric field name — VIEW-011
- [x] value the spec does not allow (`type: x` on a term) — CONF-002; a join condition in the long form — JOIN-001; with three expressions — JOIN-009
- [x] blank node with a constant value — SUBJ-007, PO-024, GRAPH-015
- [x] other errors in their sections: relative `base`/`ruleBase` — BASE-004…BASE-006; two rules with the same local name — BASE-016; prefix name ending in `.` — PFX-007; empty prefix name — PFX-013; value without `~` that is not a source — DS-038, VIEW-005

Warnings (rules still generated):
- [x] document without `mappings` — CONF-003
- [x] mapping without a source that uses references — MAP-003
- [x] key together with its short key (last one used) — SC-027
- [x] YAML null in `nullValues` — DS-039
- [x] database type not in the table of `type` — DS-043
- [x] key that neither the spec nor an extension defines (the key is ignored) — CONF-004
- [ ] feature the generated rules cannot express — no example in the spec of such a feature
