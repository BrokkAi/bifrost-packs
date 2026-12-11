# Java Spring @RequestParam to JDBC fixture

Qualifies the Spring MVC source of `bifrost.security.java.servlet-parameter-to-jdbc`
for BrokkAi/bifrost-packs#135. The source is a parameter annotated with
`org.springframework.web.bind.annotation.RequestParam`, selected by resolved
annotation type with `decorator-bindings :annotation-type`
(BrokkAi/bifrost-dev#3734), on a handler method: one that carries a
`RequestMapping`, `GetMapping`, `PostMapping`, `PutMapping`, `DeleteMapping` or
`PatchMapping` annotation. A single-type import or a fully qualified annotation
resolves without the Spring JAR. A workspace annotation with the same simple name
resolves to its own type and does not match. The sinks are the SQL operands of
the exact `Statement.execute(String)` and `Statement.executeQuery(String)`
overloads, as for the servlet `getParameter` sources. The fixture needs no
workspace semantic models.

## Cases

- **Positives** (`src/`, spring-web 5.3.39), each reported:
  - `LessonController.java:27`: an imported `@RequestParam String query` passed
    straight to `executeQuery`, the shape of WebGoat's `SqlInjectionLesson2`.
  - `LessonController.java:34`: `@RequestParam("name")` concatenated into
    `Statement.execute`.
  - `LessonController.java:40`: a fully qualified
    `@org.springframework.web.bind.annotation.RequestParam` on a fully qualified
    `@GetMapping` handler.
  - `UserQueries.java:17`: `@RequestParam(value = ..., required = false)` on a
    `@RequestMapping` handler, passed into a workspace DAO method that builds the
    SQL.
- **Near misses** (`near-miss/`), no findings:
  - `LocalAnnotationController.local`: a workspace annotation
    `demo.web.RequestParam` with the same simple name.
  - `LocalAnnotationController.unannotated`: an unannotated parameter.
  - `SafeQueries.constantQuery`: a Spring parameter that is only checked, with a
    constant query.
  - `SafeQueries.prepared`: a Spring parameter bound with
    `PreparedStatement.setString`, which is not a SQL structure sink.
  - `ReportQueries.runReport`: Spring's `@RequestParam` on a method with no
    request-mapping annotation, called only with a constant. Spring binds no
    request data there. A selector on the parameter annotation alone reports
    `ReportQueries.java:23`; the handler condition removes it.
- **Incomplete** (`incomplete/`): `WildcardController` imports
  `org.springframework.web.bind.annotation.*`. On-demand imports do not resolve
  the annotation type on Bifrost 0.16.0, so the source stays incomplete and the
  run is inconclusive with no finding, not clean.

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
| this directory | inconclusive (`partial_discovery`) | 4 possible: `LessonController.java` 27, 34, 40; `UserQueries.java` 17 |
| `near-miss/` | inconclusive (`partial_discovery`) | none |
| `incomplete/` | inconclusive (`partial_discovery`, source `environment_derivation_incomplete`) | none |

Every finding is `possible` and every run inconclusive, as for the servlet
sources: the JDBC interfaces are not final, so `Connection.createStatement` and
the `Statement` sinks bind with `dispatch outcome=unproven`.

WebGoat at `3284a8e466dfde083858f681e89aabb94e8b9c9e`, unscoped: inconclusive
(`partial_discovery`) with no finding (125 s, 1.2 GB peak). The issue accepts an
inconclusive result there. The `SqlInjectionLesson2.java:49` sink stays unbound
(`dispatch outcome=unknown`) because WebGoat's dependencies include
multi-release JARs (`JVM selection shards unavailable`,
BrokkAi/bifrost-dev#20965).

## Known limits

- On-demand (`.*`) imports of the Spring annotation package leave the source
  incomplete. The run is inconclusive, not clean.
- The handler condition matches the method's mapping annotation by simple name;
  only the `@RequestParam` annotation is matched by resolved type. Composed
  mapping annotations (a workspace annotation meta-annotated with
  `@RequestMapping`) are not recognised, so their parameters are not sources.
- `@PathVariable`, `@RequestHeader`, `@RequestBody` and `@ModelAttribute` are
  not sources yet. Each needs its own fixtures.
- On Bifrost 0.16.0, a multi-release dependency JAR stops every Java call from
  binding (BrokkAi/bifrost-dev#20965), and calls in a class with a
  dependency-JAR supertype do not bind (BrokkAi/bifrost-dev#20964).
