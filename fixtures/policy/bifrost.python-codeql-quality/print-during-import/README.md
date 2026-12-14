# Python `print-during-import` fixture

Mirrors CodeQL `python/ql/src/Statements/TopLevelPrint.ql` at commit `ae741615f3e178ce61289a651790dc67fcc18e19`. This rule has no upstream query-test suite; the fixture exercises module-scope builtin calls and the CodeQL main-guard exception.

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) on 2026-12-14. Policy hash `6ec3b1fbbcdde72212eb908c689773a67e1ad0034b309c17e4b285a933adb1b8`. The run is `complete` with 4 findings.

Positive cases: `noisy_module.py:1`, `noisy_module.py:4`, `noisy_module.py:14` and `main.py:2`. `main.py` imports the module. In `print(len(str(enabled)), undefined_name)` only `print` is reported, not the builtins in its arguments (#683). Near misses stay clean: the function-body call at `noisy_module.py:8`, and the `if __name__ == "__main__"` call at `noisy_module.py:12`.
