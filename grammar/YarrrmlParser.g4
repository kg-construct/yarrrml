/*
 * ANTLR 4 parser for YARRRML documents (https://w3id.org/yarrrml, standard.html).
 *
 * The lexer (YarrrmlLexer.g4) gives the block structure of YAML as flow-style tokens,
 * so every collection here is written once, in the form { key: value, ... } or [ item, ... ].
 *
 * Scalars are not parsed further here. Their content (expressions with $(...),
 * prefixed names, ~iri / ~lang / ~csv suffixes, one-line functions, author short forms)
 * is parsed with YarrrmlExpressionParser.g4.
 *
 * Some short forms can only be told apart with the names in the document, which a context-free
 * grammar does not know. They are parsed as the more general form; the comments say which.
 * The checks of "Conformance and errors" (undefined sources, duplicate keys, a key together
 * with its short key, ...) are left to the processor.
 */
parser grammar YarrrmlParser;

options {
    tokenVocab = YarrrmlLexer;
}

// ================================================================ document

document
    : LBRACE ( rootEntry ( COMMA rootEntry )* COMMA? )? RBRACE EOF
    | EOF
    ;

rootEntry
    : BASE COLON scalar                         # baseIri
    | RULE_BASE COLON scalar                    # ruleBaseIri
    | PREFIXES COLON prefixes                   # prefixesEntry
    | sourcesKey COLON sourceDefinitions        # sourcesEntry
    | targetsKey COLON targetDefinitions        # targetsEntry
    | mappingsKey COLON mappingDefinitions      # mappingsEntry
    | authorsKey COLON authors                  # authorsEntry
    ;

// ================================================================ prefixes and namespaces

prefixes
    : LBRACE ( prefixDeclaration ( COMMA prefixDeclaration )* COMMA? )? RBRACE
    | EMPTY
    ;

prefixDeclaration
    : name COLON scalar   // prefix: namespace
    ;

// ================================================================ data sources

sourceDefinitions
    : LBRACE ( namedSource ( COMMA namedSource )* COMMA? )? RBRACE
    | EMPTY
    ;

namedSource
    : name COLON source
    ;

source
    : scalar               // access~referenceFormulation, e.g. data/person.csv~csv
    | sourceShortcut       // [access~referenceFormulation, iterator]
    | sourceDescription
    ;

sourceShortcut
    : LBRACK scalar ( COMMA scalar )? COMMA? RBRACK
    ;

sourceDescription
    : LBRACE sourceEntry ( COMMA sourceEntry )* COMMA? RBRACE
    ;

sourceEntry
    : TYPE COLON scalar
    | ACCESS COLON scalarOrList
    | CREDENTIALS COLON credentials
    | TABLE COLON scalar
    | ENCODING COLON scalar
    | DELIMITER COLON scalar
    | REFERENCE_FORMULATION COLON scalar
    | ITERATOR COLON scalar
    | COMPRESSION COLON scalar
    | nullValuesKey COLON scalarOrList
    | ROOT COLON scalar
    // extensions: SPARQL endpoints and Web of Things
    | QUERY COLON scalar
    | CONTENT_TYPE COLON scalar
    | OPERATION_TYPE COLON scalar
    | SECURITY COLON security
    // views
    | VIEW_ON COLON sourcesValue
    | FIELDS COLON fields
    | LEFT_JOIN COLON joins
    | INNER_JOIN COLON joins
    | ANNOTATIONS COLON annotations
    ;

credentials
    : LBRACE credentialsEntry ( COMMA credentialsEntry )* COMMA? RBRACE
    ;

credentialsEntry
    : USERNAME COLON scalar
    | PASSWORD COLON scalar
    ;

// security: none is short for security: [{type: none}]
security
    : scalar
    | securityScheme
    | LBRACK ( securityScheme ( COMMA securityScheme )* COMMA? )? RBRACK
    ;

securityScheme
    : LBRACE securityEntry ( COMMA securityEntry )* COMMA? RBRACE
    ;

securityEntry
    : TYPE COLON scalar
    | IN COLON scalar
    | NAME COLON scalar
    | valueKey COLON scalar
    ;

