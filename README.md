# YARRRML

YARRRML is a human readable text-based representation for declarative generation rules.

- Specification: http://w3id.org/rml/yarrrml/spec
<!-- - Test-cases: [test-cases](./test-cases) -->

## Specification

The specification webpage is generated from directory [/spec](spec).

It is accessible using URL https://w3id.org/rml/yarrrml/spec.

#### Edition quickstart

- cd to [/spec](spec)
- Edit index.html
- Make sure all your local assets are in the `resources` folder, and the links in your `index.html` file are relative (important because the publishing script creates multiple nested paths)
- Run a HTTP server in this directory: `python3 -m http.server`
- Open `index.html` with a browser as http://localhost:8000/index.html
- Save as snapshot to `rendered.html` [using the respec functionality](https://respec.org/docs/#using-browser) (button ReSpec/Export/HTML) and copy it to this same folder

URL https://w3id.org/rml/yarrrml/spec must redirect to the `/spec/docs`(docs) folder.


## License

YARRRML (c) by W3C Community Group on Knowledge Graph Construction

YARRRML is licensed under a
Creative Commons Attribution 4.0 International License (CC BY 4.0).

You should have received a copy of the license along with this
work.  If not, see <https://creativecommons.org/licenses/by/4.0/>.
