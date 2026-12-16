# Extensions

Spec: <https://w3id.org/kg-construct/yarrrml/spec#extensions>

The spec gives the RML of only some extensions; the others have no cases yet (see todo.csv).

### Remote files (`#remote-files`)
- [ ] `type: remotefile`; implicit for an `http://…` access — RML not given by the spec

### Reference formulations
- [ ] `css3`; `sparqlcsv` — RML not given by the spec

### SPARQL endpoints (`#sparql-endpoints`)
- [ ] source `type: sparql` with query as iterator — RML not given by the spec
- [x] target `type: sparql` — EXT-001, `type: sd` — EXT-002

### Web of Things (`#web-of-things`)
- [x] `type: wot`, `contentType`, `operationType: read`, `security: none` — EXT-003
- [x] `security` as a YAML sequence (`[{type: none}]`) — EXT-004
- [x] `operationType: write` — EXT-005
- [x] local names `wot_N`, `propertyAffordance_N` in document order — EXT-006
- [ ] `security` `type: apikey` (`in`, `name`, `value`) — RML not given by the spec

### Authors (`#authors`)
- [x] YAML mapping `name`, `email`, `website` — EXT-007
- [x] string `name <email> (website)` — EXT-008; without email — EXT-009; without website — EXT-010
- [x] WebID — EXT-011
- [x] one author without a YAML sequence — EXT-012
- [x] short keys `author` — EXT-013, `a` — EXT-014
- [x] rules as `void:Dataset` `<#rules>` with the authors as `dcterms:contributor` — EXT-007…EXT-014

Other extensions (HTTP request access, dynamic targets, IncRML/LDES) have their own specifications: out of scope.
