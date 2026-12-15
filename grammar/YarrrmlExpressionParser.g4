/*
 * ANTLR 4 parser for the content of YARRRML scalars (https://w3id.org/yarrrml, standard.html):
 * the text of a scalar after YAML has read it (quotes removed, YAML escapes resolved).
 * It implements the EBNF of the section Grammar of the specification, which is normative:
 * the entry rules have the names of its start symbols, and accept the same strings (the test checks this).
 *
 * Entry rules, by where the scalar is in the document:
 *   expressionValue   an expression                     foo-$(id), ex:$(id)/test\:hello, $(simres:SimModelType)
 *   termValue         an expression with a suffix       $(colleague)~iri, en~lang, ex:$(id)~blank
 *   accessValue       an access with a suffix           data/person.json~jsonpath, data/dump.nq~sparql
 *   functionValue     the value of the key function     ex:toLowerCase, ex:toLowerCase(input = $(firstname))
 *   authorValue       an author in the short form       John Doe <john@doe.com> (https://johndoe.com), a WebID
 *
 * Whether a candidate prefix (rule `prefix`) is a prefixed name depends on the declared
 * and predefined prefixes; an undeclared prefix is kept as text.
 */
parser grammar YarrrmlExpressionParser;

options {
    tokenVocab = YarrrmlExpressionLexer;
}

// ================================================================ entry rules

// A ~name at the end is text here (SUFFIX is a token of the lexer, not a suffix).
expressionValue
    : expression SUFFIX? EOF
    ;

// ~iri, ~blank, ~literal (term types) and ~lang (the expression is a language tag)
termValue
    : expression SUFFIX? EOF
    ;

// The last ~ separates the access from the reference formulation (source) or the type (target);
// for a target, only when what follows has no / or . (a SUFFIX has neither).
accessValue
    : expression SUFFIX? EOF
    ;

functionValue
    : WS? ( functionCall | iri ) WS? EOF
    ;

authorValue
    : WS? ( authorShortForm | absoluteIri ) WS? EOF
    ;

// ================================================================ expressions

// 0 or more constant strings and 0 or more references.
// A prefixed name is expanded when it is at the start of an expression; a reference is never expanded.
expression
    : prefix? expressionPart*
    ;

prefix
    : PNAME_NS
    ;

expressionPart
    : reference
    | constant
    ;

reference
    : REF_OPEN referencePart* REF_CLOSE
    ;

referencePart
    : REF_TEXT
    | REF_ESCAPE          // \( \) \: \\
    | REF_COLON
    | REF_BACKSLASH
    ;

constant
    : NAME
    | TEXT
    | WS
    | PNAME_NS
    | COLON
    | PNAME_SPACE         // a colon followed by a space never ends a prefix
    | COLON_SPACE
    | ESC_COLON           // \: is a colon that never ends a prefix
    | ABSOLUTE_IRI_START
    | TILDE
    | DOLLAR
    | BACKSLASH
    | LPAREN
    | RPAREN
    | COMMA
    | EQUALS
    | LT
    | GT
    | DQ
    ;

// ================================================================ one-line functions

// ex:fn(p1 = v1, p2 = v2): parameters without a prefix have the prefix of the function
functionCall
    : iri WS? LPAREN WS? ( parameterAssignment ( WS? COMMA WS? parameterAssignment )* )? WS? RPAREN
    ;

parameterAssignment
    : iri WS? EQUALS WS? parameterValue
    ;

parameterValue
    : quotedValue         // may contain , and =; the quotes are removed
    | functionCall        // a nested function
    | inlineValue
    ;

// "…": text and references, without "
quotedValue
    : DQ ( reference | ~( DQ | REF_OPEN ) )* DQ
    ;

// An expression without unquoted , = ( and )
inlineValue
    : inlineAtom ( WS? inlineAtom )*
    ;

inlineAtom
    : reference
    | NAME
    | TEXT
    | PNAME_NS
    | COLON
    | ESC_COLON
    | ABSOLUTE_IRI_START
    | TILDE
    | DOLLAR
    | BACKSLASH
    | LT
    | GT
    | PNAME_SPACE
    | COLON_SPACE
    ;

iri
    : PNAME_NS NAME?      // prefixed name
    | PNAME_SPACE         // prefixed name without local name, followed by white space
    | NAME                // a parameter without prefix
    | absoluteIri
    ;

absoluteIri
    : ABSOLUTE_IRI_START iriPart*
    ;

iriPart
    : NAME
    | TEXT
    | PNAME_NS
    | COLON
    | PNAME_SPACE         // ends the IRI: the white space follows it
    | COLON_SPACE
    | ABSOLUTE_IRI_START
    | TILDE
    | SUFFIX              // a ~name at the end is part of the IRI
    | DOLLAR
    ;

// ================================================================ authors

// name <email> (website)
authorShortForm
    : authorName ( WS? LT email GT )? ( WS? LPAREN website RPAREN )?
    ;

authorName
    : nameAtom+ ( WS nameAtom+ )*
    ;

nameAtom
    : NAME
    | TEXT
    | PNAME_NS
    | COLON
    | PNAME_SPACE
    | COLON_SPACE
    | TILDE
    | DOLLAR
    | COMMA
    | EQUALS
    | DQ
    | ABSOLUTE_IRI_START
    | SUFFIX
    | ESC_COLON
    | BACKSLASH
    ;

// no white space, quotes, < > ( or )
email
    : ~( GT | LT | LPAREN | RPAREN | REF_OPEN | DQ | WS | PNAME_SPACE | COLON_SPACE )+
    ;

website
    : ~( GT | LT | LPAREN | RPAREN | REF_OPEN | DQ | WS | PNAME_SPACE | COLON_SPACE )+
    ;
