import java.util.ArrayDeque;
import java.util.Deque;

import org.antlr.v4.runtime.CharStream;
import org.antlr.v4.runtime.CommonToken;
import org.antlr.v4.runtime.Lexer;
import org.antlr.v4.runtime.Token;

/**
 * Base class of YarrrmlLexer: turns the YAML block structure (indentation and "- ")
 * into the flow-style tokens { } [ ] , so that the parser only needs the flow form.
 *
 * A block mapping at column n gives LBRACE, a COMMA before every next key at column n,
 * and RBRACE when a line is less indented. A block sequence gives LBRACK, COMMA, RBRACK
 * in the same way; its entries may be at the column of the key that holds the sequence.
 * A key or "-" without a value gives EMPTY.
 *
 * Other targets than Java need a port of this class, as for the Python grammars in grammars-v4.
 */
public abstract class YarrrmlLexerBase extends Lexer {

    private static final int MAP = 0;
    private static final int SEQ = 1;

    /** Open block collections: {column, kind}. */
    private final Deque<int[]> blocks = new ArrayDeque<>();
    /** Tokens to return before the next token of the input. */
    private final Deque<Token> pending = new ArrayDeque<>();

    /** Depth of real flow collections ([ ] { }); newlines and indentation are ignored inside them. */
    protected int flowDepth = 0;
    /** The last key or "-" has no value on its own line: its value is on the following lines, or it is empty. */
    private boolean valueExpected = false;
    /** Index in the input where the block content of the current line starts. */
    private int contentStart = -1;
    private boolean started = false;
    private boolean ended = false;

    protected YarrrmlLexerBase(CharStream input) {
        super(input);
    }

    @Override
    public Token nextToken() {
        if (!started) {
            started = true;
            startFirstLine();
        }
        if (!pending.isEmpty()) {
            return pending.poll();
        }
        Token token = super.nextToken();
        if (token.getType() == Token.EOF && !ended) {
            ended = true;
            if (valueExpected) {
                emitVirtual(YarrrmlLexer.EMPTY, "");
                valueExpected = false;
            }
            while (!blocks.isEmpty()) {
                close();
            }
        }
        if (!pending.isEmpty()) {
            pending.add(token);
            return pending.poll();
        }
        return token;
    }

    @Override
    public void reset() {
        super.reset();
        blocks.clear();
        pending.clear();
        flowDepth = 0;
        valueExpected = false;
        contentStart = -1;
        started = false;
        ended = false;
    }

    // ------------------------------------------------------------ called from the grammar

    /** The current position is the start of the block content of the line (or of the content after "- "). */
    protected boolean atContentStart() {
        return flowDepth == 0 && _input.index() == contentStart;
    }

    /** The "-" at the current position is followed by a space or the end of the line. */
    protected boolean dashAhead() {
        return isSeparator(_input.LA(2));
    }

    protected void onNewline() {
        skip();
        if (flowDepth > 0) {
            return;
        }
        int c = _input.LA(1);
        if (c == Token.EOF || c == '\n' || c == '\r' || c == '#') {
            return; // blank line or comment line
        }
        handleLine(getCharPositionInLine(), _input.index(), false);
    }

    protected void onDash() {
        if (isLineEndAt(skipSpaces(_input.index()))) {
            valueExpected = true; // "-" with its value on the following lines
            return;
        }
        handleLine(getCharPositionInLine(), _input.index(), true);
    }

    protected void onColon() {
        if (flowDepth == 0 && isLineEndAt(skipSpaces(_input.index()))) {
            valueExpected = true; // "key:" with its value on the following lines
        }
    }

    /** Reads the lines of a block scalar: the lines that are more indented than the collection that holds it. */
    protected void readBlockScalar() {
        int threshold = blocks.isEmpty() ? -1 : blocks.peek()[0];
        int line = getLine();
        int column = getCharPositionInLine();
        while (true) {
            int i = 1;
            if (_input.LA(i) == '\r') {
                i++;
            }
            if (_input.LA(i) != '\n') {
                if (i == 2) {
                    i = 1; // a lone \r is a line break too
                } else {
                    break;
                }
            }
            int j = i + 1;
            int indent = 0;
            while (_input.LA(j) == ' ') {
                j++;
                indent++;
            }
            int c = _input.LA(j);
            boolean blank = c == '\n' || c == '\r';
            if (c == Token.EOF || (!blank && indent <= threshold)) {
                break;
            }
            for (int k = 1; k < j; k++) {
                _input.consume(); // the line break and the indentation
            }
            line++;
            column = indent;
            while (!isBreak(_input.LA(1))) {
                _input.consume(); // the content of the line, also a #
                column++;
            }
        }
        getInterpreter().setLine(line);
        getInterpreter().setCharPositionInLine(column);
    }

