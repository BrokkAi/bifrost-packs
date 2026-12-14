# `python-shared-class-attribute-mutation` instance attribute fixture

Every mutated attribute is created in `__init__`, or has a name the rule treats as deliberate shared state (`_hooks`). The method names, call arguments and right-hand sides are full of members that can't be resolved, such as `part.get_content_type().encode()` and `result.timezone`. The run must be `complete` with no findings (#683). With the rule before #683 it is `inconclusive`.

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.22.0` bundle on 2026-12-14. Policy hash `6358a00986002c0b3b58886e704ede7dd4cc75b7e7c9efe6bf6bfe72f31e46a9`.

The main fixture is `../python-shared-class-attribute-mutation`.
