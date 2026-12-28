# Changelog

Notable changes are listed here. This project follows [Semantic Versioning](https://semver.org/).

## [0.1.2] - 2026-12-28

### Fixed

- `scripts/find_sessions.py` missed three cases: a value written right after `密碼` or `密碼是` with more text behind it, `Authorization` headers with other schemes, and passwords that start with `basic` or `bearer`.

## [0.1.1] - 2026-12-28

### Fixed

- `scripts/find_sessions.py` now also masks quoted values such as `"password": "..."`, `Bearer` and `Basic` headers, URLs without a user name, private key blocks and more token formats.

## [0.1.0] - 2026-12-28

First release.
