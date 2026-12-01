# YARRRML compliance

Test cases for every key, short key and syntax form of the YARRRML spec,
branch [`yarrrml-kgc`](https://github.com/RMLio/yarrrml-spec/tree/yarrrml-kgc) (`standard.html`).
One folder per spec section; each folder's README is the checklist of what to test.
This is the atomic version: every case tests one feature with one value. The grouped versions,
[yarrrml-compliance-bis/](../yarrrml-compliance-bis/) and [yarrrml-compliance-ter/](../yarrrml-compliance-ter/), are generated
from it; [compliance-versions.md](../compliance-versions.md) compares the three.

| Spec section | Folder |
| --- | --- |
| Expressions | [expressions/](expressions/) |
| Base IRI | [base-iri/](base-iri/) |
| Prefixes and namespaces | [prefixes-and-namespaces/](prefixes-and-namespaces/) |
| Data sources (incl. Views) | [data-sources/](data-sources/) |
| Targets | [targets/](targets/) |
| Mappings | [mappings/](mappings/) |
| Functions | [functions/](functions/) |
| Conditions | [conditions/](conditions/) |
| Shortcuts | [shortcuts/](shortcuts/) |
| Conformance and errors | [conformance-and-errors/](conformance-and-errors/) |
| Extensions | [extensions/](extensions/) |

Not covered (no normative content yet): Terminology, Grammar, Interpreting YARRRML as RML.

## Test cases

One folder per case, `<SECTION>-<NNN>`, inside the section folder:

```
yarrrml-compliance/<section>/<SECTION>-<NNN>/
  mapping.yml     YARRRML: the smallest document that shows the feature
  mapping.ttl     expected RML (valid cases only)
  data.csv, ...   input data (valid cases only; also for error cases when the error is not about the data)
  output.nq       expected RDF, N-Quads (valid cases only)
  README.md       title, description, spec anchor, **Error expected?**, **Warning expected?**
```

Every syntax form gets a valid case and, where the spec restricts it, an error case (the processor must reject
the document: no `mapping.ttl`, no `output.nq`) or a warning case (rules still generated).

### Conventions

- **Smallest YARRRML**: one CSV source (`data.csv~csv`) unless the feature needs another format;
  predefined prefixes only (`foaf`, `rdf`, ...), so no `prefixes` key unless it is the topic;
  `po: [[a, foaf:Person]]` when a case needs a triple but the predicate-object is not the topic.
- **Expected RML** uses `http://w3id.org/rml/` and **none of the shortcuts of the RML specs**: the constant shortcuts
  `rml:subject`, `rml:predicate`, `rml:object`, `rml:graph`, `rml:datatype`, `rml:language` and the reference shortcuts
  `rml:child`, `rml:parent` (RML Core), and `rml:function`, `rml:parameter`, `rml:return`, `rml:inputValue` (RML-FNML) are
  written as the expression maps they stand for; `rml:class` as a predicate-object map with `rdf:type`.
  Rules are named as the spec says (`<#person>`, `<#person_0>`, ...), relative unless the case sets `ruleBase`.
- **Comparison** (see [tools/rml_compare.py](../tools/rml_compare.py)): generated and expected RML are both normalized,
  then compared as graphs: shortcuts expanded, inferable `rdf:type`s dropped, RML default term types made explicit,
  defaults of RML-IO and RML-CC dropped, and shared blank nodes (one logical source for two triples maps) treated as copies.
- **Expected output**: N-Quads; relative IRIs resolve against the processor's default base IRI `http://example.com/`.

### Checking the cases

[tools/check_cases.py](../tools/check_cases.py) checks every case: README fields, no shortcuts in `mapping.ttl`,
and that [BURP](https://github.com/kg-construct/BURP) running `mapping.ttl` on the input gives `output.nq`.
That catches a wrong expected RML or a wrong expected output. Cases with a feature that BURP does not implement are listed in
[tools/burp-limitations.csv](../tools/burp-limitations.csv); cases without `output.nq` (databases, Web APIs, SPARQL endpoints) are not run. With `--parser`, it also reports where
YARRRML-Parser disagrees (information only: the parser may lag behind the spec).

```sh
python tools/check_cases.py --burp <burp.jar> [--parser <yarrrml-parser dir>] yarrrml-compliance
```
