# axios and undici request URLs (#478)

`genpacks.py` writes `semantic-packs/npm/axios/javascript/` and
`semantic-packs/npm/undici/javascript/` (see those directories' READMEs). The
rule is `rules/bifrost.security/policies/javascript/process-input-to-axios-undici-url.rqlp`.

## Placement

The packs and the rule are public because they serve an open benchmark (owner
decision, 2026-12-15; see `semantic-packs/npm/README.md`).

## What the rule covers

The version-independent part of #478: a `process.argv` value in the URL of an
axios or undici request chooses the host the program contacts (CWE-918), on
every release. The global `fetch` part is the separate
`process-input-to-fetch-url` (#486).

## Version gates

The CVE-specific parts are not reported, because the calls they need bind to
no model on Bifrost 0.16.0 and 0.17.0 (bifrost-dev#14203):

- CVE-2025-27152 (axios `>=1.0.0, <1.8.2` and `<0.30.0`) and CVE-2024-39338
  (axios `>=1.3.2, <=1.7.3`): an absolute or protocol-relative URL replaces the
  `baseURL` of an `axios.create()` instance.
- CVE-2022-35949 (undici `<=5.8.1`): an absolute `path` replaces the origin of
  a `Client` or `Pool` request.

So the axios packs split at 0.27.0 only for the `*Form` methods, not at an
affected range, and the rule has no version gate. Once #14203 lands, a
`baseURL` rule can name the affected ranges' instance members the way the
lodash deep-setter rule does.

## Real projects

On released Bifrost 0.16.0 and 0.17.0 (each probe copy adds `engines.node` and
the rule's `.bifrost` directory):

- **wait-on** (axios 1.20.0 from `package-lock.json`): the later axios pack activates.
  Its only request is `axios(httpOptions)` on an `axios.create()` instance, the
  form that binds to no model, and it reads arguments with
  `process.argv.slice(2)`, not a keyed read. 0 findings, `complete`, 4.8 s CPU.
- **localtunnel** (axios 0.21.4): its Yarn v1 `yarn.lock` is not activation
  evidence, so no pack activates; it reads arguments through yargs. 0 findings,
  `complete`, 4.7 s CPU.

Neither project has a source this rule selects, so neither result shows
anything about the sinks. The fixture is the evidence that they bind.
