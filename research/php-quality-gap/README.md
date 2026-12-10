# PHP language and standard-library quality gap

On rules 0.18.1 and packs 0.18.0, PHP gets 21 rules: 17 generic multi-language correctness and smell rules and 4 PHP-specific ones (`bifrost.security.php.store-requires-validation`, `bifrost.security.php.stored-request-to-sql`, `bifrost.security.php.request-input-to-proc-open-command` and `bifrost.effects.php.selected-boundary-no-network-io`). Java, C#, Python, Rust and JavaScript each have a `*-codeql-quality` pack; PHP has nothing comparable.

This page records 44 rule leads for plain PHP and its standard library, filed between #502 and #566 (the range also holds unrelated issues filed at the same time; the table lists each one), and one packs issue, #501, for the stub-slice extension several of them need. Framework rules (Laravel, Shopify) are mined separately and are out of scope here. Each lead is a queued research candidate, not an implemented rule or a vulnerability report.

## Method

- Ideas came from public rule catalogs: PHPStan core rules and phpstan-strict-rules, Psalm issue types and taint analysis, SonarSource's PHP rule descriptions, PHP_CodeSniffer and Slevomat, Exakat, phpcs-security-audit, and the OWASP cheat sheets. Catalogs are cited by name and URL only. No rule text, example or code was copied; every policy, case and description is written here. Semgrep rules were not used, because their licence forbids reuse.
- Candidates were classified against what the shipped engine and packs expose for PHP today (Bifrost 0.15.4, the `policy-authoring.json` pin, and `bifrost-dev` master `crates/bifrost-php/src/structural.rs`). Only "expressible now" and "one small named capability" leads were filed.
- Real-world evidence is public fix history: GitHub commit search and the GitHub advisory database (Composer advisories that link a fix commit), with each diff and pre-fix file read through the GitHub API. Nothing was built, installed or run, and no analyzer was run locally; the only clone was a blobless, read-only `phpstorm-stubs` checkout at the pinned revision, to see which extensions declare each builtin. The search was time-boxed, so "not found yet" means none was recorded, not that none exists. Commits are listed in each issue and below, and the fix commits are queued for a later run of the shipped rules.
- Duplicates were checked against open and closed issues: #22 (stored-payload PHP leads lit-php-01 to 08), #309 to #318 (PHP runtime CVE leads), #23, and the existing rule catalog. Where a lead extends an existing multi-language rule, the issue names it.

## What PHP exposes to RQLP today

Expressible now:

- Builtins in the pinned stub slice (`Core`, `standard`, `SPL`, `PDO`, `date`, `json`, `mbstring`, `pcre`, `ctype`, `Reflection`, `intl`, `redis`) resolve as `_php_global_.<fn>` with `:proof declared`, and `call-shape` gives arity, positional literal arguments and named arguments.
- Superglobal reads are taint sources (`(identifier :name "_GET")`), with concatenation as built-in flow; helpers on the path need reviewed summaries authored here.
- Reserved-word constructs that tree-sitter-php parses as calls (`eval`, `empty`, `isset`) can be selected by callee name without shadowing risk.
- Assignments, properties and class constants carry `:left`/`:right`; catch clauses, loops and `if` exist as kinds; string, numeric, boolean and null literals carry values.

Not expressible yet, and the capability that unblocks it (A-items are analyzer work in bifrost-dev, not filed from here):

