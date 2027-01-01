# Python performance loops over stdlib json, re and pickle

Policies: `bifrost.performance.parsing-in-loop`,
`bifrost.performance.serialization-in-loop`,
`bifrost.performance.file-read-in-loop` (#774) and
`bifrost.performance.regex-compile-in-loop` (#168).

Expected findings, all in `positive.py`:
- parsing, `possible`: 19 (a constant), 65 (a triple-quoted constant), 26 and 27 (a name set outside the loop, the second with a keyword), 42 (an inner loop's iterable, which runs once per outer iteration), 72 (beside an unpacking of other names) and 80 (a name unpacked before the loop).
- serialization, `possible`: 34 (`json.dumps` with two keywords) and 73.
- file read, `possible`: 50 (a constant path), 51 (a path set outside the loop), 58 (a loop over an inline list of nine elements) and 74.
- regex compile, `definite`: 11 (`re.compile`) and 12 (`re.compile` with flags).

Near misses:
- `positive.py:8` to `:10`: `json.loads` and `json.dumps` of the loop variable. Reported before #774.
- `loop_dependent.py`: the three shapes from #774 (`iterable`, `file_per_path`, `json_lines`), and inputs that are reassigned, formatted, changed, counted or grown in the loop; a parse in a `return`; a read from an open handle; a `while` loop that polls a file; a local `loads` helper, which declares no parsing effect; an object or a list that takes its own serialization; an inline list of five pairs; a fixed mode beside a path that changes; `client.open(key).read()`; and inputs that the loop sets by unpacking (`seq, body = ...`, nested, starred, or beside an attribute), reported before `bifrost.code-smells` 5.0.2.
- `shadowed_open.py`, `imported_open.py` and `open_parameter.py`: an `open` that is not the builtin.
- `near_miss.py`: `json.loads` and `re.compile` called once, before the loop, and `re.compile` over a three-element literal.

Validation of #774, on the released Bifrost 0.16.0 and 0.17.4 with the native `packs/v0.25.0` bundle: every run ends **complete** with exactly the findings above. The `pickle` cases moved to [`python-performance-pickle-loops`](../python-performance-pickle-loops/README.md), because their calls do not resolve and one unresolved call leaves the whole run inconclusive.

Not reported, although the work repeats: an input that the loop only reads in an unpacking assignment (`seq, body = text, row`, `box[text], body = row`), and one that an outer loop unpacks and an inner loop uses unchanged.

A `json` call inside a `match` statement does not resolve on 0.16.0 or 0.17.4, and leaves the whole run inconclusive (BrokkAi/bifrost-dev#23898).

Semantic model: `bifrost.python-performance-summaries.json` 1.2.0, the model this directory's `.bifrost/semantic-models` copies.

Earlier validation of the 1.2.0 model, on the rules and `positive.py` as they were before #774 and the released Bifrost 0.15.4 (build `ea8da845e8d702206a9acc0c6f28d8bd18fa71c0`) with the native `packs/v0.16.0` bundle:
- With the 1.2.0 model: all three runs **Complete** with exactly the findings expected then, for `requires-python >=3.11` and for `>=3.13.5, <3.13.6`, where the security-sink summaries also activate.
- With only the bundle's 1.1.0 model (the `.bifrost` directory removed): all three runs **Inconclusive** (`capability_incomplete`) with no findings.
- pallets/flask `41cb747c` and psf/requests `dae7ef63` give the same completions with either model. flask's `parsing-in-loop` stays inconclusive: `config.py:162` calls a `loads` parameter whose default is `json.loads`, and `tests/test_json.py:102, 130` call `flask.json.loads` through the package attribute, which Bifrost leaves dispatch-unproven.

Taint pass-through (`taint/`): these summaries are also read by taint rules, so each one that returns data from its input declares that transfer. `json` and `pickle` move every parameter to the return value, and `re.compile` its pattern (matching the security-sink summary, which is also active on 3.13.5). `sorted` moves its iterable, `subprocess.run` its `args`, and buffered `read` and `Cursor.execute` their receiver. With `requires-python = ">=3.13.5, <3.13.6"`, `bifrost.security.python.process-input-to-urlopen` reports `taint/main.py:8` (`json.loads`), `:12` (`json.loads` with a keyword) and `:16` (`pickle.loads`), `proven_by_summary`. Without transfers the same run was `proven_by_summary` with no findings, a false clean, and it already was for `pickle.loads` under 1.1.0. With the bundle's 1.1.0 model it is inconclusive for the two `json.loads` calls.

Run from this fixture directory:

```console
bifrost --root . --policy-id bifrost.performance.parsing-in-loop --policy-id bifrost.performance.serialization-in-loop --policy-id bifrost.performance.file-read-in-loop --policy-id bifrost.performance.regex-compile-in-loop --format json
```
