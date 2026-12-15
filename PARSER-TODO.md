# TODO for YARRRML-Parser

The review of the YARRRML spec ([RMLio/yarrrml-spec](https://github.com/RMLio/yarrrml-spec/issues)) changed things that [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) does differently.
The list of these changes, with what to change in the parser, is the plan in `spec-update.md` of YARRRML-Parser (branch `fix/spec-alignment`, next to this repository: `../yarrrml-parser/spec-update.md`).

Until the parser implements it, `tools/parser-pending.js` keeps `PARSER_PENDING = true`, and the RML tabs of the examples of these changes are written by hand.
The last step of the plan regenerates the examples and removes this file.

The same changes probably apply to Yatter and Morph-KGC; their code has not been checked.
