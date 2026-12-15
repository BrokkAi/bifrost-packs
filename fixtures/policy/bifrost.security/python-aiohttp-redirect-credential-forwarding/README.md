# aiohttp forwards credentials to a redirect's new origin

These fixtures qualify
`bifrost.security.python.aiohttp-redirect-credential-forwarding-affected-version`
for BrokkAi/bifrost-packs#424. aiohttp's client follows redirects by default,
and on a redirect to another origin some releases keep a credential:

| Advisory | Affected | Credential | Fix |
| --- | --- | --- | --- |
| CVE-2026-34518 (GHSA-966j-vmvw-g2g9) | before 3.13.4 | `Cookie` and `Proxy-Authorization` request headers, also a session's default headers | 5351c980 |
| CVE-2026-47265 (GHSA-hg6j-4rv6-33pg) | before 3.14.0 | the request's own `cookies=` argument | f54c4085 |
| CVE-2026-54276 (GHSA-hpj7-wq8m-9hgp) | up to 3.14.0 | `DigestAuthMiddleware` answers a challenge from any origin | 38d16060, in 3.14.1 |

The rule reports, while redirects stay on (no `allow_redirects`, or
`allow_redirects=True`; `head` defaults to `False`, so for `head` only
`allow_redirects=True`; and not `max_redirects=1`):

- before 3.13.4: a `ClientSession` request method (`request`, `get`,
  `options`, `head`, `post`, `put`, `patch`, `delete`), `aiohttp.request` or
  the `ClientSession` constructor whose own `headers=` argument is a dict
  literal with a `Cookie` or `Proxy-Authorization` key, written as a string
  (any case) or as `hdrs.COOKIE` / `hdrs.PROXY_AUTHORIZATION`;
- before 3.14.0: a session request method with a `cookies=` argument that is
  not `None` and not an empty `{}`, `[]` or `()` literal;
- up to 3.14.0: every `DigestAuthMiddleware` constructor.

The version gate is the record id of the activated declaration pack. Four
packs in `semantic-packs/python/http-client/` declare the same aiohttp members
for disjoint ranges (see its README): `-3-12-8-` (3.12.8 up to 3.13.4),
`-3-13-4-` (3.13.4 up to 3.14.0), `-3-14-0-` (3.14.0 only) and
`bifrost.python-aiohttp-declarations` 0.2.0 (3.14.1 up to 3.15.0). The rule
keeps only the record ids of the ranges each credential is forwarded on, so a
call on a fixed release binds and is not reported.

Each case directory is its own workspace with the policy and an aiohttp
version from a different source. `affected-3-13-3`, `uv-lock-3-13-5`,
`poetry-lock-3-14-0` and `fixed-3-14-5` share one `app.py`, so the findings
show which advisories each release is affected by.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, archive SHA-256
verified against each `.sha256` asset), evaluation date 2026-12-15,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
and a fresh `BIFROST_CACHE_DIR` for each run.

`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names a bundle that the released 0.15.5
producer (`bifrost-semantic-pack-v0.15.5-x86_64-unknown-linux-gnu.tar.gz`,
archive and executable SHA-256 as pinned in `native-generation.json`, run under
Docker) generated from the four aiohttp specs and merged, with no rejected
entries. No packs release delivers these packs yet. Both engines gave the same
results.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/aiohttp-redirect-credential-forwarding-affected-version.rqlp
```

| Case | aiohttp evidence | Selected pack | Result |
| --- | --- | --- | --- |
| `affected-3-13-3` | `requirements.txt` `aiohttp==3.13.3` | `-3-12-8-` | complete; 10 definite findings: lines 7, 12, 17, 21 and 25 (headers), 30, 35 and 49 (`cookies=`; 49 is `head` with `allow_redirects=True`), 39 and 43 (`DigestAuthMiddleware`) |
| `uv-lock-3-13-5` | `uv.lock` 3.13.5 (`pyproject.toml` asks `>=3.12,<4`) | `-3-13-4-` | complete; 5 definite findings: lines 30, 35, 39, 43 and 49. The header calls are fixed in 3.13.4 |
| `poetry-lock-3-14-0` | `poetry.lock` 3.14.0 (`pyproject.toml` asks `~3.14.0`) | `-3-14-0-` | complete; 2 definite findings: the `DigestAuthMiddleware` lines 39 and 43 |
| `fixed-3-14-5` | `requirements.txt` `aiohttp==3.14.5` | `bifrost.python-aiohttp-declarations` 0.2.0 | complete; 0 findings. Every call binds to a fixed-range record |
| `near-miss` | `requirements.txt` `aiohttp==3.13.3` | `-3-12-8-` | complete; 0 findings. See below |
| `with-target` | `requirements.txt` `aiohttp==3.13.3` | `-3-12-8-` | inconclusive (`partial_discovery`); 2 definite findings at lines 6 and 11 |
| `unpinned` | `pyproject.toml` `aiohttp>=3.12`, no lockfile | none | `not_run`, not clean |

