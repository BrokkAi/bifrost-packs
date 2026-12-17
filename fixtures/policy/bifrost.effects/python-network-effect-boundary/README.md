# Python network-effect boundary (`urllib.request.urlopen`)

Fixtures for `bifrost.effects.python.selected-boundary-no-network-io` (#692).

Each case runs the released policy file byte for byte. The protected functions
come from `.bifrost/effect-boundaries/python-network-io.rqlp`, as they do for a
user. There is no workspace copy of a semantic model, so the cases test the
delivered packs: run them with a native bundle that contains the versions below.

```bash
BIFROST_OPEN_SEMANTIC_PACK_BUNDLE=<extracted bundle> \
bifrost --root fixtures/policy/bifrost.effects/python-network-effect-boundary/<case> \
  --no-builtin-policies \
  --policy-file .bifrost/policies/selected-boundary-no-network-io.rqlp \
  --format json
```

Validated on released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with a bundle whose changed packs the
released 0.15.5 producer built.

| Case | Completion | Findings with `packs/v0.22.0` | Findings with `bifrost.python-security-sink-summaries` 0.7.0 |
| --- | --- | --- | --- |
| `finding` | complete | 0 | 3, one for each selected function |
| `near-miss` | complete | 0 | 0 |

`urlopen-in-loop` runs the default policy `bifrost.performance.network-call-in-loop`,
which had the same gap: complete with no finding before, two findings now. That
policy accepts only `definite` effects. So `urlopen` is `definite`, like
`net/http.Get` and the source-only `bifrost.web-network-python`, although a `file:`
or `data:` URL stays on the machine.

The pack is active only on CPython 3.13.5, which `.python-version` selects. On
other versions `urlopen` has no native summary and the run is inconclusive. The
pack also declares the effect on `ftplib.FTP.login` (definite) and on
`smtplib.SMTP.login`, `socket.socket.recv` and `socket.socket.bind` (possible). On
0.16.0 a boundary that calls one of the two `login` methods is reported in an
inconclusive run; the two socket calls do not resolve and stay inconclusive.

`webbrowser.open`, `os.system` and `subprocess.run` start another process. What that
process does is not this process's network access, so they declare no network
effect (#697).
