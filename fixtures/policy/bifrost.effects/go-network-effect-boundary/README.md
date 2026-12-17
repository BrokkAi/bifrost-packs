# Go network-effect boundary (`net`, `net/http` and stream readers)

Fixtures for `bifrost.effects.go.selected-boundary-no-network-io` (#692).

Each case runs the released policy file byte for byte. The protected functions
come from `.bifrost/effect-boundaries/go-network-io.rqlp`, as they do for a
user. There is no workspace copy of a semantic model, so the cases test the
delivered packs: run them with a native bundle that contains the versions below.

```bash
BIFROST_OPEN_SEMANTIC_PACK_BUNDLE=<extracted bundle> \
bifrost --root fixtures/policy/bifrost.effects/go-network-effect-boundary/<case> \
  --no-builtin-policies \
  --policy-file .bifrost/policies/selected-boundary-no-network-io.rqlp \
  --format json
```

Validated on released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with a bundle whose changed packs the
released 0.15.5 producer built.

| Case | Completion | Findings with `packs/v0.22.0` | Findings with the packs below |
| --- | --- | --- | --- |
| `finding` | complete | 1 (`fetch`) | 12, one for each selected function: 2 definite, 10 possible |
| `near-miss` | complete | 0 | 0 |

The effect comes from these summaries. `possible` means that the argument or the
receiver decides: a `unix` network or a file-backed reader never leaves the
machine.

| Pack | Operations | Certainty |
| --- | --- | --- |
| `bifrost.go.stdlib.net` 3.2.0 | `Dial`, `DialTimeout`, `Listen`, `Conn.Close`, `Listener.Accept`, `Listener.Close` | possible |
| `bifrost.go.stdlib.net-http` 3.2.0 | `Get`, `ListenAndServe` | definite |
| `bifrost.go.stdlib.net-http` 3.2.0 | `Serve` | possible |
| `bifrost.go.stdlib.io` 0.4.0 | `ReadAll` | possible |
| `bifrost.go.stdlib.compress-gzip` 0.4.0 | `NewReader`, which reads the gzip header | possible |
| `bifrost.go.stdlib.encoding-gob` 0.4.0 | `Encoder.Encode`, `Encoder.EncodeValue` | possible |

Both 0.16.0 and 0.17.0 (build identity `3613a7a03138a7d5a94f00d4daed4d5af57936b2`)
report a finding from a `possible` effect as `possible`, because the policy sets
`treat-may-as-finding`. Without it, 0.17.0 withholds the finding and the run ends
inconclusive (#708).

Known limits:

- The effect does not depend on the argument, so a selected function that calls
  `io.ReadAll` on a local file is reported too.
- `net.Conn.Read` and `net.Conn.Write` have no summary. A boundary that calls one
  of them is inconclusive, not clean.
- A boundary that calls `gob.Encoder.Encode` is reported, but the run stays
  inconclusive on 0.16.0.
- A network call inside a `time.AfterFunc` callback is not reported, and the run
  ends complete. The summary names the callback, so this is an engine gap:
  bifrost-dev#21588.
