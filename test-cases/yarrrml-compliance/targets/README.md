# Targets (document root)

Spec: <https://w3id.org/kg-construct/yarrrml/spec#targets>

### Keys
- [x] `type`: `localfile` — TGT-001; default for a path — TGT-002; invalid type: error — TGT-003
- [x] `access` required; missing: error — TGT-004
- [x] `serialization`: every value of the table — TGT-005 (`nquads`, default) … TGT-027 (`trig`)
- [x] without `serialization`, from the extension of the path: `dump.ttl` — TGT-050; before a compression extension, `dump.ttl.gz` — TGT-051; an extension not in the table gives N-Quads — TGT-052; `serialization` over the extension — TGT-053
- [x] `compression`: `gzip` — TGT-028, `zip` — TGT-029, `targz` — TGT-030, `tarxz` — TGT-031; unknown: error — TGT-032
- [x] `encoding`: `utf-16` (RDF/XML, as N-Quads is always UTF-8) — TGT-033, `utf-8` — TGT-034; `utf-16` with N-Quads: a warning — TGT-048
- [x] `mode`: `write` — TGT-035, `append` — TGT-036, `read` — TGT-037, `readwrite` — TGT-038, `writeread` — TGT-039, `appendread` — TGT-040; `append` with JSON-LD: a warning — TGT-049
- [x] `root`: `mapping` — TGT-041, `cwd` — TGT-042

### Examples / shortcuts
- [x] `[access~type, serialization, compression]` — TGT-043; `[access, serialization]` — TGT-044; `[access]` — TGT-045; `[access]` with the serialization from the extension — TGT-054
- [x] string form `t: dump.nq` — BASE-012
- [x] last `~` separates unless what follows has `/` or `.`: `dump~v1.nq` — TGT-046; `dump.nq~localfile` — TGT-047

The expected output of a target case is the RDF that the mapping generates (BURP's output); the content of the
target file itself is not checked.
