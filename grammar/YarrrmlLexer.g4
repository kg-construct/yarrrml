/*
 * ANTLR 4 lexer for YARRRML documents (https://w3id.org/yarrrml, standard.html).
 *
 * YARRRML is a subset of YAML. This lexer covers the YAML that YARRRML documents use:
 * block mappings, block sequences (also "- key: value" items and sequences at the
 * indentation of their key), flow sequences and flow mappings, plain, single-quoted and
 * double-quoted scalars, literal/folded block scalars (| and >), and comments.
 * Anchors, aliases, tags, multi-line plain scalars and multiple documents are not supported.
 *
 * The block structure is turned into flow-style tokens by YarrrmlLexerBase:
 * a block mapping gives LBRACE ... COMMA ... RBRACE and a block sequence gives
 * LBRACK ... COMMA ... RBRACK, exactly as if the document were written in YAML flow style.
 * A key without a value ("subjects:" followed by nothing) gives the token EMPTY.
 * So the parser (YarrrmlParser.g4) only needs the flow form of every construct.
 *
 * The keys of YARRRML are keyword tokens. A keyword is also a valid scalar
 * (e.g. a mapping named "person" is a PLAIN token, a mapping named "source" a SOURCE token),
 * so the parser rule `scalar` accepts every keyword.
 */
lexer grammar YarrrmlLexer;

options {
    superClass = YarrrmlLexerBase;
}

tokens {
    EMPTY // a key or "-" without a value: null in YAML
}

// ---------------------------------------------------------------- structure

DOC_START : {getCharPositionInLine() == 0}? '---' -> skip ;

// "- " at the start of the content of a line: a block sequence entry (structure handled in the base class)
DASH : {atContentStart() && dashAhead()}? '-' [ \t]* {onDash();} -> skip ;

NEWLINE : ( '\r'? '\n' | '\r' ) [ \t]* {onNewline();} ;

WS : [ \t]+ -> skip ;

COMMENT : '#' ~[\r\n]* -> skip ;

LBRACE : '{' {flowDepth++;} ;
RBRACE : '}' {flowDepth--;} ;
LBRACK : '[' {flowDepth++;} ;
RBRACK : ']' {flowDepth--;} ;
COMMA  : ',' ;
COLON  : ':' {onColon();} ;

// ---------------------------------------------------------------- keys of YARRRML
// Long keys and their short keys (section "Shortcuts") are separate tokens; the parser groups them.

// root
BASE          : 'base' ;
RULE_BASE     : 'ruleBase' ;
PREFIXES      : 'prefixes' ;
MAPPINGS      : 'mappings' ;
MAPPING       : 'mapping' ;      // short key of mappings; also the key "mapping" of an object that refers to another mapping
M             : 'm' ;
SOURCES       : 'sources' ;
SOURCE        : 'source' ;
TARGETS       : 'targets' ;
TARGET        : 'target' ;
T             : 't' ;
AUTHORS       : 'authors' ;
AUTHOR        : 'author' ;
A             : 'a' ;            // short key of authors; also the predicate shortcut for rdf:type

// sources
TYPE                  : 'type' ;
ACCESS                : 'access' ;
CREDENTIALS           : 'credentials' ;
USERNAME              : 'username' ;
PASSWORD              : 'password' ;
TABLE                 : 'table' ;
ENCODING              : 'encoding' ;
DELIMITER             : 'delimiter' ;
REFERENCE_FORMULATION : 'referenceFormulation' ;
ITERATOR              : 'iterator' ;
COMPRESSION           : 'compression' ;
NULL_VALUES           : 'nullValues' ;
NULL_VALUE            : 'nullValue' ;
ROOT                  : 'root' ;
QUERY                 : 'query' ;
CONTENT_TYPE          : 'contentType' ;
OPERATION_TYPE        : 'operationType' ;
SECURITY              : 'security' ;
IN                    : 'in' ;
NAME                  : 'name' ;