`near-miss/app.py` pins an affected release. It makes, in order: a `Cookie`
header and `cookies=` with `allow_redirects=False`; only an `Authorization`
header, which every release drops; `Cookie` as a header value; `cookie` as a
key inside a JSON string value; `Vary: Cookie`; `cookies=None`, `cookies={}`
and `cookies=[]`; `head` with a `Cookie` header or `cookies=` and no
`allow_redirects`, which `head` turns off by default; `max_redirects=1`,
which raises `TooManyRedirects` before the redirected request; a commented-out
`Cookie` entry; `allow_redirects=` from a variable; headers from a `**`
spread; `cookies=` on the `ClientSession` constructor, which go to the
session's cookie jar and are not the advisory's per-request cookies; and an
application class whose `get` takes `headers=` and `cookies=`.

`with-target` reaches the session through `async with aiohttp.ClientSession()
as session`. The findings are reported, but the engine leaves the `as` target's
receiver lookup open, so the run is inconclusive, as for the aiohttp
TLS-verification fixtures.

The existing `aiohttp-tls-verification-disabled` positive app, with no model
copy, pinned in turn to 3.12.8, 3.13.3, 3.13.5, 3.14.0 and 3.14.5 and run with
the same bundle, is complete with its 6 findings on each: all four packs
declare the members it binds, so it now also runs on 3.12.8 to 3.13.x.

## Real projects

Bifrost 0.16.0 with a bundle of the four generated packs. None of these
projects pins aiohttp, so each copy was pinned to 3.13.3.

- gpt4free (e6dca3e): inconclusive, 0 findings, about 100 s CPU for the
  whole project; see #21777 below. `g4f/Provider` alone gives 2 definite
  findings, both real: `BlackboxPro.py:2712` sends the browser's cookies for
  blackbox.ai with `session.get(..., cookies=...)`, and `Gemini.py:1722`
  sends the Google auth cookies with `client.post(..., cookies=cookies)`,
  both with redirects on.
- django-nextjs (b1b4cc0), zlibrary (c9acd41) and ruia (c9b610b): complete,
  0 findings, 0.7 to 1.6 s CPU. They pass cookies only to the `ClientSession`
  constructor (the cookie jar), or as variables on a session parameter (see
  #21775 below), or not at all.
- hermes-osint, NLWeb, noisy and Anubis make no aiohttp call that sends a
  cookie or credential.

## Known limits

- Headers that reach the call through a variable, a settings object or a
  `**kwargs` spread are not reported, nor are cookies from a spread, so a clean
  run is not evidence that no credential is forwarded.
- A `ClientSession(headers={"Cookie": ...})` is reported at the constructor,
  where the credential is set. The rule doesn't follow the session to its
  requests, so it is reported even when every request turns redirects off
  or is a default `head`. Requests default to following redirects; move the
  header onto the requests that need it, or upgrade, to clear it.
- `cookies=` given a variable or another expression is reported, even when it
  may hold `None` or an empty mapping at run time: real code passes cookies
  through variables, and only literal `None` and empty literals are left out.
- A session passed in as an annotated parameter (`session: ClientSession`) is
  not reported: the engine finds the declared member but can't prove the call
  target exactly, and the run is inconclusive (BrokkAi/bifrost-dev#21775; the
  shipped `aiohttp-tls-verification-disabled` has the same gap). On gpt4free
  most of the `cookies=` call sites take this form.
- A file that builds a dict from `dir(builtins)` in a comprehension hides
  every finding in the project (BrokkAi/bifrost-dev#21777). gpt4free has one
  in `g4f/mcp/pa_provider.py`: its whole project, pinned to aiohttp 3.13.3,
  gives 0 findings, and `g4f/Provider` alone gives the 2 real `cookies=`
  findings (BlackboxPro.py and Gemini.py).
- `aiohttp.request(..., cookies=...)` is not reported: `aiohttp.request` puts
  those cookies in its session's cookie jar, not on the request, so the
  CVE-2026-47265 fix doesn't change it. `ws_connect` is not covered.
- Releases before 3.12.8 have no reviewed pack, so the rule is not run there.
- The same-host, other-port case (8b10afd4) and repeated credential headers
  (ee53d655) have no advisory and are not covered.
- A workspace that pins two aiohttp versions activates two packs and the
  member identity is ambiguous: the rule is not run.
