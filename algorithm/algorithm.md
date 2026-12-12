## Interpreting YARRRML as RML

The [RML mapping graph](https://w3id.org/rml/core/spec#dfn-mapping-graph) of a YARRRML document is an RDF graph containing the RML rules obtained by interpreting that document according to this specification.

The RML mapping graph is determined by the following algorithm. YARRRML processors MAY employ alternative implementations, provided that the resulting RML rules are semantically equivalent to those obtained by this algorithm.

| Role | Name | Description |
|---|---|---|
| Input | **yarrrml** | A YARRRML document |
| Output | **rml** | The resulting RML mapping graph |

Let **rml** be an empty RDF graph.

Apply the following steps:

1. Expand the [shortcuts](#shortcuts) of **yarrrml** in their respective contexts. Apply the defaults specified for each construct.
2. Interpret all [data sources](#data-sources), [views](#views), and [targets](#targets) defined outside the [`mappings`](#mappings) key of **yarrrml** and add their corresponding RML descriptions to **rml**.
3. For each **mapping** declared under the [`mappings`](#mappings) key of **yarrrml**, generate its triples maps as described below.
4. Return **rml**.

Rule identifiers MUST be assigned according to [IRIs of the generated rules](#base-iri-rules). Expressions and prefixes MUST be interpreted according to [Expressions](#expressions) and [Prefixes and namespaces](#prefixes-and-namespaces), respectively.

### Generating the Triples Maps of a Mapping

Let:

- **sources** be the [sources](#mapping-sources) of **mapping**.
- **subjects** be the [subjects](#subjects) of **mapping**.
- **base** be the value of `base` in **mapping**, if specified, or otherwise the value of `base` in **yarrrml**, if specified, according to [Base IRI of the mappings](#base-iri-mappings).

If **mapping** has no source, let **sources** contain one alternative without a source. If its subjects are omitted or `null`, let **subjects** contain one description of a [blank node](https://w3id.org/rml/core/spec#dfn-blank-node) subject without a value.

For each **source** in **sources**, in order, and for each **subject** in **subjects**, in order, apply the following steps:

1. Create a [triples map](https://w3id.org/rml/core/spec#dfn-triples-map) **tm** in **rml**.
2. Associate **tm** with the [logical source](https://w3id.org/rml/core/spec#dfn-abstract-logical-source) corresponding to **source** and with **base**, where specified.
3. [Generate](#generating-a-term-map) the [subject map](https://w3id.org/rml/core/spec#dfn-subject-map) of **tm** from **subject**.
4. For each [graph](#graphs) of **mapping**, [generate](#generating-a-term-map) a [graph map](https://w3id.org/rml/core/spec#dfn-graph-maps) and associate it with the subject map of **tm**.
5. For each [predicate-object combination](#predicates-and-objects) **combination** of **mapping**, apply the following steps.
   1. Create a [predicate-object map](https://w3id.org/rml/core/spec#dfn-predicate-object-map) **pom** for **tm**.
   2. For each predicate of **combination**, [generate](#generating-a-term-map) a [predicate map](https://w3id.org/rml/core/spec#dfn-predicate-map) and associate it with **pom**.
   3. For each object of **combination**, apply the following steps.
      1. If the object [refers to another mapping](#joins), [generate](#generating-referencing-object-maps) its [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) and associate each with **pom**.
      2. Otherwise, [generate](#generating-a-term-map) an [object map](https://w3id.org/rml/core/spec#dfn-object-map) and associate it with **pom**.
   4. For each [graph](#graphs) of **combination**, [generate](#generating-a-term-map) a [graph map](https://w3id.org/rml/core/spec#dfn-graph-maps) and associate it with **pom**.

### Generating a Term Map

To generate a [term map](https://w3id.org/rml/core/spec#dfn-term-map) from a YARRRML value at a given position in **yarrrml**, apply the following steps.

1. Determine the applicable [term type](#term-types).
2. Generate the [term map](https://w3id.org/rml/core/spec#dfn-term-map) according to the form of the YARRRML value.
   - For a [function](#functions), recursively [generate](#generating-a-term-map) a term map for each input value.
   - For a [collection or container](#collections-and-containers), process each member in order.
     1. If the member [refers to another mapping](#joins), [generate](#generating-referencing-object-maps) its [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) and append them to the member list in the order returned.
     2. Otherwise, recursively [generate](#generating-a-term-map) a term map for the member and append it to the member list.
   - Otherwise, if an [expression](#expressions) is present, generate the corresponding [constant-valued](https://w3id.org/rml/core/spec#dfn-constant-valued-expression-map), [reference-valued](https://w3id.org/rml/core/spec#dfn-reference-valued-expression-map), or [template-valued](https://w3id.org/rml/core/spec#dfn-template-valued-expression-map).
3. Associate the applicable [datatype](#datatypes), [language](#languages), [conditions](#conditions), and [targets](#mapping-targets) with the term map according to the position of the value.
4. Return the resulting term map.

### Generating Referencing Object Maps

To generate [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) from an object with a [`mapping` key](#joins), apply the following steps.

1. For each mapping named by `mapping`, in order, determine the IRIs of its triples maps from its sources and subjects according to [IRIs of the generated rules](#base-iri-rules).
2. For each IRI in that order, create a referencing object map whose [parent triples map](https://w3id.org/rml/core/spec#dfn-parent-triples-map) is identified by that IRI. Associate the [join conditions](#joins) of the object with the referencing object map, if any.
3. Return the referencing object maps in the order in which they were created.
