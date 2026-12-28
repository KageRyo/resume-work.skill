# Changelog

Notable changes are listed here. This project follows [Semantic Versioning](https://semver.org/).

## [0.1.5] - 2026-12-28

### Changed

- `scripts/find_sessions.py` no longer shows a prompt that mentions a password, token, key, account or `ssh` login. Earlier versions kept the text around the word, and could show the secret in some phrasings.
- Password-like text that contains a slash is now hidden too.

## [0.1.4] - 2026-12-28

### Fixed

- `scripts/find_sessions.py` missed a password after an `ssh` command with options, such as `ssh -p 22 user@host`, and a plain-word password written before the keyword, as in `<value> 是密碼`.

## [0.1.3] - 2026-12-28

### Changed

- `scripts/find_sessions.py` no longer guesses where a secret ends. When a prompt mentions a password, token, key, account name or an `ssh` login, everything after that word is hidden. Text that looks like a password is hidden even without such a word.

## [0.1.2] - 2026-12-28

### Fixed

- `scripts/find_sessions.py` missed three cases: a value written right after `密碼` or `密碼是` with more text behind it, `Authorization` headers with other schemes, and passwords that start with `basic` or `bearer`.

## [0.1.1] - 2026-12-28

### Fixed

- `scripts/find_sessions.py` now also masks quoted values such as `"password": "..."`, `Bearer` and `Basic` headers, URLs without a user name, private key blocks and more token formats.

## [0.1.0] - 2026-12-28

First release.
