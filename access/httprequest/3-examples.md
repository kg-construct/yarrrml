## Examples

### Direct HTTP request as data source

In the following example a [data source](https://w3id.org/imec/rml/yarrrml/spec/#data-sources) is defined using a direct HTTP request. 

<aside class="ex-yarrrml">

```yaml
sources:
  ls_persons:
    type: directhttprequest
    access: "https://w3id.org/imec/rml/specs/rml-target/Friends.json"
    methodName: GET
    headers: 
      name: Accept
      value: application/json
    referenceFormulation: jsonpath
    iterator: "$[*]"
```
</aside>
<aside class="ex-rml">

```turtle
<#ls_persons> a rml:LogicalSource ; 
  rml:source [
    a rml:Source, rmle:HttpRequest ;
    htv:absoluteURI "https://w3id.org/imec/rml/specs/rml-target/Friends.json" ;
    htv:methodeName "GET" ; 
    htv:headers ([
      a htv:RequestHeader ; 
      htv:fieldName "Accept" ; 
      htv:fieldValue "application/json" ; 
    )] ;  
  ] ;
  rml:referenceFormulation rml:JSONPath ; 
  rml:iterator "$[*]" ;
.
```
</aside>

### Direct HTTP request as data source, with defaults

The above example can be shortened, counting on the defaults defined in the RML [HTTP Request Access](https://w3id.org/imec/rml/specs/access/httprequest/) specification. 

<aside class="ex-yarrrml">

```yaml
sources:
  ls_persons:
    type: directhttprequest
    access: "https://w3id.org/imec/rml/specs/rml-target/Friends.json"
    referenceFormulation: jsonpath
    iterator: "$[*]"
```
</aside>
<aside class="ex-rml">

```turtle
<#ls_persons> a rml:LogicalSource ; 
  rml:source [
    a rml:Source, rmle:HttpRequest ;
    htv:absoluteURI "https://w3id.org/imec/rml/specs/rml-target/Friends.json" ;
  ] ;
  rml:referenceFormulation rml:JSONPath ; 
  rml:iterator "$[*]" ;
.
```
</aside>

### Direct HTTP request and linked HTTP request as target, with authentication

In the following example two [targets](https://w3id.org/imec/rml/yarrrml/spec/#targets) are defined:
`lt_persons` using a direct HTTP request and  `lt_persons_acl` uses a linked HTTP request using [=rel=] relation `acl`. 
Both targets require [=authentication=], using the same [=email=], [=password=], [=webId=], and [=oidcIssuer=] parameters.

<aside class="ex-yarrrml">

```yaml
targets:
  lt_persons:
    type: directhttprequest
    access: "https://pod.playground.solidlab.be/user1/persons"
    referenceFormulation: turtle
    authentication: auth
  lt_persons_acl:
    type: linkedhttprequest
    access: "https://pod.playground.solidlab.be/user1/persons"
    rel: acl
    referenceFormulation: turtle
    authentication: auth

authentications:
  auth:
    type: cssclientcredentials
    email: user1@pod.playground.solidlab.be
    password: user1
    webId: "https://pod.playground.solidlab.be/user1/profile/card#me"
    oidcIssuer: "https://pod.playground.solidlab.be/"
```
</aside>

<aside class="ex-rml">

```turtle
<#lt_persons> a rml:LogicalTarget ;
  rml:serialization formats:Turtle ;
  rml:target [
    a rml:Target, rmle:HttpRequest ;
    htv:absoluteURI "https://pod.playground.solidlab.be/user1/persons" ;
    rmle:userAuthentication <#auth> ; 
  ] ;
. 

<#lt_persons_acl> a rml:LogicalTarget ;
  rml:serialization formats:Turtle ;
  rml:target [
    a rml:Target, rmle:LinkedHttpRequest ;
    rmle:linkingAbsoluteURI "https://pod.playground.solidlab.be/user1/persons" ;
    rmle:linkRelation "acl" ;
    rmle:userAuthentication <#auth> ; 
  ] ;
. 

<#auth> a rmle:CssClientCredentialsAuthentication ;
  rmle:authEmail "user1@pod.playground.solidlab.be" ;
  rmle:authPassword "user1" ;
  rmle:authWebId <https://pod.playground.solidlab.be/user1/profile/card#me> ;
  rmle:authOidcIssuer <https://pod.playground.solidlab.be/> ;
.
```
</aside>
