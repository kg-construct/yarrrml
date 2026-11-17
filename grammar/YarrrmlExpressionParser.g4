/*
 * ANTLR 4 parser for the content of YARRRML scalars (https://w3id.org/yarrrml, standard.html):
 * the text of a scalar after YAML has read it (quotes removed, YAML escapes resolved).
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

expressionValue
    : expression EOF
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
// A prefixed name is expanded when it is at the start of an expression or of a reference.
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
    : REF_OPEN referencePrefix? referencePart* REF_CLOSE
    ;

referencePrefix
    : REF_PNAME_NS
    ;

referencePart
    : REF_TEXT
    | REF_ESCAPE          // \( \) \: \\
    | REF_COLON
    | REF_PNAME_NS
    | REF_BACKSLASH
    ;

constant
    : NAME
    | TEXT
    | WS
    | PNAME_NS
    | COLON
    | COLON_SPACE         // a colon followed by a space never ends a prefix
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
    | DQ_STRING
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
    : DQ_STRING           // may contain , and =; the quotes are removed
    | functionCall        // a nested function
    | inlineValue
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
    ;

iri
    : PNAME_NS NAME?      // prefixed name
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
    | TILDE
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
    | COLON_SPACE
    | TILDE
    | DOLLAR
    | COMMA
    | EQUALS
    | DQ_STRING
    ;

email
    : ~( GT )+
    ;

website
    : ~( RPAREN )+
    ;
