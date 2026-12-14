# `python-shared-class-attribute-mutation` unresolved receiver fixture

`self.adapters.pop(key)` mutates an attribute that could come from `vendor.Base`, which is not in the workspace. The run must stay `inconclusive` with no findings. It must never be `complete`.

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.22.0` bundle on 2026-12-14. Policy hash `7658ec8cf1ec1d44978f04aa5ec18110997f92305b6988b905779c86e80b64e2`.

The main fixture is `../python-shared-class-attribute-mutation`.
