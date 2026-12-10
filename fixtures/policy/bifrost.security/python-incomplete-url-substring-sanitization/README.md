# Python Incomplete URL Substring Sanitization

Expected findings (all definite): `helpers.py:5, 9, 17, 33-38, 52-55, 66-67, 78, 82, 84, 88-90, 101-114`; `upstream/urltest.py:8, 10`.

Near misses: boundary-aware suffix at `helpers.py:13, 39` and `upstream/urltest.py:16`; scheme-anchored prefix at `helpers.py:21` and `upstream/urltest.py:19`; parsed hostname equality at `helpers.py:25`; allowlist membership at `upstream/urltest.py:13`; reversed membership at `helpers.py:29`. File names, invalid host labels, unrelated identifiers and the issue reproduction at `helpers.py:40-45, 56-60, 72-77, 83, 91-97` remain clean. Request-provenance near misses at `helpers.py:118-124` (non-URL keys, a non-URL `str()` operand, a non-URL callee, and a boundary-aware suffix on `get_host()`) also remain clean.

Request provenance kept from the previous rule (`helpers.py:101-114`): URL-returning calls (`get_host`, `build_absolute_uri`, `get_full_path`, `geturl`, URL-named callees such as `get_url`), subscripts and `.get(...)` reads with a URL or header string key (`url`, `next`, `redirect`, `HTTP_HOST`, `HTTP_REFERER`, `Origin`, `X-Forwarded-Host`), `str(...)`, and chained normalization wrappers. Released 0.15.5 has no Python `subscript` structural kind, so these shapes are matched by a `text/regex` over the operand's source text.

Deliberate losses (#663): non-literal keys (`request.META[HOST_KEY]`), `.get(...)` defaults or call arguments with nested parentheses (`request.META.get("HTTP_HOST", default_host())`, `get_url(str(u))`), indexed list reads (`request.args.getlist("next")[0]`), and aliases without URL vocabulary (`h = request.get_host()`).

The upstream Flask request/redirect wrappers were omitted. This public structural rule models no framework source or sink. Name matching is heuristic, and aliases without URL vocabulary can be missed. Generic `next` and `target` names match only as whole names; `location` alone is excluded. Plural names are excluded, but singular-token collection names such as `host_list` can still match.

Semantic models: none.

Validation: **Complete**, 37 definite findings at the lines above, policy hash `b5514ea1e200aedd60d532c86e72034e1e7fb5a87b5cc673fb1790ddc3f3ba2e`. Validated on 2026-12-10 with released Bifrost 0.15.5 (build identity `5fddba999212cb83f5e44a7df5675bb13de4e83b`) and released Bifrost 0.16.0 (build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`); both give identical results.

Run from this fixture directory:

```console
bifrost --root . --policy-file .bifrost/policies/incomplete-url-substring-sanitization.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-10
```
