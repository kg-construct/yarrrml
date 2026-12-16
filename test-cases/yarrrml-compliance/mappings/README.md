# Mappings

Spec: <https://w3id.org/kg-construct/yarrrml/spec#mappings>

- [x] several mappings — MAP-001; short keys `mapping`, `m` — see [shortcuts](../shortcuts/)
- [x] mapping without sources: constants, triples generated once — MAP-002
- [x] mapping without sources that uses references: warning — MAP-003

### Keys (`#mapping-keys`)
- [x] short keys `source`, `subject`/`s`, `predicateobject`/`po`, `graph`/`g`, `condition`/`c` — SC-003…SC-023
- [x] `base` — BASE-002

### Data sources (`#mapping-sources`)
- [x] inline source long form — MAP-006; short form — DS-033…DS-035; source name — DS-001
- [x] sequence of names — MAP-004; mix of names and inline sources — MAP-005; one triples map per source — BASE-007

### Subjects (`#subjects`)
- [x] expression — every case; YAML mapping with `value` — SUBJ-001; `type: iri` — SUBJ-002
- [x] several subjects: one triples map per subject — BASE-008
- [x] `type: blank` with `value` — SUBJ-003, without — SUBJ-004; `~blank` — SUBJ-008; constant value: error — SUBJ-007
- [x] no `subjects` — SUBJ-005; `subjects: null` — SUBJ-006
- [x] function on a subject — FN-005

### Predicates and objects (`#predicates-and-objects`)
- [x] long form `predicates`/`objects` — PO-001; several predicates and objects — PO-002; several combinations — PO-003
- [x] object literal by default, explicit `rml:Literal` for a template — PO-004
- [x] `~iri` — PO-005, `type: iri` — PO-006, `~blank` — PO-007, `type: blank` without value — PO-008; `~blank` with a constant value: error — PO-024
- [x] other IRI term types: `type: unsafeiri` — PO-029, `~unsafeiri` — PO-030, `type: uri` — PO-031, `~uri` — PO-032, `type: unsafeuri` — PO-033, `~unsafeuri` — PO-034
- [x] object of `rdf:type` is an IRI: `a` — PO-009, `rdf:type` — PO-010, other prefix — PO-011, full IRI — PO-012
- [x] `~literal` — PO-013, `type: literal` — PO-014 on the object of `rdf:type`
- [x] YAML numbers and booleans: integer — PO-015, fraction — PO-016, boolean — PO-017, quoted — PO-018, long form — PO-019
- [ ] exponent (`1e3`): lexical form not defined (todo.csv)
- [x] `"1.5"` with `xsd:decimal` — PO-020
- [x] `inversepredicates` — PO-021 (and BASE-010); literal object: error — PO-022; blank-node subject with value — PO-023
- [x] inverse predicate in a mapping whose subjects are blank nodes without a value (no subjects): error — PO-028

### Datatypes (`#datatypes`)
- [x] `datatype` — DT-001; `[p, o, datatype]` — DT-002; object `[o, datatype]` — DT-003
- [x] two objects with their own datatype — DT-004; datatype from an expression — DT-005; full IRI — DT-006

### Languages (`#languages`)
- [x] `language` — LANG-001; `~lang` — LANG-002; from an expression — LANG-003; `rdf:langString` + language — LANG-004

### Joins between mappings (`#joins`)
- [x] join condition `[child, parent]` — JOIN-003; several join conditions — JOIN-004
- [x] `mapping` with a sequence of names — JOIN-005
- [x] no condition: natural join — JOIN-006
- [x] with `inversepredicates` (join swapped) — JOIN-007
- [x] several sources on both sides: Cartesian product — JOIN-008
- [x] errors: the long form `function: equal` with `str1`/`str2` (left out of the spec) — JOIN-001; three expressions — JOIN-009;
  other function than `equal` — JOIN-010
- [x] `[a, b]` on an object without `mapping` is an `equal` condition, not a join condition — see COND-008

### Graphs (`#graphs`)
- [x] on a mapping — GRAPH-001; on a predicate-object — GRAPH-002; both — GRAPH-003
- [x] several graphs — GRAPH-004; graph from an expression — GRAPH-005
- [x] `defaultGraph` with a named graph — GRAPH-006, GRAPH-007
- [x] YAML mapping with `value` — GRAPH-014; function — FN-016
- [x] blank-node graph name from a value: `~blank` — GRAPH-008, `type: blank` with `value` — GRAPH-009
- [x] new blank-node graph name per record: `type: blank` without a value — GRAPH-010, `null` — GRAPH-011, `graphs` without a value — GRAPH-012, `null` in a YAML sequence — GRAPH-013
- [x] blank-node graph name with a constant value: error — GRAPH-015

### Collections and containers (`#collections-and-containers`)
- [x] `gatherAs`: `list` — COLL-001, `bag` — COLL-002, `seq` — COLL-003, `alt` — COLL-004
- [x] one member — COLL-005; nested collections — COLL-006
- [ ] members referring to other mappings
- [x] members `~iri` — COLL-007; template members are literals — COLL-008
- [x] `strategy`: `cartesianProduct` — COLL-009, `append` — COLL-010
- [x] `empty: true` — COLL-011
- [x] IRI with `value` — COLL-012; blank node from `value` — COLL-013
- [x] collection as subject — COLL-014
- [x] shortcuts `list:` — COLL-015, `bag:` — COLL-016, `seq:` — COLL-017, `alt:` — COLL-018

### Targets (`#targets-0`)
- [x] on subjects — BASE-012; predicates — TERMT-001; objects — TERMT-002; graphs — TERMT-003; datatypes — TERMT-004; languages — TERMT-005
- [x] inline long form — TERMT-006; inline short form — TERMT-007; several — TERMT-008; name and inline — TERMT-009
- [x] YAML sequence of strings without `~` that are no names: one target in the short form — TERMT-011; with `~`: several targets — TERMT-012
- [x] undefined target: error — TERMT-010

### Not checked by BURP
- MAP-002: BURP needs a logical source in every triples map (RML Core does not).
- GRAPH-004, GRAPH-007, GRAPH-013: RML Core shapes allow one graph map (see todo.csv).
