# urllib3 request body sent to the target of a 303 redirect fixture

Qualifies two rules for BrokkAi/bifrost-packs#749 (CVE-2023-45803,
GHSA-g4mx-q9vg-27p4; CWE-200):
- `bifrost.security.python.urllib3-303-redirect-body-affected-version`, on
  urllib3 2.0.0 to 2.0.6;
- `bifrost.security.python.urllib3-1-26-303-redirect-body-affected-version`, on
  urllib3 1.26.0 to 1.26.17.

They report urllib3 calls that send a request body with redirects on. They are
two rules because `urllib3.request`, which the 2.x rule matches, does not exist
on 1.26, and a qualified locator that resolves to nothing leaves a rule not run.
Both are opt-in. They need the urllib3 packs in
`semantic-packs/python/http-client/` (see its `README.md`).

Each subdirectory is its own workspace, and `app.py` is the same in every one.

## Cases

`app.py` positives:
- line 11: `PoolManager.request` with `body=`;
- line 16: `fields=` on a `POST`, through `PoolManager` imported as `Manager`;
- line 21: a third positional argument on a `PUT` (2.x: `body`; 1.26:
  `fields`, which a `PUT` encodes into the body);
- line 26: `PoolManager.urlopen` with `body=`;
- line 31: `HTTPConnectionPool.urlopen` with a positional body;
- line 36: `ProxyManager.request` with `body=` and `retries=3`;
- line 76 (2.x only): a third positional argument on a `GET`, which is the
  body on 2.x and URL-encoded `fields` on 1.26;
- line 81: `fields=` with `method="POST"` passed by keyword;
- line 91: `HTTPSConnectionPool.urlopen` with `body=`.

Near misses, never reported:
- line 41: `fields=` on a `GET`, which go into the URL;
- line 46: no body;
- line 51: `body=None`;
- line 56: `redirect=False`;
- line 61: `retries=False`;
- line 66: `PoolManager.urlopen` with `redirect` passed positionally as `False`;
- line 71: `HTTPConnectionPool.urlopen` with `redirect` passed positionally as
  `False`;
- line 86: `HTTPConnectionPool.urlopen` with `retries` passed positionally as
  `False`.

Known limit, not covered by a case: on 2.x, `fields` or `json` passed
positionally to `request` (the fourth and sixth arguments) is not reported;
matching them exceeds the 256-pattern-node limit of one query.

## Results

Same results on Bifrost 0.16.0 and 0.17.0, with every urllib3 pack loaded:

| Workspace | Evidence | 2.x rule | 1.26 rule |
| --- | --- | --- | --- |
| `affected-1-26-17` | `requirements.txt` `urllib3==1.26.17` | `not_run` (no `urllib3.request` on 1.26) | lines 11, 16, 21, 26, 31, 36, 81 and 91; `complete` |
| `affected-2-0-6` | `requirements.txt` `urllib3==2.0.6` | lines 11, 16, 21, 26, 31, 36, 76, 81 and 91; `complete` | 0 findings; `complete` |
| `fixed-1-26-18` | `requirements.txt` `urllib3==1.26.18` | `not_run` | `not_run`: no pack covers 1.26.18 |
| `fixed-2-0-7` | `requirements.txt` `urllib3==2.0.7` | 0 findings; `complete` | 0 findings; `complete` |
| `unpinned` | `pyproject.toml` `urllib3>=1.26`, no lockfile | `not_run` | `not_run` |

`not_run` is not a clean result.
