# Python HTTP-client declaration packs

These packs declare the request surface of requests, httpx, aiohttp and
urllib3 that the TLS-verification rules for BrokkAi/bifrost-packs#427 and the
urllib3 and aiohttp redirect rules for #423 and #424 use:

- `bifrost.security.python.requests-tls-verification-disabled`
- `bifrost.security.python.httpx-tls-verification-disabled`
- `bifrost.security.python.aiohttp-tls-verification-disabled`
- `bifrost.security.python.urllib3-tls-verification-disabled`
- `bifrost.security.python.urllib3-redirect-credential-forwarding-affected-version`
- `bifrost.security.python.aiohttp-redirect-credential-forwarding-affected-version`
- `bifrost.security.python.process-input-to-aiohttp-cookie-jar-load` (#441)

| Pack | Version | Activates on | Reviewed at |
| --- | --- | --- | --- |
| `bifrost.python-requests-declarations` | 0.1.0 | `pkg:pypi/requests` `>=2.32.0, <2.35.0` | v2.32.0, v2.32.5, v2.33.0, v2.33.1, v2.34.0, v2.34.2 |
| `bifrost.python-httpx-declarations` | 0.1.0 | `pkg:pypi/httpx` `>=0.28.0, <0.29.0` | 0.28.0, 0.28.1 |
| `bifrost.python-aiohttp-3-12-8-declarations` | 0.1.0 | `pkg:pypi/aiohttp` `>=3.12.8, <3.13.4` | v3.12.8, v3.13.3 |
| `bifrost.python-aiohttp-3-13-4-declarations` | 0.1.0 | `pkg:pypi/aiohttp` `>=3.13.4, <3.14.0` | v3.13.4, v3.13.5 |
| `bifrost.python-aiohttp-3-14-0-declarations` | 0.1.0 | `pkg:pypi/aiohttp` `>=3.14.0, <3.14.1` | v3.14.0 |
| `bifrost.python-aiohttp-declarations` | 0.2.0 | `pkg:pypi/aiohttp` `>=3.14.1, <3.15.0` | v3.14.1, v3.14.5 |
| `bifrost.python-aiohttp-cookie-jar-3-0-0-declarations` | 0.1.0 | `pkg:pypi/aiohttp` `>=3.0.0, <3.14.0` | every 3.x tag from v3.0.0 to v3.13.5 |
| `bifrost.python-urllib3-2-0-0-declarations` | 0.1.0 | `pkg:pypi/urllib3` `>=2.0.0, <2.0.6` | 2.0.0, 2.0.5 |
| `bifrost.python-urllib3-2-0-6-declarations` | 0.1.0 | `pkg:pypi/urllib3` `>=2.0.6, <2.2.2` | 2.0.6, 2.2.1 |
| `bifrost.python-urllib3-2-2-2-declarations` | 0.1.0 | `pkg:pypi/urllib3` `>=2.2.2, <2.7.0` | 2.2.2, 2.6.3 |
| `bifrost.python-urllib3-declarations` | 0.2.0 | `pkg:pypi/urllib3` `>=2.7.0, <2.9.0` | 2.7.0, 2.8.0 |

Each signature is copied from the runtime definition (the `else` branch of the
`TYPE_CHECKING` split where a library has one) at the tags above. Every tag in
a range gave the same signatures for the declared members. A range ends where a
signature changed or where nothing later was reviewed:

- requests 2.34.0 added an explicit `params` formal to `Session.get`. The pack
  has one shard for the shared surface (2.32.0 up to 2.35.0) and one
  `Session.get` shard for each signature.
- aiohttp 3.12.5 and 3.13.4 changed the `ClientSession` and `TCPConnector`
  constructors, 3.12.8 added `preemptive` to `DigestAuthMiddleware`, and
  3.14.0 changed the `ClientSession` constructor and `ws_connect`. Releases
  before 3.12.8 are not claimed.
- httpx 1.0 is still in development and changes the client API.

## urllib3 version ranges

The four urllib3 packs declare the same members. Only their record ids, which
carry the range (`member.python.urllib3-2-0-0.<...>`), and their activation
differ. `bifrost.python-urllib3-declarations` keeps its 0.1.0 record ids;
0.2.0 narrows it to the fixed releases and adds the #423 members. The ranges
end where urllib3 stopped forwarding a credential header on a redirect to
another host:

- 2.0.6 strips `Cookie` (CVE-2023-43804);
- 2.2.2 strips `Proxy-Authorization` (CVE-2024-37891);
- 2.7.0 strips all three on a connection pool's `urlopen` with
  `assert_same_host=False` (CVE-2026-44431).

The split is several packs, not one pack with several shards, because the
pinned producer (0.15.5, and 0.16.0 too) refuses an authored model whose shards
activate on different ranges: "authored semantic model shards must repeat the
pinned activation exactly". `research/python-urllib3-redirect/genpacks.py`
writes the four models and their specs from the released 0.1.0 model; run it
with `--check` to confirm they are current.

The ranges must not overlap. Two selected packs that declare the same class
make every locator on it ambiguous ("is not one class"), and the rules are then
not run. For the same reason a bundle that still carries urllib3 0.1.0
(`>=2.0.0, <2.9.0`), such as `packs/v0.21.0` or the set compiled into Bifrost
0.16.0, can't be combined with workspace copies of the 2.0.x to 2.6.x packs.

## aiohttp version ranges

The four aiohttp packs follow the urllib3 design. They declare the same
members (0.1.0's, plus `DigestAuthMiddleware`); their record ids carry the
range (`member.python.aiohttp-3-12-8.<...>`) and
`bifrost.python-aiohttp-declarations` keeps its 0.1.0 record ids. 0.2.0
narrows it to `>=3.14.1, <3.15.0`. The ranges end where aiohttp stopped
forwarding a credential to a redirect's new origin, and each also ends where
a declared signature changed:

- 3.13.4 drops the `Cookie` and `Proxy-Authorization` headers
  (CVE-2026-34518);
- 3.14.0 drops the request's own `cookies=` (CVE-2026-47265);
- 3.14.1 scopes `DigestAuthMiddleware` to the request's origin
  (CVE-2026-54276).

`research/python-aiohttp-redirect/genpacks.py` writes the four models and
specs from the released 0.1.0 model; `--check` reports stale output, and
`--verify-source <aiohttp clone>` compares every declared signature with the
source at each tag of each range (20 tags, 3.12.8 to 3.14.5). As for urllib3,
a bundle that still carries aiohttp 0.1.0 (`>=3.14.0, <3.15.0`), such as
`packs/v0.23.0`, can't be combined with a workspace copy of the 3.14.0 pack.

## Activation

The packs need `pkg:pypi/<name>` activation evidence. Bifrost 0.15.4 derives
it from `uv.lock`, `poetry.lock`, pinned requirements, or a declared Python
environment (bifrost-dev#14581). Without that evidence no member resolves and
each rule reports `not_run`, which is not a clean result.

`native-generation.json` builds the httpx, aiohttp and urllib3 packs, and
`packs/v0.18.0` is the first packs release that delivers them (urllib3 0.1.0).
The three urllib3 2.0.x to 2.6.x packs and urllib3 0.2.0 are jobs from #423 on;
no packs release delivers them yet. Nor does one deliver the three aiohttp
3.12.8 to 3.14.0 packs or aiohttp 0.2.0 (#424). The requests pack
is not a job. The pinned 0.15.3 producer requires every shard of an authored
model to repeat the spec's activation exactly, and this pack's two `Session.get`
shards activate on narrower ranges than its shared shard. Until the pack is
restructured, a workspace supplies it in `.bifrost/semantic-models`, as the
fixtures in `fixtures/policy/bifrost.security/python-http-client-tls-verification`
do. All six rules stay opt-in.

## Reviewed claims

- `requests.get`, `options`, `head`, `post`, `put`, `patch`, `delete` and
  `request` are defined in `requests/api.py` and re-exported by
  `requests/__init__.py`. They forward `**kwargs`, including `verify`, to
  `Session.request`. `requests.Session` is `requests.sessions.Session`;
  `__enter__` returns the session. `requests.session()` returns a new `Session`.
- `httpx.get` and the other top-level functions in `httpx/_api.py` take
  keyword-only `verify`. `httpx.Client` and `httpx.AsyncClient`
  (`httpx/_client.py`) take keyword-only `verify` in `__init__`; their request
  methods take no `verify` in 0.28.
- `aiohttp.request` and the `ClientSession` request methods forward `**kwargs`
  to `ClientSession._request`, which takes `ssl` and the deprecated
  `verify_ssl`. `ClientSession.ws_connect` and `TCPConnector.__init__` take both
  keywords directly. `ClientSession.__aenter__` returns the session.
  `aiohttp.DigestAuthMiddleware` is
  `aiohttp.client_middleware_digest_auth.DigestAuthMiddleware`; its
  constructor takes `login`, `password` and, from 3.12.8, `preemptive`.
- `urllib3.PoolManager`, `ProxyManager`, `connection_from_url` and
  `proxy_from_url` forward `**kw` to the connection pool.
  `HTTPSConnectionPool.__init__` declares `cert_reqs` and `assert_hostname`.
  `resolve_cert_reqs` accepts `"CERT_NONE"` and `"NONE"` for `ssl.CERT_NONE`.
- `RequestMethods.request` (`urllib3/_request_methods.py`) is inherited by
  `PoolManager`, `ProxyManager`, `HTTPConnectionPool` and
  `HTTPSConnectionPool`; each pack states it on all four owners.
  `PoolManager.urlopen` and `ProxyManager.urlopen` take `redirect` and
  `**kw`. `HTTPConnectionPool.urlopen`, which `HTTPSConnectionPool` inherits,
  takes `headers`, `retries`, `redirect` and `assert_same_host`.
  `urllib3.request` takes them keyword-only. The signatures are the same at
  every tag from 2.0.0 to 2.8.0.

Declared parameter types are `builtins.object`: the rules select on identity
and keywords, not types. Return types are declared only where a rule needs a
receiver (`Session.__enter__`, `requests.session`, `ClientSession.__aenter__`).

## Not declared

- Response objects, adapters, transports (`httpx.HTTPTransport`), cookie jars,
  auth classes and `requests.adapters.HTTPAdapter`.
- Attribute writes such as `session.verify = False`.
- urllib3 1.x, requests before 2.32, httpx before 0.28 and aiohttp before
  3.12.8.
- `PoolManager.connection_from_url` and the other pool factories: their
  results have no declared type, so a pool reached through them has no exact
  receiver.

The packs carry the repository's `Apache-2.0` model license. They describe API
identity, not library code, and set `safety.review_required: false` as
first-party content.

## aiohttp CookieJar

`bifrost.python-aiohttp-cookie-jar-3-0-0-declarations` declares only the
`aiohttp.cookiejar.CookieJar` class (alias `aiohttp.CookieJar`), its
constructor and `load(file_path)`. From 3.0.0 up to 3.14.0, `load` passes the
file to `pickle.load` (CVE-2026-34993); 3.14.0 uses a restricted unpickler. The
pack covers only the affected releases. Its record ids carry the range
(`member.python.aiohttp-cookie-jar-3-0-0.<...>`).
- It declares no `aiohttp` module type, so it coexists with the redirect packs
  above.
- The constructor declares the union of its keyword-only formals: `unsafe` and
  `loop` from 3.0.0, `quote_cookie` from 3.7.0 and `treat_as_secure_origin`
  from 3.8.0.

`research/python-aiohttp-cookie-jar/genpacks.py` writes the pack, and `--check`
fails when it is stale. `--verify-source <aiohttp clone>` checks the export, the
signatures and the `pickle.load` call at every 3.x tag: 104 affected tags and 0
mismatches, and no `pickle.load` from 3.14.0. The pack has no spec in
`native-generation.json` yet.
