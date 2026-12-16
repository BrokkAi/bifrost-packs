# aiohttp static route with follow_symlinks fixture

Qualifies `bifrost.security.python.aiohttp-static-follow-symlinks-affected-version`
(BrokkAi/bifrost-packs#440, the aiohttp configuration variant; CVE-2024-23334,
GHSA-5h86-8mv2-jq9f; CWE-22).
- The rule reports `UrlDispatcher.add_static` and `web.static` calls with a
  `follow_symlinks` keyword whose value is not a falsy literal (`False`,
  `None`, `0`, or an empty string or container), on aiohttp
  3.0.0 to 3.9.1.
- It needs `bifrost.python-aiohttp-web-3-0-0-declarations` (see
  `semantic-packs/python/web-server/README.md`).
- It is opt-in.

Each subdirectory is its own workspace, and `app.py` is the same in every one.

## Cases

`app.py` positives:
- line 12: `app.router.add_static(..., follow_symlinks=True)`;
- line 18: `web.static(..., follow_symlinks=True)` in `app.add_routes`;
- line 25: `add_static` on a local copy of `app.router`;
- line 31: `follow_symlinks` set from a configuration value.

Near misses, never reported:
- lines 36 and 37: no `follow_symlinks`;
- line 43: `follow_symlinks=False`;
- lines 54 and 55: `follow_symlinks=None` and `follow_symlinks=0`, which aiohttp
  treats as off.

Line 48 calls `add_static` on an unannotated parameter. It doesn't bind and
leaves the run inconclusive.

| Case | aiohttp evidence | Result |
| --- | --- | --- |
| `affected-3-9-1` | `requirements.txt` `aiohttp==3.9.1` | lines 12, 18, 25 and 31; `inconclusive (partial_discovery)` |
| `poetry-lock-3-8-6` | `poetry.lock` 3.8.6 | the same |
| `fixed-3-9-2` | `requirements.txt` `aiohttp==3.9.2` | `not_run`: the pack does not activate |
| `unpinned` | `pyproject.toml` `aiohttp>=3.8`, no lockfile | `not_run`, not clean |

The affected runs are inconclusive for two reasons:
- the `add_static` arm binds with `:proof declared`, because a call on a
  receiver reached through `Application.router` gets no exact proof;
- line 48 doesn't bind at all.

A workspace that only uses `web.static` on an affected release is `complete`.
The vulhub demo server for this CVE is one such workspace.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`).
- Evaluation date 2026-12-16.
- Environment: `BIFROST_WORKSPACE_SEMANTIC_MODELS=on` and
  `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`.
- Flags: `--no-builtin-policies` and `--no-incremental`, with a fresh
  `BIFROST_CACHE_DIR` for each run.

No bundle carries the pack yet. Each workspace was copied with the pack in
`.bifrost/semantic-models`, with no bundle and `HOME` pointing at an empty
directory. Both engines gave the results in the table.

## Known limits

- `follow_symlinks` passed through a `**` mapping is not seen.
- `StaticResource` built directly is not covered.
- `add_static` on an unannotated or annotated parameter doesn't bind
  (bifrost-dev#21775).
- Releases before 3.0.0 are not claimed.
- The general traversal pattern of #440 (a request path joined to a base and
  resolved before a containment check) needs branch-sensitive containment
  sanitizers and is not covered.
