# Python process input to aiohttp CookieJar.load fixture

Qualifies `bifrost.security.python.process-input-to-aiohttp-cookie-jar-load`
(BrokkAi/bifrost-packs#441; CVE-2026-34993, GHSA-jg22-mg44-37j8; CWE-502).
- The sources are `os.environ` and `sys.argv` keyed reads, as in
  `process-input-to-os-system`.
- The sink is the `file_path` argument of `aiohttp.CookieJar.load`. From
  3.0.0 up to 3.14.0 it passes the file to `pickle.load`.
- The sink is declared by `bifrost.python-aiohttp-cookie-jar-3-0-0-declarations`,
  which activates only on `pkg:pypi/aiohttp` `>=3.0.0, <3.14.0` (see
  `semantic-packs/python/http-client/README.md`).
- On 0.16.0 and 0.17.0 a taint sink on a Python method never gets exact proof,
  even on a receiver built in the same function and with a complete summary for
  `load` (bifrost-dev#21911). So the sink uses `:proof declared`, a finding is
  `possible` and a run is `inconclusive (partial_discovery)`.
- The policy is opt-in.

Each subdirectory is its own workspace, and `app.py` is the same in every one.

## Cases

`app.py` positives:
- line 13: `aiohttp.CookieJar()` and a `sys.argv` path;
- line 20: `from aiohttp import CookieJar`;
- line 27: an `os.environ` path;
- line 34: `from aiohttp.cookiejar import CookieJar as Jar`;
- line 41: `load(file_path=path)`.

Near misses, never reported:
- line 46: a fixed path;
- line 52: `jar.save` of an argument, which writes the file and doesn't unpickle it;
- line 58: `http.cookiejar.MozillaCookieJar().load`, which parses the Netscape
  text format.

| Case | aiohttp evidence | Result |
| --- | --- | --- |
| `affected-3-13-3` | `requirements.txt` `aiohttp==3.13.3` | lines 13, 20, 27, 34 and 41 |
| `affected-3-7-4` | `uv.lock` 3.7.4 (`pyproject.toml` asks `>=3.7,<3.8`) | the same five lines |
| `fixed-3-14-0` | `requirements.txt` `aiohttp==3.14.0` | 0 findings: the pack does not activate |
| `unpinned` | `pyproject.toml` `aiohttp>=3.0`, no lockfile | 0 findings: the pack does not activate. That is not a clean result |

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`).
- Evaluation date 2026-12-16.
- Environment: `BIFROST_WORKSPACE_SEMANTIC_MODELS=on` and
  `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`.
- Flags: `--no-builtin-policies` and `--no-incremental`, with a fresh
  `BIFROST_CACHE_DIR` for each run.

No bundle carries the CookieJar pack yet. Each workspace was copied with three
packs in `.bifrost/semantic-models`:
- `bifrost.python-process-inputs`;
- the CookieJar pack;
- `bifrost.python-aiohttp-3-12-8-declarations`, to show that the two packs
  coexist.

There was no bundle, and `HOME` pointed at an empty directory. Both engines gave
the results in the table, every run `inconclusive (partial_discovery)`.

## Known limits

- Request inputs (Flask, Django) and uploaded or shared files are not sources
  here.
- Process input read inline in the call (`jar.load(sys.argv[1])`) is not
  resolved as a source.
- A path built with `os.path.join` loses the taint: the join has no summary.
- When several lockfiles pin aiohttp to different versions, the engine
  activates no pack and the rule is not run.
- The `pickle.load` inside aiohttp itself is
  `bifrost.correctness.unsafe-deserialization`.
