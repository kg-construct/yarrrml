/**
 * Created by bjdmeest on 10/06/2016.
 * Header comment and inline comments added by slieber on 18/01/2021
 * Copying of resources added by dyvassch and ghaesend on 06/01/2023
 *
 * Usually for specifications the most current version is available as index.html under the root address
 * and additionally for each version a dedicated version folder exists. Each version refers with
 * a link to its previous version (another folder under the root address with the version in its name)
 *
 * This script has the aim to populate a new version based on the provided content, therefore it:
 * - sets correct current and previous dates in the provided content
 * - creates a new dedicated version folder with the new content
 * - replaces the current root index.html with the new content
 * - writes the JSON Schema of YARRRML (yarrrml.schema.json) next to both, from grammar/schema/yarrrml.schema.yml
 */

var fs = require('fs');
var path = require('path');
var copydir = require('copy-dir');
var buildSchema = require('./tools/build-schema.js').buildSchema;

if (process.argv.length != 3 && process.argv.length != 4) {
    console.log("");
    console.log("Please provide the name of the HTML file which should be used to populate the new version of the spec");
    console.log("The placeholders %thisDate% and %prevDate% will be replaced with respective values.");
    console.log("Optionally, you can also provide the date");
    console.log("Usage: node publish.sh [spec HTML version] [yyyymmdd?]");
    process.exit(1);
}
var inputFilename = process.argv[2];

// Create a new directory for the new version within docs, e.g. docs/20210118
var dateString = process.argv[3] || (new Date()).toISOString().split('T')[0].replace(/-/g, '');
try {
    fs.mkdirSync(path.resolve(__dirname, 'docs', dateString));
} catch (e) {

}

// Create a list of all folders in docs, i.e. resources folder and all previous version folders without the main index.html file
var files = fs.readdirSync(path.resolve(__dirname, 'docs'));
var dirs = [];
for (var i = 0; i < files.length; i++) {
    if (fs.lstatSync(path.resolve(__dirname, 'docs', files[i])).isDirectory()) {
        dirs.push(files[i]);
    }
}

// Within the created list of directories, remove 'resources' and the version we just created
dirs.sort();
dirs.reverse();

if (dirs[0] === "resources") {
    dirs.splice(0, 1);
}

if (dirs[0] === dateString) {
    dirs.splice(0, 1);
}

// Use the content of inputFilename as new content: replace date placeholders and put it as 'current version' in docs root
var html = fs.readFileSync(inputFilename, 'utf8');
html = html.replace(/%thisDate%/g, dateString);
html = html.replace(/%prevDate%/g, dirs[0]);
fs.writeFileSync(path.resolve(__dirname, 'docs', 'index.html'), html);
copydir.sync(path.resolve(__dirname, 'resources'), path.resolve(__dirname, 'docs', 'resources'));
copydir.sync(path.resolve(__dirname, 'resources'), path.resolve(__dirname, 'docs', dateString, 'resources'));

// Next to the docs root, the current version will also reside in its dedicated version directory for which paths need to be adapted
fs.writeFileSync(path.resolve(__dirname, 'docs', dateString, 'index.html'), html);

// The JSON Schema of YARRRML, for https://w3id.org/kg-construct/yarrrml/schema
buildSchema(path.resolve(__dirname, 'docs', 'yarrrml.schema.json'));
buildSchema(path.resolve(__dirname, 'docs', dateString, 'yarrrml.schema.json'));