// ---------------------------------------------------------------- views

// A YAML mapping whose keys are the names of the fields.
fields
    : LBRACE ( namedField ( COMMA namedField )* COMMA? )? RBRACE
    ;

namedField
    : name COLON field
    ;

// name: value is short for name: {value: value}; the value is a string or a function.
// A function ({function: ..., parameters: ...}) is parsed as a field description with function keys.
field
    : scalar
    | LBRACE fieldEntry ( COMMA fieldEntry )* COMMA? RBRACE
    ;

fieldEntry
    : valueKey COLON expression
    | ITERATOR COLON scalar
    | REFERENCE_FORMULATION COLON scalar
    | FIELDS COLON fields
    // the shortcut of a field whose value is a function
    | functionKey COLON functionReference
    | parametersKey COLON parameters
    | RETURN COLON scalar
    ;

joins
    : LBRACK ( join ( COMMA join )* COMMA? )? RBRACK
    ;

join
    : LBRACE joinEntry ( COMMA joinEntry )* COMMA? RBRACE
    ;

joinEntry
    : PARENT COLON scalar
    | conditionsKey COLON joinConditions
    | FIELDS COLON fields
    ;

// [child expression, parent expression], or a YAML sequence of these
joinConditions
    : expressionPair
    | LBRACK expressionPair ( COMMA expressionPair )* COMMA? RBRACK
    ;

annotations
    : LBRACK ( annotation ( COMMA annotation )* COMMA? )? RBRACK
    ;

annotation
    : LBRACE annotationEntry ( COMMA annotationEntry )* COMMA? RBRACE
    ;

annotationEntry
    : annotationKey COLON scalarOrList
    | TARGET_VIEW COLON scalar
    | TARGET_FIELDS COLON scalarOrList
    ;

annotationKey
    : IRI_SAFE
    | NOT_NULL
    | UNIQUE
    | PRIMARY_KEY
    | INCLUSION
    | FOREIGN_KEY
    ;

// ================================================================ targets

targetDefinitions
    : LBRACE ( namedTarget ( COMMA namedTarget )* COMMA? )? RBRACE
    | EMPTY
    ;

namedTarget
    : name COLON target
    ;

target
    : scalar              // access, or access~type
    | targetShortcut      // [access~type, serialization, compression]
    | targetDescription
    ;

targetShortcut
    : LBRACK scalar ( COMMA scalar ( COMMA scalar )? )? COMMA? RBRACK
    ;

targetDescription
    : LBRACE targetEntry ( COMMA targetEntry )* COMMA? RBRACE
    ;

targetEntry
    : TYPE COLON scalar
    | ACCESS COLON scalar
    | SERIALIZATION COLON scalar
    | COMPRESSION COLON scalar
    | ENCODING COLON scalar
    | MODE COLON scalar
    | ROOT COLON scalar
    ;

// The targets of a term: a name, a target, or a YAML sequence of these.
// A YAML sequence of scalars ([a, b, c]) is either a YAML sequence of target names or one target in the short form:
// that depends on the names in the targets YAML mapping, so it is parsed as a YAML sequence.
targetsValue
    : scalar
    | targetDescription
    | LBRACK ( targetsItem ( COMMA targetsItem )* COMMA? )? RBRACK
    ;

targetsItem
    : scalar
    | targetDescription
    | targetShortcut
    ;

// ================================================================ mappings

mappingDefinitions
    : LBRACE ( namedMapping ( COMMA namedMapping )* COMMA? )? RBRACE
    | EMPTY
    ;

namedMapping
    : name COLON mapping
    ;

mapping
    : LBRACE ( mappingEntry ( COMMA mappingEntry )* COMMA? )? RBRACE
    | EMPTY
    ;

mappingEntry
    : BASE COLON scalar
    | sourcesKey COLON sourcesValue
    | subjectsKey COLON terms
    | predicateObjectsKey COLON predicateObjects
    | graphsKey COLON terms
    | conditionsKey COLON conditions
    ;

