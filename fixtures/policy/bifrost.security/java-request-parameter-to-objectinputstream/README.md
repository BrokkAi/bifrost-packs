# Java request parameter to ObjectInputStream fixture

Qualifies `bifrost.security.java.request-parameter-to-objectinputstream` for
BrokkAi/bifrost-packs#671: request parameter bytes that reach
`ObjectInputStream.readObject()` or `readUnshared()`. The policy is opt-in. The
servlet members bind through the generated shards for the servlet API JARs, and
the `java.io`, `java.lang` and `java.util` members through the generated JDK
shard. The fixture needs no workspace semantic models.

## Cases

- **`positive/`** (javax.servlet-api 4.0.1, spring-web 5.3.39), each reported:
  - `LessonController.java:16`: the WebGoat `InsecureDeserializationTask` shape.
    A Spring `@RequestParam` value goes through two chained `String.replace`
    calls, `Base64.Decoder.decode`, `ByteArrayInputStream` and
    `ObjectInputStream`.
  - `LessonController.java:27`: the same without `replace`, read with
    `readUnshared()`.
  - `StateLoader.java:23`: `getParameter(..).getBytes("ISO-8859-1")`.
  - `StateLoader.java:28`, twice: `getParameter(..).replace(..)` (`load`) and a
    `getParameterValues` element (`first`), through the helper `read`.
  - `RememberMe.java:19`: the java-sec-code shape. A cookie found by a loop
    over `getCookies()`, `getValue()`, `Base64.Decoder.decode`.
  - `RememberMe.java:27`: the verademo shape.
    `cookie.getValue().getBytes(UTF_8)`, `ByteArrayInputStream`,
    `Base64.Decoder.wrap`.
  - `RememberMe.java:34`: a Spring `@CookieValue` handler parameter.
- **`jakarta/`** (jakarta.servlet-api 6.1.0): `JakartaStateLoader.java:12`, and
  a Jakarta cookie value at `JakartaRememberMe.java:15`.
- **`servlet/`** (javax.servlet-api 4.0.1, gson 2.10.1): `StateServlet` extends
  `HttpServlet`, next to a multi-release JAR. Bifrost 0.17.0 reports line 16.
  Bifrost 0.16.0 binds no call there (BrokkAi/bifrost-dev#20964, #20965) and ends
  inconclusive with no finding.
- **`near-miss/`**, no findings: a filter set before the read, in a constructor
  and in a try-with-resources method; bytes from a constant and from a classpath
  resource; `@RequestParam` on a method that is not a handler; a `Map.replace`
  result; and a workspace `StateReader.readObject()`. `CookieChecks.java`: a
  cookie value only compared, a decoded cookie read after `setObjectInputFilter`,
  and `@CookieValue` on a method that is not a handler.

The four workspaces are side by side, not nested. Bifrost 0.16.0 reads a nested
`pom.xml` even when `.bifrostignore` lists its folder, so the gson dependency of
`servlet/` would stop calls in a parent workspace from binding.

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
| `jakarta/` | 2 possible | 1 definite, 1 possible |
| `servlet/` | none | 1 possible |
| `near-miss/` | none | none |

Every run is inconclusive (`partial_discovery`): the servlet interfaces and
`ObjectInputStream` are not final, so their calls bind with
`dispatch outcome=unproven`.

Real projects, unscoped, both releases: WebGoat `3284a8e` gives no finding and
is inconclusive at `InsecureDeserializationTask.java:40`–`43`. There the
`ByteArrayInputStream` and `ObjectInputStream` constructors stay unresolved,
because other multi-release JARs are not selected and the dependency manifest
is partial. The issue accepts an inconclusive result there.
JoyChou93/java-sec-code `4711f4e` and veracode/verademo `d2d1a34` give no
finding and are inconclusive at the cookie `getValue()` calls
(`Deserialize.java:45`, `Shiro.java:33`, `UserFactory.java:32` and `:37`), even
after `mvn dependency:resolve`. These are Spring Boot apps: the servlet API
comes only through `spring-boot-starter-tomcat`, a JAR with no classes whose
preparation fails, and its transitive `tomcat-embed-core` is not used, so
`javax.servlet.http.Cookie` stays unresolved (BrokkAi/bifrost-dev#21759). The
same shapes, with the servlet API declared directly, are the `RememberMe` cases
above.

## Known limits

- Sources are request parameters and cookie values. Headers and request bodies
  are not. Any `Cookie.getValue()` counts, not only a cookie read from the
  request.
- A read in a method, constructor or lambda that calls `setObjectInputFilter`
  on any stream is left out, and how strict the filter is isn't judged. The
  filter call is matched by name and arity, so an unrelated one-argument method
  of that name hides the read too. A
  process-wide filter (`jdk.serialFilter`) is not visible, so those streams are
  reported.
- `replace` and `getBytes` called directly on a `replace` or `getParameter`
  result are matched by name, because an overloaded method on another call's
  result does not bind (BrokkAi/bifrost-dev#21017). Only their receiver is
  followed, so `template.replace(..).replace("TOKEN", value)` with a request
  value as the replacement is not reported: following that argument by name
  would also taint a `Map.replace` result.
- On Bifrost 0.16.0, no finding inside an `HttpServlet` subclass
  (BrokkAi/bifrost-dev#20964) or in a project with a multi-release dependency
  JAR such as gson 2.10.1 (BrokkAi/bifrost-dev#20965). Those runs are
  inconclusive, not clean.
- An array element read inline in a call argument loses the finding
  (BrokkAi/bifrost-dev#20966). Reading it into a local first works.
