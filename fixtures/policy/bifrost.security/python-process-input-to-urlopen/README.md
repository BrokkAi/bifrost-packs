# Python process input reaching urllib.request.urlopen

Qualifies the version-independent part of the Python CVE lead
BrokkAi/bifrost-packs#270 (CVE-2025-15282). `urllib.request.urlopen` opens a
URL with the default opener, which dispatches on the URL scheme, so a process
input that reaches its `url` argument picks a local file (`file:`), an
internal host or a `data:` URL on any CPython version. The CVE's
header-injection part needs CPython interpreter evidence, which Bifrost 0.15.1
does not publish (bifrost-dev#3867).

Sources are the reviewed `os.environ` and `sys.argv` keyed reads of
`bifrost.security.python.process-input-to-os-system`. The sink is formal 0 of
`member.python.urllib.request.urlopen`. Both bind through the reviewed models
copied into `.bifrost/semantic-models`
(`bifrost.python-stdlib-api-declarations` 0.6.0 and
`bifrost.python-security-sink-summaries` 0.5.0) and the bundled
`bifrost.python-process-inputs` 0.1.0. The policy uses `require-model`.

The policy is opt-in (`"activation": "opt-in"`). On Bifrost 0.16.0 and 0.17.0,
`urlopen(url, timeout=5)` and `urlopen(url=...)` are proven: bifrost-dev#9991,
which failed the whole run on 0.15.1, is fixed. One gap remains from 0.15.1:

- **A process input read after any modeled call** in the same procedure is
  not selected (bifrost-dev#9999). The run is inconclusive, not clean.

The CVE's header-injection part still needs CPython interpreter evidence
(bifrost-dev#3867). `OpenerDirector.open` (`build_opener().open(url)`) is not a
sink of this rule.

## Cases

- **Positives** (`main.py`, lines 8, 13, 17, 30, 34): `urllib.request.urlopen(sys.argv[1])`,
  `os.environ["FEED_URL"]` through a local into `urlopen(url)` imported with
  `from`, `urlopen(sys.argv[1], None, 5)`, `urlopen(sys.argv[1], timeout=5)`
  and `urlopen(url=os.environ["FEED_URL"])`.
- **Near misses**: a constant URL (`main.py`), a constant URL beside an unused
  `sys.argv` read (`main.py`), and a workspace function named `urlopen`
  (`lookalike.py`).
- **Incomplete** (`incomplete/`, its own workspace; `.bifrostignore` keeps it
  out of the parent run): `read` reads the response (`HTTPResponse.read` is
  not modeled, so the run is inconclusive although the finding is definite and
  complete), `helper` passes the input through an unresolved helper (no
  finding, inconclusive), `after-call` reads `sys.argv` after a `print` call
  (bifrost-dev#9999; no finding, inconclusive), and `request-object` wraps the
  URL in a `Request` (`Request.__init__` has no summary; no finding,
  inconclusive).

## Validation

Released Bifrost v0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build
identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and v0.17.0
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, archive SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`). Both use
the native bundle that CI's `Generate native packs` run built from `main` at
`9db66b39`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, and a fresh
`BIFROST_CACHE_DIR` per run. Evaluation date 2026-12-15. Both releases give:

| Root | Completion | Findings |
| --- | --- | --- |
| `.` | `proven_by_summary` | 5, all definite (`main.py:8`, `:13`, `:17`, `:30`, `:34`) |
| `incomplete/` | `inconclusive (partial_discovery)` | 1 definite (`read/main.py:6`) |

`after-call` and `request-object`, each run on its own, are
`inconclusive (partial_discovery)` with 0 findings.

### Earlier: Bifrost 0.15.1

Bifrost `v0.15.1` (`bifrost-v0.15.1-aarch64-apple-darwin.tar.gz`, archive SHA-256 `4dd3c31a47477581610f35ca1a588d7cce50d500ed9fcf5967f1240766483a8c`, binary SHA-256 `78a4c1754a4c8468c082edb9cf56ae370f9c61be47c54b302e5ded30e4fe3b33`, build identity `90d820b9ee3b1bcca9e3dd2a049b1b51dc854b69`), with the `packs/v0.10.0` native bundle (`bifrost.public.packs-0.10.0-native.tar.gz`, SHA-256 `3f39f9f5ec2d028e293a238ff796260101915e50963a44a93c812d9d02860945`) as `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh `BIFROST_CACHE_DIR` per run. Evaluation date 2026-11-05.

| Root | Completion | Findings |
| --- | --- | --- |
| `.` | `proven_by_summary` | 3, all definite and complete (`main.py:8`, `:13`, `:17`) |
| `incomplete/` | `inconclusive (partial_discovery)` | 1 definite (`read/main.py:6`) |
| `incomplete/` `--sources read` | `inconclusive` | 1 definite |
| `incomplete/` `--sources helper` | `inconclusive` | 0 |

Policy hash `3f6c8cfbf567367dbd3e82b9852c25ac7c70ebe1cb368024381de5acba8fa9f3`.

Run from this fixture directory:

```console
bifrost --root . --policy-file .bifrost/policies/process-input-to-urlopen.rqlp --no-builtin-policies --no-incremental --format json --evaluation-date 2026-11-05
```
