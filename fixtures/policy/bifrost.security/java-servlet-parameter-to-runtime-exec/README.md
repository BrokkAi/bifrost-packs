# Java servlet parameter to Runtime.exec fixture

Qualifies `bifrost.security.java.servlet-parameter-to-runtime-exec` for
BrokkAi/bifrost-packs#134. The sources are `ServletRequest.getParameter(String)`
and `ServletRequest.getParameterValues(String)`, for both javax and Jakarta
servlets. The sink is the command operand of the exact `Runtime.exec(String)`
overload. The servlet members bind through the generated `bifrost.external.java`
shards for the servlet API JARs, and `Runtime.exec` through the generated JDK
shard. The fixture needs no workspace semantic models. The policy is opt-in.

The selectors pick the source argument by `:formal-index 0`, not
`:formal-name`. `javax:javaee-api:6.0`, which WebGoat-Legacy uses, publishes no
parameter names.

## Cases

- **Positives** (`src/`, javax.servlet-api 4.0.1), each reported:
  - `CommandController.java:10`: a parameter concatenated into `exec`.
  - `Exec.java:10`: a parameter passed into the workspace helper `Exec.execSimple`.
    `help` (lines 13–15) and `helpFile` (lines 18–21) each reach it. `helpFile`
    goes through `ParameterParser.getRawParameter`, which returns the first
    `getParameterValues` element, as WebGoat-Legacy's lesson framework does.
  - `CommandController.java:26`: through `defuse`, a helper whose name looks
    like a sanitizer but which has no sanitizer model.
  - `CommandController.java:32`: the first `getParameterValues` element, read
    into a local.
- **Jakarta** (`jakarta/`, jakarta.servlet-api 6.1.0): reported at
  `JakartaCommandHandler.java:9` (`getParameter`) and `:15`
  (`getParameterValues` element).
- **Near misses** (`near-miss/`), no findings: a constant command whose
  parameter is only checked; a parameter that reaches only
  `exec(String[])`, which is a separate argv contract outside this rule; and a
  workspace `QueryRunner.exec(String)` with the same name.
- **Incomplete** (`incomplete/`): `PingServlet extends HttpServlet`. The run is
  inconclusive with no finding, because on Bifrost 0.15.5 and 0.16.0 no call in a
  class with a dependency-JAR supertype binds (BrokkAi/bifrost-dev#20964). The
  same code in a plain class is the `CommandController.java:10` positive.

## Validation

Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`, SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build
identity `e9c1103f2e2af93cd645de4d832b74bd80131016`), JDK Temurin 21.0.8,
evaluation date `2026-12-11`. The packs are `packs/v0.21.0`
(`bifrost.public.packs-0.21.0-native.tar.gz`, SHA-256
`98eac4648a07f7eef1ae2a947b91134c357f0f24db8e2b1d8a4ec9114919a78e`) as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`. Each workspace ran on its own as a git
repository, with `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

| Workspace | Completion | Findings |
| --- | --- | --- |
| this directory | inconclusive (`partial_discovery`) | 5 possible: `CommandController.java` 10, 26, 32; `Exec.java` 10 (twice) |
| `jakarta/` | inconclusive (`partial_discovery`) | 2 possible: `JakartaCommandHandler.java` 9, 15 |
| `near-miss/` | inconclusive (`partial_discovery`) | none |
| `incomplete/` | inconclusive (`partial_discovery`) | none |

Every finding is `possible` and every run inconclusive, the same as the shipped
`system-getenv-to-runtime-exec`: `Runtime.exec` and the servlet members bind with
`dispatch outcome=unproven` because their owners are not final.

WebGoat-Legacy at `1e7e110069286fdc5ea1b6a0fd04891b7b6813f5`, unscoped:
inconclusive (`partial_discovery`, `report_retention_budget`) with no finding
(107 s, 1.5 GB peak). The issue accepts an inconclusive result there.
The `CommandInjection` lesson's path goes through `AbstractLesson` call sites
that stay unresolved.

## Known limits

- No finding inside an `HttpServlet`, `GenericServlet` or `Filter` subclass
  until BrokkAi/bifrost-dev#20964 is fixed. Those runs are inconclusive, not
  clean.
- An array element read inline in a call argument (`exec("x " + values[0])`)
  leaves the call's binding unknown and loses the finding
  (BrokkAi/bifrost-dev#20966). Reading the element into a local first works.
- On Bifrost 0.16.0, a multi-release dependency JAR such as gson 2.10.1 stops
  every Java call from binding (BrokkAi/bifrost-dev#20965). That affects this
  rule and every other Java taint rule.
- `Runtime.exec(String[])`, the other `exec` overloads and `ProcessBuilder` are
  not sinks. Each needs its own positive and near-miss fixtures first.
