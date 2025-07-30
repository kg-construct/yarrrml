async function loadTurtle() {
    //this is the function you call in 'preProcess', to load the highlighter
    const worker = await new Promise(resolve => {
        require(["core/worker"], ({ worker }) => resolve(worker));
    });
    const action = "highlight-load-lang";
    const langURL =
        "https://cdn.jsdelivr.net/gh/redmer/highlightjs-turtle/src/languages/turtle.js";
    const propName = "hljsDefineTurtle"; // This funtion is defined in the highlighter being loaded
    const lang = "turtle"; // this is the class you use to identify the language
    worker.postMessage({ action, langURL, propName, lang });
    return new Promise(resolve => {
        worker.addEventListener("message", function listener({ data }) {
            const { action: responseAction, lang: responseLang } = data;
            if (responseAction === action && responseLang === lang) {
                worker.removeEventListener("message", listener);
                resolve();
            }
        });
    });
}

var respecConfig = {
    // check https://respec.org/docs/ for the meaning of these keys
    preProcess: [loadTurtle],
    specStatus: "unofficial",
        editors: [
          {
            name: "Els de Vleeschauwer",
            company: "Ghent University &ndash; imec &ndash; IDLab",
            orcid: "0000-0002-8630-3947",
            companyURL: "https://knows.idlab.ugent.be/"
          },
          {
            name: "Ben De Meester",
            company: "Ghent University &ndash; imec &ndash; IDLab",
            url: "https://ben.de-meester.org/#me",
            orcid: "0000-0003-0248-0987",
            companyURL: "https://knows.idlab.ugent.be/"
        }
        ],
        shortName: "YARRRML HTTP Request Access",
        xref: "web-platform",
        edDraftURI: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/",
        latestVersion: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/",
        publishDate:  "2025-07-30",
        otherLinks: [
          {
            key: "This Version",
            data: [{
              value: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/%thisDate%/",
              href: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/%thisDate%/"
            }]
          },
          {
            key: "Previous Version",
            data: [{
              value: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/%prevDate%/",
              href: "https://w3id.org/imec/rml/yarrrml/spec/target/dynamictarget/%prevDate%/"
            }]
          }
        ],
        localBiblio: {
          "RML": {
            title: "RDF Mapping Language",
            href: "https://kg-construct.github.io/rml-resources/portal/",
            //  status: "Unofficial draft",
            // publisher: "https://rml.io",
            //  date: "06 October 2020",
          },
          "RML-Core": {
            title: "RML-Core",
            href: "https://w3id.org/rml/core/spec",
            status: "Draft Community Group Report",
            publisher: "W3C",
            date: "16 February 2024"
          },
          "RML-IO": {
            title: "RML-IO",
            href: "https://w3id.org/rml/io/spec",
            status: "Draft Community Group Report",
            publisher: "W3C",
            date: "27 September 2023"
          },
          "RML-DYNAMIC-TARGET": {
            title: "RML Dynamic Target",
            href: "https://w3id.org/imec/rml/specs/target/dynamictarget",
            status: "Unoffical Draft",
            date: "13 January 2025"
          },
          "YARRRML": {
            title: "YARRRML",
            href: "https://w3id.org/imec/rml/yarrrml/spec/",
            status: "Unofficial Draft",
            date: "26 January 2023"
          },
          "RDF": {
            title: "RDF 1.1 Concepts and Abstract Syntax",
            href: "https://www.w3.org/TR/rdf11-concepts/",
            status: "W3C Recommendation",
            publisher: "W3C",
            date: "25 February 2014",
          },
          "Turtle": {
            title: "RDF 1.1 Turtle",
            href: "https://www.w3.org/TR/turtle/",
            status: "W3C Recommendation",
            publisher: "W3C",
            date: "25 February 2014",
          }
        }
    }
