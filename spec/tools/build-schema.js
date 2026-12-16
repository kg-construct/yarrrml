/**
 * Writes the JSON Schema of YARRRML as JSON (yarrrml.schema.json), for editors and other JSON Schema tools.
 * The source is grammar/schema/yarrrml.schema.yml: edit that file, not the JSON.
 * publish.js calls this for the dist folder.
 *
 * Usage: node tools/build-schema.js [output file]   (default: yarrrml.schema.json in the current folder)
 */

const fs = require('fs');
const path = require('path');
const YAML = require('yaml');

const SOURCE = path.resolve(__dirname, '..', 'grammar', 'schema', 'yarrrml.schema.yml');

/** The schema as an object, read as YAML 1.2 (core schema, unique keys). */
function readSchema(file = SOURCE) {
  const doc = YAML.parseDocument(fs.readFileSync(file, 'utf8'), { version: '1.2', uniqueKeys: true });
  if (doc.errors.length) {
    throw new Error(`${file}: ${doc.errors.map(e => e.message).join('; ')}`);
  }
  return doc.toJS();
}

/** Writes the schema as JSON to a file. */
function buildSchema(output) {
  fs.mkdirSync(path.dirname(output), { recursive: true });
  fs.writeFileSync(output, JSON.stringify(readSchema(), null, 2) + '\n');
}

module.exports = { readSchema, buildSchema };

if (require.main === module) {
  const output = path.resolve(process.argv[2] || 'yarrrml.schema.json');
  buildSchema(output);
  console.log(`JSON Schema written to ${output}`);
}
