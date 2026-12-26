# Changelog

All notable changes to `snookerapi` are listed here. Versions follow [Semantic Versioning](https://semver.org).

## 1.0.0

The first release, with 31 endpoints of the [Snooker API](https://snookerapi.net).

- `Client` and `AsyncClient`, with the same resources and calls.
- `items()` and `pages()` follow every page.
- Retries for the minute's limit, server errors and lost connections. A spent quota is never retried.
- One exception for each kind of error, with the API's code, message and a link to its documentation.
- Fully typed. One dependency, httpx.
