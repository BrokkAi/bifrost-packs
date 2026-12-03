# Rust non-HTTPS URL literals

CodeQL query: rust/ql/src/queries/security/CWE-319/UseOfHttp.ql
CodeQL commit: ae741615f3e178ce61289a651790dc67fcc18e19
Engine source revision: 26c360ce219bab07f6224a490468741151b64623

The fixture uses the stable policy ID bifrost.security.rust.non-https-url. The policy matches decoded literal values. It does not follow a literal to a request: it has no request-URL sink (BrokkAi/bifrost-dev#4312).

Each directory is its own Cargo package. `scripts/rust-sast-gate.py --rule non-https-url` runs each one with the manifest policy and fresh caches. It checks every case in `expectations.json`: the run completion, the finding count, the line of each finding and its certainty.

| Case | Expected |
| --- | --- |
| `external-and-placeholder` | complete, 5 definite findings: three external literals, a literal host before format placeholders and an escaped `{{`, and a `"http://{}"` literal outside a formatting macro. HTTPS, localhost, loopback and private literals are clean. Literals inside a standard formatting macro whose authority begins with an unescaped placeholder, such as `format!("http://{}", listener.local_addr()?)`, are clean: the host is supplied at run time (bifrost-packs#339). |
| `near-miss-empty-authority` | complete, no findings. A bare `"http://"` passed to `trim_start_matches`, `strip_prefix` or `starts_with`, and `http:///`, `http://\`, `http://?q` and `http://#top`, name no host (BrokkAi/bifrost-dev#17676). |
| `near-miss-userinfo-loopback-private` | complete, no findings. The host is read as the WHATWG URL parser reads it: extra slashes or backslashes after `http://` are skipped, and so is any `userinfo@`. So `http:////localhost:8080/`, `http://user@localhost:3000`, `http://u:p@127.0.0.1/` and `http://evil.example@localhost/` are loopback. The case also covers an uppercase `LOCALHOST`, a query right after the host, each private IPv4 range at its edges, a dotted quad with the trailing dot the WHATWG IPv4 parser discards, a port given as format placeholders, alone or next to digits (`format!("http://localhost:{}", port)`, `format!("http://localhost:80{suffix}/")`), `[::1]`, `[0:0:0:0:0:0:0:1]` and fc00::/7 (BrokkAi/bifrost-dev#17676). |
| `positive-allow-list-lookalikes` | complete, 15 definite findings. Each literal names an external host that an allow-list prefix could mistake for a local one: `localhost@evil.example`, `localhost:pw@evil.example`, `localhost:80@evil.example`, `evil.example\@localhost` (a backslash ends the authority), `localhost.attacker.invalid`, `10.evil.example`, `127.0.0.1.evil.example`, `192.168.1.1@evil.example`, the invalid octet `127.999.0.1`, `172.32.0.1`, `[fc::1]` (which is 00fc::, outside fc00::/7), and `http:///evil.example/path` and `http://\evil.example/`, where the parser skips the extra slash or backslash and reaches `evil.example`, and `format!("http://localhost:{}@evil.example/", ...)`, where the placeholder is userinfo, not a port, and `http:///localhost:{pw@evil.example}/`, where the `@` inside the braces still ends the userinfo. |
| `issue-17676-repro` | complete, 1 definite finding: the reproduction from BrokkAi/bifrost-dev#17676. The bare prefix and the userinfo loopback URL are clean. The hostile test-table literal `http://localhost.attacker.invalid` names an external host and is still reported. It never reaches a request, so once the engine lets a match policy declare `possible` certainty, this rule will report sink-free literals as `possible` and this expectation will change. |

Host spellings the patterns do not recognize, such as percent-encoded hosts, numeric IPv4 forms like `http://2130706433/`, or other spellings of `::1`, are reported rather than excluded.
