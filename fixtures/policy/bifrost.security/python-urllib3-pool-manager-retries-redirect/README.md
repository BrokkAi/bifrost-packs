# urllib3 PoolManager retries ignored for redirects (#445)

`bifrost.security.python.urllib3-pool-manager-retries-redirect-affected-version`
reports `PoolManager`, `ProxyManager` and `proxy_from_url` calls whose
`retries` keyword is `False`, `0`, or a `Retry(...)` with `redirect`, `total`
or its first argument `False` or `0`, on urllib3 1.26.0 to 2.4.x. Those
releases ignore a constructor `retries` when `PoolManager.urlopen` follows a
redirect (CVE-2025-50181, GHSA-pq67-6m6q-mj2v; fixed in 2.5.0).

| Case | Pin | Expected on Bifrost 0.16.0 and 0.17.0 |
| --- | --- | --- |
| `affected-2-4-0` | `urllib3==2.4.0` | complete, `app.py` lines 5 to 12 |
| `affected-1-26-20` | `urllib3==1.26.20` | complete, `app.py` lines 5 to 12 |
| `fixed-2-5-0` | `urllib3==2.5.0` | complete, no findings |
| `unpinned` | `urllib3` with no version | not run (no version evidence; not a clean result) |

Run each case with every `bifrost.python-urllib3*` pack in
`semantic-packs/python/http-client` as a workspace semantic model.

Near misses in `app.py`: no retries, `Retry(3)`, `Retry(redirect=5)`,
`retries=None`, an `HTTPConnectionPool` with `retries=False`, and a
per-request `retries=False`. `per_request.py` builds a `PoolManager(retries=False)`
but sends its request with `redirect=False`, which every release honours, so
the module is skipped.

Known limits (also in the rule header): a retries value in a variable is not
read; an aliased import of `PoolManager` is not reported; `Retry` is matched
by name; urllib3 before 1.26.0 has no range pack, and the 1.26 packs are
source-only (not in the native release recipe yet); the `redirect=False` exclusion is per module, so one
such request hides every constructor in that module.
