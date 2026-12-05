# url-shortener-api

A small URL shortener with a JSON HTTP API, written in pure Python (standard library only, nothing to install). It stores links in SQLite, turns each id into a short base62 code, redirects visitors and counts clicks.

## What it does

- Shorten a link: `POST /api/links` with `{"url": "https://...", "alias": "optional"}`
- Open a short link: `GET /<code>` redirects (302) to the long URL and counts a click
- See stats: `GET /api/links/<code>` returns the url and the click count
- Delete a link: `DELETE /api/links/<code>`
- Only `http` and `https` links are accepted. Custom aliases are 3 to 32 letters, digits, `-` or `_`.

## How it works

1. The link is saved in SQLite and gets a row id.
2. The id (plus 1000, so codes are not tiny) is converted to base62 (`0-9a-zA-Z`). Id 1 becomes `g9`.
3. Opening `/<code>` looks the code up, adds one to `clicks` and redirects.
4. A lock guards the database, so the threaded server can handle many requests at once.

## Key files

| File | Purpose |
| --- | --- |
| `shortener/codec.py` | base62 encode and decode |
| `shortener/store.py` | SQLite storage, validation, click counting |
| `shortener/app.py` | HTTP handler and server |
| `shortener/__main__.py` | command line entry point |
| `tests/` | unit tests for the codec and store, plus API tests against a live local server |

## How to run

```bash
python -m shortener --port 8000 --db links.db

curl -XPOST localhost:8000/api/links -d '{"url":"https://example.com"}'
# {"code": "g9", "short_url": "http://localhost:8000/g9"}
curl -i localhost:8000/g9          # 302 to https://example.com
curl localhost:8000/api/links/g9   # {"code": "g9", "url": "...", "clicks": 1}
```

Run the tests (11 tests):

```bash
python -m unittest discover -v
```

## What I learned

- Base62 keeps codes short and URL safe.
- Validate input at the edge: only http and https links, simple alias rules.
- SQLite with a lock is enough for a small threaded server.
- Starting a real server on a free port makes API tests simple and honest.

## AI assistance

This project was planned, written and tested with an AI assistant working on behalf of the repository owner. The code was run and tested before upload (11 passing tests).
