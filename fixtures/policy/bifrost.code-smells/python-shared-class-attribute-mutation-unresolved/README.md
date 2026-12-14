# `python-shared-class-attribute-mutation` unresolved receiver fixture

`self.adapters.pop(key)` mutates an attribute that could come from `vendor.Base`, which is not in the workspace. The run must stay `inconclusive` with no findings. It must never be `complete`.

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.23.0` bundle on 2026-12-14. Policy hash `e417821cb3f7b672849d39f9f5468b3115904cd651e1d9c2987f9b310ccc6110`.

The main fixture is `../python-shared-class-attribute-mutation`.
