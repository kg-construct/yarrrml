## Interpreting YARRRML as RML

The [RML mapping graph](https://w3id.org/rml/core/spec#dfn-mapping-graph) of a YARRRML document is an RDF graph containing the RML rules obtained by interpreting that document according to this specification.

The RML mapping graph is determined by the following algorithm. YARRRML processors MAY employ alternative implementations, provided that the resulting RML rules are semantically equivalent to those obtained by this algorithm.

| Input | Description |
|---|---|
| **document** | A YARRRML document |
| Output | Description |
| **mapping_graph** | The resulting RML mapping graph |

Let:

- **mapping_graph** be an empty RDF graph.
- **mappings** be the mappings declared in **document**.
- **triples_maps** be an association between each mapping and the triples maps generated from it.
- **pending_references** be an initially empty collection of references to other mappings.

Apply the following steps:

1. Interpret the shortcuts and default values of **document** according to [Shortcuts](#shortcuts).
2. Interpret the [data sources](#data-sources) according to the [logical source definition](https://w3id.org/rml/io/spec#defining-logical-sources), the [views](#views) according to the [logical view definition](https://w3id.org/rml/lv/spec#dfn-logical-view), and the [targets](#targets) according to the [logical target definition](https://w3id.org/rml/io/spec#defining-targets), adding their corresponding descriptions to **mapping_graph**.
3. For each [mapping](#mappings) **mapping** in **mappings**, generate its triples maps as described below.
4. Resolve each reference in **pending_references** as described below.
5. Return **mapping_graph**.

Rule identifiers MUST be assigned according to [IRIs of the generated rules](#base-iri-rules). Expressions and prefixes MUST be interpreted according to [Expressions](#expressions) and [Prefixes and namespaces](#prefixes-and-namespaces), respectively.

### Generating the Triples Maps of a Mapping

Let:

- **sources** be the [sources of **mapping**](#mapping-sources), after resolving source references and expanding multiple access values.
- **subjects** be the [subject descriptions](#subjects) of **mapping**.
- **base** be the value of `base` in **mapping**, if specified, or otherwise the value of `base` in **document**, if specified, according to [Base IRI of the mappings](#base-iri-mappings).

If **mapping** has no source, let **sources** contain one alternative without a source. If its subjects are omitted or `null`, let **subjects** contain one description of a blank node subject without a value.

For each combination ⟨**source**, **subject**⟩ in **sources** × **subjects**, apply the following steps:

1. Create a [triples map](https://w3id.org/rml/core/spec#dfn-triples-map) **tm** in **mapping_graph** and associate it with **mapping** in **triples_maps**.
2. If **source** is present, associate its [logical source](https://w3id.org/rml/io/spec#defining-logical-sources) with **tm** using `rml:logicalSource`, as described in [Data sources](#data-sources).
3. If **base** is specified, associate it with **tm** using `rml:baseIRI`.
4. Let **sm** be the [subject map](https://w3id.org/rml/core/spec#dfn-subject-map) obtained by interpreting **subject** in [subject context](#subjects).
5. Associate **sm** with **tm** using `rml:subjectMap`.
6. Interpret the [graphs](#graphs) of **mapping** in graph context and associate the resulting [graph maps](https://w3id.org/rml/core/spec#dfn-graph-maps) with **sm**.
7. Incorporate the conditions of **mapping** into **sm** according to the [Conditions](#conditions) and their [definition](https://w3id.org/rml/fnml/spec#conditions).
8. For each [predicate-object combination](#predicates-and-objects) **combination** of **mapping**:
   1. Create a [predicate-object map](https://w3id.org/rml/core/spec#dfn-predicate-object-map) **pom** and associate it with **tm** using `rml:predicateObjectMap`.
   2. Interpret each predicate of **combination** in [predicate context](#predicates-and-objects) and associate the resulting [predicate maps](https://w3id.org/rml/core/spec#dfn-predicate-map) with **pom**.
   3. Interpret each object of **combination** in its applicable [object context](#term-types) and associate the resulting [object maps](https://w3id.org/rml/core/spec#dfn-object-map) with **pom**. [References to other mappings](#joins) are recorded for subsequent resolution.
   4. Interpret the [graphs](#graphs) of **combination** in graph context and associate the resulting [graph maps](https://w3id.org/rml/core/spec#dfn-graph-maps) with **pom**.
   5. Incorporate the conditions of **combination** into its object maps according to the [Conditions](#conditions) and their [definition](https://w3id.org/rml/fnml/spec#conditions).

### Interpreting a Term Description

Term interpretation contributes the [term map](https://w3id.org/rml/core/spec#dfn-term-map) description of a term to **mapping_graph**.

| Input | Description |
|---|---|
| **description** | A YARRRML term description |
| **context** | The position in which the term occurs |
| Output | Description |
| **term_map** | The corresponding term map, or a reference deferred for subsequent resolution |

Apply the following steps:

1. If **description** [refers to another mapping](#joins):
   1. Record the referenced mapping names, join conditions, applicable properties, context, and attachment point in **pending_references**.
   2. Return the deferred reference.
2. Create a term map **term_map**.
3. Interpret **description** as follows:
   - **For a scalar [expression](#expressions):** associate its constant, reference, or template with **term_map**, as specified there.
   - **For a [function](#functions):** create and associate its [function execution](https://w3id.org/rml/fnml/spec#dfn-function-execution); associate the function and its inputs; recursively interpret each input value in function-input context; and associate the selected output, if specified.
   - **For a [collection or container](#collections-and-containers):** recursively interpret its members in collection-member context; associate their term maps as an ordered RDF list using [`rml:gather`](https://w3id.org/rml/cc/spec#rml-gather); associate their kind using [`rml:gatherAs`](https://w3id.org/rml/cc/spec#rml-gatheras); and incorporate their [strategy](https://w3id.org/rml/cc/spec#rml-strategy-0), [empty-value behavior](https://w3id.org/rml/cc/spec#rml-allowemptylistandcontainer), and identifying [expression map](https://w3id.org/rml/core/spec#dfn-expression-map) according to the specification and this section.
   - **For a [blank node](#term-types) description without a value:** create no value expression.
4. Determine and incorporate the applicable [term type](#term-types) according to **context** and any explicit type declaration.
5. Incorporate the [datatype](#datatypes), [language](#languages), [conditions](#conditions), and [logical targets](#term-targets), where applicable. Interpret their [expressions](#expressions) recursively where required.
6. Return **term_map**.

### Resolving References to Other Mappings

For each deferred reference **reference** in **pending_references**, apply the following steps:

1. Let **parents** be all triples maps associated in **triples_maps** with the mapping names specified by **reference**.
2. For each triples map **parent** in **parents**:
   1. Create a referencing object map **rom**.
   2. Associate **parent** with **rom** using `rml:parentTriplesMap`.
   3. Incorporate the join conditions of **reference** according to [Joins](#joins) and the [referencing object map](https://w3id.org/rml/core/spec#dfn-referencing-object-map).
   4. If no join condition is specified, apply the requirements for a natural join defined in that section.
   5. Incorporate the applicable properties recorded for **reference**.
   6. Associate **rom** at the recorded attachment point. For a [collection or container](#collections-and-containers) member, preserve its position in the member list.