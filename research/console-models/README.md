# Console models: measurements

Evidence for `bifrost.console-javascript` and `bifrost.console-typescript`
(BrokkAi/bifrost-packs#622), 2026-12-27. Released `aarch64-apple-darwin`
Bifrost binaries, no built-in policies, a fresh cache for each run, and every
JavaScript and TypeScript pack in this repository that is not review-required.

## Existing fixtures

The 65 JavaScript and TypeScript fixture runs that existed before #622 have
the same status and findings with and without the console packs on 0.16.0,
0.17.0 and 0.17.4. None of them had an unresolved `console` call, so none
could move from inconclusive to complete. Total user CPU was 39.3 s without
and 39.5 s with the packs on 0.16.0, and 40.4 s and 40.8 s on 0.17.4.

The new `console/` case moves from inconclusive (10 unresolved-call
diagnostics) to `proven_by_summary`, with the same 2 findings.

## Real repositories

0 of 51 runs changed: 17 public JavaScript repositories, with the
`process-input-to-child-process-command`, `-fetch-url` and `-vm-code` rules on
0.17.4. Both sweeps gave 24 complete and 27 inconclusive runs, 0 findings, and
140.9 s and 141.2 s of user CPU. Each checkout got an `.nvmrc` of `22.11.0`,
which the `process.argv` model needs.

No run got as far as a `console` call, because no source bound. In the 14
repositories checked for the cause with the child-process rule, 10 reported an
unproven keyed read. Bifrost accepts `process.argv[n]` as a source only when
it is read plainly inside a function, and these scripts mostly read it at
module level or with a `||` default (BrokkAi/bifrost-dev#23580). The console
packs remove one obstacle; that one has to go too before these rules help on
such scripts.

Twelve of the repositories were selected because one file reads
`process.argv[n]`, calls `console` and passes a non-constant value to
`execSync` or `fetch`:
IPS-LMU/octra 3b8ff82, NathanWalker/nativescript-ng2-magic 702395c,
NyangBotLab/DBManager_deploy 0acad9e, RunOnFlux/flux-domain-manager 4f4579a,
UiPath/angular-components 9be8fd0, flesler/parallel f93fb67, h5p/h5p-cli
c0c7213, lisiur/ChatWizard 3968ca7, luozheao/setHost 4bf8526,
palxiao/bilibili-banner 6063150, xiankai/sg-pokemongo-ex-raid-map 79a3e33 and
zereight/woowacourse-tiny-cra a5c0816. The other five were picked earlier by
size: boxgaming/qbjs 8930229, etpinard/npm-link-check 4d94e48,
CamHenlin/iMessageWebClient 745d891, phodal/mole 454b41c and
klaemo/csv-stream 8a98f3c.

The axios, lodash, tar and template-engine rules were left out: their
unnamed-callee sinks are slow in the engine (BrokkAi/bifrost-dev#21903).

## TypeScript probe

No shipped TypeScript rule covers this flow, so `typescript-probe/` is run
with the JavaScript child-process rule after two changes: `(language
javascript` becomes `(language typescript`, and the sink member id
`member.node.child-process.javascript.exec-sync-1` becomes
`member.node.child-process.typescript.exec-sync-1`. With the TypeScript
child-process and runtime-values packs it is inconclusive with 3 findings.
Adding `bifrost.console-typescript` gives `proven_by_summary` with the same 3,
on 0.16.0, 0.17.0 and 0.17.4. Leave the JavaScript runtime-values pack out: it
hides the TypeScript source (BrokkAi/bifrost-dev#23581).
