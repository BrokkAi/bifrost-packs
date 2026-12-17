# Java request input to ProcessBuilder arguments fixture

Qualifies `bifrost.security.java.request-parameter-to-processbuilder` for
BrokkAi/bifrost-packs#307, the JDK part of CVE-2026-40047. The rule reports
request input in the arguments of `new ProcessBuilder(String...)` and
`ProcessBuilder.command(String...)`. Its sources are the same as the other
request-input rules: javax and Jakarta `getParameter`, `getParameterValues` and
`Cookie.getValue()`, and Spring `@RequestParam` and `@CookieValue` handler
parameters. `:formal-index 0` of the variable-arity member covers every argument
and a `String[]` passed whole. The fixture needs no workspace semantic models.
The policy is opt-in.

## Cases

- **`positive/`** (javax.servlet-api 4.0.1, spring-web 5.3.39), each reported:
  - `Converter.java:9`: the second of two arguments.
  - `Converter.java:15`: the fourth of four arguments.
  - `Converter.java:21`: concatenated into the script of `/bin/sh -c`.
  - `Converter.java:28`: `command("docling", flag)`.
  - `Converter.java:34`: a `String[]` with the value as an element.
  - `Converter.java:40`: a `getParameterValues` element.
  - `Converter.java:46`: a cookie value.
  - `ResizeController.java:9`: a Spring `@RequestParam` value, with the call
    chained to `redirectErrorStream(true).start()`.
- **`jakarta/`** (jakarta.servlet-api 6.1.0): `JakartaConverter.java:8`.
- **`near-miss/`**, no findings:
  - constant arguments
  - a `switch` that maps the input to one of two fixed flags
  - input written to a file whose constant path is the argument
  - `@RequestParam` on a method that is not a handler
  - a workspace `Job.command(String...)`
- **`list-gap/`**, no findings, but these are real flows the rule misses:
  `new ProcessBuilder(List)`, `command(List)` and `new ProcessBuilder(String)`
  with one String. See the known limits.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`), JDK Temurin 21.0.8, evaluation
date `2026-12-15`. The packs are `packs/v0.23.0` as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`. Each workspace ran on its own as a git
repository, with `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

| Workspace | 0.16.0 | 0.17.0 |
| --- | --- | --- |
| `positive/` | 8 possible | 8 possible |
| `jakarta/` | 1 possible | 1 definite |
| `near-miss/` | none | none |
| `list-gap/` | none | none |

Every run is inconclusive (`partial_discovery`).

Real projects, both releases, after `mvn dependency:resolve`:

- baidu-security/openrasp-testcases `fef5a07`, `java/vulns-servlet`: 2
  findings, both real. `CommandEcho.java:31` and `:33` pass a `getParameter`
  value to `cmd /c` and `sh -c`.
- blabla1337/skf-labs `35199b6`, `java/cmd`: no finding, inconclusive. Its
  Spring Boot parent pom can't be read in full, so the constructor call in
  `CmdController.java:16` has no target.
- apache/tez `c05cacd`, `tez-common`: no finding. `ProfileServlet` builds a
  `List` for `new ProcessBuilder(List)`, which is the known gap.

## Known limits

- `new ProcessBuilder(List)`, `command(List)` and a single-`String`
  `new ProcessBuilder(x)` don't bind on Bifrost 0.16.0 or 0.17.0
  (BrokkAi/bifrost-dev#21764), so they give no finding. The `List` form is the
  one in the advisory.
- Taint is followed through string concatenation only. Any other call stops it.
- Headers and request bodies are not sources. Neither are Spring handler
  parameters without `@RequestParam`, as in java-sec-code's `CommandInject`.
- On Bifrost 0.16.0, no finding inside an `HttpServlet` subclass or next to a
  multi-release dependency JAR (BrokkAi/bifrost-dev#20964, #20965). Spring Boot
  starters leave the servlet API unresolved on both releases
  (BrokkAi/bifrost-dev#21759).
