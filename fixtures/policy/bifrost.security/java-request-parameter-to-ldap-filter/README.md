# Java request parameter to JNDI LDAP filter fixture

Qualifies `bifrost.security.java.request-parameter-to-ldap-filter` for
BrokkAi/bifrost-packs#27 and #300 (CVE-2022-46337): a request parameter in the
filter text of a JNDI `DirContext.search` call. The policy is opt-in. The servlet
members bind through the generated shards for the servlet API JARs, and the
`javax.naming` and `java.lang` members through the generated JDK shard. The
fixture needs no workspace semantic models.

## Cases

- **`positive/`** (javax.servlet-api 4.0.1, spring-web 5.3.39), each reported:
  - `DirectoryLogin.java:24`: a `getParameter` value concatenated into
    `(&(objectClass=person)(uid=...))`, `DirContext.search(String, String,
    SearchControls)`.
  - `DirectoryLogin.java:33`: the same inline, on an `InitialDirContext` built
    with the JDK LDAP provider.
  - `DirectoryLogin.java:42`: the filter passed to a private helper that
    searches.
  - `DirectoryLogin.java:48`: the value in the `filterExpr` of
    `search(String, String, Object[], SearchControls)`. The JNDI provider
    escapes `filterArgs`, not `filterExpr`.
  - `DirectoryLogin.java:54`: `search(Name, String, SearchControls)` with a
    filter built by `StringBuilder.append`.
  - `DirectoryLogin.java:59`: `String.format("(sn=%s)", ..)`.
  - `DirectoryLogin.java:64`: the value as the second of two `String.format`
    values.
  - `DirectoryLogin.java:70`: a `getParameterValues` element read into a local.
  - `DirectoryController.java:17`: a Spring `@RequestParam` parameter of a
    `@GetMapping` handler, searched on an `LdapContext`.
  - `CookieLogin.java:22`: a cookie value concatenated into the filter.
- **`jakarta/`** (jakarta.servlet-api 6.1.0): `JakartaDirectory.java:11`.
- **`servlet/`** (javax.servlet-api 4.0.1): `LoginServlet` extends
  `HttpServlet`. Bifrost 0.17.0 reports line 18. Bifrost 0.16.0 binds no call
  there (BrokkAi/bifrost-dev#20964) and ends inconclusive with no finding.
- **`near-miss/`**, no findings: the value in `filterArgs` of
  `search(name, "(uid={0})", args, controls)`; a constant filter while the value
  is only printed; the `Attributes` overload; the value only in the search base
  name; the value escaped by a workspace function first; `@RequestParam` on a
  method that is not a handler; and a workspace class with its own
  `search(String, String, SearchControls)`.

The escaped case is not proof of a clean result. Taint stops at the
`String.charAt` and `StringBuilder.append(char)` calls inside the escaper,
because the rule models neither, and the run reports that discovery as
incomplete. A value that went through an escaper the rule can't see is never
reported, whether the escaper is right or not.

The four workspaces are side by side, not nested, as in
`java-request-parameter-to-objectinputstream`.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`), JDK Temurin
21.0.8, evaluation date `2026-12-15`. The packs are `packs/v0.23.0` as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`. Each workspace ran on its own as a git
repository, with `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

| Workspace | 0.16.0 | 0.17.0 |
| --- | --- | --- |
| `positive/` | 10 possible | 10 possible |
| `jakarta/` | 1 possible | 1 definite |
| `servlet/` | none | 1 definite |
| `near-miss/` | none | none |

Every run is inconclusive (`partial_discovery`): the servlet interfaces and
`DirContext` are not final, so their calls bind with
`dispatch outcome=unproven`.

Real projects, same setup:

- OWASP BenchmarkJava `6fa3c60`, scoped to its 59 `ldapi` tests and
  `helpers/`: 6 possible findings on 0.17.0 (tests 00021, 00044, 00630, 00694,
  01242, 01243). All 6 are true in `expectedresults-1.2.csv`, and none of the 32
  tests expected false is reported. Of the 21 true tests not reported, 12 read
  a header, cookie or `getParameterMap`, which are not sources, and 9 pass the
  value through `Base64`, a `HashMap` or `ArrayList`, or a `ThingInterface`
  helper, which stop it. Every test extends `HttpServlet`, so 0.16.0 gives no
  finding.
- clhedrick/kerberos `e831c7f` (`accounts/`, a Spring MVC application that
  searches with JNDI): no finding on either release. The login and group handlers
  pass the request value through a `filteruser` or `filtername` allowlist
  (`replaceAll`) before it reaches a filter, which stops the taint. Most of its
  searches also hand the filter to a `PrivilegedAction` through a `String[]`
  field, which this run doesn't show the rule following.
- WebGoat `f45c6f3` and JoyChou93/java-sec-code `4711f4e` have no
  `DirContext` search. SasanLabs/VulnerableApp `e2897ed` searches with the
  UnboundID SDK, which is not a sink. Apache Derby's authenticator (#300,
  CVE-2022-46337) puts the JDBC login name in the filter; that name is not a request
  parameter, so the rule doesn't reach it.

## Known limits

- Sources are request parameters only. Headers, cookies,
  `getParameterMap`, `getQueryString` and request bodies are not sources.
- Sinks are the JNDI `DirContext` and `InitialDirContext` search overloads
  only. Spring LDAP `LdapTemplate`, the UnboundID SDK and other LDAP clients
  are not covered.
- Taint is followed through concatenation, `StringBuilder.append(String)`,
  `StringBuilder.toString()` and `String.format` with up to three values only. Any other call stops it,
  so a value is not reported after `Base64`, a collection, `String.trim` or an
  escaper the rule can't see, and the run stays inconclusive.
- The search is reported whether or not its result decides a login. Injecting
  into a filter can disclose directory entries even when it doesn't bypass a
  check.
- On Bifrost 0.16.0, no finding inside an `HttpServlet` subclass
  (BrokkAi/bifrost-dev#20964) or in a project with a multi-release dependency
  JAR such as gson 2.10.1 (BrokkAi/bifrost-dev#20965). Those runs are
  inconclusive, not clean.
- A search base written inline as `new LdapName(..)` leaves the search
  unbound on 0.16.0 and 0.17.0, so its filter is not reported
  (BrokkAi/bifrost-dev#21748). A base held in a local works.
- An array element read inline in a call argument loses the finding
  (BrokkAi/bifrost-dev#20966). Reading it into a local first works.
