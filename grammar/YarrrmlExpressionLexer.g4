/*
 * ANTLR 4 lexer for the content of YARRRML scalars; see YarrrmlExpressionParser.g4.
 */
lexer grammar YarrrmlExpressionLexer;


REF_OPEN : '$(' -> pushMode(REFERENCE) ;

// http://, https://, file:// start an absolute IRI: never a prefixed name
ABSOLUTE_IRI_START : ( 'http' 's'? | 'file' ) '://' ;

// prefix: followed by a space is not a prefix (longer match than PNAME_NS)
COLON_SPACE : PN_PREFIX? ':' [ \t]+ ;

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

DQ_STRING : '"' ~["]* '"' ;

WS : [ \t\r\n]+ ;

NAME : [A-Za-z0-9_] [A-Za-z0-9_.\-]* ;

TEXT : ~[$~\\(),=<>":A-Za-z0-9_ \t\r\n]+ ;

fragment PN_PREFIX : [A-Za-z] [A-Za-z0-9_.\-]* ;

// ---------------------------------------------------------------- inside $( )

mode REFERENCE;

REF_CLOSE     : ')' -> popMode ;
REF_ESCAPE    : '\\' [():\\] ;
REF_BACKSLASH : '\\' ;
REF_PNAME_NS  : PN_PREFIX ':' ;
REF_COLON     : ':' ;
REF_TEXT      : ~[()\\:]+ ;
REF_LPAREN    : '(' ;  // not allowed: write \( for a ( in a reference
