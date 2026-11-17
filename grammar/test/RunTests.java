import java.nio.file.*;
import java.util.*;
import org.antlr.v4.runtime.*;
import org.antlr.v4.runtime.atn.PredictionMode;
import org.antlr.v4.runtime.tree.*;

/**
 * Parses every YARRRML example (a folder of .yarrrml files) and the values in them,
 * and a list of value examples from the text of the specification.
 * Usage: java RunTests folder [-v]
 */
public class RunTests {
    /** Examples that are not valid YARRRML on purpose. */
    static final Set<String> EXPECTED_FAILURES = Set.of(
        "example-mappings-yarrrrml.yarrrml" // person: ... is a placeholder
    );

    static int failures = 0;

    static class Errors extends BaseErrorListener {
        final List<String> list = new ArrayList<>();
        @Override public void syntaxError(Recognizer<?, ?> r, Object o, int line, int col, String msg, RecognitionException e) {
            list.add(line + ":" + col + " " + msg);
        }
    }

    public static void main(String[] args) throws Exception {
        boolean verbose = args.length > 1;
        List<Path> files = new ArrayList<>();
        try (var s = Files.list(Paths.get(args[0]))) { s.sorted().forEach(files::add); }
        int ok = 0;
        for (Path f : files) {
            Errors errors = new Errors();
            YarrrmlLexer lexer = new YarrrmlLexer(CharStreams.fromPath(f));
            lexer.removeErrorListeners(); lexer.addErrorListener(errors);
            CommonTokenStream tokens = new CommonTokenStream(lexer);
            YarrrmlParser parser = new YarrrmlParser(tokens);
            parser.removeErrorListeners(); parser.addErrorListener(errors);
            ParseTree tree = parser.document();
            if (EXPECTED_FAILURES.contains(f.getFileName().toString())) {
                System.out.println((errors.list.isEmpty() ? "UNEXPECTED PASS " : "expected failure ") + f.getFileName());
                if (errors.list.isEmpty()) failures++;
                continue;
            }
            if (!errors.list.isEmpty()) {
                failures++;
                System.out.println("FAIL " + f.getFileName() + " " + errors.list);
                if (verbose) {
                    StringBuilder sb = new StringBuilder();
                    for (Token t : tokens.getTokens()) sb.append(lexer.getVocabulary().getSymbolicName(t.getType())).append('(').append(t.getText().replace("\n", "\\n")).append(") ");
                    System.out.println("  " + sb);
                }
                continue;
            }
            ok++;
            // parse the scalar values with the expression grammar
            List<String> bad = new ArrayList<>();
            new ParseTreeWalker().walk(new YarrrmlParserBaseListener() {
                @Override public void enterScalar(YarrrmlParser.ScalarContext ctx) {
                    Token t = ctx.getStart();
                    if (t.getType() == YarrrmlLexer.EMPTY || t.getType() == YarrrmlLexer.BLOCK_SCALAR) return;
                    String text = t.getText();
                    if (t.getType() == YarrrmlLexer.DQ_STRING || t.getType() == YarrrmlLexer.SQ_STRING)
                        text = text.substring(1, text.length() - 1).replace("\\\\", "\\");
                    ParserRuleContext p = ctx.getParent();
                    String rule = "termValue";
                    if (p instanceof YarrrmlParser.FunctionReferenceContext) rule = "functionValue";
                    if (p instanceof YarrrmlParser.AuthorContext) rule = "authorValue";
                    String err = parseExpression(text, rule, false);
                    if (err != null) bad.add(rule + " '" + text + "' " + err);
                }
            }, tree);
            for (String b : bad) { failures++; System.out.println("FAIL " + f.getFileName() + " scalar " + b); }
        }
        System.out.println(ok + "/" + (files.size() - EXPECTED_FAILURES.size()) + " documents parsed");

        // expressions from the tables and text of the specification
        String[][] cases = {
            {"expressionValue", "foo"}, {"expressionValue", "$(id)"}, {"expressionValue", "foo-$(id)"},
            {"expressionValue", "$(\\(test\\))"}, {"expressionValue", "ex:$(id)"},
            {"expressionValue", "ex:$(id)/test\\:hello"}, {"expressionValue", "$(id)\\:\\:number"},
            {"expressionValue", "$(simres:SimModelType)"}, {"expressionValue", "$(simres\\:LibraryName)"},
            {"expressionValue", "x-$(simres:SimModelType)"}, {"expressionValue", "ex:a:b"},
            {"expressionValue", "urn:isbn:$(id)"}, {"expressionValue", "sp: $(name)"},
            {"expressionValue", "http://www.example.com/ex:a"}, {"expressionValue", "$(item.#)"},
            {"expressionValue", "$(friends[*])"},
            {"termValue", "$(colleague)~iri"}, {"termValue", "en~lang"}, {"termValue", "ex:$(id)~blank"},
            {"accessValue", "data/person.json~jsonpath"}, {"accessValue", "data/dump.ttl.gz"},
            {"accessValue", "jdbc:mysql://localhost/example"},
            {"functionValue", "ex:toLowerCase"}, {"functionValue", "ex:toLowerCase(ex:input = $(firstname))"},
            {"functionValue", "ex:toLowerCase(input = $(firstname))"},
            {"functionValue", "grel:string_split(p_string_sep = \",\", s = $(list))"},
            {"functionValue", "grel:toUpperCase(valueParam = grel:string_trim(valueParam = $(name)))"},
            {"functionValue", "equal"},
            {"authorValue", "John Doe <john@doe.com> (https://johndoe.com)"},
            {"authorValue", "Jane Doe (https://janedoe.com)"}, {"authorValue", "http://example.org/alice#me"},
            {"authorValue", "José O'Brien <jose@example.org>"},
        };
        for (String[] c : cases) {
            String err = parseExpression(c[1], c[0], verbose);
            if (err != null) { failures++; System.out.println("FAIL " + c[0] + " '" + c[1] + "' " + err); }
        }
        System.out.println(cases.length + " expression cases, " + failures + " failures in total");
        System.exit(failures == 0 ? 0 : 1);
    }

    static String parseExpression(String text, String rule, boolean print) {
        Errors errors = new Errors();
        YarrrmlExpressionLexer lexer = new YarrrmlExpressionLexer(CharStreams.fromString(text));
        lexer.removeErrorListeners(); lexer.addErrorListener(errors);
        YarrrmlExpressionParser parser = new YarrrmlExpressionParser(new CommonTokenStream(lexer));
        parser.removeErrorListeners(); parser.addErrorListener(errors);
        ParseTree tree;
        try {
            tree = (ParseTree) YarrrmlExpressionParser.class.getMethod(rule).invoke(parser);
        } catch (Exception e) { throw new RuntimeException(e); }
        if (print) System.out.println(rule + " " + text + "\n  " + tree.toStringTree(parser));
        return errors.list.isEmpty() ? null : errors.list.toString();
    }
}
