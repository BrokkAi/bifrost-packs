# Java HTTP response to ObjectInputStream fixture

Qualifies `bifrost.security.java.http-response-to-objectinputstream` for
BrokkAi/bifrost-packs#302, the JDK part of CVE-2026-40859: an HTTP response body
that reaches `ObjectInputStream.readObject()` or `readUnshared()`. The sources
are `URLConnection.getInputStream()`, `HttpURLConnection.getErrorStream()` and
`java.net.http.HttpResponse.body()`. All members bind through the generated JDK
shard. The fixture needs no dependency and no workspace semantic model. The
policy is opt-in.

## Cases

- **`positive/`**, each reported:
  - `Remote.java:19`: `getErrorStream()` after `openConnection()`, the shape in
    the issue.
  - `Remote.java:25`: `getInputStream()` wrapped in `BufferedInputStream`.
  - `Remote.java:31`: `URLConnection.getInputStream()`, read with
    `readUnshared()`.
  - `Remote.java:37`: `HttpResponse<InputStream>.body()`.
  - `Remote.java:44`: `HttpResponse<byte[]>.body()` through
    `ByteArrayInputStream`.
  - `Remote.java:51`: `getInputStream().readAllBytes()`.
  - `Fetcher.java:14`: the stream passed to a helper.
- **`near-miss/`**, no findings: a filter set before the read; a body read as
  text; a classpath resource through `getResourceAsStream` and through
  `getResource(..).openStream()`; constant bytes; and a workspace class's own
  `getInputStream()`.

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
| `positive/` | 7 definite | 7 definite |
| `near-miss/` | none | none |

Both runs are inconclusive (`partial_discovery`).

Real projects, both releases:

- Sixtisam/vesys `46bf1aa`, project `05_Internet2` on its own: 2 findings, both
  real. `ObjEchoClient.java:34` deserializes `HttpResponse<InputStream>.body()`,
  and `ObjEchoClientOld.java:29` deserializes `HttpURLConnection.getInputStream()`.
  The whole repository (many projects) gives no finding: inconclusive on 0.17.0,
  and on 0.16.0 the run fails (`internal_invariant`).
- investira/dbssdk `66ab574`: no finding, inconclusive. Its
  `DBSServletConnection` keeps the stream in a field and reads it in another
  method, which is not followed.

## Known limits

- `URL.openStream()` is not a source, because it is the usual way to read a
  classpath resource. `URLConnection.getInputStream()` also reads `file:` and
  `jar:` URLs, so a resource opened with `openConnection()` is reported.
- Only the JDK clients are sources. Camel's own Vert.x and Netty paths, Apache
  HttpClient, OkHttp, Spring `RestTemplate` and raw sockets are not.
- A stream kept in a field and read in another method is not followed.
- A read in a method, constructor or lambda that calls `setObjectInputFilter`
  on any stream is left out, matched by name and arity. How strict the filter
  is isn't judged. A process-wide filter (`jdk.serialFilter`) is not visible.
- On Bifrost 0.16.0, a multi-release dependency JAR such as gson 2.10.1 stops
  every Java call from binding (BrokkAi/bifrost-dev#20965), and calls in a class
  that extends a dependency-JAR type do not bind (BrokkAi/bifrost-dev#20964).
  Those runs are inconclusive, not clean. 0.17.0 fixes both.
