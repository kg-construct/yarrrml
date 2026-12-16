## Interpreting YARRRML as RML

The [RML mapping graph](https://w3id.org/rml/core/spec#dfn-mapping-graph) of a YARRRML document is an RDF graph containing the RML rules obtained by interpreting that document according to this specification.

The RML mapping graph is determined by the following algorithm. YARRRML processors MAY employ alternative implementations, provided that the resulting RML rules are semantically equivalent to those obtained by this algorithm.

| Role | Name | Description |
|---|---|---|
| Input | **yarrrml** | A YARRRML document without the errors of [Conformance and errors](#conformance-and-errors) |
| Output | **rml** | The resulting RML mapping graph |

Let **rml** be an empty RDF graph.

Apply the following steps:

1. Expand the [shortcuts](#shortcuts) of **yarrrml** in their respective contexts. Apply the defaults specified for each construct.
2. Interpret all [sources](#data-sources) and [targets](#targets) defined outside the [`mappings`](#mappings) key of **yarrrml** and add their corresponding RML descriptions to **rml**. A source with several values of `access` is one source per value, in their order.
3. For each **mapping** declared under the [`mappings`](#mappings) key of **yarrrml**, generate its triples maps as described below.
4. Return **rml**.

Rule identifiers MUST be assigned according to [IRIs of the generated rules](#base-iri-rules). Expressions and prefixes MUST be interpreted according to [Expressions](#expressions) and [Prefixes and namespaces](#prefixes-and-namespaces), respectively.

[Extensions](#extensions), such as [authors](#authors), add to **rml** as their own sections describe.

### Generating the Triples Maps of a Mapping

Let:

- **sources** be the [sources](#mapping-sources) of **mapping**, where a source with several values of `access`, also one given by its name, is one source per value, in their order.
- **subjects** be the [subjects](#subjects) of **mapping**.
- **base** be the value of `base` in **mapping**, if specified, or otherwise the value of `base` in **yarrrml**, if specified, according to [Base IRI of the mappings](#base-iri-mappings).

If the subjects of **mapping** are omitted or `null`, let **subjects** contain one description of a [blank node](https://w3id.org/rml/core/spec#dfn-blank-node) subject without a value.

For each **source** in **sources**, in order, or once without a source if **mapping** has none, and for each **subject** in **subjects**, in order, apply the following steps:

1. Create a [triples map](https://w3id.org/rml/core/spec#dfn-triples-map) **tm** in **rml**.
2. Associate **tm** with the [abstract logical source](https://w3id.org/rml/core/spec#dfn-abstract-logical-source) [generated](#generating-a-logical-source) from **source** and with **base**, where specified.
3. [Generate](#generating-a-term-map) the [subject map](https://w3id.org/rml/core/spec#dfn-subject-map) of **tm** from **subject**.
4. For each [graph](#graphs) of **mapping**, [generate](#generating-a-term-map) a [graph map](https://w3id.org/rml/core/spec#dfn-graph-maps) and associate it with the subject map of **tm**.
5. For each [predicate-object combination](#predicates-and-objects) **combination** of **mapping**, apply the following steps.
   1. Create a [predicate-object map](https://w3id.org/rml/core/spec#dfn-predicate-object-map) **pom** for **tm**.
   2. For each predicate of **combination**, [generate](#generating-a-term-map) a [predicate map](https://w3id.org/rml/core/spec#dfn-predicate-map) and associate it with **pom**.
   3. For each object of **combination**, apply the following steps.
      1. If the object [refers to another mapping](#joins), [generate](#generating-referencing-object-maps) its [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) and associate each with **pom**.
      2. Otherwise, [generate](#generating-a-term-map) an [object map](https://w3id.org/rml/core/spec#dfn-object-map) and associate it with **pom**.
   4. For each [graph](#graphs) of **combination**, [generate](#generating-a-term-map) a [graph map](https://w3id.org/rml/core/spec#dfn-graph-maps) and associate it with **pom**.

Then, [generate the triples maps for the inverse predicates](#generating-the-triples-maps-for-inverse-predicates) of **mapping**.

### Generating the Triples Maps for Inverse Predicates

For each [predicate-object combination](#predicates-and-objects) **combination** of **mapping** with inverse predicates, in order, and for each **object** of **combination**, in order, [generate the triples maps](#generating-the-triples-maps-of-a-mapping) of one more mapping.

If **object** [refers to another mapping](#joins) **other**, that mapping has:

- the sources, the subjects, the `base`, and the conditions of **other**, and the graphs of **mapping**;
- one predicate-object combination, with the inverse predicates of **combination** as its predicates, an object that refers to **mapping** with the [join conditions](#joins) of **object**, if any, with the child and the parent swapped, and the graphs of **combination**.

Otherwise, that mapping has:

- the sources, the `base`, and the graphs of **mapping**;
- the conditions of **mapping**, of **combination**, and of **object**;
- as its subject, **object** without its datatype, language, and conditions;
- one predicate-object combination, with the inverse predicates of **combination** as its predicates, the subjects of **mapping** as its objects, and the graphs of **combination**.

The subject and the objects of that mapping keep the [term type](#term-types) that they have in **mapping**.

### Generating a Logical Source

A source or view with a name is generated once, and its name gives the same [abstract logical source](https://w3id.org/rml/core/spec#dfn-abstract-logical-source) everywhere.

To generate the [abstract logical source](https://w3id.org/rml/core/spec#dfn-abstract-logical-source) of a [data source](#data-sources), apply the following steps.

1. If it has no `viewOn` key, generate a [logical source](https://w3id.org/rml/core/spec#dfn-logical-source) from its [keys](#data-sources) and return it.
2. Otherwise, generate a [logical view](https://w3id.org/rml/lv/spec#dfn-logical-view) as follows, and return it.
   1. Create a logical view.
   2. [Generate](#generating-a-logical-source) the abstract logical source of the value of `viewOn`, and associate it with the logical view as the [source it is on](https://w3id.org/rml/lv/spec#logicalviews).
   3. For each [field](#view-fields), in order, generate a [field](https://w3id.org/rml/lv/spec#dfn-field) and associate it with the logical view:
      - with a `value`, an [expression field](https://w3id.org/rml/lv/spec#dfn-expression-field) with the expression map of that value;
      - otherwise, an [iterable field](https://w3id.org/rml/lv/spec#dfn-iterable-field) with its `iterator` and `referenceFormulation`;
      - in both cases, recursively generate its [nested fields](https://w3id.org/rml/lv/spec#fieldparents).
   4. For each [join](#view-joins), in order, generate a [left join](https://w3id.org/rml/lv/spec#dfn-left-join) or an [inner join](https://w3id.org/rml/lv/spec#dfn-inner-join), and associate it with the logical view:
      1. [Generate](#generating-a-logical-source) the logical view of `parent`, and associate it as the [parent logical view](https://w3id.org/rml/lv/spec#dfn-parent-logical-view).
      2. Associate each [join condition](https://w3id.org/rml/core/spec#dfn-join-condition) of `condition`.
      3. Generate each field of `fields`, as in step 2.iii, and associate it with the join.
   5. Associate each [annotation](#view-annotations) under `annotations` with the logical view as a [structural annotation](https://w3id.org/rml/lv/spec#dfn-structural-annotations).

### Generating a Term Map

To generate a [term map](https://w3id.org/rml/core/spec#dfn-term-map) from a YARRRML value at a given position in **yarrrml**, apply the following steps.

1. Determine the applicable [term type](#term-types).
2. Generate the [term map](https://w3id.org/rml/core/spec#dfn-term-map) according to the form of the YARRRML value.
   - For a [function](#functions), generate a [function execution](https://w3id.org/rml/fnml/spec#dfn-function-execution) with the function and, for each parameter, its name and a term map recursively [generated](#generating-a-term-map) from its value. Associate it with the term map, with the `return` of the function, if any.
   - For a [collection or container](#collections-and-containers), generate a [gather map](https://w3id.org/rml/cc/spec#gathermapidentification) as follows.
     1. Process each member in order.
        1. If the member [refers to another mapping](#joins), [generate](#generating-referencing-object-maps) its [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) and append them to the member list in the order returned.
        2. Otherwise, recursively [generate](#generating-a-term-map) a term map for the member and append it to the member list.
     2. Associate the [member list](https://w3id.org/rml/cc/spec#rml-gather), the [kind](https://w3id.org/rml/cc/spec#rml-gatheras), the [strategy](https://w3id.org/rml/cc/spec#strategyclass), and whether an [empty collection or container](https://w3id.org/rml/cc/spec#rml-allowemptylistandcontainer) is generated with the gather map.
   - Otherwise, if an [expression](#expressions) is present, generate the corresponding [constant-valued](https://w3id.org/rml/core/spec#dfn-constant-valued-expression-map), [reference-valued](https://w3id.org/rml/core/spec#dfn-reference-valued-expression-map), or [template-valued](https://w3id.org/rml/core/spec#dfn-template-valued-expression-map) expression map.
3. Associate with the term map:
   - its [term type](https://w3id.org/rml/core/spec#dfn-term-type);
   - for an object, its [datatype](#datatypes) or [language](#languages): a [datatype map](https://w3id.org/rml/core/spec#dfn-datatype-map) or [language map](https://w3id.org/rml/core/spec#dfn-language-map) [generated](#generating-a-term-map) from the value;
   - its [targets](#mapping-targets);
   - its [conditions](#conditions): for a subject map, those of the mapping; for a predicate map, those of its predicate-object combination; for an object map, those of the object.
4. Return the resulting term map.

### Generating Referencing Object Maps

To generate [referencing object maps](https://w3id.org/rml/core/spec#dfn-referencing-object-map) from an object with a [`mapping` key](#joins), apply the following steps.

1. For each mapping named by `mapping`, in order, determine the IRIs of its triples maps from its sources and subjects according to [IRIs of the generated rules](#base-iri-rules).
2. For each IRI in that order, create a referencing object map whose [parent triples map](https://w3id.org/rml/core/spec#dfn-parent-triples-map) is identified by that IRI. Associate the [join conditions](#joins) of the object with the referencing object map, if any.
3. Return the referencing object maps in the order in which they were created.
