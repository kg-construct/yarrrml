// Generates the JavaScript parser of the expression grammar into build/.
// Usage: ANTLR_JAR=path/to/antlr-4.13.2-complete.jar node build.mjs
// Without ANTLR_JAR, the jar is looked for in the folder grammar/.

import { execFileSync } from 'node:child_process';
import { existsSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const grammarDir = resolve(here, '..');
const jar = process.env.ANTLR_JAR ? resolve(process.env.ANTLR_JAR) : join(grammarDir, 'antlr-4.13.2-complete.jar');
if (!existsSync(jar)) {
  console.error(`ANTLR jar not found: ${jar} (set ANTLR_JAR)`);
  process.exit(2);
}

const out = join(here, 'build');
rmSync(out, { recursive: true, force: true });
execFileSync('java', [
  '-jar', jar, '-Dlanguage=JavaScript', '-o', out, '-Xexact-output-dir',
  join(grammarDir, 'YarrrmlExpressionLexer.g4'),
  join(grammarDir, 'YarrrmlExpressionParser.g4'),
], { stdio: 'inherit' });
console.log(`expression parser generated in ${out}`);
