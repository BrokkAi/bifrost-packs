# Java network-effect boundary (`ObjectInputStream`)

Fixtures for `bifrost.effects.java.selected-boundary-no-network-io` (#692).

Each case runs the released policy file byte for byte. The protected functions
come from `.bifrost/effect-boundaries/java-network-io.rqlp`, as they do for a
user. There is no workspace copy of a semantic model, so the cases test the
delivered packs: run them with a native bundle that contains the versions below.

```bash
BIFROST_OPEN_SEMANTIC_PACK_BUNDLE=<extracted bundle> \
bifrost --root fixtures/policy/bifrost.effects/java-network-effect-boundary/<case> \
  --no-builtin-policies \
  --policy-file .bifrost/policies/selected-boundary-no-network-io.rqlp \
  --format json
```

Validated on released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with a bundle whose changed packs the
released 0.15.5 producer built.

| Case | Completion | Findings with `packs/v0.22.0` | Findings with `bifrost.jdk-object-input-stream-summaries` 0.2.0 |
| --- | --- | --- | --- |
| `finding` | complete | 0 | 1 possible, `src/Receiver.java:9` |
| `near-miss` | complete | 0 | 0 |

The constructor reads the stream header from its argument, which can be a socket's
input stream. The effect is `possible`: it does not depend on the argument, so a
boundary that reads a local file this way is reported too. Kotlin and Scala use
the same summary and give the same result.

Both 0.16.0 and 0.17.0 (build identity `3613a7a03138a7d5a94f00d4daed4d5af57936b2`)
report a finding from a `possible` effect as `possible`, because the policy sets
`treat-may-as-finding`. Without it, 0.17.0 withholds the finding and the run ends
inconclusive (#708).