// The sources of a mapping (and the viewOn of a view): a name, a source, or a YAML sequence of these.
// A YAML sequence of scalars is either a YAML sequence of source names or one source in the short form
// ([access~referenceFormulation, iterator]): that depends on the names in the sources YAML mapping,
// so it is parsed as a YAML sequence.
sourcesValue
    : scalar
    | sourceDescription
    | LBRACK ( sourcesItem ( COMMA sourcesItem )* COMMA? )? RBRACK
    ;

sourcesItem
    : scalar
    | sourceDescription
    | sourceShortcut
    ;

// ---------------------------------------------------------------- terms
// Subjects, predicates, inverse predicates, objects, graphs, datatypes, languages,
// members of RDF collections and containers, and values of parameters are all terms.
// Which keys of a term map are allowed depends on the position (see the specification).

terms
    : term
    | LBRACK ( term ( COMMA term )* COMMA? )? RBRACK
    ;

term
    : scalar          // an expression, optionally with ~iri, ~blank, ~literal or ~lang; null or EMPTY for a blank node
    | termMap
    ;

termMap
    : LBRACE termEntry ( COMMA termEntry )* COMMA? RBRACE
    ;

termEntry
    : valueKey COLON expression
    | TYPE COLON scalar                       // iri, blank, literal
    | DATATYPE COLON term
    | LANGUAGE COLON term
    | targetsKey COLON targetsValue
    // a function in place of the value
    | functionKey COLON functionReference
    | parametersKey COLON parameters
    | RETURN COLON scalar
    // an object that refers to other mappings
    | MAPPING COLON scalarOrList
    | conditionsKey COLON conditions
    // RDF collections and containers
    | GATHER COLON objects
    | GATHER_AS COLON scalar                  // list, bag, seq, alt
    | STRATEGY COLON scalar                   // append, cartesianProduct
    | EMPTY_KEY COLON scalar                  // true, false
    | collectionKind COLON objects            // list: [...] is gather: [...] with gatherAs: list
    ;

collectionKind
    : LIST
    | BAG
    | SEQ
    | ALT
    ;

// ---------------------------------------------------------------- predicates and objects

predicateObjects
    : LBRACK ( predicateObject ( COMMA predicateObject )* COMMA? )? RBRACK
    ;

predicateObject
    : LBRACK terms COMMA objects ( COMMA term )? COMMA? RBRACK      // [predicates, objects, datatype or language~lang]
    | LBRACE predicateObjectEntry ( COMMA predicateObjectEntry )* COMMA? RBRACE
    ;

predicateObjectEntry
    : predicatesKey COLON terms
    | inversePredicatesKey COLON terms
    | objectsKey COLON objects
    | graphsKey COLON terms
    | conditionsKey COLON conditions
    ;

// One object, or a YAML sequence of objects. In a YAML sequence, an object can be written as [value, datatype or language~lang].
objects
    : term
    | LBRACK ( objectItem ( COMMA objectItem )* COMMA? )? RBRACK
    ;

objectItem
    : term
    | LBRACK term COMMA term COMMA? RBRACK
    ;

// ================================================================ functions

// An expression: a scalar, or a function (a term map with function and parameters).
expression
    : scalar
    | termMap
    ;

// A function IRI, a one-line function (ex:fn(p = v, ...)), or [function IRI, return IRI].
functionReference
    : scalar
    | LBRACK scalar COMMA scalar COMMA? RBRACK
    ;

parameters
    : LBRACK ( parameter ( COMMA parameter )* COMMA? )? RBRACK
    ;

parameter
    : LBRACK scalar COMMA term ( COMMA scalar )? COMMA? RBRACK      // [parameter, value] or [parameter, value, from]
    | LBRACE parameterEntry ( COMMA parameterEntry )* COMMA? RBRACE
    ;

parameterEntry
    : parameterKey COLON scalar
    | valueKey COLON term
    | FROM COLON scalar                       // s, subject, o, object
    ;

// ================================================================ conditions

