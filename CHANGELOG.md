# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## Unreleased

### Added

- Release instructions
- Reference to YARRRML-Parser and tests

### Changed

- Author and editor list
- Respec fixes

### Added

- Target types `void`, `dcat`, and `sd` in the table of target types.
- An example of a function on a subject, and text for the sections Datatypes, Languages, and Graphs.

### Fixed

- Generic headers instead of accept and content-type for access/httprequest
- Examples use `mappings` instead of `mapping`, with a note that `mapping` and `m` are short keys.
- The compression `targzip` is called `targz`, as in RML-IO and YARRRML-Parser, which never supported `targzip`.
- Typos.

## [1.4.0] - 2025-02-26

### Added
- An extension explaining how to generate [IncRML](https://www.semantic-web-journal.net/system/files/swj3674.pdf), added in the `incrml` directory.
- HTTP access and dynamic targets.

## [1.3.0] - 2023-01-26

### Added
- Pronunciation
- Web of Things support
- Target support

### Fixed
- Add virtuoso, myssqlserver to type and sql2008 to queryformulation (see [issue 32](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/32))
- Example 27 (mapping with one data source using shortcuts)
- Example 74 (mapping with two datatypes)
- Some typo's
- Added shortcut for `predicateobjects` to list of shortcuts for keys.
- Link to D2RQ.

## [1.2.1] - 2020-08-27

### Fixed
- Clarify access type and query formulation (see [issue 30](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/30))

## [1.2.0] - 2020-07-31

### Added
- Explain "s" and "o" for conditions when linking (see [issue 27](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/27))
- Section about external references (see [issue 29](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/29))

### Fixed
- Example 30 is wrong (see [issue 28](https://gitlab.ilabt.imec.be/yarrrml/spec/-/issues/28))

## [1.1.0] - 2020-01-22

### Added
- Reference to parser as reference implementation (see [issue 25](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/25))

### Fixed
- Link to previous version

### Removed
- Duplicate logos (see [issue 21](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/21))
- Test files (see [issue 22](https://gitlab.ilabt.imec.be/yarrrml/spec/issues/22))

## [1.0.0] - 2020-01-22

### Added
- Release v1.0.0

[1.4.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.3.0...v1.4.0
[1.3.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.2.1...v1.3.0
[1.2.1]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.2.0...v1.2.1
[1.2.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.1.0...v1.2.0
[1.1.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/compare/v1.0.0...v1.1.0
[1.0.0]: https://gitlab.ilabt.imec.be/yarrrml/spec/-/tags/v1.0.0