// views
VIEW_ON       : 'viewOn' ;
FIELDS        : 'fields' ;
LEFT_JOIN     : 'leftJoin' ;
INNER_JOIN    : 'innerJoin' ;
PARENT        : 'parent' ;
ANNOTATIONS   : 'annotations' ;
IRI_SAFE      : 'iriSafe' ;
NOT_NULL      : 'notNull' ;
UNIQUE        : 'unique' ;
PRIMARY_KEY   : 'primaryKey' ;
INCLUSION     : 'inclusion' ;
FOREIGN_KEY   : 'foreignKey' ;
TARGET_VIEW   : 'targetView' ;
TARGET_FIELDS : 'targetFields' ;

// targets
SERIALIZATION : 'serialization' ;
MODE          : 'mode' ;

// mappings
SUBJECTS            : 'subjects' ;
SUBJECT             : 'subject' ;
S                   : 's' ;
PREDICATEOBJECTS    : 'predicateobjects' ;
PREDICATEOBJECT     : 'predicateobject' ;
PO                  : 'po' ;
PREDICATES          : 'predicates' ;
PREDICATE           : 'predicate' ;
P                   : 'p' ;
INVERSEPREDICATES   : 'inversepredicates' ;
INVERSEPREDICATE    : 'inversepredicate' ;
I                   : 'i' ;
OBJECTS             : 'objects' ;
OBJECT              : 'object' ;
O                   : 'o' ;
GRAPHS              : 'graphs' ;
GRAPH               : 'graph' ;
G                   : 'g' ;
VALUE               : 'value' ;
V                   : 'v' ;
DATATYPE            : 'datatype' ;
LANGUAGE            : 'language' ;
CONDITIONS          : 'conditions' ;
CONDITION           : 'condition' ;
C                   : 'c' ;

// collections and containers
GATHER    : 'gather' ;
GATHER_AS : 'gatherAs' ;
STRATEGY  : 'strategy' ;
EMPTY_KEY : 'empty' ;
LIST      : 'list' ;
BAG       : 'bag' ;
SEQ       : 'seq' ;
ALT       : 'alt' ;

// functions
FUNCTION   : 'function' ;
FN         : 'fn' ;
F          : 'f' ;
PARAMETERS : 'parameters' ;
PMS        : 'pms' ;
PARAMETER  : 'parameter' ;
PM         : 'pm' ;
RETURN     : 'return' ;
FROM       : 'from' ;

// authors
EMAIL   : 'email' ;
WEBSITE : 'website' ;

// ---------------------------------------------------------------- scalars

DQ_STRING : '"' ( '\\' . | ~["\\] )* '"' ;

SQ_STRING : '\'' ( '\'\'' | ~['] )* '\'' ;

// | or > with optional chomping/indentation indicators; the base class reads the indented lines that follow
BLOCK_SCALAR : [|>] [+\-0-9]* [ \t]* ( '#' ~[\r\n]* )? {readBlockScalar();} ;

// A plain scalar in block context: may contain spaces, commas and brackets;
// it ends before ": ", before " #", and at the end of the line.
PLAIN : {flowDepth == 0}? PLAIN_FIRST PLAIN_CHAR* ( [ \t]+ PLAIN_CHUNK_FIRST PLAIN_CHAR* )* ;

// A plain scalar in flow context: as in block context, but without , [ ] { }
FLOW_PLAIN : {flowDepth > 0}? FLOW_PLAIN_FIRST FLOW_PLAIN_CHAR* ( [ \t]+ FLOW_PLAIN_CHUNK_FIRST FLOW_PLAIN_CHAR* )* ;

fragment PLAIN_FIRST
    : ~[ \t\r\n\-?:,[\]{}#&*!|>'"%@`]
    | [\-?:] ~[ \t\r\n]
    ;
fragment PLAIN_CHUNK_FIRST : ~[ \t\r\n:#] | ':' ~[ \t\r\n] ;
fragment PLAIN_CHAR        : ~[ \t\r\n:]  | ':' ~[ \t\r\n] ;

fragment FLOW_PLAIN_FIRST
    : ~[ \t\r\n\-?:,[\]{}#&*!|>'"%@`]
    | [\-?:] ~[ \t\r\n,[\]{}]
    ;
fragment FLOW_PLAIN_CHUNK_FIRST : ~[ \t\r\n:#,[\]{}] | ':' ~[ \t\r\n,[\]{}] ;
fragment FLOW_PLAIN_CHAR        : ~[ \t\r\n:,[\]{}]  | ':' ~[ \t\r\n,[\]{}] ;
