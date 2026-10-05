## Dynamic targets

<dfn>Dynamic targets</dfn> generate [targets](https://w3id.org/imec/rml/yarrrml/spec/#targets) based on data of a [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources), referred to in this specification as <dfn>generated targets</dfn>. 
[=Dynamic targets=] are defined in the `targets` collections at the root of a [[YARRRML]] document. 
To describe a [=dynamic target=], [[YARRRML]] is extended with following keys for [targets](https://w3id.org/imec/rml/yarrrml/spec/#targets): 

<dl>
  <dt><dfn>source</dfn></dt>
  <dd>The unique key of a <a href="https://w3id.org/imec/rml/yarrrml/spec/#data-sources">source</a>, defined in the `sources` collection.<br />
    Datatype: `string`.<br />
  </dd>

  <dt><dfn>id</dfn></dt>
  <dd>A <a href="https://w3id.org/imec/rml/yarrrml/spec/#template">template</a> generating identifiers for the [=generated targets=] with data of the <a ref="#dfn-source">source</a> of the [=dynamic target=].<br />
    Datatype: <a href="https://w3id.org/imec/rml/yarrrml/spec/#template">template</a>.<br />
  </dd>
</dl>

Every target with the key `source` (or `sources`, with one source) is a *[=dynamic target=]*. 
A [=dynamic target=] can be used on subjects, predicates, and objects, also in a list of targets of a term; its type can be any target type, such as `localfile` (the default) or `sparql`. 
The value of the other keys of [=dynamic target=] are (dynamic) [templates](https://w3id.org/imec/rml/yarrrml/spec/#template) instead of (static) strings. 
These [templates](https://w3id.org/imec/rml/yarrrml/spec/#template) MAY contain references to data in the [=source=] of the mapping where the [=dynamic target=] is used. 
The [mapping](https://w3id.org/imec/rml/yarrrml/spec/#mappings) exporting its triples to the [=generated targets=], refers to these [=generated targets=] by the [`id`](#dfn-id) of those [=generated targets=]. For this purposing, this specification allows [templates](https://w3id.org/imec/rml/yarrrml/spec/#template) as values for the `targets` key within a [mapping](https://w3id.org/imec/rml/yarrrml/spec/#mappings). 
The mapping generates the [identifiers](#dfn-id)  for those [targets](https://w3id.org/imec/rml/yarrrml/spec/#targets) using its own [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources), which is not necessarily the same [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources) as [=source=] of the [=dynamic target=]. 

If a [mapping](https://w3id.org/imec/rml/yarrrml/spec/#mappings) and a [=dynamic target=] have the same [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources), this [mapping](https://w3id.org/imec/rml/yarrrml/spec/#mappings) MAY refer to the [=generated targets=] by the unique key of that dynamic target.
If a [=dynamic target=] is only used in [mappings](https://w3id.org/imec/rml/yarrrml/spec/#mappings) with the same source as this [=dynamic targets=], the key [`id`](#dfn-id) is optional for this [=dynamic target=]. 

