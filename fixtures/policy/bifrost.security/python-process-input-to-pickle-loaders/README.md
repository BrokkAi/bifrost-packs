# Process input to pickle loaders fixture

Qualifies the three rules for BrokkAi/bifrost-packs#446 (CWE-502):
- `bifrost.security.python.process-input-to-joblib-load`;
- `bifrost.security.python.process-input-to-pandas-read-pickle`;
- `bifrost.security.python.process-input-to-numpy-load-pickle`
  (CVE-2019-6446).

Each reports an `os.environ` or `sys.argv` value that reaches the file argument
of its loader. They need the packs in `semantic-packs/python/pickle-loaders/`
and `bifrost.python-process-inputs`. All three are opt-in.

Each subdirectory is its own workspace, and `app.py` is the same in every one.

## Cases

`app.py` positives:
- line 14: `joblib.load` of a `sys.argv` path;
- line 19: `load` imported with `from joblib import load`, of an `os.environ` path;
- line 24: `pandas.read_pickle` of a `sys.argv` path;
- line 29: `numpy.load(path, allow_pickle=True)`;
- line 34: `numpy.load(path, None, True)`, `allow_pickle` passed positionally;
- line 39 (`legacy-pins` only): `numpy.load(path)` on numpy 1.16.2, where
  `allow_pickle` defaulted to `True`.

Near misses, never reported:
- lines 43 and 47: `joblib.load` and `pandas.read_pickle` of constant paths;
- line 39 on `current-pins`: `numpy.load(path)` on numpy 2.2.6;
- lines 52, 57 and 62: `allow_pickle=False`, positional `False`, and a
  memory-mapped load with `allow_pickle=False`;
- line 68: `allow_pickle=enabled` with `enabled = False`. On `legacy-pins` this
  is not the pre-1.16.3 default either: any `allow_pickle` keyword other than
  the literal `True` is not reported.

## Results

Same results on Bifrost 0.16.0 and 0.17.0, with the pickle-loader packs and
`bifrost.python-process-inputs`:

| Workspace | Evidence | joblib | pandas | numpy |
| --- | --- | --- | --- | --- |
| `legacy-pins` | `requirements.txt` joblib 1.4.2, numpy 1.16.2, pandas 1.1.5 | lines 14, 19 | line 24 | lines 29, 34, 39 |
| `current-pins` | `requirements.txt` joblib 1.5.1, numpy 2.2.6, pandas 2.2.3 | lines 14, 19 | line 24 | lines 29, 34 |
| `unpinned` | `pyproject.toml` with no versions, no lockfile | `not_run` | `not_run` | `not_run` |

Every pinned run ends `proven_by_summary`. `not_run` is not a clean result.

Known engine limit: a `len(sys.argv)` guard anywhere in a file hides every
`sys.argv` source in it (bifrost-dev#9999), so the run is inconclusive with no
finding. `app.py` has no such guard.
