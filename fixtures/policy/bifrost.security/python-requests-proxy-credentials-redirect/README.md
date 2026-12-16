# requests proxy credentials sent to an HTTPS redirect target fixture

Qualifies `bifrost.security.python.requests-proxy-credentials-redirect-affected-version`
(BrokkAi/bifrost-packs#751; CVE-2023-32681, GHSA-j8r2-6x86-q33q; CWE-200).
- The rule reports requests request functions and `Session` request methods
  whose own `proxies=` dict literal maps the `https` key to a proxy URL with
  a username and a password, with redirects on, on requests 2.7.0 to 2.30.x.
  `rebuild_proxies` reads only that key for an HTTPS target, and adds the
  header only when both parts are non-empty.
- It needs `bifrost.python-requests-2-7-0-declarations` (see
  `semantic-packs/python/http-client/README.md`).
- It is opt-in.

Each subdirectory is its own workspace, and `app.py` is the same in every one.

## Cases

`app.py` positives:
- line 8: `requests.get` with an `https` proxy that carries credentials;
- line 13: `Session.post` with `allow_redirects=True`, where only the `https`
  entry has credentials;
- line 22: `requests.get` imported as `fetch`, with a SOCKS proxy;
- line 26: `Session.request`;
- line 30: `requests.head` with `allow_redirects=True`;
- line 79: a password that contains `**`.

Near misses, never reported:
- line 34: a proxy URL without credentials;
- line 38: credentials only on the `http` proxy, which an HTTPS redirect
  target does not use;
- line 42: `allow_redirects=False`;
- line 46: `requests.head`, which does not follow redirects by default;
- line 50: the proxies dict in a module variable, which the rule does not
  follow;
- line 54: a username without a password;
- line 58: credentials only on `all`, `HTTPS` and `https://host` entries,
  which `rebuild_proxies` does not read;
- line 63: the credential-bearing `https` entry is commented out;
- line 70: `allow_redirects=False` passed positionally to `Session.request`;
- line 75: a `**` spread after the `https` entry, which may replace it.

Known limits, not covered by a case: the rule matches the `https` entry, the
`**` spread and a second `https` key in the dict literal's source text. A
password that contains `,**`, another string value that quotes an `"https":`
entry, or a commented-out second `https` entry can therefore hide a leak or
report one that cannot happen.

## Results

Same results on Bifrost 0.16.0 and 0.17.0, with only the requests 2.7.0 pack:

| Workspace | Evidence | Result |
| --- | --- | --- |
| `affected-2-28-2` | `requirements.txt` `requests==2.28.2` | lines 8, 13, 22, 26, 30 and 79; `complete` |
| `uv-lock-2-30-0` | `uv.lock` 2.30.0 | the same |
| `fixed-2-31-0` | `requirements.txt` `requests==2.31.0` | 0 findings; `inconclusive (partial_discovery)` |
| `unpinned` | `pyproject.toml` `requests>=2.20`, no lockfile | 0 findings; `inconclusive (partial_discovery)` |

On the fixed and unpinned workspaces no pack activates, so no call resolves.
The run says so, and 0 findings there is not a clean result.
