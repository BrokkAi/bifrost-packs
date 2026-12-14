# `python-shared-class-attribute-mutation` unresolved receiver fixture

`self.adapters.pop(key)` mutates an attribute that could come from `vendor.Base`, which is not in the workspace. The run must stay `inconclusive` with no findings. It must never be `complete`.

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.22.0` bundle on 2026-12-14. Policy hash `f254b31c81e4eb3b9f2fe67e5ff217aab6c926d3bf41aaebebe272677f4a1a7d`.

The main fixture is `../python-shared-class-attribute-mutation`.
