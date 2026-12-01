# YARRRML compliance: atomic and grouped version

The YARRRML compliance cases exist in two versions, to choose from:

| | Atomic version | Grouped version |
| --- | --- | --- |
| Folder | [yarrrml-compliance/](../yarrrml-compliance/) | [yarrrml-compliance-bis/](./) (this folder) |
| Cases | 320 | 138 |
| One case tests | one feature with one value | the values of one feature, or the forms of one construct |
| Written | by hand | generated from the atomic version |
| Web page | `docs/yarrrml-compliance.html` | `docs/yarrrml-compliance-bis.html` |

## Atomic version: principles

- **One case, one feature, one value.** Every key, value, short key and syntax form of the spec has its own case:
  `compression: gzip` and `compression: zip` are two cases.
- **The smallest document.** Every case is the smallest YARRRML document that shows its feature: one CSV source,
  predefined prefixes, one mapping when possible.
- **A failure points at one feature.** When a processor fails a case, the case tells which feature and which value fail.
- **Every case is checked on its own.** BURP runs the expected RML of every case and must give its expected output,
  so every expected RML is checked separately.
- **Organized by spec section**, with a checklist per section (the README of each folder) that maps every item of
  the spec to its cases.

## Grouped version: principles

- **One case per feature.** The atomic cases that test the values of one feature (all compressions, all serializations,
  all forms of a join condition) are one case: [groups.yml](groups.yml) lists the groups.
- **One mapping per atomic case.** In a grouped case every atomic case keeps its own mapping, sources and targets, named
  after its label (from its title): `compression-gzip-person`, `compression-gzip-t`. A file that would collide with the file
  of another atomic case (other data, or a target) moves to a folder named after the label. The README of every grouped case
  lists its atomic cases and their labels.
- **Generated, not written.** [tools/build_compliance_bis.py](../tools/build_compliance_bis.py) generates this folder from
  the atomic version and groups.yml: the YARRRML (with its quoting and short forms as written), the expected RML (rules renamed
  after the labels), the input and the expected output (merged). The atomic version stays the source: never edit this folder.
- **What is not grouped stays atomic.** A case that expects an error or a warning cannot be grouped (one error rejects the
  whole document), nor can a case whose feature is the document itself (`base`, `ruleBase`, `authors`, the numbering of
  Web of Things sources, the short keys of `mappings`). These cases are copied as they are.
- **Checked as a whole.** BURP runs the expected RML of a grouped case and must give the merged output; a grouped case that
  has an atomic case that BURP cannot check is not checked (tools/burp-limitations.csv).

## Trade-offs

| | Atomic | Grouped |
| --- | --- | --- |
| Number of cases | 320 | 138 |
| Reading the suite (what does the spec allow for a key?) | spread over cases | one case per feature |
| Locating a failure | the case | the case, then the mapping (via its label) |
| A processor that fails one value | fails one case | fails the whole group |
| Expected RML per case | small | longer (one mapping per value) |
| Maintenance | by hand | generated from the atomic cases (groups.yml) |
| Checked by BURP | per value | per group: a value that BURP cannot run makes the group unchecked |

[grouping.csv](grouping.csv) gives, for every atomic case, the case of the grouped version that contains it.
To rebuild: `python tools/build_compliance_bis.py` (needs `ruamel.yaml`).
