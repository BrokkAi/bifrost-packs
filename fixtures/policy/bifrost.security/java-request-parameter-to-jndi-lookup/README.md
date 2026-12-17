# Java request parameter to JNDI lookup fixture

Qualifies `bifrost.security.java.request-parameter-to-jndi-lookup` for
BrokkAi/bifrost-packs#304, the JDK part of CVE-2026-50632: a request parameter
used as the name of `Context.lookup(String)` or `InitialContext.lookup(String)`.
The sources are the same as `request-parameter-to-objectinputstream`: javax and
Jakarta `getParameter` and `getParameterValues`, and `@RequestParam` parameters
of Spring MVC handlers. The servlet members bind through the generated shards
for the servlet API JARs, and the JNDI members through the generated JDK shard.
The fixture needs no workspace semantic models. The policy is opt-in.

## Cases

- **`positive/`** (javax.servlet-api 4.0.1, spring-web 5.3.39), each reported:
  - `QueueLocator.java:11`: `Context.lookup` with a `getParameter` value.
  - `QueueLocator.java:17`: `InitialContext.lookup` on a local.
  - `QueueLocator.java:22`: `new InitialContext().lookup(name)`. This call
    does not bind, so the rule matches this shape by name.
  - `QueueLocator.java:27`: `new InitialDirContext().lookup(name)`, the same
    shape.
  - `QueueLocator.java:33`: a `getParameterValues` element appended to
    `java:comp/env/`.
  - `QueueLocator.java:39`: a `StringBuilder` with the value appended.
  - `QueueLocator.java:45`: a `String.format` result held in a local.
  - `EndpointController.java:20`: a Spring `@RequestParam` value passed to a
    helper.
  - `CookieLocator.java:19`: a cookie value as the name.
  - `CookieLocator.java:24`: a Spring `@CookieValue` handler parameter.
- **`near-miss/`**, no findings: constant names, also with
  `new InitialContext()`; a name taken from an allow-list map; `@RequestParam`
  on a method that is not a handler; and a workspace `Registry.lookup(String)`.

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
| `positive/` | 10 possible | 10 possible |
| `near-miss/` | none | none |

Both runs are inconclusive (`partial_discovery`): `Context` is an interface and
`InitialContext` is not final, so the lookups bind with
`dispatch outcome=unproven`.

Real projects, both releases:

- baidu-security/openrasp-testcases `fef5a07`, `java/springboot-vulns`: 1
  finding, real. `JndiController.java:15` looks up a `@RequestParam` URL.
- freeciv/freeciv-web `c19ce06`, `freeciv-web`: no finding, inconclusive. It
  has 50 `lookup` calls in 22 `HttpServlet` subclasses, most of them
  `new InitialContext().lookup(..)`, all with constant names.

## Known limits

- `context.lookup(String.format(..))`, with the `format` call written inline as
  the argument, loses the flow on both releases (BrokkAi/bifrost-dev#21753).
  Through a local it is reported.
- `lookup(Name)`, `lookupLink` and `Context.PROVIDER_URL` in the environment are
  not sinks.
- The `new InitialContext(..).lookup(x)` shape is matched by name, so a
  workspace class named `InitialContext` with a `lookup` method would match too.
- A prefix check such as `startsWith("java:comp/env/")` or an allow-list check
  on the same value is not recognized, so the value is still reported. A name
  taken from an allow-list map is not reported.
- On Bifrost 0.16.0, no finding inside an `HttpServlet` subclass
  (BrokkAi/bifrost-dev#20964) or next to a multi-release dependency JAR
  (BrokkAi/bifrost-dev#20965). Those runs are inconclusive, not clean.
- An array element read inline in a call argument loses the finding
  (BrokkAi/bifrost-dev#20966). Reading it into a local first works.
