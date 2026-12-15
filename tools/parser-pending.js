/**
 * The spec has changes that YARRRML-Parser does not implement yet (PARSER-TODO.md), and examples whose rules were
 * written by hand for them. Running tools/generate-examples.js now would replace those rules
 * with the output of the parser, so it refuses to run unless it gets --force.
 * Set PARSER_PENDING to false once the parser implements PARSER-TODO.md.
 */

const PARSER_PENDING = false;

function refuseWhilePending(script) {
  if (PARSER_PENDING && !process.argv.includes('--force')) {
    console.error(`${script} is disabled until YARRRML-Parser implements PARSER-TODO.md: it would overwrite the rules ` +
      'that were written by hand for the changes of the spec. Run it with --force to run it anyway, ' +
      'and check the examples of those changes afterwards.');
    process.exit(1);
  }
}

module.exports = { PARSER_PENDING, refuseWhilePending };
