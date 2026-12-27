# Python performance loops over pickle

Policies: `bifrost.performance.parsing-in-loop` and
`bifrost.performance.serialization-in-loop` (#774).

Intended findings: `loops.py:7` (`pickle.loads` of a name set outside the loop) and `:14` (`pickle.dumps` of one). `per_item` holds the near misses.

**Neither is reported today.** On the released Bifrost 0.16.0 and 0.17.4 with the native `packs/v0.25.0` bundle, every `pickle.loads` and `pickle.dumps` call in a loop is left `DispatchUnresolved`, so both runs end **inconclusive** (`capability_incomplete`) with no findings. That is not a clean result. It was already so before #774 changed these rules.

The near misses are excluded by shape, so they do not add to the open sites.
