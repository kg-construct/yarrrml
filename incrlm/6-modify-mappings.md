# Modifying the original mappings

It is possible to act differently on different changes.
For example, changes could be written to a specific named graph,
or another target.
Or certain `predicateObject` mappings would not be executed for certain
changes.
This chapter descripbes the possibilities.

Modifications in the original mappings can be specified with the
`mappingAdd` and `mappingRemove` sub-keys of `changeDetection`.

## Example: modifying source mappings

Suppose we process a stream of messages like these:

```json
{
  "create": [{"fruit": "apple", "colour": "green"}, {"fruit": "orange", "colour": "orange"}],
  "update": [],
  "delete": []
}
```
```json
{
  "create": [{"fruit": "mellon", "colour": "yellow"}],
  "update": [{"fruit": "apple", "colour": "red"}],
  "delete": []
}
```
```json
{
  "create": [{"fruit": "pear", "colour": "green"}],
  "update": [],
  "delete": [{"fruit": "apple"}, {"fruit": "mellon"}]
}
```

All changes are explicitly advertised in separate JSON keys for every type
of change (what a coincidence!).

One way of specifying this in YARRRML is by removing the
original source(s) and add different sources
since they have a different iterator:

```yaml
# Different iterators, so different sources:
sources:
  create-source: [message.json~jsonpath, $.create.*]
  update-source: [message.json~jsonpath, $.update.*]
  delete-source: [message.json~jsonpath, $.delete.*]

mappings:

  s: http://fruit.org/$(fruit)

  po:
    - [ex:colour, $(colour)]

  changeDetection:
    create:
      explicit: true
      mappingAdd:
        sources: create-source
      mappingRemove:
        sources: []
    update:
      explicit: true
      mappingAdd:
        sources: update-source
      mappingRemove:
        sources: []
    update:
      explicit: true
      mappingAdd:
        sources: delete-source
      mappingRemove:
        sources: []
```

A more concise way achieving the same result
is "updating" the iterator from the source mapping:

```yaml
mappings:

  # This source will be updated by the operations:
  sources: [message.json~jsonpath, $.*]
  s: http://fruit.org/$(fruit)
  po:
    - [ex:colour, $(colour)]

  changeDetection:
    create:
      explicit: true
      mappingAdd:
        sources:
          - iterator: $.create.*
    update:
      explicit: true
      mappingAdd:
        sources:
          - iterator: $.update.*
    create:
      explicit: true
      mappingAdd:
        sources:
          - iterator: $.delete.*
```

## Adding and removing mappings

This is what can be done with `mappingAdd` and `mappingRemove`:

* Add a new source for this operation:
  ```yaml
  changeDetection:
    create:
      mappingAdd:
        # Adds a new source when processing this `create`
        sources: reference-to-a-new-source
  ```
  ```yaml
  changeDetection:
    create:
      mappingAdd:
        # Adds a new source when processing this `create`, this time with
        # an inline source definition
        sources:
          - [data.json~jsonpath, $.*]
  ```
* Change the original source for this operator can be done by omitting
  the `access` key at `mappingAdd/sources` level:
  ```yaml
  changeDetection:
    create:
      mappingAdd:
        # Updates the original source with a new iterator:
        sources:
          - iterator: $.*
  ```
  The same can be done for all other sub-keys of `sources`, such as
  `delimiter`, `query`, `encoding`, etc.
* Remove all sources:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        sources: []
  ```
* Remove certain references to sources:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        sources:
          - reference-to-a-source
  ```
* Remove certain keys from the original sources
(in this case `compression` and `delimiter`):
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        sources:
          - compression
          - delimiter
  ```
* Remove certain keys from the original sources and all graphs:
(in this case `compression` and `delimiter`):
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        sources:
          - compression
          - delimiter
        graphs:
  ```
* Remove all predicate-object mappings:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        predicateobjects: []
  ```
  or
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        po: []
  ```
* Remove a specific predicate-object mapping:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        po: [["ex:pressure", "$(pressure)"]]
  ```
* Remove a specific subject mapping:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        subjects: ex:sensor/$(sensor)
  ```
* Remove all targets from all subjects:
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        subjects:
          targets: []
  ```
* Remove all targets from all subjects *and* remove a specific subject
  ```yaml
  changeDetection:
    create:
      mappingRemove:
        subjects:
          - ex:sensor/$(id)  # specific subject
          - targets: []      # all targets
  ```

**Not possible yet**:
* Remove all po mappings with a given predicate or a given object.
* Remove/add graphs from/to PO mappings.
* Remove/add data types from/to PO mappings.
* Add/remove inverse predicates
* Remove sub-keys of targets, e.g. `compression`.

## How the modifications are applied

For every operation, the original mapping is copied, and then modified:

* `mappingRemove` is applied first, then `mappingAdd`.
* In `mappingRemove`, the empty list `[]` removes all values of that key (all sources, all subjects, ...);
  the name of a source or graph removes that source or graph;
  and the name of a key (such as `compression`) removes that key from every source or graph.
  A subject collection with only `targets` (`subjects: [{targets: ...}]`) removes the targets of all subjects.
* In `mappingAdd`, a collection without an identifier (without `value`, `function`, or `access`)
  is merged into every source, subject, or graph of the mapping, such as `sources: [{compression: gzip}]`;
  anything else is added.
* A `delete` operation without predicate-object mappings in `mappingAdd` keeps only the predicate-object mappings with `rdf:type`
  of the original mapping.

The mappings that inverse predicates add (see the YARRRML specification) do not get the change detection of their mapping.
