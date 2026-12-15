/*
 * ANTLR 4 lexer for the content of YARRRML scalars; see YarrrmlExpressionParser.g4.
 */
lexer grammar YarrrmlExpressionLexer;


REF_OPEN : '$(' -> pushMode(REFERENCE) ;

// scheme:// starts an absolute IRI (a colon followed by // never ends a prefix)
ABSOLUTE_IRI_START : [A-Za-z] [A-Za-z0-9+.\-]* '://' ;

// prefix: followed by a space is not a prefix (longer match than PNAME_NS)
PNAME_SPACE : PN_PREFIX ':' [ \t]+ ;
COLON_SPACE : ':' [ \t]+ ;

PNAME_NS : PN_PREFIX ':' ;

ESC_COLON : '\\:' ;

// ~name at the end of the scalar
SUFFIX : '~' [A-Za-z0-9_\-]+ EOF ;

TILDE     : '~' ;
DOLLAR    : '$' ;
BACKSLASH : '\\' ;
LPAREN    : '(' ;
RPAREN    : ')' ;
COMMA     : ',' ;
EQUALS    : '=' ;
LT        : '<' ;
GT        : '>' ;
COLON     : ':' ;

DQ        : '"' ;

WS : [ \t\r\n]+ ;

NAME : [A-Za-z0-9_] [A-Za-z0-9_.\-]* ;

TEXT : ~[$~\\(),=<>":A-Za-z0-9_ \t\r\n]+ ;

// PN_PREFIX of Turtle
fragment PN_PREFIX     : PN_CHARS_BASE ( ( PN_CHARS | '.' )* PN_CHARS )? ;
fragment PN_CHARS_BASE : [A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD\u{10000}-\u{EFFFF}] ;
fragment PN_CHARS      : PN_CHARS_BASE | [_\-0-9\u00B7\u0300-\u036F\u203F-\u2040] ;

// ---------------------------------------------------------------- inside $( )

mode REFERENCE;

REF_CLOSE     : ')' -> popMode ;
REF_ESCAPE    : '\\' [():\\] ;
REF_BACKSLASH : '\\' ;
REF_COLON     : ':' ;
REF_TEXT      : ~[()\\:]+ ;
REF_LPAREN    : '(' ;  // not allowed: write \( for a ( in a reference
