# Notes, remarks

The `delete` operation removes all PO maps from the generated triples map.
By adding POmaps using `mappingAdd`, you can create RDF that provide hints/classifications
e.g. `ex:id4 ex:currentState <deleted>` . If no `mappingAdd po` elements are added,
all original `rdf:type` `po`s are kept.
