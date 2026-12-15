# Java servlet getParameter to JDBC fixture

Qualifies the `getParameter` source of `bifrost.security.java.servlet-parameter-to-jdbc`
against the published `javax.servlet-api` 4.0.1 JAR (BrokkAi/bifrost-packs#395).
The rule selects the `getParameter` name and the SQL text of `execute` and
`executeQuery` by `:formal-index 0`. It doesn't select by `:formal-name`,
because a JAR compiled without parameter names gives a name selector nothing to
match.

## Cases

`src/main/java/app/Dao.java`:

- line 12: a `getParameter` value concatenated into `executeQuery`, the
  positive case from the issue. Reported.
- line 16: an inline `getParameter` call in `execute`. Reported.
- `constant`: the parameter is only checked, and the SQL is constant. Not
  reported.

## Validation

Released Bifrost `v0.16.0` (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`, JDK Temurin 21.0.8,
evaluation date `2026-12-15`, with `packs/v0.23.0` as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` and the same flags as the other
`bifrost.security` fixtures.

| Release | Findings |
| --- | --- |
| 0.16.0 | 2 possible (lines 12, 16) |
| 0.17.0 | line 12 possible, line 16 definite |

The run is inconclusive (`partial_discovery`). The earlier `:formal-name`
selectors give the same findings on both releases, whose generated shards now
record the names. The index selectors keep the rule from depending on that.
