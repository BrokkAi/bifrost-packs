# Python Incomplete URL Substring Sanitization

Expected findings (all definite): `helpers.py:5, 9, 17, 33-38, 52-55, 66-67, 78, 82, 84, 88-90, 101-114`; `request_keys.py:8-14, 18-24, 28-29, 33-34`; `upstream/urltest.py:8, 10`.

Near misses: boundary-aware suffix at `helpers.py:13, 39` and `upstream/urltest.py:16`; scheme-anchored prefix at `helpers.py:21` and `upstream/urltest.py:19`; parsed hostname equality at `helpers.py:25`; allowlist membership at `upstream/urltest.py:13`; reversed membership at `helpers.py:29`. File names, invalid host labels, unrelated identifiers and the issue reproduction at `helpers.py:40-45, 56-60, 72-77, 83, 91-97` remain clean. Request-provenance near misses at `helpers.py:118-124` (non-URL keys, a non-URL `str()` operand, a non-URL callee, and a boundary-aware suffix on `get_host()`) also remain clean. In `request_keys.py:35, 39-50`, these remain clean: a name without URL vocabulary, a non-URL key, a mapping of other values keyed by a host or URL, a `.get` default that is a URL, a whole `getlist` result, a boundary-aware suffix and an exact comparison.

Request provenance kept from the previous rule (`helpers.py:101-114`): URL-returning calls (`get_host`, `build_absolute_uri`, `get_full_path`, `geturl`, URL-named callees such as `get_url`), subscripts and `.get(...)` reads with a URL or header string key (`url`, `next`, `redirect`, `HTTP_HOST`, `HTTP_REFERER`, `Origin`, `X-Forwarded-Host`), `str(...)`, and chained normalization wrappers.

Added for #663 (`request_keys.py`):

- keys that are names with URL vocabulary (`request.META[HOST_KEY]`, `request.META[settings.HOST_HEADER]`), on request and environment mappings only;
- nested calls in `.get(...)` defaults and in the arguments of URL-returning calls;
- `request.args.getlist("next")[0]`;
- `removeprefix` and `removesuffix` as normalization wrappers.

Calls and `.get(...)` keys are matched structurally. Released 0.16.0 still has no Python `subscript` kind (bifrost-dev#7432), so subscripts are matched by a `text/regex` over the operand's source text (#694).

Aliases without URL vocabulary (`h = request.get_host()`) belong to the companion rule `bifrost.security.python.incomplete-url-alias-sanitization`.

The upstream Flask request/redirect wrappers were omitted. This public structural rule models no framework source or sink. Name matching is heuristic. Generic `next` and `target` names match only as whole names; `location` alone is excluded. Plural names are excluded, but singular-token collection names such as `host_list` can still match.

Semantic models: none.

Validation: **Complete**, 55 definite findings at the lines above, policy hash `a8f2a0044ef393c84e349c77fb5fe2a81f481b60d61f12c0ce61f74e0090dd10`. Validated on 2026-12-14 with released Bifrost 0.16.0 (build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.22.0` bundle. The 37 findings of the previous version are unchanged.

Run from this fixture directory:

```console
bifrost --root . --policy-file .bifrost/policies/incomplete-url-substring-sanitization.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-14
```
