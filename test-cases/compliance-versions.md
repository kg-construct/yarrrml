# YARRRML compliance: three versions

The YARRRML compliance cases exist in three versions, to choose from. They test the same: the grouped versions are
generated from the atomic one and contain all its cases.

| | Atomic | Bis: grouped per feature | Ter: grouped per spec subsection |
| --- | --- | --- | --- |
| Folder | [yarrrml-compliance/](yarrrml-compliance/) | [yarrrml-compliance-bis/](yarrrml-compliance-bis/) | [yarrrml-compliance-ter/](yarrrml-compliance-ter/) |
| Cases | 320 | 138 | 88 |
| One case tests | one feature with one value | the values of one feature, or the forms of one construct | the features of one spec subsection (or section) |
| Groups defined by | – | [groups.yml](yarrrml-compliance-bis/groups.yml): chosen per feature | [groups.yml](yarrrml-compliance-ter/groups.yml): one per subsection, packed automatically |
| Maintained | source, edited directly | generated from the atomic version | generated from the atomic version |
| Web page | `docs/yarrrml-compliance.html` | `docs/yarrrml-compliance-bis.html` | `docs/yarrrml-compliance-ter.html` |

Cases per section:

| Section | Atomic | Bis | Ter |
| --- | ---: | ---: | ---: |
| Expressions | 13 | 4 | 2 |
| Base IRI | 19 | 13 | 12 |
| Prefixes and namespaces | 12 | 8 | 3 |
| Data sources | 73 | 38 | 28 |
| Targets | 47 | 10 | 4 |
| Mappings | 91 | 29 | 16 |
| Functions | 16 | 4 | 1 |
| Conditions | 5 | 2 | 1 |
| Shortcuts | 27 | 14 | 5 |
| Conformance and errors | 3 | 3 | 3 |
| Extensions | 14 | 13 | 13 |
| **Total** | **320** | **138** | **88** |

## Atomic version

- **One case, one feature, one value.** Every key, value, short key and syntax form of the spec has its own case:
  `compression: gzip` and `compression: zip` are two cases.
- **The smallest document.** Every case is the smallest YARRRML document that shows its feature: one CSV source,
  predefined prefixes, one mapping when possible.
- **A failure points at one feature.** When a processor fails a case, the case tells which feature and which value fail.
- **Every case is checked on its own.** BURP runs the expected RML of every case and must give its expected output.
- **Organized by spec section**, with a checklist per section (the README of each folder of `yarrrml-compliance/`) that
  maps every item of the spec to its cases. The checklists stay in the atomic version.

## Shared by both grouped versions

- **One mapping per atomic case.** In a grouped case every atomic case keeps its own mapping, sources and targets, named
  after its label (from its title): `compression-gzip-person`, `compression-gzip-t`. A file that would collide with the file of
  another atomic case (other data, or a target) moves to a folder named after the label. The README of a grouped case lists
  its atomic cases and their labels; `grouping.csv` gives, for every atomic case, the grouped case that contains it.
- **Generated, not written.** [tools/build_compliance_grouped.py](tools/build_compliance_grouped.py) generates a grouped version from
  the atomic one and its `groups.yml`: the YARRRML (with its quoting and short forms as written), the expected RML (rules
  renamed after the labels) and the expected output (merged). The atomic version stays the source: never edit a grouped version.
- **Only what can be one document.** Not grouped, and copied as they are: cases that expect an error or a warning (one error
  rejects the whole document); cases whose feature is the document itself (`base` and `ruleBase` at the root, `authors`,
  the root keys `mapping` and `m`); cases whose rules have names that are not derived from their keys (the Web of Things
  numbering `wot_0`); and cases that a prefix of another case would change (a prefix that redefines a predefined prefix).
- **Checked as a whole.** BURP runs the expected RML of a grouped case and must give the merged output. A grouped case with
  an atomic case that BURP cannot check is not checked (tools/burp-limitations.csv).

## Bis: grouped per feature

- **One case per feature.** The atomic cases that test the values of one feature (all compressions, all serializations,
  all forms of a join condition) are one case. The groups are chosen one by one in `groups.yml`.
- A grouped case reads as "what the spec allows for this key".

## Ter: grouped per spec subsection

- **One case per spec subsection** (or per section when the section has no subsections), never across sections:
  all valid cases of Targets are one case; Mappings has one case per subsection (subjects, predicates and objects, joins, ...).
- **Packed automatically.** `groups.yml` lists the atomic cases of every subsection; the tool leaves out what cannot be
  grouped, and starts a new case when a case cannot be merged with the others (for example a prefix that would change
  another case: PREFIXES-1, PREFIXES-2).
- **Checkable apart.** The cases that BURP cannot check (suffix `-NOT-CHECKED`) and the cases without output (suffix
  `-NO-OUTPUT`) are grouped apart, so that one of them does not leave the whole subsection unchecked.
- A grouped case reads as "everything the spec says in this subsection".

## Trade-offs

| | Atomic | Bis | Ter |
| --- | --- | --- | --- |
| Number of cases | 320 | 138 | 88 |
| Size of a case | smallest | a few mappings | up to 44 mappings (Targets) |
| Reading the suite | a feature is spread over cases | one case per feature | one case per subsection |
| Locating a failure | the case | the case, then the mapping (label) | the case, then the mapping (label) among many |
| A processor that fails one value | fails one case | fails the feature | fails the subsection |
| Checked by BURP | per value | per feature | per subsection (unchecked cases apart) |
| Maintenance | the source: cases edited directly | generated; groups chosen one by one | generated; groups follow the spec sections |

To rebuild the grouped versions: `python tools/build_compliance_grouped.py --version bis` and `--version ter`
(needs `ruamel.yaml`).
