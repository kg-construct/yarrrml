# YARRRML

YARRRML is a human readable text-based representation for declarative generation rules.

## Getting started

- [Tutorial](./tutorial): one example that uses all supported RML modules, from YARRRML to RDF, with its input data, RML rules, and expected RDF
- [Specification](https://w3id.org/kg-construct/yarrrml/spec)
- [Test cases](https://w3id.org/kg-construct/yarrrml/test-cases) ([source](./test-cases))
- [Validator](spec/grammar/validator) for YARRRML documents

Implementations:

- [YARRRML-Parser](https://github.com/RMLio/yarrrml-parser) (JavaScript, npm `@rmlio/yarrrml-parser`) translates YARRRML to RML: `npx @rmlio/yarrrml-parser -i mapping.yml -o mapping.ttl`
- [Yatter](https://github.com/citiususc/yatter) (Python) translates YARRRML to RML
- [Morph-KGC](https://github.com/morph-kgc/morph-kgc) is an RML processor with its own YARRRML translator; it does not support logical views and logical targets yet

## Specification

The specification webpage is generated from directory [/spec](spec).

It is accessible using URL https://w3id.org/kg-construct/yarrrml/spec.

### Edition quickstart

- cd to [/spec](spec)
- Edit dev.html
- Make sure all your local assets are in the `resources` folder, and the links in your `dev.html` file are relative (important because the publishing script creates multiple nested paths)
- Run a HTTP server in this directory: `python3 -m http.server`
- Open `dev.html` with a browser as http://localhost:8000/dev.html
- Save as snapshot to `index.html` [using the respec functionality](https://respec.org/docs/#using-browser) (button ReSpec/Export/HTML) and copy it to this same folder

URL https://w3id.org/kg-construct/yarrrml/spec must redirect to the `/spec/docs`(docs) folder.


## License

YARRRML (c) by W3C Community Group on Knowledge Graph Construction

YARRRML is licensed under a
Creative Commons Attribution 4.0 International License (CC BY 4.0).

You should have received a copy of the license along with this
work.  If not, see <https://creativecommons.org/licenses/by/4.0/>.
