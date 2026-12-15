# YARRRML specification

The specification of YARRRML,
a human readable text-based representation for declarative generation rules.

## Quickstart

- edit `standard.html`, following [STANDARD.md](STANDARD.md)
- Make sure all your local assets are in the `resources` folder, and the links in your `standard.html` file are relative (important because the publishing script creates multiple nested paths)
- run `node tools/generate-examples.js` to generate the rules in the tabs of the examples with [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) (expected next to this repository, or pass its path); the test cases of the examples are in [yarrrml-test-cases](https://github.com/RMLio/yarrrml-test-cases) (`spec-examples`), which YARRRML-Parser runs. Until YARRRML-Parser implements [PARSER-TODO.md](PARSER-TODO.md), this script refuses to run, because they would overwrite rules written by hand; `--force` runs them anyway (see `tools/parser-pending.js`)
- run `node tools/generate-io.js` to generate the Input and Output tabs of the examples with [BURP](https://github.com/kg-construct/BURP) from the input files in `examples/` (see [examples/README.md](examples/README.md)); run it again after `tools/generate-examples.js`, which writes the tabs of an example without them
- run `node tools/check-standard.js` to check `standard.html` against the rules of [STANDARD.md](STANDARD.md)
- save as snapshot to `index.html` [using the respec functionality](https://respec.org/docs/#using-browser)
- run `npm install` to install package dependencies
- run `node publish.js index.html` to get the index.html + archived version in the `dist` folder, each with the JSON Schema of YARRRML (`yarrrml.schema.json`, from `grammar/schema/yarrrml.schema.yml`)
- copy the folder `./resources` into your `dist` folder.

The `dist` folder contents should mimic the contents on `https://w3id.org/yarrrml/spec`

## License

YARRRML is licensed under a
Creative Commons Attribution 4.0 International License (CC BY 4.0).

You should have received a copy of the license along with this
work.  If not, see <https://creativecommons.org/licenses/by/4.0/>.