| Capability | What is missing | Leads |
| --- | --- | --- |
| Stubs (#501, #318) | `hash`, `random`, `curl`, `session`, `openssl` declarations | #507, #508, #511, #512, #515 |
| A1 operators | `binary_expression`/comparison, `!`, `@`, casts and array literals are not in `PHP_KIND_TABLE` | #503, #509, #512, #517, #523, #526, #528 |
| A2 control roles | no `:test` on `if`/`while`/`for`, no `:iterable`/`:binder` (by-ref) on `foreach`, no `switch`/`case`/`break`/`exit` | #524, #526, #527, #531, #540, #559 |
| A3 constructs | `include`/`require`, `echo`/`print` and backticks are neither kinds nor sinks | #505, #513, #516 |
| A4 local def-use | `:local-value` is Python-only | #526, #527, #528, #540, #556 |
| A5 format strings | no decoded printf-family formats | #535 |
| A6 object result-use | result-use indexes function calls only | #537 |
| A7 catch-type resolution | resolution status of catch types not in RQL | #534 |
| A8 finally relation | pending-cleanup-flow lacks PHP | #543 |
| A9 builtin members | receiver typing for `DateTimeInterface`, `PDO` (bifrost-dev#9329) | #532, #533 |

A1 and A2 matter most: together they block 12 of the 44 leads, and comparisons also leave PHP procedure semantics unknown for taint today (see the proc_open fixture README).

## Counts

| Category | Expressible now | Small named capability | Total |
| --- | ---: | ---: | ---: |
| Security | 16 | 7 | 23 |
| Correctness | 5 | 9 | 14 |
| Performance | 5 | 2 | 7 |
| **Total** | **26** | **18** | **44** |

"Now" leads may still have a wider arm that needs a capability; the table names it.

## Leads

| Issue | Candidate | Category | Inspiration | Feasibility | Evidence |
| --- | --- | --- | --- | --- | --- |
| [#502](https://github.com/BrokkAi/bifrost-packs/issues/502) | Request value to unserialize | security | Psalm taint analysis, OWASP Deserialization Cheat Sheet | Now (wider arms: summaries) | `wpmudev/marketpress@e4a4546` |
| [#503](https://github.com/BrokkAi/bifrost-packs/issues/503) | unserialize without allowed_classes | security | Exakat rule reference, SonarSource PHP rules | Now (wider arms: A1 operators) | `joedolson/my-calendar@e58d6dc` |
| [#504](https://github.com/BrokkAi/bifrost-packs/issues/504) | extract on request arrays | security | Psalm taint analysis, Exakat rule reference, phpcs-security-audit | Now | `openises/tickets@39bd511` |
| [#505](https://github.com/BrokkAi/bifrost-packs/issues/505) | Request-controlled include path | security | Psalm taint analysis, phpcs-security-audit, SonarSource PHP rules | Capability: A3 constructs, summaries | `opennetadmin/ona@f8ab43e`, `librenms/librenms@ec89714` |
| [#506](https://github.com/BrokkAi/bifrost-packs/issues/506) | Dynamic code evaluation | security | Psalm issue types, Psalm taint analysis, SonarSource PHP rules, phpcs-security-audit | Now | `mantisbt/mantisbt@78c0af6` |
| [#507](https://github.com/BrokkAi/bifrost-packs/issues/507) | Fast hash for passwords | security | SonarSource PHP rules, OWASP Password Storage Cheat Sheet | Now (wider arms: stubs (#501/#318)) | `bdovore/website@0b9f1ba` |
| [#508](https://github.com/BrokkAi/bifrost-packs/issues/508) | Non-cryptographic randomness for secrets | security | SonarSource PHP rules, Exakat rule reference, OWASP Session Management Cheat Sheet | Capability: stubs (#501/#318) | `owncloud/updater@46c9a54`, `poweradmin/poweradmin@021e5fe` |
| [#509](https://github.com/BrokkAi/bifrost-packs/issues/509) | Non-constant-time secret comparison | security | Exakat rule reference, phpstan-strict-rules, SonarSource PHP rules | Capability: A1 operators | `themegrill/user-registration@064dd7a`, `getgrav/grav@a076b90`, `mantisbt/mantisbt@966554a`, `roundcube/roundcubemail@2e6a99b` |
| [#510](https://github.com/BrokkAi/bifrost-packs/issues/510) | Open redirect | security | Psalm taint analysis, SonarSource PHP rules, OWASP Unvalidated Redirects and Forwards Cheat Sheet | Now (wider arms: summaries) | not found yet |
| [#511](https://github.com/BrokkAi/bifrost-packs/issues/511) | Weak openssl cipher choice | security | SonarSource PHP rules, OWASP Cryptographic Storage Cheat Sheet | Capability: stubs (#501/#318) | not found yet |
| [#512](https://github.com/BrokkAi/bifrost-packs/issues/512) | TLS verification disabled | security | SonarSource PHP rules, phpcs-security-audit | Capability: stubs (#501/#318), A1 operators | `czim/file-handling@c70166a`, `cschalenborgh/php-pushover@58e8e32` |
| [#513](https://github.com/BrokkAi/bifrost-packs/issues/513) | Request value to shell commands | security | Psalm taint analysis, OWASP OS Command Injection Defense Cheat Sheet, phpcs-security-audit | Now (wider arms: summaries, A3 constructs) | `pheditor/pheditor@62b43df` |
| [#514](https://github.com/BrokkAi/bifrost-packs/issues/514) | Request-controlled file path | security | Psalm taint analysis, SonarSource PHP rules, OWASP Path Traversal | Now (wider arms: summaries) | `WWBN/AVideo@941decd` |
| [#515](https://github.com/BrokkAi/bifrost-packs/issues/515) | Request-controlled fetch URL | security | Psalm taint analysis, SonarSource PHP rules, OWASP SSRF Prevention Cheat Sheet | Now (wider arms: summaries, stubs (#501/#318)) | not found yet |
| [#516](https://github.com/BrokkAi/bifrost-packs/issues/516) | Reflected output | security | Psalm taint analysis, SonarSource PHP rules, OWASP XSS Prevention Cheat Sheet | Capability: A3 constructs, summaries | not found yet |
| [#517](https://github.com/BrokkAi/bifrost-packs/issues/517) | Cookie without HttpOnly or Secure | security | SonarSource PHP rules, OWASP Session Management Cheat Sheet | Now (wider arms: A1 operators) | `LibArea/libarea@b78ed71` |
| [#518](https://github.com/BrokkAi/bifrost-packs/issues/518) | World-writable permissions | security | SonarSource PHP rules, Exakat rule reference | Now | `gujiangjiang/his-inpatient@7d5c494`, `moldokipgen23/jailaoi@3766848` |
| [#519](https://github.com/BrokkAi/bifrost-packs/issues/519) | Debug disclosure | security | SonarSource PHP rules, OWASP PHP Configuration Cheat Sheet, phpcs-security-audit | Now | `rodrigovecco/meralda@423937b` |
| [#520](https://github.com/BrokkAi/bifrost-packs/issues/520) | Hardcoded credentials | security | SonarSource PHP rules, OWASP Secrets Management Cheat Sheet | Now | `emmanuelaprofir/mealpro@882c7b4` |
| [#521](https://github.com/BrokkAi/bifrost-packs/issues/521) | Request-controlled regex | security | SonarSource PHP rules, Psalm taint analysis | Now (wider arms: summaries) | `Shardj/zf1-future@853b199` |
| [#522](https://github.com/BrokkAi/bifrost-packs/issues/522) | Request-controlled callable | security | Psalm taint analysis, phpcs-security-audit | Now (wider arms: summaries) | not found yet |
| [#523](https://github.com/BrokkAi/bifrost-packs/issues/523) | Non-recursive path sanitising | security | SonarSource PHP rules, OWASP Path Traversal | Now (wider arms: A1 operators) | not found yet |
| [#524](https://github.com/BrokkAi/bifrost-packs/issues/524) | Execution after redirect | security | OWASP Execution After Redirect, SonarSource PHP rules, Exakat rule reference | Capability: A2 control roles | `LikhithNG/Car-rental@d633d18` |
| [#525](https://github.com/BrokkAi/bifrost-packs/issues/525) | Loose in_array/array_search | correctness | phpstan-strict-rules, Exakat rule reference, SonarSource PHP rules | Now | `zeropingheroes/lanager@4a207b4` |
| [#526](https://github.com/BrokkAi/bifrost-packs/issues/526) | Position and compare results used as booleans | correctness | Exakat rule reference, phpstan-strict-rules, SonarSource PHP rules | Capability: A1 operators, A2 control roles, A4 local def-use | not found yet |
| [#527](https://github.com/BrokkAi/bifrost-packs/issues/527) | Dangling foreach reference | correctness | Exakat rule reference, SonarSource PHP rules, PHP manual foreach | Capability: A2 control roles, A4 local def-use | not found yet |
| [#528](https://github.com/BrokkAi/bifrost-packs/issues/528) | Error suppression operator | correctness | PHP_CodeSniffer standards, Exakat rule reference, SonarSource PHP rules | Capability: A1 operators, A4 local def-use | not found yet |
| [#529](https://github.com/BrokkAi/bifrost-packs/issues/529) | Unchecked json_decode | correctness | Exakat rule reference, PHPStan core rules | Now | not found yet |
| [#530](https://github.com/BrokkAi/bifrost-packs/issues/530) | empty() on string input | correctness | phpstan-strict-rules, Exakat rule reference | Now | not found yet |
| [#531](https://github.com/BrokkAi/bifrost-packs/issues/531) | Switch fallthrough | correctness | PHP_CodeSniffer standards, SonarSource PHP rules, Exakat rule reference | Capability: A2 control roles | `api-platform/core@dc4fc84` |
| [#532](https://github.com/BrokkAi/bifrost-packs/issues/532) | Week-numbering year | correctness | SonarSource PHP rules, Exakat rule reference | Now (wider arms: A9 builtin members) | not found yet |
| [#533](https://github.com/BrokkAi/bifrost-packs/issues/533) | Month arithmetic overflow | correctness | Exakat rule reference | Now (wider arms: A9 builtin members) | not found yet |
| [#534](https://github.com/BrokkAi/bifrost-packs/issues/534) | Unqualified catch type in a namespace | correctness | PHPStan core rules, Psalm issue types, Slevomat coding standard | Capability: A7 catch-type resolution | `ogioncz/eudyptes@4b13263` |
| [#535](https://github.com/BrokkAi/bifrost-packs/issues/535) | printf argument mismatch | correctness | PHPStan core rules, Psalm issue types | Capability: A5 format strings | not found yet |
| [#537](https://github.com/BrokkAi/bifrost-packs/issues/537) | Exception created but not thrown | correctness | Exakat rule reference, SonarSource PHP rules, PHPStan core rules | Capability: A6 object result-use | `flexiodata/flexio-web-app@375f6b5`, `EasyCorp/EasyAdminBundle@ca3754e` |
| [#540](https://github.com/BrokkAi/bifrost-packs/issues/540) | False-returning result iterated | correctness | Psalm issue types, PHPStan core rules | Capability: A2 control roles, A4 local def-use | not found yet |
| [#543](https://github.com/BrokkAi/bifrost-packs/issues/543) | Cleanup overrides control flow | correctness | SonarSource PHP rules, PHPStan core rules | Capability: A8 finally relation | not found yet |
| [#547](https://github.com/BrokkAi/bifrost-packs/issues/547) | I/O inside a loop | performance | Exakat rule reference, SonarSource PHP rules | Now | not found yet |
| [#550](https://github.com/BrokkAi/bifrost-packs/issues/550) | sleep or subprocess inside a loop | performance | Exakat rule reference, SonarSource PHP rules | Now | not found yet |
| [#553](https://github.com/BrokkAi/bifrost-packs/issues/553) | Parsing or serialization inside a loop | performance | Exakat rule reference | Now | not found yet |
| [#556](https://github.com/BrokkAi/bifrost-packs/issues/556) | Loop-invariant sort | performance | Exakat rule reference | Capability: A4 local def-use | not found yet |
| [#559](https://github.com/BrokkAi/bifrost-packs/issues/559) | count() in a for-loop condition | performance | Exakat rule reference, SonarSource PHP rules | Capability: A2 control roles | not found yet |
| [#562](https://github.com/BrokkAi/bifrost-packs/issues/562) | array_merge accumulation in a loop | performance | Exakat rule reference, PHP manual array_merge | Now | not found yet |
| [#566](https://github.com/BrokkAi/bifrost-packs/issues/566) | Linear search inside nested loops | performance | Exakat rule reference | Now | not found yet |

## Considered and not filed

- Regex compilation in a loop: PHP's PCRE extension caches compiled patterns per request, so the `regex-compile-in-loop` contract does not carry over.
- `assert()` with a string and `preg_replace` with the `/e` modifier evaluate code only on PHP before 8.0 and 7.0; both are errors on supported runtimes. `parse_str` with one argument is likewise an `ArgumentCountError` on PHP 8.
- `htmlspecialchars` without `ENT_QUOTES`: the default became `ENT_QUOTES | ENT_SUBSTITUTE` in PHP 8.1, so the lead needs PHP runtime version evidence and does not affect PHP 8.1 or later.
- `mail()` header injection: rare in current code, which uses mailer libraries; framework leads cover those.
- Direct request-to-SQL through `PDO::query` or `mysqli_query`: covered in part by `bifrost.security.php.stored-request-to-sql` and #22 lit-php-01; the direct route needs PDO member binding (bifrost-dev#9329) and mysqli stubs, and framework query builders are mined separately.
- Loose `==` in general (phpstan-strict-rules): too broad without types; the narrower hash, position and search leads cover the harmful cases.
- XXE through libxml (#310, #316), SSRF through `FILTER_VALIDATE_URL` (#309) and proxy contexts (#313): already filed.
- `excessive-parameters` for PHP: trivial to extend, but not a quality gap worth a lead.

## Outcomes

Not qualified yet. Record each lead's outcome here when it is built or blocked, as in `research/python-science-fix-leads/README.md`.

