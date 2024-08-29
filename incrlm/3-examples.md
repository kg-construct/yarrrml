# Examples of explicit / implicit operation

Here are some brief examples.

```yaml
# explicit create with default options
create:
  explicit: true
```
```yaml
# implicit create with default options
create:
  explicit: false
```
```yaml
# explicit create with a specific data source
create:
  explicit: true
  mappingRemove:
    sources: []
  mappingAdd:
    sources: create-source
```
```yaml
# implicit update with properties to watch for change.
# Results in using the default `implicitUpdate` IDLab function
# to check the properties.
update:
  explicit: false
  watchedProperties: [$(temperature)]
```
```yaml
# Custom change detection can be accomplished by just using
# functions at subjects level without specifying changeDetection.
mappings:
  general-mapping:
    subjects:
      - function: idlab-fn:implicitUpdate
        parameters:
          - [idlab-fn:watchedProperty, $(temperature)]
```
