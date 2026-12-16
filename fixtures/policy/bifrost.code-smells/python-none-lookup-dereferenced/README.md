# `python-none-lookup-dereferenced` fixture

Exercises `bifrost.correctness.python-none-lookup-dereferenced`, the Python slice of BrokkAi/bifrost-packs#638: a lookup that returns None on a miss, dereferenced in the same expression.

Validated with the Bifrost 0.16.0 and 0.17.0 `aarch64-apple-darwin` releases on 2026-12-16. No semantic models are needed. On both, the run is `complete` with these definite findings:

- `positive.py:9`: `re.match(...).group(1)`.
- `positive.py:13`: `VERSION.search(text).groups()`, on a compiled pattern.
- `positive.py:17`: `os.environ.get("HOME").rstrip("/")`.
- `positive.py:21`: `getenv("USER").lower()`, after `from os import getenv`.
- `positive.py:25`: `int(os.getenv("PORT"))`.
- `positive.py:29`: `environ.get("LANG").split(".")`, after `from os import environ`.
- `positive.py:37`: a chain in a function whose only handler catches `ValueError`.
- `positive.py:41`: `float(os.environ.get("TIMEOUT"))`.
- `positive.py:45`: `re.search(...).span()`.

The near misses in `near_miss.py`, `near_miss_local_names.py` and `near_miss_other_import.py` produce no findings:
- a match stored and checked;
- `os.environ.get` and `os.getenv` with a positional or keyword default, including under `int`;
- `session.get(url).json()` and `record.get("id").strip()`: general `.get` is not selected;
- `config.getenv("PORT").strip()`: only `getenv` and `os.getenv` are selected;
- bare `environ.get(...)` and `getenv(...)` in a module whose `environ` and `getenv` are its own objects, not imported with `from os import`;
- a module-level `environ` dict in a module that imports only `getenv` from `os`;
- `os.environ["HOME"]`;
- `(re.match(...) or fallback).group(0)`;
- chains in functions that catch `AttributeError`, `Exception` or everything, including an `except (` tuple spread over several lines;
- `path.match("*.py")`;
- `str(os.getenv(...))`;
- a chain inside a lambda passed to a `try_call` helper.

## Real code (0.17.0)

| Project | Files | Result | CPU, `python-pandas-inplace-result-used` for comparison |
| --- | --- | --- | --- |
| yt-dlp/yt-dlp `484e9d2` | 1125 | `complete`, 17 findings | 113.5 s user (115.2 s) |
| httpie/cli `5b604c3` | 133 | `complete`, 0 findings | 7.5 s (7.5 s) |

Every yt-dlp finding is a real unguarded chain. For example, `re.search(r'https?://[^/]+', referrer).group(0)` in `extractor/brightcove.py` raises AttributeError when the referrer is not a URL. A few match a URL against the extractor's own `_VALID_URL`, which the caller has already checked, so in practice they cannot miss (`extractor/thisvid.py`, `extractor/rts.py`). Before the lambda exclusion there were 4 more findings, in `try_call(lambda: ...)` and `traverse_obj` callbacks that catch the error.

## Known edges

- Only the chained shape is covered. A result stored in a local and dereferenced later without a check needs nilness facts and guard dominance, which exist only for Go (bifrost-dev#21938).
- A subscript on a match (`re.match(...)[1]`) is not selected: Python subscript patterns end `capability_incomplete` (bifrost-dev#7432).
- The engine has no try-statement kind, so an `except AttributeError`, `TypeError`, `Exception` or bare `except:` anywhere in the function excludes all its chains, even ones outside the `try`.
- `os.environ.get(key, None)` is not selected.
- A bare `environ` or `getenv` counts as the os one when its module imports that name from `os`. A parameter or local of the same name that shadows the import would still be reported.
- A pattern that always matches, or a match the caller has already checked, is still reported.
- The regex arm matches by method names, not types. A non-regex `match`, `search` or `fullmatch` whose result has a `group`-like method and is never None would be reported.
