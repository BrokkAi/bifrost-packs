# Console packs

`javascript/bifrost.console-javascript.json` and
`typescript/bifrost.console-typescript.json` (0.1.0, BrokkAi/bifrost-packs#622)
declare the global `console` object's `log`, `info`, `debug`, `error` and
`warn` methods. Each method has a complete procedure summary with no transfers
and no effects. Without them, a `console.log(...)` call on a taint path has no
resolved target and no external model, and the run stays inconclusive even
when every other call is modelled.

The engine binds a declaration only to calls with the declared parameter
count, and a variadic parameter does not cover more than one argument. So each
method has one overload per argument count from 0 to 8, each with its own
locator symbol, such as `console.log(data, arg1)`. A call with 9 or more
arguments has no model and stays unknown, which keeps the run inconclusive.

`console` binds as a module type, like `globalThis` in
`bifrost.web-network-javascript`. A parameter or local named `console` is not
the global object. Its calls stay unknown instead of binding to these models
(`fixtures/policy/bifrost.security/javascript-process-input-to-child-process-command/console`).

`research/console-models/genpacks.py` writes both packs, their specs and
notices. `--check` reports stale output. `--verify-source` fetches Node.js
v22.11.0 `doc/api/console.md`, checks its SHA-256
(`6a1f97fcc765c8dd4fcc88462d9a23f3e9a9ec612aa7f8696e99536f3a5cf487`), and
checks that each method takes `data` and `...args`, that `info` and `debug`
are aliases for `log` and `warn` for `error`, and that `log` and `error` pass
their arguments to `util.format()`.

## Coverage boundary

- **Ignored effects:** `util.format` can call a value's own `toString` or
  `[util.inspect.custom]`. The summaries do not model that, nor the write to
  stdout or stderr.
- **Overwritten methods:** a module that assigns its own `console.log = …`
  still binds to these models. A flow through the replacement function is not
  seen, and the run can end `proven_by_summary` without it. A pack cannot
  express this (BrokkAi/bifrost-dev#23584).
- **Out of scope:** other `console` members (`dir`, `table`, `trace`,
  `assert`, `group`, `time`, …) and `new console.Console(...)` instances are
  not modelled.
- **Array and Map:** `Array.prototype.push`/`shift`, `new Map()` and
  `Map.prototype.get`/`set` are not here. The engine does not type array
  literal or `new Map()` receivers, so a pack cannot bind them
  (BrokkAi/bifrost-dev#21951).