    // ------------------------------------------------------------ block structure

    private void startFirstLine() {
        int index = skipSpaces(_input.index());
        int c = peek(index);
        if (c == Token.EOF || c == '\n' || c == '\r' || c == '#') {
            return; // the first content line comes after a NEWLINE
        }
        handleLine(index - _input.index(), index, false);
    }

    /**
     * Starts the content of a line at the given column and index.
     * afterDash: the content follows "- " on the same line.
     */
    private void handleLine(int column, int index, boolean afterDash) {
        contentStart = index;
        boolean dash = peek(index) == '-' && isSeparator(peek(index + 1));
        boolean mapping = !dash && isMappingEntry(index);

        if (!afterDash) {
            boolean deeper = blocks.isEmpty() || column > top();
            boolean sequenceAtKeyColumn = !blocks.isEmpty() && column == top() && dash && kind() == MAP;
            if (valueExpected && !deeper && !sequenceAtKeyColumn) {
                emitVirtual(YarrrmlLexer.EMPTY, "");
                valueExpected = false;
            }
            while (!blocks.isEmpty() && top() > column) {
                close();
            }
            if (!valueExpected && !blocks.isEmpty() && top() == column && kind() == SEQ && !dash) {
                close(); // a sequence at the column of its key ends at the next key
            }
        }

        if (valueExpected || afterDash || blocks.isEmpty() || column > top()) {
            valueExpected = false;
            if (dash) {
                open(SEQ, column);
            } else if (mapping) {
                open(MAP, column);
            }
            // otherwise the value is a scalar or a flow collection: nothing to open
        } else if (column == top()) {
            emitVirtual(YarrrmlLexer.COMMA, ","); // the next entry of the collection
        }
    }

    private void open(int kind, int column) {
        blocks.push(new int[] {column, kind});
        emitVirtual(kind == MAP ? YarrrmlLexer.LBRACE : YarrrmlLexer.LBRACK, kind == MAP ? "{" : "[");
    }

    private void close() {
        int[] block = blocks.pop();
        emitVirtual(block[1] == MAP ? YarrrmlLexer.RBRACE : YarrrmlLexer.RBRACK, block[1] == MAP ? "}" : "]");
    }

    private int top() {
        return blocks.peek()[0];
    }

    private int kind() {
        return blocks.peek()[1];
    }

    private void emitVirtual(int type, String text) {
        int index = _input.index();
        CommonToken token = new CommonToken(_tokenFactorySourcePair, type, DEFAULT_TOKEN_CHANNEL, index, index - 1);
        token.setText(text);
        token.setLine(getLine());
        token.setCharPositionInLine(getCharPositionInLine());
        pending.add(token);
    }

    // ------------------------------------------------------------ looking ahead in the input

    /** The line that starts at index is a "key: value" or "key:" entry. */
    private boolean isMappingEntry(int index) {
        int c = peek(index);
        if (c == '[' || c == '{') {
            return false;
        }
        int i = index;
        if (c == '"' || c == '\'') {
            i++;
            while (peek(i) != Token.EOF && peek(i) != c) {
                if (c == '"' && peek(i) == '\\') {
                    i++;
                } else if (c == '\'' && peek(i) == '\'' && peek(i + 1) == '\'') {
                    i++;
                }
                i++;
            }
            i = skipSpaces(i + 1);
            return peek(i) == ':' && isSeparator(peek(i + 1));
        }
        for (; !isBreak(peek(i)); i++) {
            int ch = peek(i);
            if (ch == ':' && isSeparator(peek(i + 1))) {
                return true;
            }
            if (ch == '#' && i > index && (peek(i - 1) == ' ' || peek(i - 1) == '\t')) {
                return false;
            }
        }
        return false;
    }

    /** The character at an absolute index at or after the current position. */
    private int peek(int index) {
        return _input.LA(index - _input.index() + 1);
    }

    private int skipSpaces(int index) {
        while (peek(index) == ' ' || peek(index) == '\t') {
            index++;
        }
        return index;
    }

    /** At the index: the end of a line, of the input, or the start of a comment. */
    private boolean isLineEndAt(int index) {
        return isBreak(peek(index)) || peek(index) == '#';
    }

    /** A line break or the end of the input. */
    private static boolean isBreak(int c) {
        return c == Token.EOF || c == '\n' || c == '\r';
    }

    private static boolean isSeparator(int c) {
        return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == Token.EOF;
    }
}
