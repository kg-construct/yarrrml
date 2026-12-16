# Spec examples

Extracted from RMLio/yarrrml-spec `yarrrml-kgc` at commit `4b2f85577fbb2e35164b3b14db950b94ae8a0f0c`.

| Spec section | Case | Title | Complete YARRRML in the spec | Input in the spec | Output in the spec |
| --- | --- | --- | :-: | :-: | :-: |
| Introduction | [overview](overview/) | a mapping and its rules | ✓ | ✓ | ✓ |
| Base IRI > IRIs of the generated rules | [base-inverse](base-inverse/) | names of the triples maps for inverse predicates | ✓ |  |  |
| Base IRI | [base-mapping](base-mapping/) | base IRIs | ✓ |  |  |
| Prefixes and namespaces | [custom-prefixes](custom-prefixes/) | custom prefixes | ✓ | ✓ | ✓ |
| Prefixes and namespaces | [override-prefix](override-prefix/) | overriding a predefined prefix | ✓ | ✓ | ✓ |
| Data sources > Keys | [namespaces](namespaces/) | XML namespaces |  |  |  |
| Data sources > Examples | [ds1](ds1/) | one data source |  |  |  |
| Data sources > Examples | [ds1-sc](ds1-sc/) | one data source using shortcuts |  |  |  |
| Data sources > Examples | [csv-keys](csv-keys/) | a CSV file with an encoding, a delimiter, and null values |  |  |  |
| Data sources > Examples | [db](db/) | mapping with database as source | ✓ |  |  |
| Data sources > Views > Fields | [views-fields](views-fields/) | mapping with a view with nested fields | ✓ | ✓ | ✓ |
| Data sources > Views > Fields | [logical-views-index](logical-views-index/) | mapping with the index of a field | ✓ | ✓ | ✓ |
| Data sources > Views > Joins | [logical-views](logical-views/) | mapping with a view that joins two sources | ✓ | ✓ | ✓ |
| Data sources > Views > Annotations | [logical-views-annotations](logical-views-annotations/) | views with annotations |  |  |  |
| Targets > Examples | [singletarget](singletarget/) | one target |  |  |  |
| Targets > Examples | [st-shortcut](st-shortcut/) | one target using shortcuts |  |  |  |
| Targets > Examples | [target-encoding-mode](target-encoding-mode/) | target with an encoding and a mode |  |  |  |
| Mappings | [mappings](mappings/) | two mappings |  |  |  |
| Mappings | [mapping-without-source](mapping-without-source/) | mapping without a source | ✓ |  | ✓ |
| Mappings > Data sources | [ds](ds/) | mapping with one data source | ✓ |  |  |
| Mappings > Data sources | [ds-sc](ds-sc/) | mapping with one data source using shortcuts | ✓ |  |  |
| Mappings > Data sources | [ds2](ds2/) | mapping with two data sources | ✓ |  |  |
| Mappings > Data sources | [ds2-sc](ds2-sc/) | mapping with two data sources using shortcuts | ✓ |  |  |
| Mappings > Data sources | [ds3](ds3/) | mapping with one data source | ✓ |  |  |
| Mappings > Data sources | [ds4](ds4/) | mapping with two data sources | ✓ |  |  |
| Mappings > Data sources | [ds5](ds5/) | mapping with two data sources | ✓ |  |  |
| Mappings > Subjects | [subject](subject/) | mapping with one subject | ✓ |  |  |
| Mappings > Subjects | [subject2](subject2/) | mapping with two subjects | ✓ |  |  |
| Mappings > Subjects | [subject-blank](subject-blank/) | mapping with blank-node subjects generated from a value | ✓ |  |  |
| Mappings > Predicates and objects | [po](po/) | mapping with one predicate and object | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po-sc](po-sc/) | mapping with one predicate and object using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po2](po2/) | mapping with two predicates and objects | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po2-sc](po2-sc/) | mapping with two predicates and objects using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po3](po3/) | mapping with object that generates an IRI | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po3-sc](po3-sc/) | mapping with object that generates an IRI using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po-types](po-types/) | mapping with the default term types of objects | ✓ | ✓ | ✓ |
| Mappings > Predicates and objects | [po-inverse](po-inverse/) | mapping with one inverse predicate | ✓ | ✓ | ✓ |
| Mappings > Datatypes | [datatype](datatype/) | mapping with one datatype | ✓ | ✓ | ✓ |
| Mappings > Datatypes | [datatype-sc](datatype-sc/) | mapping with one datatype using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Datatypes | [datatype2](datatype2/) | mapping with two datatypes | ✓ | ✓ | ✓ |
| Mappings > Datatypes | [datatype2-sc](datatype2-sc/) | mapping with two datatypes using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Datatypes | [datatype-map](datatype-map/) | mapping with the datatype from the data | ✓ | ✓ | ✓ |
| Mappings > Languages | [lang](lang/) | mapping with one language | ✓ | ✓ | ✓ |
| Mappings > Languages | [lang-sc](lang-sc/) | mapping with one language using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Languages | [lang2](lang2/) | mapping with two languages | ✓ | ✓ | ✓ |
| Mappings > Languages | [lang2-sc](lang2-sc/) | mapping with two languages using shortcuts | ✓ | ✓ | ✓ |
| Mappings > Languages | [lang-map](lang-map/) | mapping with the language tag from the data | ✓ | ✓ | ✓ |
| Mappings > Joins between mappings | [ref-map](ref-map/) | interlinking two mappings | ✓ | ✓ | ✓ |
| Mappings > Joins between mappings | [ref-map-list](ref-map-list/) | interlinking with a list of mappings and several conditions | ✓ | ✓ | ✓ |
| Mappings > Joins between mappings | [ref-map-natural](ref-map-natural/) | interlinking two mappings with the same sources | ✓ | ✓ | ✓ |
| Mappings > Joins between mappings | [ref-map-inverse](ref-map-inverse/) | interlinking two mappings in both directions | ✓ | ✓ | ✓ |
| Mappings > Joins between mappings | [ref-map-sources](ref-map-sources/) | interlinking two mappings with several sources | ✓ | ✓ | ✓ |
| Mappings > Graphs > All triples | [graphs-s](graphs-s/) | mapping with graph for all triples | ✓ | ✓ | ✓ |
| Mappings > Graphs > All triples with a specific predicate and object | [graphs-po](graphs-po/) | mapping with graph for all triples with a specific predicate and object | ✓ | ✓ | ✓ |
| Mappings > Graphs > Graph names from the data | [graphs-data](graphs-data/) | mapping with graph names from the data | ✓ | ✓ | ✓ |
| Mappings > Graphs > Several graphs | [graphs-several](graphs-several/) | mapping with several graphs | ✓ | ✓ | ✓ |
| Mappings > Graphs > The default graph and named graphs | [graphs-default](graphs-default/) | mapping with triples in the default graph and a named graph | ✓ | ✓ | ✓ |
| Mappings > Graphs > Blank nodes as graph names | [graphs-blank](graphs-blank/) | mapping with blank-node graph names generated from a value | ✓ | ✓ | ✓ |
| Mappings > Graphs > Blank nodes as graph names | [graphs-null](graphs-null/) | mapping with a new blank-node graph name for every record | ✓ | ✓ | ✓ |
| Mappings > Collections and containers | [collections-long](collections-long/) | mapping with an RDF list and an RDF bag (long form) | ✓ | ✓ | ✓ |
| Mappings > Collections and containers | [collections](collections/) | mapping with an RDF list and an RDF bag | ✓ | ✓ | ✓ |
| Mappings > Targets | [t](t/) | mapping with one target | ✓ |  |  |
| Mappings > Targets | [ts](ts/) | mapping with one target using shortcuts | ✓ |  |  |
| Mappings > Targets | [tt](tt/) | mapping with two targets for subject | ✓ |  |  |
| Mappings > Targets | [tts](tts/) | mapping with two targets for subject using shortcuts | ✓ |  |  |
| Mappings > Targets | [oto](oto/) | mapping with one target for subject | ✓ |  |  |
| Mappings > Targets | [otts](otts/) | mapping with two targets for subject | ✓ |  |  |
| Mappings > Targets | [otc](otc/) | mapping with two targets for subject | ✓ |  |  |
| Functions | [fn](fn/) | mapping with function on firstname | ✓ | ✓ | ✓ |
| Functions | [fn-sc](fn-sc/) | mapping with function on firstname using shortcuts | ✓ | ✓ | ✓ |
| Functions | [fn-datatype](fn-datatype/) | mapping with function on firstname and setting datatype to integer | ✓ | ✓ | ✓ |
| Functions | [subject-fn](subject-fn/) | mapping with a function on the subject | ✓ |  |  |
| Functions | [fn-recursive](fn-recursive/) | mapping with multiple functions | ✓ | ✓ | ✓ |
| Functions | [fn-return](fn-return/) | mapping with a function that has several outputs | ✓ | ✓ | ✓ |
| Functions | [fn-return-sc](fn-return-sc/) | mapping with a function that has several outputs using shortcuts | ✓ | ✓ | ✓ |
| Conditions | [cond](cond/) | mapping with condition on predicate object | ✓ | ✓ | ✓ |
| Conditions | [cond2](cond2/) | mapping with condition | ✓ | ✓ | ✓ |
| Conditions | [cond-several](cond-several/) | mapping with several conditions | ✓ | ✓ | ✓ |
| Conditions | [cond-object](cond-object/) | mapping with condition on an object | ✓ | ✓ | ✓ |
| Extensions > SPARQL endpoints | [sparql-target](sparql-target/) | mapping with SPARQL endpoint as target | ✓ |  |  |
| Extensions > Web of Things > Example | [wot](wot/) | mapping with a Web API as source (WoT) | ✓ |  |  |
| Extensions > Authors | [author](author/) | authors | ✓ |  |  |
