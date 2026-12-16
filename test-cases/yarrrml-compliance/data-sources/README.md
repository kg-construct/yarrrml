# Data sources (document root)

Spec: <https://w3id.org/kg-construct/yarrrml/spec#data-sources>

### Keys
- [x] `access`, `referenceFormulation` — DS-001; missing `access`: error — DS-003
- [x] `type`: `localfile` — DS-002; database types with their JDBC driver: `mysql` — DS-008, `postgresql` — DS-031, `mssql` — DS-040, `oracle` — DS-041, `db2` — DS-042; a type not in the table: no `d2rq:jdbcDriver`, a warning — DS-043
- [x] `access` as YAML sequence: one triples map per value — DS-004
- [x] `access` values with different reference formulations: error — DS-005
- [x] `referenceFormulation`: `csv` — DS-001, `jsonpath` — DS-006, `xpath` — DS-007, `sql2008query` — DS-008, `sql2008table` — DS-009
- [x] default reference formulation from `.csv` — DS-010, `.json` — DS-011, `.xml` — DS-012, database — DS-013
- [x] no reference formulation given or derivable: `.txt` — DS-014, `data.csv.gz` — DS-015
- [x] `iterator`; not needed for `csv` (all CSV cases); SQL query vs table name — DS-008, DS-009
- [x] `delimiter`: other delimiter -> CSVW table — DS-016; `,` explicit stays a file — DS-017
- [x] `encoding`: `utf-16` — DS-018, `utf-8` — DS-019
- [x] `nullValues`: single value — DS-020, sequence — DS-021; `nullValue` — DS-022; a YAML null (`NULL` without quotes): no null value, with a warning — DS-039
- [x] `root`: `mapping` — DS-023, `cwd` — DS-024; no root for a CSVW table — DS-025
- [x] `compression`: `gzip` — DS-026, `zip` — DS-027, `targz` — DS-028, `tarxz` — DS-029 (one file, one triples map); unknown: error — DS-030
- [x] `credentials`: `username`, `password` — DS-008
- [x] undefined source referenced from a mapping: error — DS-032

### Examples / shortcuts
- [x] `[access~referenceFormulation, iterator]` — DS-033
- [x] `[data.csv~csv]` — DS-034 and string `data.csv~csv` — DS-035
- [x] last `~` separates: access containing `~` — DS-036
- [x] at the root: `~referenceFormulation` left out when derivable — DS-037 (and DS-010…DS-012)
- [x] in a mapping's `sources`: a value without `~` is a source name — DS-038; in `viewOn` — VIEW-005

### Views (`#views`)
- [x] `viewOn`: source name — VIEW-001, view name — VIEW-002, inline long form — VIEW-003, inline short form — BASE-013
- [x] view without `fields`: error — VIEW-004
- [x] a view is on one source: a source with several values of `access` — VIEW-036 (named), VIEW-037 (inline); a YAML sequence of several sources — VIEW-038: errors

#### Fields (`#view-fields`)
- [x] field shortcut — BASE-013; long form `value` — VIEW-006
- [x] field value as function — VIEW-035
- [x] field with `iterator` — VIEW-007; with `iterator` + `referenceFormulation` — VIEW-008
- [x] field with `value` and nested `fields` over that value (embedded CSV in JSON) — VIEW-009
- [x] reference to nested field `$(item.type)` — VIEW-007; index `$(item.#)` — VIEW-010
- [x] non-alphanumeric field name: error — VIEW-011
- [x] field with neither value nor nested fields: error — VIEW-012

#### Joins (`#view-joins`)
- [x] `leftJoin` — VIEW-013, `innerJoin` — VIEW-014
- [x] several conditions — VIEW-015; several joins — VIEW-016
- [x] join without fields — VIEW-017; join field with nested fields — VIEW-018; join field without value — VIEW-019: errors

#### Annotations (`#view-annotations`)
- [x] `iriSafe` (string) — VIEW-020, `notNull` (sequence) — VIEW-021, `unique` — VIEW-022, `primaryKey` — VIEW-023
- [x] `inclusion` — VIEW-024, `foreignKey` — VIEW-025, with `targetView`, `targetFields`; target view in rules although unused
- [x] errors: no annotation key — VIEW-026; two keys — VIEW-027; unknown field — VIEW-028; missing `targetView` — VIEW-029;
  missing `targetFields` — VIEW-030; unknown target field — VIEW-031; target fields count mismatch — VIEW-032;
  `foreignKey` target not unique — VIEW-033; two `primaryKey` — VIEW-034

### Not checked by BURP
- DS-016, DS-025: BURP downloads the relative `csvw:url` of a CSVW table (see todo.csv).
- VIEW-013, VIEW-015: BURP fails on a left join with a record without match.
- VIEW-016: BURP fails on two joins with the same parent view.
- DS-008, DS-009, DS-013, DS-031: databases, no output.
