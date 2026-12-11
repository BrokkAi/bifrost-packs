# urllib3 forwards credential headers on cross-host redirects

These fixtures qualify
`bifrost.security.python.urllib3-redirect-credential-forwarding-affected-version`,
the urllib3 part of BrokkAi/bifrost-packs#423:

| Advisory | Affected urllib3 2.x | Forwarded header | Path |
| --- | --- | --- | --- |
| CVE-2023-43804 (GHSA-v845-jxx5-vc9f) | 2.0.0 to 2.0.5 | `Cookie` | `PoolManager`, `ProxyManager`, `urllib3.request` |
| CVE-2024-37891 (GHSA-34jh-p97f-mpxf) | 2.0.0 to 2.2.1 | `Proxy-Authorization` | `PoolManager`, `ProxyManager`, `urllib3.request` |
| CVE-2026-44431 (GHSA-qccp-gfcp-xxvc) | 2.0.0 to 2.6.3 | `Authorization`, `Cookie`, `Proxy-Authorization` | a connection pool's `request` or `urlopen` with `assert_same_host=False` |

The rule binds each call with `:proof exact` to a member of one of the four
urllib3 packs in `semantic-packs/python/http-client/`, and keeps only the
record ids of the ranges on which that header is forwarded. Each case directory
is its own workspace with the policy and an app. The urllib3 version comes from
a pinned requirement, `uv.lock` or `poetry.lock`. The cases carry no model
copies: the packs come from the bundle (see Validation).

`affected-2-0-5`, `uv-lock-2-2-1`, `poetry-lock-2-6-3`, `fixed-2-7-0` and
`unpinned` share one `app.py`:

| Line | Call |
| --- | --- |
| 6 | `PoolManager().request(..., headers={"Cookie": ...})` |
| 11 | `PoolManager(num_pools=4).urlopen(..., headers={"proxy-authorization": ...})` |
| 15 | `urllib3.request(..., headers={"Accept": ..., "Cookie": ...})` |
| 20 | `ProxyManager(...).request(..., headers={"Proxy-Authorization": ...}, redirect=True, retries=3)` |
| 25 | `HTTPConnectionPool(host).urlopen(..., headers={"Authorization": ...}, assert_same_host=False)` |
| 30 | `HTTPSConnectionPool(host, port=443).request(..., headers={"Cookie": ...}, assert_same_host=False)` |

## Validation

Released Bifrost 0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
archive SHA-256 verified against its `.sha256` asset, executable SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8`),
evaluation date 2026-12-11, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, and a fresh home and `BIFROST_CACHE_DIR`
for each run.

`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names a bundle that the released 0.15.5
producer (`bifrost-semantic-pack-v0.15.5-x86_64-unknown-linux-gnu.tar.gz`,
archive and executable SHA-256 as pinned in `native-generation.json`, run under
Docker) generated from the four urllib3 specs and merged. No packs release
delivers these packs yet. Every case was run twice with the same result.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/urllib3-redirect-credential-forwarding-affected-version.rqlp
```

| Case | urllib3 evidence | Selected pack | Result |
| --- | --- | --- | --- |
| `affected-2-0-5` | `requirements.txt` `urllib3==2.0.5` | `-2-0-0-` | complete; 6 definite findings: lines 6, 11, 15, 20, 25 and 30 |
| `uv-lock-2-2-1` | `uv.lock` 2.2.1 (`pyproject.toml` asks `>=2,<3`) | `-2-0-6-` | complete; 4 definite findings: lines 11, 20, 25 and 30. The `Cookie` calls at 6 and 15 are fixed in 2.0.6 |
| `poetry-lock-2-6-3` | `poetry.lock` 2.6.3 (`pyproject.toml` asks `^2.6`) | `-2-2-2-` | complete; 2 definite findings: the pool calls at 25 and 30 |
| `fixed-2-7-0` | `requirements.txt` `urllib3==2.7.0` | `bifrost.python-urllib3-declarations` 0.2.0 | complete; 0 findings. Every call binds to a fixed-range record |
| `near-miss` | `requirements.txt` `urllib3==2.0.5` | `-2-0-0-` | complete; 0 findings. See below |
| `unpinned` | `pyproject.toml` `urllib3>=2`, no lockfile | none | `not_run` (`qualified-call-locator-zero`), not clean |

`near-miss/app.py` pins an affected release. It makes, in order:
`redirect=False`; `retries=False`; `retries=` a `Retry` with
`remove_headers_on_redirect`; only an `Authorization` header on a
`PoolManager`, which 2.x always strips there; `cookie:` inside a header value,
not a key; a pool `urlopen` without `assert_same_host=False`, which raises
`HostChangedError` instead of following another host; `redirect=` from a
variable; an application class whose `request` method takes `headers=`;
`PoolManager.urlopen` with `False` as its third positional argument
(`redirect`); `retries=0`, which raises `MaxRetryError` on the first redirect;
`Cookie` inside a JSON string value, after a comma; `Vary: Cookie`; and a
commented-out `Cookie` entry.

The existing `urllib3-tls-verification-disabled` positive app, pinned to 2.0.5
and run with the same bundle and no model copies, is complete with its 8
findings: the 2.0.x packs declare the members it binds.

With `packs/v0.21.0` instead (native archive SHA-256 verified against its
`.sha256` asset), whose urllib3 0.1.0 declares no request members, the pinned
cases are `not_run` (`qualified-call-locator-partial`: the 0.1.0 model gives
`HTTPSConnectionPool` no `urlopen` and no runtime ancestry) and `unpinned` is
`not_run` (`qualified-call-locator-zero`). Adding copies of the 2.0.x to 2.6.x
packs to the workspace doesn't help while urllib3 0.1.0 is also active, in the
bundle or in the set compiled into Bifrost 0.16.0: both are selected and the
locators are ambiguous (`not_run`, `qualified-call-locator-ambiguous`).

## Known limits

- Headers passed through a variable, a settings object or a `**kwargs`
  spread are not examined, nor are default headers given to the `PoolManager`
  constructor. A clean run doesn't prove no credential is forwarded.
- A call that passes `retries=` a `Retry` object or a variable is not
  reported, even when that `Retry` still follows redirects without stripping
  the header; the rule can't read the object's settings.
- The rule has no key-only matcher. It needs a string literal in the dict
  that is exactly the header name, and the name in key position in the
  literal's text (opening it or after a comma, then a colon). A dict whose
  value is exactly `"Cookie"` and that also holds `, "Cookie":` inside another
  string value would still match (bifrost-dev#20990 asks for a key pattern).
- Retry settings given to a pool's constructor are not read. A connection
  pool built with `retries=False` or `retries=0` returns a cross-host redirect
  instead of following it, but its `urlopen(..., assert_same_host=False)` is
  still reported. On the `PoolManager` path this doesn't arise: before 2.5.0,
  `PoolManager(retries=False)` did not stop the manager from following
  redirects (GHSA-pq67-6m6q-mj2v), and that path is affected only before
  2.2.2.
- Pools reached through `connection_from_url` or `PoolManager.connection_from_url`
  have no declared type and are not bound.
- urllib3 1.26.x is affected by all three advisories but has no reviewed
  model, so no pack activates and the rule is not run there.
- requests (CVE-2023-32681, `Proxy-Authorization` leaked on redirect before
  2.31.0) is not covered: the reviewed requests model starts at 2.32.0.
