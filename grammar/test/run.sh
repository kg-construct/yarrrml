#!/bin/sh
# Generates the parsers from the grammars (in build/), then parses every YARRRML example of the specification.
# Usage: ANTLR_JAR=path/to/antlr-4.13.2-complete.jar test/run.sh [spec.html [-v]]
# -v prints the tokens of a document that fails, and the parse trees of the value cases.
set -e
cd "$(dirname "$0")/.."
ANTLR_JAR="${ANTLR_JAR:-antlr-4.13.2-complete.jar}"
SPEC="${1:-../standard.html}"
[ $# -gt 0 ] && shift
if [ ! -f "$ANTLR_JAR" ]; then
  echo "ANTLR jar not found: $ANTLR_JAR (set ANTLR_JAR)" >&2
  exit 2
fi
case "$(uname -s)" in CYGWIN*|MINGW*|MSYS*) SEP=';' ;; *) SEP=':' ;; esac

rm -rf build
java -jar "$ANTLR_JAR" -o build -Xexact-output-dir \
  YarrrmlLexer.g4 YarrrmlParser.g4 YarrrmlExpressionLexer.g4 YarrrmlExpressionParser.g4
cp YarrrmlLexerBase.java build/
javac -cp "$ANTLR_JAR" -d build build/*.java test/RunTests.java
python3 test/extract-examples.py "$SPEC" build/examples
java -cp "$ANTLR_JAR$SEP"build RunTests build/examples "$@"
