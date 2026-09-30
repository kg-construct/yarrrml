## HTTP Requests

HTTP requests can define the access for a [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources) or a [target](https://w3id.org/imec/rml/yarrrml/spec/#targets) in resp. the `sources` or the `targets` collections of a [[YARRRML]] document. 

To describe an HTTP request access, [[YARRRML]] is extended with following keys for the `sources` and `targets` collection: 

<dl>
  <dt><dfn>methodName</dfn></dt>
  <dd>HTTP method name of the HTTP request.<br />
    Datatype: `string`.<br />
  </dd>

  <dt><dfn>headers</dfn></dt>
  <dd>Headers of the HTTP request.<br />
    Datatype: `collection` or `sequence of collections`.<br /> 
  </dd>

  <dt><dfn>rel</dfn></dt>
  <dd>Link relation in the Link header for retrieving the URI of a <a href="https://w3id.org/imec/rml/specs/access/httprequest/#LinkedHttpRequest">Linked HTTP Request</a></td>. <br />
    Datatype: `string`. 
  </dd>

  <dt><dfn>authentication</dfn></dt>
  <dd>The key of an authentication, defined in the `authentications` collection.<br />
    Datatype: `string`.
  </dd>
</dl>

The following values extend the supported values for the key `type` for [data sources](https://w3id.org/imec/rml/yarrrml/spec/#data-sources) and [targets](https://w3id.org/imec/rml/yarrrml/spec/#targets):


| Data source type or target type                                                              | Value               |
|----------------------------------------------------------------------------------------------|---------------------|
| [Direct HTTP Request](https://w3id.org/imec/rml/specs/access/httprequest/#DirectHttpRequest) | `directhttprequest` |
| [Linked HTTP Request](https://w3id.org/imec/rml/specs/access/httprequest/#LinkedHttpRequest) | `linkedhttprequest` |

### Headers

This key's value describes one or more headers, as a collection or sequence of collections. A collection describing one header has following keys: 

<dl>
  <dt><dfn>name</dfn></dt>
  <dd>The name of the header.<br />
    Datatype: `string`.<br />
  </dd>

  <dt><dfn>value</dfn></dt>
  <dd>The value of the header.<br />
    Datatype: `string`.<br /> 
  </dd>
</dl>

The headers can also be written in short, as a collection of header names and their values: `headers: {Accept: application/json}` is the same as `headers: {name: Accept, value: application/json}`.
A header that is named `name` or `value` is written in the long form.

### Default values for HTTP requests as data source

If unspecified, the value of the key [=methodName=] is by default `"GET"`.

If unspecified, the [accept header](https://www.rfc-editor.org/rfc/rfc9110.html#name-accept) is by default derived from the [reference formulation](https://w3id.org/imec/rml/yarrrml/spec/#reference-formulation) of the [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources), following the table below:

| referenceFormulation | accept             |
|----------------------|--------------------|
| `csv`                | `text/plain`       |
| `jsonpath`           | `application/json` |
| `xpath`              | `application/xml`  |
| `xquery`             | `application/xml`  |

### Default values for HTTP requests as target

If unspecified, the value of the key [=methodName=] is by default `PUT`.

If unspecified, the [content-type header](https://www.rfc-editor.org/rfc/rfc9110.html#name-content-type) is by default derived from the [serialization](https://w3id.org/imec/rml/yarrrml/spec/#serialization) of the [target](https://w3id.org/imec/rml/yarrrml/spec/#targets), following the table below:

| serialization | contentType             |
|---------------|-------------------------|
| `jsonld`      | `application/ld+json`   |
| `n3`          | `text/n3`               |
| `ntriples`    | `application/n-triples` | 
| `nquads`      | `application/n-quads`   | 
| `turtle`      | `text/turtle`           |
| `trig`        | `application/trig`      |

## Authentications

A [=authentication=] is defined in the `authentications` collection in the root of the YARRRML document. Each [=authentication=] is added to this collection via a key-value pair. The key has to be unique for every [=authentication=]. The key's value is a collection with the keys described below.

<dl>
  <dt><dfn>type</dfn></dt>
  <dd>The type of the authentication.<br />
    Datatype: `string`.<br />
  </dd>

  <dt><dfn>email</dfn></dt>
  <dd>Email for the authentication.<br />
    Datatype: `string`.<br />
  </dd>

  <dt><dfn>password</dfn></dt>
  <dd>Password for the authentication. <br />
    Datatype: `string`.
  </dd>

  <dt><dfn>oidcIssuer</dfn></dt>
  <dd>OIDC issuer for the authentication. <br />
    Datatype: `string`.
  </dd>

  <dt><dfn>webId</dfn></dt>
  <dd>WebID for the authentication.<br />
    Datatype: `string`.
  </dd>
</dl>

#### Type

This key's value describes what [=type=] of [=authentication=] is used, so that the correct way of authenticating be determined. The following values are supported:

| Authentication type                                                                                                             | Value                  |
|---------------------------------------------------------------------------------------------------------------------------------|------------------------|
| [CSS Client Credentials Authentication](https://w3id.org/imec/rml/specs/access/httprequest/#CssClientCredentialsAuthentication) | `cssclientcredentials` |