// One condition or a YAML sequence of conditions, which all have to hold.
// A condition is a function, or the short form [subject expression, object expression] of an equal condition.
conditions
    : condition
    | LBRACK condition ( COMMA condition )* COMMA? RBRACK
    ;

condition
    : functionCall
    | expressionPair
    ;

functionCall
    : LBRACE functionEntry ( COMMA functionEntry )* COMMA? RBRACE
    ;

functionEntry
    : functionKey COLON functionReference
    | parametersKey COLON parameters
    | RETURN COLON scalar
    ;

expressionPair
    : LBRACK scalar COMMA scalar COMMA? RBRACK
    ;

// ================================================================ authors (extension)

authors
    : author
    | LBRACK ( author ( COMMA author )* COMMA? )? RBRACK
    ;

author
    : scalar          // name <email> (website), or a WebID
    | LBRACE authorEntry ( COMMA authorEntry )* COMMA? RBRACE
    ;

authorEntry
    : NAME COLON scalar
    | EMAIL COLON scalar
    | WEBSITE COLON scalar
    ;

// ================================================================ keys and their short keys

mappingsKey          : MAPPINGS | MAPPING | M ;
sourcesKey           : SOURCES | SOURCE ;
targetsKey           : TARGETS | TARGET | T ;
authorsKey           : AUTHORS | AUTHOR | A ;
subjectsKey          : SUBJECTS | SUBJECT | S ;
predicateObjectsKey  : PREDICATEOBJECTS | PREDICATEOBJECT | PO ;
predicatesKey        : PREDICATES | PREDICATE | P ;
inversePredicatesKey : INVERSEPREDICATES | INVERSEPREDICATE | I ;
objectsKey           : OBJECTS | OBJECT | O ;
graphsKey            : GRAPHS | GRAPH | G ;
conditionsKey        : CONDITIONS | CONDITION | C ;
nullValuesKey        : NULL_VALUES | NULL_VALUE ;
functionKey          : FUNCTION | FN | F ;
parametersKey        : PARAMETERS | PMS ;
parameterKey         : PARAMETER | PM ;
valueKey             : VALUE | V ;

// ================================================================ scalars

scalarOrList
    : scalar
    | LBRACK ( scalar ( COMMA scalar )* COMMA? )? RBRACK
    ;

// A name of a prefix, source, target or mapping
name
    : scalar
    ;

scalar
    : PLAIN
    | FLOW_PLAIN
    | DQ_STRING
    | SQ_STRING
    | BLOCK_SCALAR
    | EMPTY
    | keyword
    ;

keyword
    : BASE | RULE_BASE | PREFIXES | MAPPINGS | MAPPING | M | SOURCES | SOURCE | TARGETS | TARGET | T
    | AUTHORS | AUTHOR | A
    | TYPE | ACCESS | CREDENTIALS | USERNAME | PASSWORD | TABLE | ENCODING | DELIMITER
    | REFERENCE_FORMULATION | ITERATOR | COMPRESSION | NULL_VALUES | NULL_VALUE | ROOT | QUERY | CONTENT_TYPE
    | OPERATION_TYPE | SECURITY | IN | NAME
    | VIEW_ON | FIELDS | LEFT_JOIN | INNER_JOIN | PARENT | ANNOTATIONS | IRI_SAFE | NOT_NULL
    | UNIQUE | PRIMARY_KEY | INCLUSION | FOREIGN_KEY | TARGET_VIEW | TARGET_FIELDS
    | SERIALIZATION | MODE
    | SUBJECTS | SUBJECT | S | PREDICATEOBJECTS | PREDICATEOBJECT | PO | PREDICATES | PREDICATE | P
    | INVERSEPREDICATES | INVERSEPREDICATE | I | OBJECTS | OBJECT | O | GRAPHS | GRAPH | G
    | VALUE | V | DATATYPE | LANGUAGE | CONDITIONS | CONDITION | C
    | GATHER | GATHER_AS | STRATEGY | EMPTY_KEY | LIST | BAG | SEQ | ALT
    | FUNCTION | FN | F | PARAMETERS | PMS | PARAMETER | PM | RETURN | FROM
    | EMAIL | WEBSITE
    ;
