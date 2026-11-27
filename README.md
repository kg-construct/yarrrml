# YARRRML specification

The specification of YARRRML,
a human readable text-based representation for declarative generation rules.

## Quickstart

- edit `dev.html`
- Make sure all your local assets are in the `resources` folder, and the links in your `dev.html` file are relative (important because the publishing script creates multiple nested paths)
- run `node tools/generate-examples.js` to generate the rules in the tabs of the examples with [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) (expected next to this repository, or pass its path); this also writes every example as a test case of the parser in its `test/spec-examples`. Until YARRRML-Parser implements [PARSER-TODO.md](PARSER-TODO.md), this script and `tools/derive-standard.js` refuse to run, because they would overwrite rules written by hand; `--force` runs them anyway (see `tools/parser-pending.js`)
- run `node tools/generate-io.js` to generate the Input and Output tabs of the examples with [BURP](https://github.com/kg-construct/BURP) from the input files in `examples/` (see [examples/README.md](examples/README.md)); run it again after `tools/generate-examples.js` or `tools/derive-standard.js`, which write the tabs of an example without them
- update `standard.html`, the input for the standardization of YARRRML, as [STANDARD.md](STANDARD.md) says (it is the prompt for an agent; `tools/derive-standard.js` generates its examples and checks it)
- save as snapshot to `index.html` [using the respec functionality](https://respec.org/docs/#using-browser)
- run `npm install` to install package dependencies
- run `node publish.js index.html` to get the index.html + archived version in the `dist` folder
- copy the folder `./resources` into your `dist` folder.

The `dist` folder contents should mimic the contents on `https://w3id.org/yarrrml/spec`
