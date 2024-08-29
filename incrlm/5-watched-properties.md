# watchedProperties

Implicit changes sometimes require monitoring certain properties or
attributes of the data that are *not* used for subject IRI generation.

For example, consider this initial dataset:

| sensorID | temperature |
|----------|-------------|
| 1        | 15.1        |
| 2        | 14.9        |

We'd map this in YARRRML as an implicit create because an update would
would use the same sensor IDs.

```yaml
mapping:
  temperatures:
    subjects: https://thermometer.net/sensor_$(sensorID)
    po:
      - [ex:temperature, $(temperature)]
    changeDetection:
      create:
        explicit: false
```

Next we get an update of this data set:

| sensorID | temperature |
|----------|-------------|
| 1        | 17          |
| 2        | 14.9        |

Notice that sensor 1 changes its reading while sensor 2 stays the same.
We want to capture the change in sensor 1's value.

We'd map this in YARRRML as an implicit update:

```yaml
mapping:
  temperatures:
    subjects: https://thermometer.net/sensor_$(sensorID)
    po:
      - [ex:temperature, $(temperature)]
    changeDetection:
      update:
      create:
        explicit: false
      update:
        explicit: false
```
This is not enough though; the result of this mapping would not generate triples:
the `sensorID`s remain the same, so no change is detected in the subject IRI.

To fix this, a `watchedProperties` key can be added: we can specify to
monitor `temperature` for changes:

```yaml
mapping:
  temperatures:
    subjects: https://thermometer.net/sensor_$(sensorID)
    po:
      - [ex:temperature, $(temperature)]
    changeDetection:
      update:
      create:
        explicit: false
      update:
        explicit: false
        watchedProperties: [$(temperature)]
```

When processing the updated dataset the temperature change of sensor 1
will be detected and a new triple will be generated.
