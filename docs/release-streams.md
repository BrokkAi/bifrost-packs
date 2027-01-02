# Independent public release streams

Public policy rules and semantic packs have separate identities and version
sequences:

| Stream | Manifest pack ID | Release tag |
| --- | --- | --- |
| Policy rules | `bifrost.public.rules` | `rules/vX.Y.Z` |
| Semantic packs | `bifrost.public.packs` | `packs/vX.Y.Z` |

A rules release does not imply a packs release, and matching version numbers do
not imply the contents were qualified together. Legacy releases keep their
existing manifest schema, engine range, and qualification semantics.

See [release versioning](release-versioning.md) for the independent stream bump
rules and compatibility boundaries.

## Current release status

As of 2027-01-01, the latest published streams are `packs/v0.26.0` and
`rules/v0.25.0`. `packs/v0.26.0` requires Bifrost 0.15.5 or later;
`rules/v0.25.0` depends exactly on `packs/v0.26.0` and requires Bifrost
**0.16.0**. Consumers on 0.15.5 stay on `packs/v0.19.0` and
`rules/v0.19.2`, and consumers on 0.15.4 or earlier stay on `packs/v0.18.0` and
`rules/v0.18.1`.

`rules/v0.25.1` is prepared next. It still depends exactly on `packs/v0.26.0` and
requires Bifrost **0.16.0**; it also runs on 0.17.4. It is a patch release: it
removes false positives in five policies, all on by default, and policy IDs,
activation and required capabilities are unchanged. There are still 362 policies,
and released 0.16.0 and 0.17.4 both reproduce all their locked identities.

- `bifrost.code-smells` moves from 5.0.0 to 5.0.2: `parsing-in-loop`,
  `serialization-in-loop` and `file-read-in-loop` skip an input that the loop
  unpacks (#774), and `dynamic-evaluation` reports only the called Python builtin
  (#657).
- `bifrost.python-codeql-quality` moves from 0.2.1 to 0.2.2:
  `use-of-exit-or-quit` reports only the called builtin (#657).
- The other policy packs are unchanged. The sections "Prepared for rules 0.25.1"
  below describe each change and what it still gets wrong.
- The console models (#622) are not part of it. They need a packs release.

`packs/v0.26.0` is a minor release, because it delivers
five Ruby packs natively for the first time (#760, #762). The six opt-in Ruby
CVE rules that read them no longer need workspace copies. It is built by the
same checksum-pinned 0.15.5 producer (index schema 5) and requires Bifrost
0.15.5 or later. The bundle lists 144 packs, up from 139. The other 139 keep
their IDs, versions, manifests and artifacts.

- New: `bifrost.ruby.json` 0.2.0, `bifrost.ruby.net-imap` 0.3.0,
  `bifrost.ruby.rexml` 0.2.0 and `bifrost.ruby.rubygems-installer` 0.2.0
  (`semantic-packs/ruby/`), and their `bifrost.web-network-ruby` 2.0.0 source.
  They moved from model schema 2 to authored schema 16, without the
  engine-version compatibility key that native releases refuse. Pack, shard,
  type and member IDs are unchanged, so the rules are unchanged.
- The json, net-imap and rexml packs keep their per-range shards. Their specs
  pin each shard's activation (`shard_activation_pins`), so no pack is split.
- The producer requires an upper bound on every package range, so the newest
  range of each gem now ends at its next breaking release: json `>=3.0.0,
  <4.0.0` (the json-3 shard), net-imap `>=0.6.5, <0.7.0` and rexml `>=3.4.2,
  <4.0.0`. A project on net-imap 0.7 or rexml 4 activates no member shard and
  stays inconclusive, not clean. json 4 gets only the json 2.x declarations, so
  it is reported, not silent.
- All 32 Ruby fixture runs give the same completion and findings from the native
  bundle without workspace copies as from the copies on `packs/v0.25.0`, on
  released Bifrost 0.16.0 and on 0.17.4.
- 0.17.4 reports everything 0.16.0 does, and the json `string-eval` case too.
  The net-imap, rexml and gem-installer findings are `possible` there instead of
  `definite`, as the json findings already were, and the runs end inconclusive,
  not clean (bifrost-dev#22803). A consumer that shows only definite findings
  shows none of them.
- Bifrost 0.17.2 loses the findings of `ruby.network-input-to-gem-installer`
  (bifrost-dev#22050). 0.17.4 reports them again.
- The fixtures still hold their workspace copies, which are no longer needed.
- Not included: `bifrost.jdk-collection-flows` and its new `java.util` `List` and
  `ArrayList` rows (#619). It is in no native-generation job. The rows need a
  producer that accepts the `sequence` shape, 0.16.0 or later, and the producer
  stays on 0.15.5 until bifrost-dev#20684 is fixed.

`rules/v0.25.0` depends exactly on `packs/v0.26.0`. It is a
minor release. It reduces false positives in seven policies, all on by default,
and adds or removes none: there are still 362. Three of them need more engine
capabilities than before, which is a tighter consumer contract, and a tighter
contract is a minor change during `0.x`. Like `rules/v0.24.0` it requires Bifrost
**0.16.0**, which has those capabilities. It also runs on 0.17.4. Released 0.16.0
and 0.17.4 both reproduce all 362 locked policy identities.

- `bifrost.code-smells` moves from 4.3.0 to 5.0.0: `parsing-in-loop`,
  `serialization-in-loop` and `file-read-in-loop` report only repeated work
  (#774). Their findings are now `possible`, so a consumer that shows only
  definite findings shows none of them. They report loops over a small named
  collection again (bifrost-dev#23554).
- `bifrost.python-codeql-quality` moves from 0.1.4 to 0.2.1:
  `unused-loop-variable` (#771), `unused-global-variable` (#772) and
  `local-shadows-global` (#773).
- `bifrost.rust-codeql-quality` moves from 0.3.0 to 0.3.1: `unused-value` (#770).
- The other policy packs are unchanged. The sections "Released in rules 0.25.0"
  below describe each change.
- The six opt-in Ruby rules no longer need workspace copies with
  `packs/v0.26.0`. On 0.17.4 their findings are `possible` (bifrost-dev#22803).
- Catalog load: `bifrost --list-policies` takes 2 to 3 percent more CPU than
  with `rules/v0.24.0`: 1.87 s against 1.83 s on 0.16.0, and 0.71 s against
  0.69 s on 0.17.4 (macOS arm64, four runs each).
`packs/v0.25.0` is a minor release, because it delivers
28 new native packs and narrows three others. The matching `rules/v0.24.0` adds
the opt-in rules that read them. It is built by the same checksum-pinned 0.15.5
producer (index schema 5) and requires Bifrost 0.15.5 or later. The bundle
lists 139 packs, up from 111. The other 108 keep their IDs, versions and
manifests.

- npm: the four jsonwebtoken declaration packs, JavaScript and TypeScript for
  `>=4.0.0, <9.0.0` and `>=9.0.0, <10.0.0` (#743), and the two node-tar packs,
  `>=3.0.0, <8.0.0` and `>=8.0.0, <9.0.0` (#747), all 0.1.0.
- lodash splits at 4.17.21 (#745): `bifrost.npm-lodash-javascript-declarations`
  0.2.0 activates on `>=4.17.21, <5.0.0`, and the new
  `bifrost.npm-lodash-4-17-19-javascript-declarations` 0.1.0 covers
  `>=4.17.19, <4.17.21`.
- urllib3: `bifrost.python-urllib3-2-0-6-declarations` 0.2.0 narrows to
  `>=2.0.6, <2.0.7` and the new `2-0-7` 0.1.0 covers `>=2.0.7, <2.2.2` (#754);
  `2-2-2` 0.2.0 narrows to `>=2.2.2, <2.5.0` and the new `2-5-0` 0.1.0 covers
  `>=2.5.0, <2.7.0` (#757). The new `1-26-0` and `1-26-18` packs cover 1.26.
  Each split ships with its pair, so the urllib3 TLS and redirect rules keep
  their findings on every range, 2.5.x and 2.6.x included.
- Python, all 0.1.0: `bifrost.python-requests-2-7-0-declarations` (requests
  2.7.0 to 2.30.x, #753), `bifrost.python-aiohttp-cookie-jar-3-0-0-declarations`
  (#748), `bifrost.python-aiohttp-web-3-0-0-declarations` (#752), and fourteen
  joblib, numpy and pandas declaration and summaries packs in
  `semantic-packs/python/pickle-loaders/` (#755).
- Not included: `bifrost.ruby.json` (#744) and the other Ruby CVE packs, which
  `packs/v0.26.0` delivers. With 0.25.0 those rules need workspace copies;
  without them the runs are inconclusive, not clean.

`rules/v0.24.0` depends exactly on `packs/v0.25.0`. It
is a minor release, because it adds 15 policies, all opt-in, and changes three.
Like `rules/v0.23.0` it requires Bifrost **0.16.0** and also runs on 0.17.0.
`bifrost.security` moves from 3.33.1 to 3.43.0 and `bifrost.code-smells` from
4.2.2 to 4.3.0; the other policy packs are unchanged. There are 362 policies.
Released 0.16.0 and 0.17.0 both reproduce all 362 locked policy identities, and
no default policy is added or changed.

- Opt-in JavaScript and TypeScript rules: the two
  `jsonwebtoken-verify-algorithms-not-pinned` rules (#472),
  `process-input-to-lodash-template-variable` (#465) and
  `process-input-to-tar-extract-file` (#483). They need the jsonwebtoken,
  lodash and tar packs of `packs/v0.25.0`.
- Opt-in Python rules: `process-input-to-aiohttp-cookie-jar-load` (#441),
  `aiohttp-static-follow-symlinks-affected-version` (#440),
  `requests-proxy-credentials-redirect-affected-version` (#751), the two
  urllib3 `303-redirect-body` rules (#749),
  `urllib3-pool-manager-retries-redirect-affected-version` (#445), and the
  joblib, pandas and numpy pickle-loader rules (#446). They need the packs of
  `packs/v0.25.0`.
- `bifrost.correctness.python-none-lookup-dereferenced` (#638) is structural
  and needs no semantic pack.
- Opt-in `ruby.network-input-to-json-object-creation` (#227) needs workspace
  copies of `bifrost.ruby.json` and `bifrost.web-network-ruby`, like the other
  Ruby CVE rules: they are schema 2 packs that no native release delivers.
- Changed: the two lodash rules name the 4.17.19 records, and
  `urllib3-redirect-credential-forwarding-affected-version` names the 2-0-7 and
  2-5-0 records, so they keep their findings across the pack splits.
- Catalog load: `bifrost --list-policies` takes 4 to 7 percent more CPU than
  with `rules/v0.23.0`: 1.93 s against 1.86 s on 0.16.0, and 2.03 s against
  1.89 s on 0.17.0 (macOS arm64, four runs each).

`packs/v0.24.0` is a minor release, because it delivers 15
new native packs and adds summaries or declarations to eleven others. It is
built by the same checksum-pinned 0.15.5 producer (index schema 5) and requires
Bifrost 0.15.5 or later; released 0.16.0 and 0.17.0 load it. The bundle lists
111 packs, up from 96. The other 85 keep their IDs, versions and manifests, and
the bundle reads the same model schemas as 0.23.0.

- npm: the eight lodash, Handlebars, ejs, axios and undici declaration packs,
  all 0.1.0, are delivered natively for the first time (#725, #728, #737). They
  activate on the version in `package-lock.json` or `pnpm-lock.yaml`. The four
  opt-in JavaScript rules described below need them; without them no call binds
  and those runs are inconclusive.
- PHP: `bifrost.php-builtin` 2026.12.15 adds the `curl` stubs, 59 new records
  (#710). `bifrost.php-network-summaries` 0.3.0 adds `get_headers`, `curl_init`
  and `curl_exec`, and `bifrost.php-file-summaries` 0.1.0 is new (#729).
  `bifrost.php-data-summaries` 0.1.0 is new and `bifrost.php-process-summaries`
  0.2.0 is delivered natively for the first time (#705).
- Python: aiohttp is split into four version-range packs. Three new 0.1.0 packs
  cover 3.12.8 to 3.14.0, and `bifrost.python-aiohttp-declarations` 0.2.0
  covers `>=3.14.1, <3.15.0` and adds `DigestAuthMiddleware` (#723).
- Java: the new `bifrost.jdk-collection-summaries` 0.1.0 models ordinary
  `List`, `ArrayList`, `Map` and `HashMap` calls (#726).
- Network effects (#699, #692): eight packs now declare `bifrost.network_io` on
  calls that use the network: `bifrost.go.stdlib.net` and `net-http` 3.2.0,
  `bifrost.go.stdlib.io`, `compress-gzip` and `encoding-gob` 0.4.0,
  `bifrost.php.result-use-obligations` 1.1.0,
  `bifrost.python-security-sink-summaries` 0.7.0 and
  `bifrost.jdk-object-input-stream-summaries` 0.2.0. A complete summary with no
  effect told the opt-in `selected-boundary-no-network-io` rules that a call
  such as Go `net.Dial` uses no network: a false clean. They now report these
  calls. Where the argument decides, the effect is `possible`, so they also
  report a function that only reads or removes a local file with `io.ReadAll`
  or `unlink`. The default `bifrost.performance.network-call-in-loop` had the
  same false clean for `urlopen` in a loop on CPython 3.13.5 and now reports it.

`rules/v0.23.0` depends exactly on `packs/v0.24.0`. It is a
minor release, because it adds 24 policies, five of them on
by default. Like `rules/v0.22.1` it requires Bifrost **0.16.0** and also runs on
0.17.0. `bifrost.security` moves from 3.14.1 to 3.33.1 and
`bifrost.javascript-codeql-quality` from 0.2.2 to 0.2.3; the other policy packs
are unchanged. There are 347 policies. Released 0.16.0 and 0.17.0 both
reproduce all 347 locked policy identities.

- On by default, structural, and need no semantic pack:
  `php.curl-tls-verification-disabled` and `php.stream-tls-verification-disabled`
  (#512), `php.single-pass-traversal-removal` (#523),
  `php.dynamic-code-evaluation` (#506) and `python.netloc-split-as-host` (#425).
  A value held in a variable leaves them inconclusive.
- `java.servlet-parameter-to-jdbc` selects parameters by index, so a JAR compiled
  without parameter names binds (#395). Findings on 0.16.0 are unchanged.
- Opt-in PHP request rules: `request-value-to-unserialize` (#502),
  `request-input-to-shell-command` (#513), `request-value-chooses-callback`
  (#522), `request-value-to-include-path` (#505), `request-value-to-file-path`
  (#514), `request-url-to-curl` (#515) and `unserialize-without-allowed-classes`
  (#503). They need the PHP packs of `packs/v0.24.0`.
- Opt-in Java rules: `request-parameter-to-processbuilder` (#307),
  `request-parameter-to-objectinputstream`, `-to-ldap-filter` and
  `-to-jndi-lookup` with cookie sources (#715),
  `http-response-to-objectinputstream`, `document-builder-factory-xxe` and
  `zip-entry-path-traversal` (#303).
- Opt-in JavaScript rules on `process.argv` values: the two lodash rules (#465,
  #466), Handlebars and ejs template source (#470) and axios and undici URLs
  (#478). They match the resolved member, so import aliases are reported (#739),
  and need the npm packs of `packs/v0.24.0`.
- Opt-in `python.aiohttp-redirect-credential-forwarding-affected-version` (#424)
  needs the four aiohttp packs of `packs/v0.24.0`.
- Known limit (#740): the seven Node runtime rules in `bifrost.security` and
  `file-system-race` miss a renamed Node core import (`const { execSync: run } =
  require("child_process")`). The run can be `complete` with no finding: a false
  clean, until bifrost-dev#21843 is fixed. The rules only document it.
- Catalog load: the new opt-in PHP rules carry large pattern sets, which the
  engine compiles many times per start (bifrost-dev#21659), so
  `bifrost --list-policies` takes about 2.6 times the CPU of `rules/v0.22.1`
  on 0.16.0 and 0.17.0 alike, for example 2.2 s against 0.85 s.

`rules/v0.22.1` is a patch release of `rules/v0.22.0`, cut from the
`rules/v0.22.0` tag rather than `main`, so it carries only the four fixes below
and none of the rules added on `main` since. On `main` the same changes carry
later pack versions, because they landed among other changes; the sections for
them below give both. Like 0.22.0 it depends exactly on
`packs/v0.23.0`. Released 0.16.0 and 0.17.0 both reproduce all 323 locked
policy identities, and both load the catalog with the same output. Policy IDs,
scope and required capabilities are unchanged; no policy is added or removed.

- Findings that rest on `may` evidence (#708). Bifrost 0.17.0 withholds such an
  assertion finding unless the policy asks for it (bifrost-dev#21111). Thirteen
  opt-in rules now ask with `treat-may-as-finding`: the 12
  `bifrost.effects.*.selected-boundary-no-network-io` rules (`bifrost.effects`
  2.0.1), when a pack declares the network effect as `possible`, and
  `bifrost.security.python.incomplete-url-alias-sanitization`
  (`bifrost.security` 3.14.1), when the checked local holds the URL or host on
  only some paths. These findings are now `possible` on 0.16.0 and 0.17.0. Rules
  0.22.0 reports them as `definite` on 0.16.0, which is too strong, and misses
  them on 0.17.0 with an inconclusive run. Use 0.22.1 before you move to 0.17.0.
- `bifrost.correctness.python-shared-class-attribute-mutation`
  (`bifrost.code-smells` 4.2.2) takes about as long as in rules 0.21.0 again
  (#703). Rules 0.22.0 made it 25 to 50 times slower on some Python changes. The
  rule now traces only receivers that can be a shared class attribute
  (bifrost-dev#21664). Findings are unchanged.
- Faster catalog loading (#704). Every Bifrost start compiles each copy of each
  pattern in the catalog about 20 times, also for opt-in rules
  (bifrost-dev#21659). `php.request-host-to-socket`,
  `php.request-url-to-stream-open` and the two Python `incomplete-url-` rules
  (`bifrost.security` 3.14.1) now use `[0-9A-Za-z_\x{80}-\x{10FFFF}]` instead
  of `\w`, which matches the same names. `bifrost --list-policies` takes about
  1.2 s of CPU instead of 2.7 s on 0.16.0 and 0.17.0 (macOS arm64).
- `bifrost.python-codeql-quality.implicit-string-concatenation-in-list`
  (`bifrost.python-codeql-quality` 0.1.4) now says that on Bifrost 0.17.0 it
  reports only strings concatenated on one line, one finding per concatenation
  (bifrost-dev#20542, #709). The query is unchanged, and 0.16.0 still reports
  the split-line cases.

The `packs/v0.23.0` and `rules/v0.22.0` notes follow.

`packs/v0.23.0` is a minor release, because it delivers two new native packs and
adds declarations to a third. It is built by the same checksum-pinned 0.15.5
producer (index schema 5) and requires Bifrost 0.15.5 or later; 0.16.0 also
loads it. The producer stays on 0.15.5 because the 0.16.0 producer still refuses
`bifrost.scala-library` (bifrost-dev#20684).

- `bifrost.php-builtin` 2026.12.14 adds the `SimpleXML`, `dom`, `libxml`,
  `xmlreader` and `filter` stubs (part of #318): 751 new records. All 4,992
  records of 2026.9.4 keep their IDs.
- `bifrost.php-xml-summaries` 0.3.0 and `bifrost.php-network-summaries` 0.2.0 are
  delivered natively for the first time. They let the four opt-in PHP request
  rules described below report definite findings. See
  [generation](generation.md#php-xml-and-network-summary-jobs).
- Both summary packs declare a `possible` network effect on the builtins that can
  open a URL or a socket. So the opt-in
  `bifrost.effects.php.selected-boundary-no-network-io` now reports a selected
  function that calls one of them, where it was inconclusive before. It also
  reports a call that only reads a local file, because the effect does not depend
  on the argument.
- The other 93 packs keep their IDs, versions and manifests. The bundle lists
  96 packs.

`rules/v0.22.0` is a minor release that depends exactly on `packs/v0.23.0`. It
is minor because it adds five opt-in policies and widens two others. Like
`rules/v0.21.0` it requires Bifrost **0.16.0**. Released 0.16.0 reproduces all
323 locked policy identities.

- Four opt-in PHP rules for request values (`bifrost.security` 3.11.0 to 3.13.0),
  described below: `request-xml-external-entities` (#310),
  `request-url-to-xml-loader` (#316), `request-url-to-stream-open` (#309) and
  `request-host-to-socket` (#314). With `packs/v0.23.0` they report definite
  findings for calls to PHP functions; `DOMDocument` and `SimpleXMLElement`
  methods, and socket calls with error arguments, get possible findings. Code
  outside functions is not analyzed (bifrost-dev#21540).
- `java.objectinputstream-read-without-filter` (`bifrost.security` 3.10.0) also
  reports `readUnshared()` (#301).
- Opt-in `python.incomplete-url-alias-sanitization` (`bifrost.security` 3.14.0)
  reports a host check on a local that holds a URL or host, and
  `python.incomplete-url-substring-sanitization` now also covers named keys,
  nested calls, `getlist(...)[0]` and `removeprefix`/`removesuffix` (#663). Both
  run without a semantic pack.
- `python-shared-class-attribute-mutation` (`bifrost.code-smells` 4.2.1) reports
  findings on 0.16.0 again (#683). `print-during-import`
  (`bifrost.python-codeql-quality` 0.1.3) and `alert-call`
  (`bifrost.javascript-codeql-quality` 0.2.2) no longer report names in the
  arguments.
- All other policies, IDs and required capabilities are unchanged from
  `rules/v0.21.0`.

The `packs/v0.22.0` and `rules/v0.21.0` notes follow.

`packs/v0.22.0` is a minor release, because it delivers three new native
packs. It is built by the same checksum-pinned 0.15.5 producer (index schema 5)
and requires Bifrost 0.15.5 or later; 0.16.0 also loads it. The producer stays
on 0.15.5 because the 0.16.0 producer still refuses `bifrost.scala-library`
(bifrost-dev#20684).

- urllib3 version ranges, described below: `bifrost.python-urllib3-declarations`
  0.2.0 narrows to `>=2.7.0, <2.9.0`, and the new
  `bifrost.python-urllib3-2-0-0-declarations`, `-2-0-6-` and `-2-2-2-` 0.1.0
  cover 2.0.0 up to 2.7.0. Together they cover the range 0.1.0 covered, and they
  add the request members the redirect rule reads. Deliver the four together.
- The other 90 packs keep their IDs, versions and manifests. The bundle lists
  94 packs.

`rules/v0.21.0` is a minor release that depends exactly on `packs/v0.22.0`
and, like `rules/v0.20.0`, requires Bifrost **0.16.0**. Released 0.16.0
reproduces all 318 locked policy identities.

- `bifrost.security` 3.7.0 adds the opt-in
  `bifrost.security.java.servlet-parameter-to-runtime-exec` (#134, CWE-78):
  javax and Jakarta `ServletRequest.getParameter` and `getParameterValues`
  values that reach `Runtime.exec(String)`. It is opt-in because calls in a
  class that extends a dependency-JAR type such as `HttpServlet` stay
  unresolved on 0.16.0, so that common shape gives no finding
  (bifrost-dev#20964).
- `bifrost.security.java.servlet-parameter-to-jdbc` (`bifrost.security` 3.8.0)
  also takes Spring `@RequestParam` parameters of request-mapping handlers as a
  source (#135). The annotation is matched by resolved type; an on-demand
  import leaves the run inconclusive.
- `bifrost.security` 3.9.0 adds the opt-in urllib3 redirect rule, described
  below. It needs `packs/v0.22.0` and is not run with earlier packs.
- `python.overly-permissive-file` reports world bits or group-write only
  (3.6.1), limits its candidates to `os.chmod`/`os.open` call shapes (3.9.1),
  and covers parenthesized `os` receivers and tuple aliases (3.9.2), all
  described below.
- All other policies, IDs and required capabilities are unchanged from
  `rules/v0.20.0`.

The `packs/v0.21.0` notes follow.

`packs/v0.21.0` is a minor release, because it delivers a
new native pack. It is built by the same checksum-pinned 0.15.5 producer
(index schema 5) and requires Bifrost 0.15.5 or later; 0.16.0 also loads it.

- Rust std transfer summaries, described below: `bifrost.rust-std-transfers`
  0.1.0 is delivered natively for the first time. No released rule reads it
  yet; `rust.uncontrolled-allocation-size` (#421) will.
- `bifrost.rust-std-sql-taint` 0.2.1 shares its `Result` and `Result::unwrap`
  records with that pack, described below.
- The other 89 packs keep their IDs, versions and manifests. The bundle lists
  91 packs.

The `packs/v0.20.0` and `rules/v0.20.0` notes follow.

`packs/v0.20.0` is a minor release. It is built by the same checksum-pinned
0.15.5 producer as `packs/v0.19.0` (index schema 5) and still requires
Bifrost 0.15.5; 0.16.0 also loads it. The producer stays on 0.15.5 because
the 0.16.0 producer refuses `bifrost.scala-library` (bifrost-dev#20684).

- Go stdlib applicability, described below: 28 Go standard-library packs take
  a minor version with older toolchain floors.
- Result-use taint transfers, described below: the PHP, C# and Ruby
  result-use obligation packs move to 1.0.1.
- Rust command and path injection, described below: `bifrost.rust-std-sql-taint`
  0.2.0, `bifrost.rust-std-process` 0.1.0 and `bifrost.rust-std-fs` 0.1.0 are
  delivered natively for the first time.
- The other 56 packs keep their IDs, versions and manifests. The bundle lists
  90 packs.

`rules/v0.20.0` is a minor release that depends exactly on `packs/v0.20.0`
and requires Bifrost **0.16.0**. Bifrost 0.15.5 refuses
`identical-conditional-branches` as invalid, so consumers on 0.15.5 stay on
`rules/v0.19.2`. Released 0.16.0 reproduces all locked policy identities.

- `identical-conditional-branches` (`bifrost.code-smells` 4.2.0) reports
  adjacent runs only, described below. This change sets the engine
  requirement.
- `empty-failure-handler` (`bifrost.code-smells` 4.1.3) skips absent-outcome
  Python handlers, described below.
- `python.incomplete-url-substring-sanitization` requires host literals and
  URL provenance, described below.
- `bifrost.security` 3.6.0 adds two opt-in Rust rules,
  `rust.command-line-injection` and `rust.path-injection`, described below.
- All other policies, IDs and required capabilities are unchanged from
  `rules/v0.19.2`.

The `rules/v0.19.2` notes follow.

`rules/v0.19.2` is a patch release on the same packs and engine. All other
policies, IDs and required capabilities are unchanged from `rules/v0.19.1`.

- `bifrost.security.rust.non-https-url` (`bifrost.security` 3.5.1) reads the
  host after any userinfo, as a URL parser does. A URL such as
  `http://user@evil.example@localhost` is judged by its real host, and external
  hosts that only resembled allow-listed ones are now reported
  (bifrost-dev#17676 parts 1-2). A bare `"http://"` prefix literal is no longer
  reported, as with other placeholders.
- `bifrost.correctness.go-nil-dereference` (`bifrost.code-smells` 4.1.2) is the
  Go nilness certainty change described below. On released 0.15.5 its findings
  are unchanged; it takes effect with an engine containing bifrost-dev#17835.

`rules/v0.19.1` is a patch release. It also requires Bifrost 0.15.5, and
released 0.15.5 reproduces all 314 locked policy identities.

- `bifrost.javascript-codeql-quality.file-system-race`
  (`bifrost.javascript-codeql-quality` 0.2.1) no longer joins every check with
  every use that shares a path string across files. On large JavaScript
  workspaces that join could reach the pipeline row cap and the rule deadline
  (bifrost-dev#15244, #15246). The rule now joins checks to uses through
  intra-procedural reachability and compares paths in the group filter. This
  relies on bifrost-dev#15250 and #15414, both in 0.15.5, so the release cannot
  move to an older engine.
- On released 0.15.5, its fixture gives byte-identical findings to the old
  form. On the bifrost-dev JavaScript corpus the findings are also identical,
  with pipeline rows reduced from 47,224 to 1,975.
- All other policies, IDs and required capabilities are unchanged from
  `rules/v0.19.0`.

The `packs/v0.19.0` and `rules/v0.19.0` notes follow.

`packs/v0.19.0` is a minor release, because it raises the consumer requirement
to Bifrost 0.15.5. It is built by the released, checksum-pinned
`bifrost-semantic-pack` 0.15.5, which fixes the Java panic that held the
producer at 0.15.3 (bifrost-dev#15349). The index moves to schema 5, and
`bifrost.rust-stdlib` moves to model schema 45 with `inherent_impl_bounds`;
Bifrost 0.15.4 refuses the whole bundle.

- Added: `bifrost.rust-core-logging` 0.2.0 and `bifrost.rust-std-io-write`
  0.6.0, the models `rust.cleartext-logging` needs.
- Regenerated with new manifests: `bifrost.jdk`, `bifrost.rust-stdlib`,
  `bifrost.php-builtin`, `bifrost.python-stdlib`, `bifrost.kotlin-stdlib`,
  `bifrost.scala-library`, `bifrost.typescript-stdlib` and the generated
  `bifrost.external.java`.
- The other 77 packs keep their IDs, versions and manifests. The bundle lists
  87 packs. See [generation](generation.md).

All 320 open policy fixtures were run on released 0.15.5 with `packs/v0.18.0`
and with this bundle. 319 give the same completion, reasons and findings.
`ctor-initialization/app` is inconclusive and loses its finding with
`packs/v0.18.0` on 0.15.5, and is complete with its finding with this bundle, as
on 0.15.4. No Java fixture panics.

`rules/v0.19.0` is a minor release that depends exactly on `packs/v0.19.0` and
requires Bifrost 0.15.5. The rules catalog has no engine-version field, so
this requirement is stated here and in the release notes. Released 0.15.5
reproduces all 314 locked policy identities.

- `python.flask-request-to-urlopen` and `python.django-request-to-urlopen`
  (`bifrost.security` 3.5.0) run by default. With bifrost-dev#15505 in 0.15.5,
  a repository without the framework reports them as not run; on 0.15.4 it
  would report them as failed.
- The default Python rules `insecure-temporary-file`, `overly-permissive-file`
  and `xml-bomb` complete with their expected findings on 0.15.5, and
  `polynomial-redos` reports 3 of 4 (inconclusive). On 0.15.4 they did not run
  (bifrost-dev#14548). The rules themselves are unchanged.
- `rust.cleartext-logging` can run from the released packs alone. It stays
  opt-in until bifrost-dev#12054 and #12055 are fixed.
- `identical-conditional-branches` is unchanged: its engine fix
  (bifrost-dev#16227) is not in 0.15.5.

### Not yet released: console models for JavaScript and TypeScript

New packs `bifrost.console-javascript` and `bifrost.console-typescript` 0.1.0
(#622) model `console.log`, `info`, `debug`, `error` and `warn` with 0 to 8
arguments. Each has a complete summary with no transfers. A `console` call on
a JS or TS taint path then no longer leaves the run inconclusive. No rule
changes. This is a minor packs change.

On 17 real repositories no run changed yet, because `process.argv` reads at
module level are not sources (BrokkAi/bifrost-dev#23580).

If an application replaces one of these methods, its calls still bind to the
model. A flow through the replacement is then missed, and the run can be proven
instead of inconclusive (BrokkAi/bifrost-dev#23584).

Array `push`/`shift` and Map `get`/`set` are not included. The engine does not
type their receivers, so a pack cannot bind them (BrokkAi/bifrost-dev#21951).

### Prepared for rules 0.25.1: loop rules skip an input that the loop unpacks (#774)

`bifrost.code-smells` 5.0.2 fixes a false positive in `parsing-in-loop`,
`serialization-in-loop` and `file-read-in-loop`. They reported an input that the
loop sets by unpacking, as in `seq, body = line.split(" ", 1)` followed by
`json.loads(body)`. This affected Python, JavaScript, TypeScript and Rust
(`(seq, body) = row`), but only when the name existed already or the language has
no separate declaration. A loop that unpacks other names is still reported.
JavaScript loops whose own target is an existing variable, such as
`for (body of rows)`, are still reported by mistake.

It is a patch: policy IDs and required capabilities are unchanged, and the rules
report less than before. Some real repeats next to an unpacking are now missed;
the fixture READMEs list them. The engine cause is bifrost-dev#23897; the
workaround can go once that is fixed.

### Prepared for rules 0.25.1: Python builtins passed as arguments are not calls

Two rules also reported a matching builtin that a call only passes on (#657).
Both changes are patches: they restore declared behavior, and IDs and required
capabilities are unchanged.

- `bifrost.python-codeql-quality.use-of-exit-or-quit`
  (`bifrost.python-codeql-quality` 0.2.2) reports `quit(exit)` once, at `quit`.
- `bifrost.correctness.dynamic-evaluation` (`bifrost.code-smells` 5.0.1) reports
  Python `eval(source, {"run": exec})` once, at `eval`. Its description now says
  that hosted SlopCop checks leave out its findings in test and example paths
  (#674). JavaScript and TypeScript are unchanged.

`print-during-import`, the subject of #657, has had this fix since rules 0.22.0.

### Released in rules 0.25.0: Python local-shadows-global reports only assignments that do nothing

`bifrost.python-codeql-quality.local-shadows-global`
(`bifrost.python-codeql-quality` 0.2.1) reported every local variable that shares
its name with a module variable, which is mostly correct code (#773). It now
reports one only when nothing reads the local and the module assigns the same
name. Such an assignment has no effect, and the usual cause is a missing
`global`. This departs from CodeQL on purpose. The policy ID is unchanged.

### Released in rules 0.25.0: Python unused-global-variable reports only names outside the public interface

`bifrost.python-codeql-quality.unused-global-variable`
(`bifrost.python-codeql-quality` 0.2.0) reported `__all__` itself, the names
`__all__` lists, and constants that other modules read (#772). It now reports an
unread module variable only when its name starts with an underscore or the
module's `__all__` leaves it out. A name that a string in the module spells, or
that any module imports or reads as an attribute, is not reported. Nor is any
name in a module that computes `__all__` or looks names up dynamically.

The rule is now an assertion in policy schema 4, so the bump is minor and not a
patch. Bifrost 0.16.0, which rules 0.23.0 already requires, supports it. The
policy ID is unchanged.

### Released in rules 0.25.0: loop rules that report only repeated work (#774)

`bifrost.code-smells` 5.0.0 changes `bifrost.performance.parsing-in-loop`,
`bifrost.performance.serialization-in-loop` and
`bifrost.performance.file-read-in-loop` in Python, Java, JavaScript, TypeScript
and Rust. They reported every such call in a loop. Now they report one only when
its input is a constant, or a plain name that is set outside the loop and not
assigned inside it. The loop's own iterable, input that depends on the loop, and
a call inside a `return` are left out, and so is a file read in a `while` loop,
which usually polls.

Findings are `possible` instead of `definite`, because a value can still change
through an alias or a call. A consumer that shows only definite findings shows
none of these. The Python arm of `file-read-in-loop` now matches
`open(path).read()` by shape, where `open` is the builtin. Its effect test never resolved on Bifrost 0.16.0 or
0.17.4 and only made runs inconclusive.

The bump is major because the consumer contract is tighter: the three rules now
require `loop-iteration-containment`, `value-origin-assertion` and
`reaching-binding-assertion`, and they use policy schema 4. Bifrost 0.16.0, which
rules 0.23.0 already requires, supports all of them. Policy IDs are unchanged.

### Released in rules 0.25.0: Python unused-loop-variable ignores underscore names

`bifrost.python-codeql-quality.unused-loop-variable`
(`bifrost.python-codeql-quality` 0.1.5) no longer reports a loop target whose
name starts with `_`, such as `_key` in `for _key, value in pairs` (#771). This
departs from CodeQL on purpose: CodeQL ignores only `_` and names that start
with `__`. It is a patch: it narrows false positives, and consumer requirements
are unchanged.

### Released in rules 0.25.0: Rust unused-value leaves out underscore names

`bifrost.rust-codeql-quality.unused-value` (`bifrost.rust-codeql-quality` 0.3.1)
no longer reports a local whose name starts with `_`, such as a lock guard
`_guard` (#770). CodeQL leaves these out too. The filter reads the `name` field
of `dead-write` rows (bifrost-dev#13914), which released 0.16.0 and 0.17.4 both
have. It is a patch: it narrows false positives within the declared behavior,
and consumer requirements are unchanged. A crate with any function parameter
still ends `inconclusive` (bifrost-dev#13020).

### Prepared for rules 0.24.0: urllib3 PoolManager retries ignored for redirects

`bifrost.security` 3.43.0 adds the opt-in rule
`python.urllib3-pool-manager-retries-redirect-affected-version` for #445
(CVE-2025-50181). It reports a `PoolManager`, `ProxyManager` or
`proxy_from_url` call whose `retries` is `False`, `0`, or a `Retry` with
`redirect`, `total` or its first argument `False` or `0`, on urllib3 1.26.0 to
2.4.x. Those releases still follow redirects. The models change too:
- `bifrost.python-urllib3-2-2-2-declarations` 0.2.0 narrows to
  `>=2.2.2, <2.5.0`;
- the new `bifrost.python-urllib3-2-5-0-declarations` 0.1.0 covers
  `>=2.5.0, <2.7.0`;
- the new `bifrost.python-urllib3-1-26-18-declarations` 0.1.0
  covers `>=1.26.18, <1.27.0`.

The two 2.x packs must ship together, and
`python.urllib3-redirect-credential-forwarding-affected-version` now also
accepts the 2-5-0 records, so it keeps its findings on 2.5.x and 2.6.x. `packs/v0.25.0` delivers all three, and the
1.26 packs, so the new rule covers 1.26.0 to 2.4.x. This is a minor rules change and a minor packs
change.

### Prepared for rules 0.24.0: Python lookup that can return None dereferenced in the same expression

`bifrost.code-smells` 4.3.0 adds the opt-in structural rule
`bifrost.correctness.python-none-lookup-dereferenced`, the Python slice of #638.
It reports a regex match chained into `group`, `groups`, `groupdict`, `start`,
`end`, `span` or `expand`. It also reports `os.environ.get` or `os.getenv` with
no default when the result is chained into a method call or passed to `int` or
`float`. It is a minor rules change and needs no semantic models.

The general shape, a result stored and dereferenced later without a check,
waits on nilness facts for Python, Java and C# (bifrost-dev#21938).

### Prepared for rules 0.24.0: process input picks a file that numpy, pandas or joblib unpickles

`bifrost.security` 3.42.0 adds three opt-in taint rules for #446 (CWE-502):
- `python.process-input-to-joblib-load` (joblib 0.7.0 to 1.6.x);
- `python.process-input-to-pandas-read-pickle` (pandas 1.0.0 to 3.1.x);
- `python.process-input-to-numpy-load-pickle`: `allow_pickle=True` on numpy
  1.10.0 to 2.5.x, or no `allow_pickle` on 1.10.0 to 1.16.2 (CVE-2019-6446).

Each reports an `os.environ` or `sys.argv` value that reaches the loader's file
argument. It is a minor rules change.

They need the fourteen new packs in
`semantic-packs/python/pickle-loaders/` (a declarations and a summaries pack
per signature range). `packs/v0.25.0` delivers them.

A `len(sys.argv)` guard anywhere in a file hides every `sys.argv` source in it
on 0.16.0 and 0.17.0 (bifrost-dev#9999), so most real CLI scripts end
inconclusive with no finding.

### Prepared for rules 0.24.0: urllib3 request bodies sent to the target of a 303 redirect

`bifrost.security` 3.41.0 adds the opt-in
`python.urllib3-303-redirect-body-affected-version` (urllib3 2.0.0 to 2.0.6)
and `python.urllib3-1-26-303-redirect-body-affected-version` (1.26.0 to
1.26.17) (#749; CVE-2023-45803, GHSA-g4mx-q9vg-27p4; CWE-200). They report
urllib3 calls that send a request body with redirects on: a 303 See Other then
turns the request into a GET but keeps the body. They are two rules because
`urllib3.request` does not exist on 1.26. It is a minor rules change. The
`python.urllib3-redirect-credential-forwarding-affected-version` rule now also
names the `-2-0-7-` records, with the same results.

Packs:
- `bifrost.python-urllib3-2-0-6-declarations` 0.2.0 narrows its activation
  from `>=2.0.6, <2.2.2` to `>=2.0.6, <2.0.7`, and the new
  `bifrost.python-urllib3-2-0-7-declarations` 0.1.0 covers `>=2.0.7, <2.2.2`.
  `packs/v0.25.0` ships them together; apart, 2.0.7 to 2.2.1 would lose the
  urllib3 TLS and redirect rules.
- `packs/v0.25.0` also delivers the new
  `bifrost.python-urllib3-1-26-0-declarations` 0.1.0.

On medialab/minet at a6043be, pinned to urllib3 1.26.17, the 1.26 rule is
`complete` with 0 findings (its one call passes the body through `**kwargs`
with a variable method), at 11 to 14 s of CPU, the same as
`python.process-input-to-os-system`.

### Prepared for rules 0.24.0: requests proxy credentials sent to an HTTPS redirect target

`bifrost.security` 3.40.0 adds the opt-in
`python.requests-proxy-credentials-redirect-affected-version` (#751;
CVE-2023-32681, GHSA-j8r2-6x86-q33q; CWE-200). It reports requests request
functions and `Session` request methods whose `proxies=` dict literal maps
`https` to a proxy URL with a username and password, and that follow redirects, on
requests 2.7.0 to 2.30.x. It is a minor rules change.

It needs the new pack
`bifrost.python-requests-2-7-0-declarations` 0.1.0
(`semantic-packs/python/http-client/`), which `packs/v0.25.0` delivers.

On sherlock at 8d04b63, pinned to requests 2.28.2, the run is `complete` with
0 findings (its proxy dict is built from a variable), at about 1 s of CPU, the
same as `python.process-input-to-os-system`.

### Prepared for rules 0.24.0: aiohttp static routes that follow symlinks on affected releases

`bifrost.security` 3.39.0 adds the opt-in
`python.aiohttp-static-follow-symlinks-affected-version` (#440;
CVE-2024-23334, GHSA-5h86-8mv2-jq9f; CWE-22). It reports
`UrlDispatcher.add_static` and `web.static` calls that pass `follow_symlinks`
with a value other than a falsy literal, on aiohttp 3.0.0 to 3.9.1. It is a minor rules
change.

It needs the new pack
`bifrost.python-aiohttp-web-3-0-0-declarations` 0.1.0
(`semantic-packs/python/web-server/`), which `packs/v0.25.0` delivers.

Results on real projects:
- The vulhub CVE-2024-23334 demo server reports its `web.static` line, and the
  run is `complete`.
- On smoked-salmon at b148e31 (`poetry.lock` 3.9.1) the call goes through an
  unannotated parameter, so the run is inconclusive with 0 findings. It took
  10 s of CPU, against 5 s for `python.process-input-to-os-system`.
### Prepared for rules 0.24.0: process input unpickled by aiohttp CookieJar.load

`bifrost.security` 3.38.0 adds the opt-in
`python.process-input-to-aiohttp-cookie-jar-load` (#441; CVE-2026-34993,
GHSA-jg22-mg44-37j8; CWE-502). It reports an `os.environ` or `sys.argv` value
that reaches the `file_path` argument of `aiohttp.CookieJar.load` on aiohttp
3.0.0 to 3.13.x, which unpickle the file without restriction. It is a minor
rules change.

It needs the new pack
`bifrost.python-aiohttp-cookie-jar-3-0-0-declarations` 0.1.0
(`semantic-packs/python/http-client/`), which `packs/v0.25.0` delivers. On jd4 (vijos/jd4 at c68f2e1d,
aiohttp pinned to 3.7.4) the rule took 4 to 5 s of CPU with 0 findings, against
1.2 to 1.4 s for `python.process-input-to-os-system`.

### Prepared for rules 0.24.0: process arguments as node-tar archive paths

`bifrost.security` 3.37.0 adds the opt-in
`javascript.process-input-to-tar-extract-file` (#483; CVE-2021-32804,
CVE-2026-23745 and later node-tar advisories; CWE-22). It reports a
`process.argv` value that reaches the `file` property of an inline options
object passed to `tar.x` or `tar.extract` on tar 3.0.0 to 7.x, where crafted
entries can write outside `cwd`. On 8.x it reports the same value only when
the options also set `preservePaths: true` (or `P: true`), for `tar.x`,
`tar.extract` and `tar.extractSync`. It uses policy schema 4 for its field
sink ports (bifrost-dev#17731). It is a minor rules change.

It needs the new packs
`bifrost.npm-tar-3-0-0-javascript-declarations` and
`bifrost.npm-tar-javascript-declarations` 0.1.0 (`semantic-packs/npm/tar/`),
which `packs/v0.25.0` delivers. Options held in a variable are not examined and leave the run
incomplete (bifrost-dev#17922). On node-gyp 9.4.1 with tar pinned at 6.1.2 the
rule took 69 s of CPU, against 15 s for
`javascript.process-input-to-fs-write-path`; most of that is the engine trying
bindings for calls the arms can't name by callee (bifrost-dev#21903).
### Prepared for rules 0.24.0: lodash template variable names, and lodash split at 4.17.21

`bifrost.security` 3.36.0 adds the opt-in
`javascript.process-input-to-lodash-template-variable` (#465, options case;
CVE-2021-23337; CWE-94). It reports a `process.argv` value that reaches the
`variable` property of an inline options object passed to `_.template` on
lodash 4.6.0 to 4.17.20, which splice it unchecked into the compiled
function's source. It is the first policy here on policy schema 4, which its
field sink port (bifrost-dev#17731) needs; released Bifrost 0.16.0 and 0.17.0
run it. Options held in a variable are not examined (bifrost-dev#17922). It is
a minor rules change.

The lodash packs split at 4.17.21:
`bifrost.npm-lodash-javascript-declarations` 0.2.0 now activates on
`>=4.17.21, <5.0.0`, and the new `bifrost.npm-lodash-4-17-19-javascript-declarations`
0.1.0 covers `>=4.17.19, <4.17.21` with `member.npm.lodash-4-17-19.*` record
ids. `packs/v0.25.0` delivers both. The two existing lodash rules name the new records too, so
they keep their findings on 4.17.19 and 4.17.20 after the split; the
property-path rule reports those under a new sink,
`lodash-path-fixed-4-17-19`, because one union allows at most 16 branches.
With packs 0.24.0 the existing rules still bind there through the 0.1.0
unprefixed pack, and the new rule doesn't bind on 4.17.19 or 4.17.20, so
those runs are inconclusive rather than clean. A workspace copy of the new pack
beside packs 0.24.0 makes two active packs declare the same members, which
leaves the call unresolved. Ship these rules with the packs release that
carries the split. The specs' artifact URLs point at this change's branch
commit; the packs release should re-pin them to main.

`tools/rule_stats.py` now accepts policy schema 4.

### Prepared for rules 0.24.0: network JSON parsed with object creation enabled (Ruby)

`bifrost.security` 3.35.0 adds the opt-in
`ruby.network-input-to-json-object-creation` (#227; CVE-2020-10663; CWE-502).
It reports a `Net::HTTP.get` response body that reaches `JSON.load`,
`JSON.restore` or `JSON.unsafe_load` (unless the call passes
`create_additions: false`), or `JSON.parse` or `JSON.parse!` with
`create_additions: true`. On json 2.x those calls instantiate the class a
document names in `json_class`; json 3.0.0 removed `create_additions`. It is a
minor rules change.

It needs the new source-only pack `bifrost.ruby.json` 0.1.0
(`semantic-packs/ruby/bifrost.ruby.json.json`). It is a model schema 2 pack,
which the pinned 0.15.5 producer can't take, so `packs/v0.25.0` does not
deliver it, and a workspace must supply it in `.bifrost/semantic-models`, as
for the other Ruby CVE rules. The pack also needs the
Ruby `bifrost.web-network-ruby` source. Its declarations activate without a
package version, because json is a default gem and Bifrost has no default-gem
version evidence (bifrost-dev#9318). A `Gemfile.lock` on json 3.0.0 or later
adds a second declaration, which leaves each call unresolved (inconclusive, not
reported). A project that runs json 3.x without locking it gets warnings. One
string `eval` in a Ruby workspace stops every model-declared call from binding
(bifrost-dev#21878), so such projects are inconclusive. On released Bifrost
0.16.0 and 0.17.0 the fixtures give their expected results.

### Prepared for rules 0.24.0: jsonwebtoken verify calls that do not pin the algorithms

`bifrost.security` 3.34.0 adds two opt-in rules,
`javascript.jsonwebtoken-verify-algorithms-not-pinned` and
`typescript.jsonwebtoken-verify-algorithms-not-pinned` (#472; CVE-2022-23540,
CVE-2022-23541, CVE-2022-23539; CWE-347). They are the same apart from the
language. Each reports a `jwt.verify` call on jsonwebtoken before 9.0.0 that passes no
`options.algorithms` (no options, a callback in their place, or an inline
object without the property, or with `algorithms: null`), and a call on
any release whose inline `algorithms` list contains `"none"` and whose key is
not a nonempty string literal. It is a minor rules change.

It needs four new packs, all 0.1.0, which `packs/v0.25.0` delivers:

- `bifrost.npm-jsonwebtoken-4-0-0-{javascript,typescript}-declarations`
  (jsonwebtoken `>=4.0.0, <9.0.0`);
- `bifrost.npm-jsonwebtoken-{javascript,typescript}-declarations`
  (jsonwebtoken `>=9.0.0, <10.0.0`).

They activate on a version from `package-lock.json` or `pnpm-lock.yaml`.
Without the packs or a lockfile, no call binds and the run is inconclusive, not
clean. Options held in a variable or spread from another object are not
examined; nor is an `algorithms` array literal holding `"none"` in an object
that also has a spread. On released Bifrost 0.16.0 and 0.17.0 the fixtures
give their expected results.

### Released in rules 0.23.0: Node runtime rules document the renamed-import gap

`bifrost.security` 3.33.1 and `bifrost.javascript-codeql-quality` 0.2.3
change only comments. The seven Node runtime rules in `bifrost.security`
(child-process command, fs path, fs write path, vm code, legacy URL parse,
fetch URL and unbounded decompression) and `file-system-race` now state a
known false clean. A renamed Node core import (`const { execSync: run } =
require("child_process")`, `import { readFileSync as read } from "fs"`) does
not resolve to the declared member on Bifrost 0.16.0 and 0.17.0. Its call
binds no sink, so the run can be `complete` with no finding. The fix needs
the engine (bifrost-dev#21843): matching without the callee name, as the npm
rules now do, only makes those runs inconclusive and multiplies CPU on real
code. No rule behaviour or pack changes; it is a patch rules change.

### Released in rules 0.23.0: npm rules match aliased imports

`bifrost.security` 3.33.0 changes how three opt-in JavaScript rules match their
sinks: `javascript.process-input-to-lodash-template-source`,
`javascript.process-input-to-lodash-property-path` and
`javascript.process-input-to-template-engine-source`. Their sinks used to
require the method name at the call site as well as the resolved lodash,
Handlebars or ejs member, so an import alias (`const { set: assign } =
require("lodash")`, `import { compile as c } from "handlebars"`) bound
nothing. A file with only alias calls ran `complete` with no finding: a false
clean. The sinks now match the resolved member alone, as the axios and undici
rule does. Calling a member through a variable (`const f = _.set; f(x)`) still
binds to no member on Bifrost 0.16.0 and 0.17.0; the run is then
`capability_incomplete`, not clean. It is a patch rules change; no pack
changes.

### Released in rules 0.23.0: axios and undici request URLs

`bifrost.security` 3.32.0 adds the opt-in
`javascript.process-input-to-axios-undici-url` (#478; CVE-2025-27152,
CVE-2024-39338, CVE-2022-35949; CWE-918). It reports a `process.argv` value
in the URL argument of the axios request methods (`request`, `get`,
`delete`, `head`, `options`, `post`, `put`, `patch`, and from 0.27.0
`postForm`, `putForm` and `patchForm`) or of undici `request`, `stream`,
`pipeline` and `fetch`, on every release. It is a minor rules change.

It needs these packs, all 0.1.0, which `packs/v0.24.0` delivers natively:

- `bifrost.npm-axios-0-19-0-javascript-declarations` (axios
  `>=0.19.0, <0.27.0`);
- `bifrost.npm-axios-javascript-declarations` (axios `>=0.27.0, <2.0.0`);
- `bifrost.npm-undici-javascript-declarations` (undici `>=5.0.0, <9.0.0`).

They activate on a version from `package-lock.json` or `pnpm-lock.yaml`.
Without the packs or a lockfile, no call binds and a run that uses them is
inconclusive, not clean. `axios(url)` calls and `axios.create()` instances bind
to no model (bifrost-dev#14203), so the `baseURL` bypass of CVE-2025-27152
itself is not reported. On released Bifrost 0.16.0 and 0.17.0 with the CI
native bundle from `main` at `9db66b39`, the fixtures give their expected
results.

### Released in rules 0.23.0: PHP request values in include paths

`bifrost.security` 3.31.0 adds the opt-in
`bifrost.security.php.request-value-to-include-path` (#505, CWE-98, CWE-22). It
reports a `$_GET`, `$_POST`, `$_REQUEST` or `$_COOKIE` value in the path of
`include`, `include_once`, `require` or `require_once`. These constructs are not
calls, so the sink is the value inside the include operand. A `basename` result
and an `(int)`, `(float)` or `(bool)` cast are not reported. A function with a
check that looks like a fixed list, a pattern or a path check, or with a
`switch` or `match`, is never reported and is undecided (bifrost-dev#21539).
Code outside functions, where most include-by-request code lives, is not
analyzed (bifrost-dev#21540). It is a minor rules change and needs no new pack.

### Released in rules 0.23.0: PHP request values to file paths and curl URLs

`bifrost.security` 3.30.0 adds two opt-in rules. It is a minor rules change. It
needs `packs/v0.24.0`, so that packs release comes first.

Packs (minor):

- `bifrost.php-file-summaries` 0.1.0 is new: `basename`, `realpath`, `readfile`,
  `file`, `copy` and `move_uploaded_file`.
- `bifrost.php-network-summaries` 0.3.0 adds `get_headers`, `curl_init` and
  `curl_exec`. It needs `bifrost.php-builtin` 2026.12.15 (the curl stubs, #710) in
  the same release.
- `readfile`, `file`, `copy`, `get_headers` and `curl_exec` declare a `possible`
  network effect. The opt-in
  `bifrost.effects.php.selected-boundary-no-network-io` now reports a selected
  function that calls one, where it was inconclusive.

Rules:

- `bifrost.security.php.request-value-to-file-path` (#514, CWE-22, CWE-73)
  reports a request value, or the `full_path` the client sent for an upload, in the
  path of `readfile`, `file`, `file_put_contents`, `unlink`, `copy`, `rename` or
  `move_uploaded_file`. A `basename` result is not followed. `fopen` and
  `file_get_contents` stay with `request-url-to-stream-open`.
- `bifrost.security.php.request-url-to-curl` (#515, CWE-918) reports a request
  value in the URL of `curl_init` or `get_headers`, in `curl_setopt` with
  `CURLOPT_URL`, or in a `curl_setopt_array` `CURLOPT_URL` entry, also after
  `FILTER_VALIDATE_URL`. Findings through `curl_setopt` are possible, because it
  changes the handle and has no summary.

Both are opt-in. A function with a check that looks like a fixed list or a path
or URL check, or with a `switch` or `match`, is never reported and leaves the run
inconclusive (bifrost-dev#21539). A checked value passed on to a helper is lost,
as in `request-url-to-stream-open`. Code outside functions is not analyzed (bifrost-dev#21540),
and a path built by concatenating a call result leaves the run inconclusive
(bifrost-dev#12563). With `packs/v0.23.0` alone the curl rule has no target for
`curl_init` and the file-path rule's findings on `readfile`, `file`, `copy` and
`move_uploaded_file` are possible.

### Released in rules 0.23.0: Handlebars and ejs template source

`bifrost.security` 3.29.0 adds the opt-in
`javascript.process-input-to-template-engine-source` (#470; CVE-2021-23369,
CVE-2019-20920, CVE-2026-33937, CVE-2026-106445, CVE-2026-106446; CWE-94). It
reports a `process.argv` value in the template text of `ejs.compile` or
`ejs.render` on any release, or of `Handlebars.compile` or
`Handlebars.precompile` before 4.7.10. ejs runs template code by design.
Every Handlebars release before 4.7.10 has a published escape from its
template sandbox, and none is known in 4.7.10. It is a minor rules change.

It needs these packs, all 0.1.0, which `packs/v0.24.0` delivers natively:

- `bifrost.npm-handlebars-3-0-2-javascript-declarations` (handlebars
  `>=3.0.2, <4.7.10`), whose members the rule names;
- `bifrost.npm-handlebars-javascript-declarations` (handlebars
  `>=4.7.10, <5.0.0`), which keeps fixed releases bound;
- `bifrost.npm-ejs-javascript-declarations` (ejs `>=2.5.1, <8.0.0`). They activate on a version from
`package-lock.json` or `pnpm-lock.yaml`. Without the packs or a lockfile, no
call binds and a run that uses them is inconclusive, not clean. On released
Bifrost 0.16.0 and 0.17.0 with the `packs/v0.23.0` bundle, the fixtures give
their expected results.

### Released in rules 0.23.0: lodash template source and property paths

`bifrost.security` 3.28.0 adds two opt-in JavaScript rules:
`javascript.process-input-to-lodash-template-source` (#465; CVE-2021-23337,
CVE-2026-4800; CWE-94) reports a `process.argv` value in the template text of
`_.template`, which is code on every lodash release, and
`javascript.process-input-to-lodash-property-path` (#466; CVE-2020-8203;
CWE-1321) reports one in the path of `_.set`, `_.setWith`, `_.update` or
`_.updateWith`. Its sink names whether the
locked lodash is in the affected range (4.6.0 to 4.17.18, a prototype write)
or later (a caller-chosen property path). It is a minor rules change.

Both need the packs
`bifrost.npm-lodash-4-6-0-javascript-declarations` and
`bifrost.npm-lodash-javascript-declarations` 0.1.0 (see
`semantic-packs/npm/lodash/README.md`), which `packs/v0.24.0` delivers
natively. They activate on a lodash version from `package-lock.json` or
`pnpm-lock.yaml`. Without the packs or a lockfile, no call binds and a run
that uses lodash is inconclusive, not clean. On released Bifrost 0.16.0 and
0.17.0 with the `packs/v0.23.0` bundle, the fixtures give their expected
results.

### Released in rules 0.23.0: Java ZIP entry path traversal

`bifrost.security` 3.27.0 adds one opt-in rule. It is a minor rules change. It
needs only the JDK shard, and no new semantic pack.

- `bifrost.security.java.zip-entry-path-traversal` (#303, CWE-22, error)
  reports file writes (`new FileOutputStream`, `new FileWriter`, `Files.copy`,
  `Files.newOutputStream`, `Files.write`, `Files.writeString`,
  `Files.newBufferedWriter`) whose path is built from `ZipEntry.getName()`
  through `new File`, `Path.resolve`, `Paths.get`, `Path.of` or string
  concatenation (zip slip, CVE-2025-70952). A method that normalizes the path
  and calls `startsWith`, compares a canonical path with a trailing separator,
  or calls a containment check (by name) is not reported. A canonical-path
  prefix check without the separator is.

It is opt-in because the guard is matched by method and call names, not by
the paths compared, and because two engine gaps hide findings: a constructor
whose argument is a `new` expression or a JDK static field doesn't bind, as in
`new FileOutputStream(new File(dir, name))` (bifrost-dev#21767), and a Maven
archetype template in the tree stops all resolution (bifrost-dev#21770). On
pf4j it reports the CVE write before the fix and nothing after it on 0.17.0;
0.16.0 doesn't bind that tree. Every run is inconclusive and findings are
possible.

### Released in rules 0.23.0: aiohttp credential forwarding on redirects

`bifrost.security` 3.26.0 adds the opt-in
`bifrost.security.python.aiohttp-redirect-credential-forwarding-affected-version`
(#424; CVE-2026-34518, CVE-2026-47265, CVE-2026-54276; CWE-200). On a pinned
aiohttp release that forwards it, it reports a request or session whose
literal `headers=` dict carries a `Cookie` or `Proxy-Authorization` key (before
3.13.4), a request's own `cookies=` argument (before 3.14.0), and every
`DigestAuthMiddleware` (up to 3.14.0), while redirects stay on. It is a minor
rules change.

`packs/v0.24.0` delivers the four aiohttp packs together (see
[generation](generation.md#aiohttp-version-range-jobs)):
`bifrost.python-aiohttp-declarations` 0.2.0 narrows to `>=3.14.1, <3.15.0`,
and the new `bifrost.python-aiohttp-3-12-8-declarations`, `-3-13-4-` and
`-3-14-0-` 0.1.0 cover 3.12.8 up to 3.14.1. The rule needs that packs release:
with `packs/v0.23.0`, whose aiohttp 0.1.0 has no `DigestAuthMiddleware` and no
affected-range records, it is not run (not a clean result). `aiohttp-tls-verification-disabled`
binds on every range, now from 3.12.8. On released Bifrost 0.16.0 and 0.17.0
with a bundle of the four generated packs, the fixtures give their expected
results, with aiohttp versions from `requirements.txt`, `uv.lock` and
`poetry.lock`.

### Released in rules 0.23.0: JDBC rule selects parameters by index

`bifrost.security` 3.25.1 is a patch (#395). `servlet-parameter-to-jdbc`
selected the `getParameter` name and the `execute`/`executeQuery` SQL text by
parameter name (`:formal-name`). A JAR compiled without parameter names, such
as `javax.servlet-api` 4.0.1, left those selectors undecided on 0.15.1. They now
select by `:formal-index 0`. All eight selectors are on one-parameter
signatures. On the 0.16.0 pin, results don't change: the old and new selectors
give the same findings on the Spring fixture and on the new servlet fixture.

### Released in rules 0.23.0: Java request input to ProcessBuilder arguments

`bifrost.security` 3.25.0 adds one opt-in rule. It is a minor rules change. It
needs the servlet API and JDK shards, and no new semantic pack.

- `bifrost.security.java.request-parameter-to-processbuilder` (#307, CWE-88,
  error) reports the arguments of `new ProcessBuilder(String...)` and
  `ProcessBuilder.command(String...)` that come from a request parameter, a
  cookie value, or a Spring `@RequestParam` or `@CookieValue` handler
  parameter. This is the JDK part of CVE-2026-40047.

`new ProcessBuilder(List)`, `command(List)` and a single-`String`
`new ProcessBuilder(x)` don't bind on 0.16.0 or 0.17.0 (bifrost-dev#21764), so
they give no finding. The `List` form is the one in the advisory. The rule is
opt-in for that gap and for the servlet gaps of the rules below. Every run is
inconclusive and every finding possible.

### Released in rules 0.23.0: cookie sources for the Java request-input rules

`bifrost.security` 3.24.0 adds cookie values as sources of three opt-in rules
(#715). It is a minor rules change, with no new semantic pack.

- `request-parameter-to-objectinputstream`, `request-parameter-to-ldap-filter`
  and `request-parameter-to-jndi-lookup` now also take javax and Jakarta
  `Cookie.getValue()` values and Spring `@CookieValue` handler parameters.
- The ObjectInputStream rule also follows `Base64.Decoder.wrap(InputStream)` and
  `cookie.getValue().getBytes(..)`.
- Spring Boot apps get the servlet API only through a starter, so `Cookie` stays
  unresolved and their runs end inconclusive (bifrost-dev#21759).
  java-sec-code and verademo are such apps.

### Released in rules 0.23.0: Java default DocumentBuilderFactory XXE

`bifrost.security` 3.23.0 adds one opt-in rule. It is a minor rules change. It
needs only the JDK shard, and no new semantic pack.

- `bifrost.security.java.document-builder-factory-xxe` (#306, CWE-611,
  warning) reports `newDocumentBuilder()` on a factory from
  `DocumentBuilderFactory.newInstance()`, `newDefaultInstance()`,
  `newNSInstance()` or `newDefaultNSInstance()` that was not hardened first
  with `disallow-doctype-decl`, secure processing, an empty
  `ACCESS_EXTERNAL_DTD`, or both external entity features and external DTD
  loading off. A later setter that turns a defense back off undoes it. This is the JDK
  part of CVE-2026-54082. Whether the XML is untrusted is not checked.

It is opt-in because the parsed XML is often the application's own, and
because a factory that is configured before `newDocumentBuilder()` is lost at
its first setter call on 0.16.0 and 0.17.0 (bifrost-dev#21755): only chained
factories and factories whose first call is `newDocumentBuilder()` are
reported. On joychou/java-sec-code it reports the request-body XXE handler and
two class-path config parsers. Every run is inconclusive and findings are
possible.

### Released in rules 0.23.0: Java request parameter to JNDI lookup

`bifrost.security` 3.22.0 adds one opt-in rule. It is a minor rules change. It
needs the servlet API and JDK shards, and no new semantic pack.

- `bifrost.security.java.request-parameter-to-jndi-lookup` (#304, CWE-74,
  error) reports the name of `Context.lookup(String)` and
  `InitialContext.lookup(String)` when it comes from a javax or Jakarta
  `getParameter` or `getParameterValues` value, or from a Spring MVC handler's
  `@RequestParam` parameter. This is the JDK part of CVE-2026-50632.
  `new InitialContext().lookup(name)`, which does not bind, is matched by name.

It is opt-in for the same reason as the ObjectInputStream rule below: Bifrost
0.16.0 gives no finding in an `HttpServlet` subclass or next to a multi-release
dependency JAR (bifrost-dev#20964, #20965). Every run is inconclusive and every
finding possible.

### Released in rules 0.23.0: Java request parameter to LDAP filter

`bifrost.security` 3.21.0 adds one opt-in rule. It is a minor rules change. It
needs the servlet API and JDK shards, and no new semantic pack.

- `bifrost.security.java.request-parameter-to-ldap-filter` (#27 and #300,
  CWE-90, error) reports a JNDI `DirContext.search` or
  `InitialDirContext.search` whose raw filter, or whose `filterExpr` in the
  `filterArgs` overloads, contains a javax or Jakarta `getParameter` or
  `getParameterValues` value, or a Spring MVC handler's `@RequestParam`
  parameter. Values passed in `filterArgs` are not reported.

It is opt-in for the same 0.16.0 reasons as the ObjectInputStream rule
(bifrost-dev#20964, #20965). On OWASP BenchmarkJava's LDAP tests, 0.17.0 gives
6 findings, all true, and reports none of the 32 tests expected false. Every
run is inconclusive. Findings are possible, except that 0.17.0 reports the
Jakarta and servlet fixtures as definite.

### Released in rules 0.23.0: Java HTTP response to ObjectInputStream

`bifrost.security` 3.20.0 adds one opt-in rule. It is a minor rules change. It
needs only the JDK shard.

- `bifrost.security.java.http-response-to-objectinputstream` (#302, CWE-502,
  warning) reports `readObject()` and `readUnshared()` on an `ObjectInputStream`
  built from `URLConnection.getInputStream()`, `HttpURLConnection.getErrorStream()`
  or `java.net.http.HttpResponse.body()`. This is the JDK part of
  CVE-2026-40859. A method that calls `setObjectInputFilter` is left out.

It is opt-in because `URLConnection.getInputStream()` also reads `file:` and
`jar:` URLs, and because many applications trust the server they call. Every
run is inconclusive; the fixture's findings are definite.

### Released in rules 0.23.0: Java request parameter to ObjectInputStream

`bifrost.security` 3.19.0 adds one opt-in rule. It is a minor rules change. It
needs the servlet API and JDK shards, and no new semantic pack.

- `bifrost.security.java.request-parameter-to-objectinputstream` (#671, CWE-502,
  error) reports `readObject()` and `readUnshared()` on an `ObjectInputStream`
  built from a javax or Jakarta `getParameter` or `getParameterValues` value, or
  from a Spring MVC handler's `@RequestParam` parameter. A method that calls
  `setObjectInputFilter` is left out.

It is opt-in because Bifrost 0.16.0 gives no finding in a class that extends
`HttpServlet`, or in a project with a multi-release dependency JAR
(bifrost-dev#20964, #20965). Bifrost 0.17.0 reports both. Every run is
inconclusive. Findings are possible, except that 0.17.0 reports the Jakarta
fixture as definite.

### Released in rules 0.23.0: Python host taken from netloc

`bifrost.security` 3.18.0 adds one rule that **runs by default**. It is a minor
rules change. It is structural and needs no semantic pack.

- `bifrost.security.python.netloc-split-as-host` (#425, CWE-20) reports
  `urlparse(url).netloc.split(":")[0]` and the same with `urlsplit`, `rsplit`,
  `partition`, unpacking, or the parsed URL or netloc in a local. For
  `http://trusted.example:@attacker.example/` that text is `trusted.example`, but
  the request goes to `attacker.example`. `hostname` is the correct attribute.
  This is the defect behind requests CVE-2024-47081.

It reports the split, not a later use of the host. A function that checks for `@`
or `username`, or removes the userinfo, is left out. In a function, a netloc of
unknown origin, and yarl's `authority` and `raw_authority`, leave the run
inconclusive.

### Released in rules 0.23.0: PHP TLS verification and single-pass traversal filters

`bifrost.security` 3.17.0 adds three rules that **run by default**. It is a minor
rules change. They are structural, need no semantic pack, and also cover code
outside functions.

- `bifrost.security.php.curl-tls-verification-disabled` (#512, CWE-295) reports
  `curl_setopt` and `curl_setopt_array` calls that set `CURLOPT_SSL_VERIFYPEER` or
  `CURLOPT_SSL_VERIFYHOST` to a literal off value. `CURLOPT_SSL_VERIFYHOST` with 1
  is not reported: libcurl keeps the full check for it since 7.28.1.
- `bifrost.security.php.stream-tls-verification-disabled` (#512, CWE-295) reports a
  `stream_context_create` literal that turns off `verify_peer` or
  `verify_peer_name`, or turns on `allow_self_signed`.
- `bifrost.security.php.single-pass-traversal-removal` (#523, CWE-22) reports a
  `str_replace`, `str_ireplace` or `preg_replace` that removes `../` or `..\` once,
  because `....//` then becomes `../`. A loop that may repeat until the text stops
  changing is not reported; it leaves the run inconclusive.

A value, option or options array in a variable leaves the TLS rules inconclusive.
The traversal rule is inconclusive when the same function also calls `realpath` or
`basename` or searches for `..`.

`bifrost.php-builtin` 2026.12.15 adds the `curl` stubs (part of #501): 59
declarations, and no change to the 5,743 earlier records. It is a minor packs
change. The new rules don't read it, so users who have the rules but not the new
pack get the same results. Without it, a taint rule that names a `curl_*` function
as its sink (#515) has no target. The pack declares the functions only. It doesn't
say whether they use the network, so
`bifrost.effects.php.selected-boundary-no-network-io` stays inconclusive on
`curl_exec`, as before.

### Released in rules 0.23.0: PHP request values to unserialize, shell commands and callbacks

`bifrost.security` 3.16.0 adds three rules. It is a minor rules change. They need
`packs/v0.24.0`, so that packs release comes first.

Packs (minor, two new native packs):

- `bifrost.php-process-summaries` 0.2.0 is delivered natively for the first time.
  It covers `proc_open`, `exec`, `shell_exec`, `system`, `passthru`, `popen`
  and `escapeshellcmd`. The released opt-in
  `request-input-to-proc-open-command` rule now reports definite findings and can
  complete. With `packs/v0.23.0` its findings are possible and every run that
  meets a `proc_open` call is inconclusive.
- `bifrost.php-data-summaries` 0.1.0 is new: `base64_decode`, `urldecode`,
  `rawurldecode`, `stripslashes`, `hex2bin` and `json_decode`.
- The functions that start a command declare a `possible` network effect. The opt-in
  `bifrost.effects.php.selected-boundary-no-network-io` now reports a selected
  function that calls one, where it was inconclusive.

Rules:

- `bifrost.security.php.request-value-to-unserialize` (#502, CWE-502) is opt-in. It
  reports a request or cookie value, or the request body, that reaches
  `unserialize`, also with `allowed_classes => false`: the option stops objects,
  but the client still chooses the data. The opt-in
  `unserialize-without-allowed-classes` checks only that option and not the source,
  so one call can get a finding from each.
- `bifrost.security.php.request-input-to-shell-command` (#513, CWE-78) is opt-in. It
  reports a request value in the command of `exec`, `system`, `shell_exec`,
  `passthru` or `popen`, also after `escapeshellcmd`. A command built with
  `escapeshellarg` is not reported, but leaves the run inconclusive, as does a
  backtick command with a variable (bifrost-dev#21619).
- `bifrost.security.php.request-value-chooses-callback` (#522, CWE-470) is opt-in.
  Findings are always possible, because the engine doesn't know what the callback
  does. `array_map`, `array_walk` (bifrost-dev#21618) and `$f()` leave the run
  inconclusive.

A function that checks a value against a fixed list is never reported and leaves
the run inconclusive (bifrost-dev#21539). Code outside functions is not analyzed
(bifrost-dev#21540).

All three are opt-in because they rarely give a verdict on real projects yet, not
because they are noisy: they had no finding on the projects tried. One file with a
closure that uses `$this` can fail the run (bifrost-dev#21606), and on a project
of 540 PHP files the released `proc_open` rule doesn't finish in 30 minutes
(bifrost-dev#21638).

### Released in rules 0.23.0: PHP unserialize and dynamic code evaluation

`bifrost.security` 3.15.0 adds two rules. It is a minor rules change. Both are
structural, need no semantic pack, and also cover code outside functions.

- `bifrost.security.php.dynamic-code-evaluation` (#506, CWE-95) **runs by
  default**. It reports `eval` and the global `create_function` when the code is
  not a constant string. Code made of named constants leaves the run
  inconclusive.
- `bifrost.security.php.unserialize-without-allowed-classes` (#503, CWE-502) is
  opt-in. It reports a call to the global `unserialize` without options, or with a
  literal options array that leaves `allowed_classes` out or sets it to `true`. It
  doesn't check where the data comes from, so most findings are hardening work.
  Options in a variable leave the run inconclusive.

A project that declares its own `unserialize` or `create_function` in a namespace
gets findings on calls to it, and the run is inconclusive. The exact dispatch
evidence that would tell them apart is missing on Bifrost 0.16.0 in files with a
closure that uses `$this` (bifrost-dev#21606) and at file scope
(bifrost-dev#21540).

### Released in rules 0.22.1: findings that rest on `may` evidence

Bifrost 0.17.0 withholds an assertion finding that rests only on `may` evidence,
unless the policy asks for it (bifrost-dev#21111). Thirteen opt-in rules now ask
for it with `treat-may-as-finding` (#708). This is a patch change: IDs, scope and
required capabilities are unchanged. Use these versions before you move to 0.17.0.

- `bifrost.security.python.incomplete-url-alias-sanitization`
  (`bifrost.security` 3.17.1), when the checked local holds the URL or host on
  only some paths.
- The 12 `bifrost.effects.*.selected-boundary-no-network-io` rules
  (`bifrost.effects` 2.0.1), when a pack declares the network effect as
  `possible`.

These findings are now `possible` on 0.16.0 and 0.17.0. Earlier versions of the
rules report them as `definite` on 0.16.0, which was too strong, and miss them on
0.17.0 with an inconclusive run. `slopcop check` lists only `definite` findings by
default, so pass `--certainty all` to see them there.

In `rules/v0.22.1` these are `bifrost.security` 3.14.1 and `bifrost.effects`
2.0.1.

### Released in rules 0.22.1: implicit string concatenation on Bifrost 0.17.0

On Bifrost 0.17.0, `bifrost.python-codeql-quality.implicit-string-concatenation-in-list`
reports only strings concatenated on one line, such as `["-Wall" "-Werror"]`.
The engine no longer proves a concatenation split over lines or grouped in
parentheses, because those are often deliberate wraps (bifrost-dev#20542). It
also reports one finding per concatenation, not one per literal. The rule's
text and fixture now say so (`bifrost.python-codeql-quality` 0.1.4, #709). This
is a patch change: the query, ID and required capabilities are unchanged, and
0.16.0 still reports the split-line cases. On `mail-parser`, the move to 0.17.0
drops 30 findings of this rule, all deliberate wraps in test strings.

`rules/v0.22.1` carries this change with the same version.

### Released in rules 0.22.1: faster catalog loading

`bifrost.security` 3.16.1 is a patch: its findings stay the same. Every Bifrost
start compiles each copy of each pattern in the catalog about 20 times, also for
opt-in rules (bifrost-dev#21659). Seven PHP rules and the two Python
`incomplete-url-` rules repeated `\w` in them, up to 987 times in one rule, and
`\w` is expensive because it covers all of Unicode (#704).

- They now use `[0-9A-Za-z_\x{80}-\x{10FFFF}]`, which matches the same names. It
  also accepts non-ASCII punctuation, as PHP names do.
- Four PHP rules also write "a word other than null, true or false" in a quarter
  of the length.

`tests/test_rule_patterns.py` keeps new rules from repeating `\w`. Loading still
takes longer than with `rules/v0.21.0` until the engine shares compiled patterns.

`rules/v0.22.1` carries this change for the four of these rules that exist in
`rules/v0.22.0`: `php.request-host-to-socket`, `php.request-url-to-stream-open`
and the two Python `incomplete-url-` rules, in `bifrost.security` 3.14.1. With
it `bifrost --list-policies` takes about 1.2 s of CPU instead of 2.7 s.

### Released in rules 0.22.1: faster python-shared-class-attribute-mutation

`bifrost.correctness.python-shared-class-attribute-mutation`
(`bifrost.code-smells` 4.2.2) takes about as long as in rules 0.21.0 again
(#703). Rules 0.22.0 made it 25 to 50 times slower on some Python changes,
enough to reach a 60 s deadline on `psf/requests`. On Bifrost 0.16.0
`candidates-of` traces a whole file for a single row (bifrost-dev#21664), so the
rule now sends it only receivers that can be a shared class attribute. A large
file with such a receiver still pays for that trace. This is a patch change:
findings, ID and required capabilities are unchanged.

`rules/v0.22.1` carries this change with the same version.

### Released in rules 0.22.0: Python URL substring checks through keys, nested calls and locals

`bifrost.security` 3.14.0 widens one rule and adds one (#663). It is a minor
rules change. Existing IDs and required capabilities are unchanged.

- `bifrost.security.python.incomplete-url-substring-sanitization` now also
  accepts keys that are names with URL vocabulary (`request.META[HOST_KEY]`) on
  request and environment mappings, nested calls in `.get(...)` defaults and in
  the arguments of URL-returning calls, `request.args.getlist("next")[0]`, and
  `removeprefix`/`removesuffix`. Subscripts are still matched on source text,
  because 0.16.0 has no Python `subscript` kind (bifrost-dev#7432).
- `bifrost.security.python.incomplete-url-alias-sanitization` is new and opt-in.
  It reports a local that is assigned a URL or host and then checked with a host
  literal, such as `h = request.get_host(); h.endswith("example.com")`. It needs
  no semantic model and never reports a check the first rule reports. A run with
  a finding is often inconclusive until bifrost-dev#21567 is fixed; the finding
  stays definite. #694 lists the aliases it doesn't follow.

### Released in rules 0.22.0: rules that read a whole call or assignment

Three rules selected names with `occurrences-in` over a whole call or
assignment, which also yields the names in its arguments or right-hand side
(#683). All three changes are patches: they restore declared behavior, and IDs
and required capabilities are unchanged.

- `bifrost.correctness.python-shared-class-attribute-mutation`
  (`bifrost.code-smells` 4.2.1) resolves only the mutated or assigned
  `self.<name>`. On 0.16.0, unresolved members left 29 of 50 measured hosted
  Python checks without a verdict (bifrost-dev#21117). The rule also reports
  its findings on 0.16.0 again, where it had none. A run stays inconclusive when a mutated attribute is unresolved,
  and, until bifrost-dev#21554 is fixed, when it is a class-body attribute.
- `bifrost.python-codeql-quality.print-during-import`
  (`bifrost.python-codeql-quality` 0.1.3) no longer reports other builtins
  called in the arguments, such as `len` in `print(len(x))`.
- `bifrost.javascript-codeql-quality.alert-call`
  (`bifrost.javascript-codeql-quality` 0.2.2) no longer reports the names in
  the arguments, such as `x` in `alert(x)`.

### Released in rules 0.22.0: PHP request values that choose a fetched URL or a socket host

`bifrost.security` 3.13.0 adds two opt-in rules (CWE-918). It is a minor rules
change.

- `bifrost.security.php.request-url-to-stream-open` (#309): a `$_GET`, `$_POST`,
  `$_REQUEST` or `$_COOKIE` value that reaches the file name or URL of
  `file_get_contents` or `fopen`, also after `filter_var` with
  `FILTER_VALIDATE_URL`.
- `bifrost.security.php.request-host-to-socket` (#314): such a value that reaches
  the host of `fsockopen` or the address of `stream_socket_client`, also after a
  comparison of its `parse_url` result.

A function that checks a value against a fixed list leaves the run inconclusive
and is not reported, because the engine can't prove PHP guards yet
(bifrost-dev#21539). A location or host that comes from a variable, a property,
an array or a call also leaves the run inconclusive, but request values that
reach it are still reported.

What they need for definite findings:

- `bifrost.php-builtin` 2026.12.14, which adds the `filter` stub (part of #318)
  to the XML stubs of 2026.12.13. Only the URL rule needs it; the host rule works
  with the declarations of `packs/v0.22.0`.
- `bifrost.php-network-summaries`. The URL rule also uses
  `bifrost.php-xml-summaries`.

`packs/v0.23.0` delivers all three. With `packs/v0.22.0` the rules keep their
findings as possible and the run is inconclusive.

### Released in rules 0.22.0: PHP request values that choose an XML location

`bifrost.security` 3.12.0 adds the opt-in
`bifrost.security.php.request-url-to-xml-loader` (#316, CWE-918): a `$_GET`,
`$_POST`, `$_REQUEST` or `$_COOKIE` value that reaches the file name or URL of
`simplexml_load_file`, `DOMDocument::load` or `XMLReader::open`. A location
that comes from a variable, a property, an array or a call, such as stored
configuration, leaves the run inconclusive. It is a minor rules change.

Like the rule in the next section it needs `packs/v0.23.0`, which delivers the XML
stubs and `bifrost.php-xml-summaries`. With `packs/v0.22.0` the rule is not run.

### Released in rules 0.22.0: PHP request XML with external entities

`bifrost.security` 3.11.0 adds the opt-in
`bifrost.security.php.request-xml-external-entities` (#310, CWE-611): a `$_GET`,
`$_POST`, `$_REQUEST` or `$_COOKIE` value or the `php://input` body that reaches
`simplexml_load_string`, `SimpleXMLElement::__construct`,
`DOMDocument::loadXML` or `XMLReader::XML` with `LIBXML_NOENT`,
`LIBXML_DTDLOAD`, `LIBXML_DTDATTR` or `LIBXML_DTDVALID`. Options the engine
cannot evaluate leave the run inconclusive. It is a minor rules change.

The rule needs `packs/v0.23.0`. Its `bifrost.php-builtin` adds the `SimpleXML`,
`dom`, `libxml` and `xmlreader` stubs (part of #318), and it delivers
`bifrost.php-xml-summaries`, without which the findings would be possible and the
run inconclusive. With `packs/v0.22.0`, which carries `bifrost.php-builtin`
2026.9.4, the rule is not run.

### Released in rules 0.22.0: unshared reads of an unfiltered ObjectInputStream

`bifrost.security.java.objectinputstream-read-without-filter`
(`bifrost.security` 3.10.0) also reports `readUnshared()` before
`setObjectInputFilter` (#301; CVE-2026-41586). Before, only `readObject()` was
an event, so such a stream reported nothing. On released Bifrost 0.16.0 with
`packs/v0.22.0` the fixture gives 9 findings on JDK 17 and 21: the 7 from
before and 2 new positives. They are still `possible` and the run inconclusive,
so the rule stays opt-in (#617). The fixture no longer carries a copy of the
`bifrost.jdk-object-input-stream-summaries` pack, which displaced the bundled
one and left 0 findings (#666). On a JDK 25 home without `jmods`, such as
Temurin 25, Bifrost 0.16.0 binds no JDK call, so the rule reports nothing
(bifrost-dev#21444). It is a minor change: the policy covers one more call. The
policy ID, capabilities and consumer requirements are unchanged.

### Released in rules 0.21.0: Python overly permissive file wrapped and tuple aliases

`bifrost.security.python.overly-permissive-file` (`bifrost.security` 3.9.2)
covers two more alias shapes (#676). A parenthesized module receiver,
`(os).chmod(...)` or `(os).open(...)`, is now a candidate, as `os.chmod(...)`
is. The file gate also opens when an assignment's right side is a plain
comma-separated list, optionally in one pair of brackets, with `os`,
`chmod`/`open` or a `.chmod`/`.open` attribute as one element and any other
expressions without top-level spaces as the rest, as in
`set_mode, x = os.chmod, f()` or `set_mode, label = os.chmod, "mode"`. Strings,
comments, call arguments (`register(os.chmod)`), set or dict braces,
comprehensions, lambda parameters and indexed or compared tuples don't open it.
Released Bifrost 0.16.0 resolves neither shape: before, these calls
were silently clean, and now they leave the run inconclusive, which fails safe.
The fixture's 22 findings are unchanged and complete. This repository's own
Python (58 files) and another 259-file Python project stay complete. A
subscripted receiver (`backends[0].chmod(...)`) is still not a candidate:
every receiver predicate wider than one identifier or attribute makes the run
inconclusive on 0.16.0 (bifrost-dev#21001). On 0.16.0 one `(os)` call anywhere
in a workspace leaves every `os.chmod` call binding undecided
(bifrost-dev#21010), with this rule or the previous one. It is a patch: the
policy ID, capabilities and consumer requirements are unchanged.

### Released in rules 0.21.0: Python overly permissive file call candidates

`bifrost.security.python.overly-permissive-file` (`bifrost.security` 3.9.1) no
longer treats every two- or three-argument call with a matching integer literal
as an `os.chmod`/`os.open` candidate (#625). Candidates are now
`os.chmod`/`os.open` calls on an `os` receiver, and, in a file that imports
`os as X` or `chmod`/`open` (or `*`) from `os`, or assigns `os`, `chmod`/`open` or
a `.chmod`/`.open` attribute to a name, every call of the right shape through a
bare name or on an identifier or attribute receiver. Unrelated calls such as
`round(x, 2)`, `client.fetch(x, 3)` and same-named project functions
(`archive_os.chmod(...)`) no longer make the run inconclusive
(`partial_discovery`): on this repository's own Python the previous rule had 32
gap sites, and the new one is complete. Findings are unchanged, and the two
mode classes are merged into one mask (`23`: world bits or group-write). Inside
a gated file, unrelated candidates and rebindings the engine cannot resolve
still leave the run inconclusive, as before. Value-flow aliases outside the
gates, such as `backends[0].chmod(...)`, are not candidates (#676). Released
Bifrost 0.16.0 gives a
complete run on the updated fixture. It is a patch: the policy ID, capabilities
and consumer requirements are unchanged.

### Released in rules 0.21.0 and packs 0.22.0: urllib3 credential forwarding on redirects

`bifrost.security` 3.9.0 adds the opt-in
`bifrost.security.python.urllib3-redirect-credential-forwarding-affected-version`
(#423; CVE-2023-43804, CVE-2024-37891, CVE-2026-44431; CWE-200). It reports a
urllib3 request with a credential header in a literal `headers=` dict that
follows redirects, on a pinned urllib3 release that forwards that header to
another host. It is a minor rules change.

`packs/v0.22.0` delivers four urllib3 packs together (see
[generation](generation.md#urllib3-version-range-jobs)):
`bifrost.python-urllib3-declarations` 0.2.0 narrows to `>=2.7.0, <2.9.0`, and
the new `bifrost.python-urllib3-2-0-0-declarations`, `-2-0-6-` and `-2-2-2-`
0.1.0 cover 2.0.0 up to 2.7.0. The rule needs that packs release: with
`packs/v0.21.0`, whose urllib3 0.1.0 has no request members, it is not run.
`urllib3-tls-verification-disabled` binds on every range, as before. On
released Bifrost 0.16.0 with a bundle of the four generated packs, the
fixtures give their expected results, including urllib3 versions from
`uv.lock` and `poetry.lock`.

### Released in rules 0.21.0: Python overly permissive file group mask

`bifrost.security.python.overly-permissive-file` (`bifrost.security` 3.6.1)
reports group-write (`0o020`) instead of any group bit (`0o070`), as its
message and bifrost-dev#4341 state. Group-read or group-execute modes without
world bits, such as `0o640`, `0o650` and CodeQL's `0o550` case, are no longer
reported (#95); world bits and group-write (`0o660`, `0o666`, `0o620`) still are.
Released Bifrost 0.16.0 gives a complete run on the updated fixture. It is a
patch: the policy ID, capabilities and consumer requirements are unchanged.

### Released in rules and packs 0.20.0: Rust command injection

`bifrost.security` 3.6.0 adds the opt-in
`bifrost.security.rust.command-line-injection` (CWE-78/88): reviewed
`std::env` and `Stdin::read_line` inputs reaching
`std::process::Command::{new, arg, args}` argument 0, the standard-library
rows of CodeQL's `process.model.yml`. It declares CodeQL's numeric, Boolean
and fieldless-enum barriers and its allowlist guards (`contains`, `==`, `!=`)
as RQL barriers and guard barriers; released engines leave the guards
undecided, so guarded flows stay possible findings. It is a minor rules
change, so `bifrost.security` moves from the pending patch 3.5.2 to 3.6.0.

The next packs release delivers two Rust packs natively: the
`rust-std-sql-taint` job delivers `bifrost.rust-std-sql-taint` 0.2.0 (model
schema 2 to 8, removing `compatibility.bifrost`; shards, identities and
facts are unchanged) and the `rust-std-process` job delivers the new
`bifrost.rust-std-process` 0.1.0. Both keep `review_required: false` and
activate without a toolchain condition, like `bifrost.rust-std-io-write`. See
[generation](generation.md#rust-process-input-and-stdprocess-jobs).

### Released in rules and packs 0.20.0: Rust path injection

`bifrost.security` 3.6.0 also adds the opt-in
`bifrost.security.rust.path-injection` (CWE-22): the reviewed `std::env` and
`Stdin::read_line` inputs reaching the 24 standard-library path-injection sinks
of CodeQL's `fs.model.yml`. It declares CodeQL's `contains("..")` guard as guard
barriers; released engines leave the guard undecided. The next packs release
delivers `bifrost.rust-std-fs` 0.1.0 natively (`rust-std-fs` job, after the
`rust-std-sql-taint` source job), with `std::path::Path::{new, join,
with_file_name, to_path_buf}` taint summaries. It activates without a
toolchain condition and keeps `review_required: false`.

### Released in packs 0.20.0: Go stdlib applicability

The next packs stream is 0.20.0: a minor release because it broadens the
Go standard-library packs to older toolchains. See the [applicability audit](../semantic-packs/go/go-stdlib-floor-applicability.md)
for floors, historical sources and the existing HTTP registration approximation.
Provenance and modeled facts remain unchanged; behavior qualification is pending.

### Released in packs 0.21.0: Rust std transfer summaries

Packs 0.21.0 adds the direct job `rust-std-transfers`, which delivers
`bifrost.rust-std-transfers` 0.1.0 (MIT, `review_required: false`). It declares
and summarizes `str::parse` (receiver to `Result::Ok(0)`),
`Result::{unwrap, unwrap_or, unwrap_or_default}` and `fs::Metadata::is_dir`,
translated from CodeQL `1be292a1` model rows. Its declarations use the std
paths the generated `bifrost.rust-stdlib` aliases, so a workspace with the
stdlib enabled binds them. On Bifrost 0.16.0, a parse result read through the
unwrap family is a definite, complete finding; on 0.15.5 only `is_dir` binds,
because 0.15.5 leaves method dispatch on `Result` open. See
`tests/cases/rust-std-transfers/README.md`. No released rule reads it yet;
`rust.uncontrolled-allocation-size` (#421) will. Adding a pack is a minor packs
change and does not change consumer requirements.

The same release updates `bifrost.rust-std-sql-taint` to 0.2.1. Both packs
now declare `std.result.Result` and `Result::unwrap`, and summarize `unwrap`,
with the same record ids and contents, so a workspace that receives both packs
sees one `unwrap` member. Its `std.fs` module record likewise reuses
`bifrost.rust-std-fs`'s id. 0.2.1 adds the `Result` type parameters and the
`unwrap` return type `T`; its sources, sinks and transfers are unchanged.

### Released in rules 0.20.0: Python URL substring sanitization precision

`bifrost.security.python.incomplete-url-substring-sanitization`
(`bifrost.security` 3.6.0) reports only DNS host or IPv4 literals, so file
names such as `artifact["name"].endswith("-host.zip")` are no longer reported
(bifrost-dev#17682). The checked value must now carry URL or host provenance:
a URL-named identifier or field, a URL-returning call (`get_host`,
`build_absolute_uri`, `get_full_path`, `geturl`, URL-named callees), a
subscript or `.get()` with a URL or header key (`url`, `next`, `HTTP_HOST`,
`Origin`, ...), or `str()` and chained normalization wrappers around one of
those. Non-URL strings that the old rule reported are now clean. Values with
no URL vocabulary in their text, such as aliases and non-literal keys, are
missed (#663). It runs on released Bifrost 0.15.5.

### Released in rules 0.19.2: Go nilness certainty

`bifrost.correctness.go-nil-dereference` publishes explicit possible nilness
rows as possible findings with their reason. Exact Nil and unconditionally
reached joined nils remain definite; unmet coverage obligations still make the
run inconclusive. Released Bifrost 0.15.5 does not emit the new certainty rows,
so this change takes effect with an engine containing bifrost-dev#17835, the
engine side of bifrost-dev#17678. It ships in `rules/v0.19.2`.

### Released in rules 0.20.0: identical-conditional-branches reports adjacent runs only

`bifrost.correctness.identical-conditional-branches` (`bifrost.code-smells`
4.2.0) reports only runs of adjacent equal arms, one finding per run
(#496). Equal arms with a different arm between them, which can't be merged
without reordering the conditional, are no longer reported. On the #494
labelled sample, 33 of the rule's 49 false positives were of this kind. The
rule reads `branch_relation.run_start_ordinal`, which only Bifrost 0.16.0
provides. No engine capability names that field, so the requirement is stated
here: Bifrost 0.15.5 refuses the policy as invalid, and the invocation that
loads it fails. A rules release carrying this change requires Bifrost 0.16.0,
so it is a minor release.

### Released in rules 0.20.0: empty-failure-handler absent-outcome handlers

`bifrost.correctness.empty-failure-handler` (`bifrost.code-smells` 4.1.3) no
longer reports a Python `except` clause that catches a single absent-outcome
type: `FileNotFoundError`, `FileExistsError`, `ProcessLookupError` or a
capitalized class name containing `NotFound` (bifrost-dev#17681). The caller
already has the state it asked for. Clauses that also name a broad type
(`Exception`, `BaseException`, `OSError`, `IOError`, `EnvironmentError`),
tuples, unparenthesized PEP 758 lists, and clauses with a `TODO`, `FIXME` or
`XXX` comment stay reported. It is a patch: it narrows false positives within
the declared behavior, and consumer requirements are unchanged.

### Released in packs 0.20.0: result-use taint transfers

The next packs release carries a patch for a false clean in three reviewed
result-use packs: `bifrost.php.result-use-obligations`,
`bifrost.csharp.bcl-result-use-obligations` and
`bifrost.ruby.core-result-use-obligations` move from 1.0.0 to 1.0.1. Their
pure string transformations (PHP `trim`, `ltrim`, `rtrim`, `strtolower`,
`strtoupper`, `str_replace`, `substr`; C# `String.Trim`, `TrimStart`,
`TrimEnd`, `ToLower`, `ToUpper`, `ToLowerInvariant`, `ToUpperInvariant`,
`Replace`, `Substring`; Ruby `String#strip`, `lstrip`, `rstrip`, `downcase`,
`upcase`, `sub`, `gsub`) were complete summaries with no transfers. So taint
rules took their results as clean: `proc_open(trim($_GET['cmd']), …)` was
`proven_by_summary` with no finding. 1.0.1 carries the string argument or
receiver to the result, plus the replacement for `str_replace`, `Replace`,
`sub` and `gsub`. Result-use obligations and the summaries' IDs, targets and
activation are unchanged. It is a patch: it restores the declared behavior and
does not change consumer requirements. Rules that read these packs can report
findings they missed.

The `packs/v0.18.0` and `rules/v0.18.1` notes follow.

`packs/v0.18.0` is a minor release. It stays on the 0.15.3 producer
(bifrost-dev#15349), and the index stays schema 4.

- Added: `bifrost.python-httpx-declarations`, `-aiohttp-declarations` and
  `-urllib3-declarations`, which activate only on pinned PyPI versions;
  `bifrost.python-untrusted-parsing-declarations` and `-summaries`;
  `bifrost.node-zlib-javascript-declarations` and `-summaries`; and
  `bifrost.web-network-javascript` 1.1.0, now schema 8 without an inner Bifrost
  gate. See [generation](generation.md).
- Not delivered: `bifrost.python-requests-declarations` (its shards do not
  repeat the pack activation), `bifrost.rust-core-logging` and
  `bifrost.rust-std-io-write` (schema 44, which the 0.15.3 producer rejects),
  and the review-required `bifrost.node-fs-javascript-*` packs.
- The other 77 packs keep their IDs, versions and manifests.

All 320 open policy fixtures give the same result on released 0.15.4 with
`packs/v0.17.0` and with this bundle, including each finding's location,
certainty and severity. No rule gains `qualified-call-locator-ambiguous` from
the untrusted-parsing declarations.

`rules/v0.18.1` is a patch release that depends exactly on `packs/v0.18.0`.
`empty-failure-handler` (`bifrost.code-smells` 4.1.1, #494) no longer reports a
handler that says why it ignores the failure: a comment inside it, a binding
named `_`, `ignore`, `ignored`, `expected` or `tolerated`, or a Python clause
naming only `ImportError` or `ModuleNotFoundError`. A `TODO`, `FIXME` or `XXX`
comment keeps it reported.

With `packs/v0.18.0` alone, with no workspace models, these opt-in rules now
report on their fixtures: the httpx, aiohttp and urllib3 TLS-verification rules
(on pinned package versions), Flask request-to-`parse_qs` and
request-to-decompress, and Node process-input-to-`fetch`-URL. The requests TLS
rule and `rust.cleartext-logging` still need packs that are not delivered, and
Node file-content-to-unbounded-decompression needs the review-required Node fs
packs. All nine stay opt-in.

The earlier release notes follow.

`packs/v0.17.0` is a minor release. It stays on the 0.15.3 producer, because a
0.15.4-produced bundle panics Java analysis on released 0.15.4
(bifrost-dev#15349), and the index stays schema 4.

- Added (#418): the reviewed Flask, Werkzeug and Django request packs
  (`bifrost.python-flask-request-declarations`,
  `bifrost.python-werkzeug-request-declarations` and `-summaries`,
  `bifrost.python-django-request-declarations` and `-summaries`, all 0.1.0).
  They activate only on pinned `pkg:pypi/flask`, `werkzeug` and `django`
  versions, and only on Bifrost 0.15.4 or later.
- Changed: `bifrost.python-performance-summaries` 1.2.0 (#168) models
  `json.loads`, `json.dumps`, `re.compile` and the missing `pickle` arities, and
  carries input to the return value so taint is not cut through them.
  `bifrost.python-stdlib-api-declarations` is regenerated from its updated spec.
- The other 70 packs keep their IDs, versions and manifests.

All 319 open policy fixtures give the same result on released 0.15.4 with
`packs/v0.16.0` and with this bundle. A parallel first pass under heavy machine
load varied on the eight Flask and Django request fixtures with both bundles
(`endpoint_role_unresolved` failures and an engine panic); run one at a time,
all eight match.

`rules/v0.18.0` is a minor release that depends exactly on `packs/v0.17.0`:

- New default policies: `python.predictable-temporary-path` (#96) and six
  Python correctness rules in `bifrost.code-smells` 4.1.0 (NumPy global RNG next
  to a local generator, `or`-default argument mutation, pandas chained and
  result-used `inplace`, shared class-attribute mutation and `split('.')[1]`
  file extensions). On 0.15.4 all seven complete on a plain Python project.
- New opt-in policies: `python-assert-argument-validation`; the requests,
  httpx, aiohttp and urllib3 TLS-verification rules (#427); Flask
  request-in-`assert`, request-to-decompress and request-to-`parse_qs`; Node
  file-content-to-unbounded-decompression and process-input-to-`fetch`-URL;
  and the candidate `rust.cleartext-logging` (#94). Except for the assert rules,
  they need source-only packs that are not in `packs/v0.17.0`, so with the
  released packs alone those runs are not clean.
- `python.flask-request-to-urlopen` and `python.django-request-to-urlopen` stay
  opt-in. Their packs now ship, but on 0.15.4 a default run reports them as
  failed in every repository without the framework (bifrost-dev#15470, fixed by
  bifrost-dev#15505, not yet in a release).
- Changed: `python.hardcoded-credentials` no longer has an ambiguous
  `hmac.new` sink (#417); `python.insecure-temporary-file` drops Python 2
  `os.tempnam` and `os.tmpnam` (#488); `comparison-using-is-non-portable` drops
  an unused capability requirement (#487).
- Known on 0.15.4: `python.insecure-temporary-file`, `overly-permissive-file`,
  `polynomial-redos` and `xml-bomb` report `not_run` because typeshed and an
  authored pack both declare the callable (bifrost-dev#14548, fixed after 0.15.4).

`packs/v0.15.0` is a minor release that raises the consumer requirement to
Bifrost 0.15.3 (#311). It is built by the released, checksum-pinned
`bifrost-semantic-pack` 0.15.3 (public commit
`f7e104a77b4f869f342dd73af0cc622c4a1a0584`) instead of 0.15.1. Migration: the
regenerated `bifrost.rust-stdlib` manifest uses semantic-model schema 40, so
the bundle's read schemas become 8, 14, 16, 19, 22 and 40, and Bifrost 0.15.2
rejects the whole bundle ("unsupported semantic-model schema version 40",
checked with the released 0.15.2 `install-semantic-packs`); 0.15.3 installs
it. The release index stays schema 4, with the same 71 packs, IDs and
versions. Seven generated packs get new manifests:

- `bifrost.php-builtin` is now certified callable-family complete
  (bifrost-dev#9337), shard `4d5075c2…`, so builtin sinks such as `proc_open`
  bind as complete. The shard was reproduced locally in linux/amd64 Docker
  with the same producer.
- `bifrost.jdk`, `bifrost.rust-stdlib` (producer `0.15.3+rust-pack-12`, with
  bifrost-dev#12213, #12073 and #12364) and `bifrost.scala-library` change
  semantically. `bifrost.rust-stdlib` stays review-required.
- `bifrost.kotlin-stdlib`, `bifrost.python-stdlib` and
  `bifrost.typescript-stdlib` keep their semantic hashes; only the producer
  version and content hash change.

The source-only models listed below are not in this native release.

`rules/v0.16.0` is a minor release that raises the engine requirement to
Bifrost **0.15.3** or later. Migration: Bifrost 0.15.2 and earlier reject its
whole catalog, because the restored policy below declares an empty
`required_capabilities` list ("incomplete inventory metadata"); upgrade the
engine, or stay on `rules/v0.15.0`. It depends exactly on `packs/v0.15.0`. Bifrost 0.15.3 accepts an empty list
(bifrost-dev#10941). The policy authoring CLI pin and the rules smoke test move
to the released v0.15.3 (build identity
`cc7ebd1676e002b657e10304cfd977bc289e25ed`); it reproduces every locked
authoring identity unchanged.

- `bifrost.security` 3.2.0 restores the opt-in
  `bifrost.security.rust.cargo-ssh-git-host-key-unverified` (#248, #387,
  CVE-2022-46176), held out since `rules/v0.13.0`. Bifrost 0.15.3 no longer
  reports a workspace `.cargo/config.toml` as unsupported dependency evidence,
  so the policy now reads the root file's `net.git-fetch-with-cli` TOML
  configuration fact: the boolean `true` suppresses the finding for a pinned
  Rust 1.39.0 or later, unless a `.cargo/config.toml` in a subdirectory sets it
  to anything else, where earlier engines left the run inconclusive. 16 fixture
  cases pass on Bifrost 0.15.3; see `docs/qualification/rust-cargo-ssh-git.json`.
- `bifrost.security` 3.2.0 also adds the opt-in
  `bifrost.security.ruby.network-input-to-net-imap-host` (#284,
  CVE-2026-42245): a `Net::HTTP.get` body that chooses the server of
  `Net::IMAP.new` on net-imap before 0.4.24, 0.5.0 to 0.5.13 or 0.6.0 to 0.6.3.
  It needs the source-only `bifrost.ruby.net-imap` 0.2.0, which is not in
  `packs/v0.15.0`; with the released packs alone the run is inconclusive, never
  clean. 0.6.4 and 0.6.4.1, an unlocked net-imap and a `**opts` splat stay
  inconclusive.
- `bifrost.security` 3.2.0 also adds three opt-in Node core taint policies
  (#393), each from a `process.argv` keyed read:
  `javascript.process-input-to-fs-path` (`fs.readFileSync`, `readdirSync`,
  `existsSync`, `statSync`, `lstatSync`, `accessSync`, `unlinkSync`, `rmSync`,
  and as possible findings the callback and `fs/promises` forms; CWE-22),
  `javascript.process-input-to-child-process-command`
  (`child_process.execSync(command)`; CWE-78) and
  `javascript.process-input-to-vm-code` (`vm.runInNewContext`,
  `vm.runInThisContext`, `new vm.Script`; CWE-94; every finding is possible
  and the run inconclusive, because evaluated code can escape its context).
  The command policy works with the released `packs/v0.14.0` and the prepared
  `packs/v0.15.0` models. The fs policy needs the source-only, review-required
  `bifrost.node-fs-javascript-*` packs, and the vm policy the new source-only
  `bifrost.node-vm-javascript-declarations` pack; without them those runs are
  inconclusive, never clean. Open redirects through `http.ServerResponse`
  headers, `exec`, `spawn` and the `shell: true` forms are not covered.
- `bifrost.security` 3.2.0 also adds the opt-in, first PHP security policy
  `bifrost.security.php.request-input-to-proc-open-command` (#311,
  CVE-2024-1874, version- and OS-independent part): a `$_GET` value that
  reaches the `proc_open` command as a string or as an array element. It needs
  a `bifrost.php-builtin` pack from `bifrost-semantic-pack` 0.15.2 or later and
  the source-only `bifrost.php-process-summaries` 0.1.0. `packs/v0.15.0` is the
  first release with such a php-builtin pack. With `packs/v0.14.0`, whose shard
  comes from the 0.15.1 producer, every run is inconclusive. The Windows and
  PHP runtime check of the CVE is not made.
- `bifrost.python-codeql-quality` 0.1.2 narrows `missing-docstring` (#383,
  bifrost-dev#11358): it no longer reports test code (pytest-collected modules,
  `unittest.TestCase` subclasses, `test*` functions in modules that import
  pytest or nose) or a function a module's `__main__` block calls. It reads the
  `test_scope` and `entry_point` fields that Bifrost 0.15.3 first emits
  (bifrost-dev#11705); an undecided row is withheld, never reported clean.
  This departs from CodeQL parity on purpose.

Source-only model change, not in any packs release yet: `bifrost.ruby.net-imap`
0.2.0 declares `Net::IMAP.new` as the constructor net-imap prepends,
`(host, port_or_options = nil, *deprecated, **options)`, in shards split at the
CVE-2026-42245 fixed versions, and summarizes it for 1 to 8 arguments. On
Bifrost 0.15.3 keyword calls such as `Net::IMAP.new(host, port: 993, ssl: true)`
now bind, so `network-input-to-net-imap-raw-arguments` reports what follows such
a call instead of staying inconclusive. Its fixtures with four sinks in one
method are inconclusive on Bifrost 0.15.3 although every finding stays
definite (bifrost-dev#14210).

Source-only Node model changes, not in any packs release yet:
`bifrost.node-fs-javascript-declarations` 0.2.1 adds `readFileSync`,
`readdirSync`, `unlinkSync` and `rmSync`, plus declarations with no summary for
the callback `readFile`, `readdir` and `unlink` and an `fs/promises` module;
`bifrost.node-fs-javascript-summaries` 0.3.0 adds summaries for the new
synchronous members and for `statSync`, `lstatSync` and `accessSync`;
`bifrost.node-vm-javascript-declarations` 0.1.0 is new and has no summaries
on purpose, because evaluated code can escape its context; every throwing fs
summary carries all of its arguments to the exceptional return.

No other policy, policy ID or required capability changes from
`rules/v0.15.0`. The `packs/v0.14.0` and `rules/v0.15.0` notes follow.

`packs/v0.14.0` is a minor release. It is built by the same released,
checksum-pinned `bifrost-semantic-pack` 0.15.1 producer, keeps release index
schema 4 and the same semantic-model read schemas, and needs Bifrost 0.15.1 or
later. Its only native addition is `bifrost.rust-std-deref-summaries` 0.1.0
(#338): complete `<String as Deref>::deref` and `<PathBuf as Deref>::deref`
summaries for the pinned Rust nightly 2026-08-24 stdlib. The pack is
review-required, so it stays dormant until a consumer enables it together with
the matching `bifrost.rust-stdlib`, and a missing companion must fail closed. It
does not certify callable-family completeness. The engine change that consumes
these summaries is not in a Bifrost release yet. The Ruby `rexml`, `net-imap`
and `rubygems-installer` models and the C# ASP.NET Core WebAssembly server and
hosting models (#392) are source-only and not in a release recipe. No consumer
requirement changes.

`rules/v0.15.0` is a minor release. It requires Bifrost 0.15.2 or later, as
`rules/v0.14.0` did, and depends exactly on `packs/v0.14.0`:

- `bifrost.rust-codeql-quality` 0.3.0 adds `access-after-lifetime-ended`,
  `access-invalid-pointer`, `unused-variable` and `unused-value` (#400).
  `unused-value` also reports `_`-prefixed locals that CodeQL excludes
  (bifrost-dev#13914).
- `bifrost.security` 3.1.0 adds five opt-in policies (#392): the two REXML
  denial-of-service rules (CVE-2024-35176, CVE-2025-58767), Net::IMAP raw
  arguments (CVE-2026-47240, CVE-2026-47241), `Gem::Installer` install
  (CVE-2017-0903, install part) and the ASP.NET Core WebAssembly debugging
  affected-version rule (CVE-2026-96230). Their models are not in
  `packs/v0.14.0`. With the released packs alone, Bifrost 0.15.2 reports these
  runs as inconclusive (`partial_discovery`) with no findings, never clean. A
  project can supply the models under `.bifrost/semantic-models`.

No other policy, policy ID or required capability changes from
`rules/v0.14.0`. The `packs/v0.13.0` and `rules/v0.14.0` notes follow.

`packs/v0.13.0` is a minor release. It is built by the same released,
checksum-pinned `bifrost-semantic-pack` 0.15.1 as `packs/v0.12.0`, keeps
release index schema 4 and the same semantic-model read schemas, and needs
Bifrost 0.15.1 or later. It adds the native
`bifrost.go.stdlib.database-sql-declarations` 1.0.0 (`sql.DB`, `sql.Tx`,
`sql.Stmt`, `sql.Result` and their `Exec` methods), and
`bifrost.go.stdlib.net-http-declarations` 3.1.0 adds `net/http.Request` and
`FormValue` (#224, #225). Both activate only on a Go toolchain of 1.26.0 or
later. The CodeQL-generated Java JDK summary pack (#143) is source-only and not
in a release recipe. No consumer requirement changes.

`rules/v0.14.0` is a minor release that raises the engine requirement to
Bifrost **0.15.2** or later. Bifrost 0.15.1 rejects its whole catalog:
`bifrost.javascript-codeql-quality` declares an `identifier_typos` table, and
`bifrost.rust-codeql-quality.ctor-initialization` declares
`:completion (inconclusive-on [depth_bound_reached])`. Both are read only by
0.15.2. To migrate, upgrade to Bifrost 0.15.2, or stay on `rules/v0.13.0`.
Every locked policy identity verifies on the released 0.15.2, whose capability
names are the same as 0.15.1's. It depends exactly on `packs/v0.13.0` and
contains:

- `bifrost.java-codeql-quality` 0.2.0: the new
  `missing-override-annotation` policy (#120). Same-arity overloads are no
  longer reported on 0.15.2 (bifrost-dev#9900). Overrides of JDK methods whose
  ancestor is unread stay unreported and make the run inconclusive
  (bifrost-dev#7027).
- `bifrost.javascript-codeql-quality` 0.2.0: an Apache-2.0 identifier typo
  table, so `misspelled-identifier` reports only known misspellings instead of
  leaving every run inconclusive (#332, bifrost-dev#10386).
- `bifrost.rust-codeql-quality` 0.2.0: `ctor-initialization` reports an
  inconclusive run when its caller search reaches the depth bound, instead of a
  complete run that could miss deeper calls (#333, bifrost-dev#10088).
- `bifrost.java-codeql-security` 0.1.0: 26 CodeQL-generated Java and Servlet
  source and sink catalogs (#143). It registers no policy and enables nothing.

No other policy, policy ID or required capability changes from
`rules/v0.13.0`. The `rules/v0.13.0` notes follow.

`rules/v0.13.0` is a minor release. It requires Bifrost 0.15.1 or later and
makes the default rules catalog load on released engines again. Released
Bifrost engines through 0.15.2 reject the whole catalog, and load no policy,
for either of two defects that rules 0.10.0 through 0.12.0 contain:

- A directory under the rules root without `manifest.json`. The staged
  `rules/bifrost.rust-codeql-security` catalogs (#326) were one, so rules
  0.11.0 and 0.12.0 failed with "configured policy source
  `bifrost.rust-codeql-security/manifest.json` does not exist". The catalogs
  registered no policy. They now live in `research/rust-codeql-security/`,
  outside every release stream, until a policy pack registers them.
- A policy whose `required_capabilities` list is empty, which these engines
  report as "incomplete inventory metadata". The opt-in
  `bifrost.security.rust.cargo-ssh-git-host-key-unverified` (#248, CVE-2022-46176)
  declares none, because no capability name covers the Rust toolchain
  dependency evidence it reads, so rules 0.10.0 and later failed with it.
  This release holds the policy out: it moves to
  `research/rust-cargo-ssh-git/` with its fixtures, qualification and manifest
  entry, and `bifrost.security` becomes 3.0.0.

bifrost-dev#10941 makes later engines skip a manifest-less directory and
accept an empty capability list. The held-out policy returns in
`rules/v0.16.0`, which requires Bifrost 0.15.3. No other policy, policy ID, finding or
required capability changes from `rules/v0.12.0`.

The `packs/v0.12.0` and `rules/v0.12.0` notes follow.

`packs/v0.12.0` is a minor release. It is built by the same released,
checksum-pinned `bifrost-semantic-pack` 0.15.1 as `packs/v0.11.0`, keeps
release index schema 4 and the same semantic-model read schemas, lists 68
packs, and needs Bifrost 0.15.1 or later. Its only native change is the Python
`venv` module (#355, #373): `bifrost.python-stdlib-api-declarations` 0.7.0
declares `venv.create`, and `bifrost.python-security-sink-summaries` 0.6.0
summarizes it, with escape events for `env_dir` and `prompt`. No consumer
requirement changes. The `java.util` Map and HashMap collection-flow models
in `bifrost.jdk-collection-flows` (#336, #337, #372) are source-only: the pack
activates on 0.15.1 but changes no result until the engine change in
bifrost-dev#10989 lands, so it is not in a release recipe.

`rules/v0.12.0` is a minor release. It requires Bifrost 0.15.1 or later and
depends exactly on `packs/v0.12.0`. `bifrost.security` 2.4.0 adds the opt-in
`bifrost.security.python.process-input-to-venv-create` (CVE-2024-9287, the
version-independent part), which reports process input that reaches the
`env_dir` argument of `venv.create`. It is opt-in for the same reasons as the
other Python process-input policies (bifrost-dev#9999, #9991), and the
affected-interpreter check needs CPython version evidence (bifrost-dev#3867).
Two false-positive fixes change findings without changing IDs or
capabilities:

- `bifrost.security.rust.non-https-url` (`bifrost.security` 2.4.0, #339, #340)
  skips an `http://` literal whose authority is a format placeholder inside a
  standard formatting macro, such as `format!("http://{}", addr)`.
- `bifrost.correctness.dynamic-evaluation` (`bifrost.code-smells` 4.0.2,
  #376, #379) matches builtin identity instead of the callee name, so member
  calls such as `model.eval()`, `df.eval(...)` and `session.exec(...)` are no
  longer reported. A shadowed Python `eval` leaves the run incomplete with no
  finding, and `ImageMath.eval` is no longer reported.

The `packs/v0.11.0` and `rules/v0.11.0` notes follow.

`packs/v0.11.0` is a minor release. It is built by the same released,
checksum-pinned `bifrost-semantic-pack` 0.15.1 as `packs/v0.10.0`, keeps
release index schema 4 and the same semantic-model read schemas, lists 68
packs, and needs Bifrost 0.15.1 or later. It has three kinds of change:

- **Four new native Go packs.** `bifrost.go.stdlib.io-declarations` 1.0.0
  (#244, partial) and `bifrost.go.stdlib.io` 0.2.0, `bifrost.go.stdlib.compress-gzip`
  and `bifrost.go.stdlib.compress-gzip-declarations` 0.2.0 (#320). `io.Copy` has
  no summary, because the semantic-model schema cannot express its write into
  the destination.
- **A tighter consumer requirement (#328, #335).** All 27 Go standard-library
  packs declare the Go toolchain range
  `>=1.26.0, <2.0.0` as compatibility and activation selector, because the
  exact-coordinate gate cannot bind a pack with an empty selector. A project
  built with an older Go toolchain, or one whose version Bifrost cannot read,
  no longer gets these models and sees a version near-miss warning. Twenty-one
  packs move to 3.0.0, and `encoding-gob` and its declarations pack move to
  0.2.0. Bifrost 0.15.1 reads these selectors in its dependency-pack
  activation, so the engine minimum does not change. The migration is to build
  with Go 1.26.0 or later.
- **Default activation (#327).** Nine packs lose `review_required` and keep
  their versions: `bifrost.typescript-stdlib` 7.0.2 and eight Node packs
  (buffer, child-process and runtime-values, JavaScript and TypeScript). Their
  model content is unchanged, but findings that depend on them can now appear
  without a `.bifrost/packs.json` entry. `bifrost.rust-stdlib` stays
  review-required.

`bifrost.python-stdlib-api-declarations` 0.6.0 and
`bifrost.python-security-sink-summaries` 0.5.0 add the `webbrowser` module
(#323). Source-only or staged, not native: the C# `System.Data` and
`System.Text.RegularExpressions` models (#319), the Node path, url and fs
models (#317), the CodeQL Rust standard-library summaries (#326) and the Rust
`std` module-function remodel in `bifrost.rust-std-sql-taint` (#329).

`rules/v0.11.0` is a minor release. It requires Bifrost 0.15.1 or later and
depends exactly on `packs/v0.11.0`. `bifrost.security` 2.3.0 adds eight
policies. Two C# taint policies are default-on:
`bifrost.security.csharp.regex-pattern-injection` (CVE-2019-0820) and
`bifrost.security.csharp.dataset-read-xml-external-location` (CVE-2020-1147).
Six are opt-in: `go.network-read-all-unbounded` (CVE-2022-30631),
`java.objectinputstream-read-without-filter` (CVE-2026-41586, typestate),
`python.process-input-to-urlopen`, `python.process-input-to-webbrowser-open`,
`javascript.process-input-to-fs-write-path` and
`javascript.process-input-to-legacy-url-parse`. The two C# and the two
JavaScript policies rely on source-only models, so without them the C#
policies report `not_run` and the JavaScript policies report an inconclusive
run with no findings. The Java policy reports every finding as possible and
its runs as inconclusive on 0.15.1 (bifrost-dev#10001). The Python policies
are opt-in because of bifrost-dev#9999 and #9991.

Severity changes (#330, #331) leave detection logic unchanged. Fifty-one
CodeQL-parity quality policies that upstream rates as recommendations move
from warning to note, so a gate that fails on warning no longer fails on
them. Ten that upstream rates as errors move from warning to error, so a gate
that fails on error now fails on them. The packs are
`bifrost.csharp-codeql-quality` 0.5.1 and `bifrost.java-codeql-quality`,
`bifrost.javascript-codeql-quality` and `bifrost.python-codeql-quality` 0.1.2.
The staged `bifrost.rust-codeql-security` catalogs (#326) enable nothing.
(`rules/v0.13.0` moves them out of the shipped rules root.)

The `packs/v0.10.0` and `rules/v0.10.0` notes follow.

`packs/v0.10.0` is a minor release. It adds two native packs,
`bifrost.go.stdlib.encoding-gob-declarations` and
`bifrost.go.stdlib.encoding-gob`. Their summaries leave `Decoder.Decode` and
`DecodeValue` unsummarized, because the semantic-model schema cannot express a
write into the argument (bifrost-dev#9907). `bifrost.go.stdlib.net` 2.1.0 adds
`net.Conn` and `net.Listener` interface summaries. The thirteen Go declaration
packs move to new minors that mark every declared callable
`callable_family_complete` (#213). It is the first packs release built by the
released 0.15.1 producer. Its `bifrost.external.java` production uses
semantic-model schema 22 instead of 21, so it needs Bifrost 0.15.1 or later.
The bundle keeps release index schema 4 and lists 64 packs.

`rules/v0.10.0` is a minor release. It requires Bifrost 0.15.1 or later and
depends exactly on `packs/v0.10.0`. It adds the new `bifrost.rust-generic`
0.1.0 pack (#243): four note-severity review prompts from public Rust bug
fixes, enabled by default. They match calls by name (`output`, `read_dir`,
`remove_file`, `sleep`/`try_recv` and `HOME`/`USERPROFILE` env reads), not by
proven standard-library identity, and need only `structural-match`.
`bifrost.security` 2.2.0 adds two opt-in policies. `bifrost.security.rust.cargo-ssh-git-host-key-unverified`
(CVE-2022-46176) uses the Rust toolchain dependency evidence that 0.15.1
introduced. No capability name covers that evidence, so it declares none, and
Bifrost 0.15.0 rejects it at validation. (Every released engine through
0.15.2 rejects it, and with it the whole catalog; `rules/v0.13.0` holds it out.)
`bifrost.security.go.gob-decode-network-input` (CVE-2024-34156) needs the
`packs/v0.10.0` gob and `net` models and 0.15.1's binding of calls through
model-declared interfaces. Its runs that reach `Decoder.Decode` are
inconclusive. The rules smoke test in `pack-release.yml` runs Bifrost 0.15.1.

The `rules/v0.9.1` notes follow. It was a patch release that changes only the
exact packs dependency, from `packs/v0.8.0` to `packs/v0.9.0`. Bifrost 0.15.1
no longer falls back to its embedded packs (bifrost-dev#4438), so the six packs
that only `packs/v0.9.0` ships reach online users only once a rules release
depends on it. Policies, IDs and consumer requirements are unchanged from
`rules/v0.9.0`, which already requires Bifrost 0.15.0, the version
`packs/v0.9.0` needs.

`packs/v0.9.0` (bifrost-dev#4438) is a minor release for two reasons. First, it adds six native packs: Lombok,
Getset, Scala case-class, Python process-inputs and the two Node
runtime-values packs. With them the native bundle contains all 46 packs that
Bifrost's legacy embedded registry provides, so offline installs and
`BIFROST_OPEN_PACKS_DISABLE` users can take every built-in pack from a packs
release. Second, it is the first packs release built by Bifrost 0.15.0: the
released, checksum-pinned `bifrost-semantic-pack` 0.15.0 binary, not a source
build. Its output tightens what a consumer must read. The bundle uses release
index schema 4, and the generated productions use semantic-model schema 19
(`bifrost.external.java`: 21) instead of 17. An engine that reads only index
schema 3 skips this release during selection, so use Bifrost 0.15.0 or later.
Every other job and recipe is unchanged from 0.8.0. The
[generation notes](generation.md#legacy-built-in-packs) describe the six jobs.

`rules/v0.8.0` and `rules/v0.9.0` keep their exact dependency on
`packs/v0.8.0`, so normal acquisition through those rules releases selects
0.8.0, without the six packs. `rules/v0.9.1` moves that dependency.

The 0.8.0 release notes follow. They were prepared as `packs/v0.8.0` and
`rules/v0.8.0` (bifrost-dev#4438). `packs/v0.8.0` is a minor release: it adds
36 native packs that Bifrost previously supplied only through its embedded built-in
registry, so online runs that pin a packs release no longer lose them. The
[generation notes](generation.md#legacy-built-in-packs) list them and the six
built-in packs it kept source-only because its 0.14.0 producer could not
measure rules-only or runtime-value packs. It was published first.

`rules/v0.8.0` requires Bifrost 0.15.0 or later. A consumer engine older than
0.15.0 rejects the release at admission. It was prepared as the patch
`rules/v0.7.1`, which changed only the exact packs dependency to 0.8.0. It was
published as a minor release for two reasons. First, five existing policies now declare
a capability that only Bifrost 0.15.0 advertises (bifrost-dev#8117), so they
require more of a consumer. Second, the C# and security packs gained policies
after `rules/v0.7.0` was tagged.

### Precise capabilities from Bifrost 0.15.0

Bifrost 0.15.0 (build `09a2503c5f7ced1630a9e3c445ead53dfc5925e8`) is the first
release to advertise `resolved-value`, `field-write-value`,
`configuration-absence` and `configuration-code`. Before it, a policy that
used the `(resolved-value ...)` RQL operator could not declare that capability
without being rejected, so it listed only `exact-call-target`.

| Policy | Pack version | Before | Now |
| --- | --- | --- | --- |
| `bifrost.csharp-codeql-quality.call-to-obsolete-method` | 0.4.0 | `exact-call-target` | `exact-call-target`, `resolved-value` |
| `bifrost.csharp-codeql-quality.console-output` | 0.4.0 | `exact-call-target` | `exact-call-target`, `resolved-value` |
| `bifrost.csharp-codeql-quality.use-of-file-upload` | 0.4.0 | `exact-call-target` | `resolved-value` |
| `bifrost.security.csharp.xmldocument-url-resolver` | 2.0.0 | `exact-call-target` | `exact-call-target`, `resolved-value` |
| `bifrost.security.python.insecure-protocol` | 2.0.0 | `exact-call-target` | `exact-call-target`, `resolved-value` |

Each policy's other capabilities are unchanged. `use-of-file-upload` resolves
no call targets, so it no longer lists `exact-call-target`. The other four also
use `call-sites-to` or `resolved-call`, so they keep it. No public policy uses
`field-write-value`, `configuration-absence` or `configuration-code`. The
public configuration rules use only the operators behind `configuration-facts`,
so they keep that name. Policy sources and IDs are unchanged. The
[0.15.0 capability check](qualification/v0150-precise-capabilities.md) records
the engine and the focused outcomes.

The pack bumps follow the consumer-contract rule in
[release versioning](release-versioning.md): a stricter required capability is
a minor bump before 1.0 (`bifrost.csharp-codeql-quality` 0.3.0 → 0.4.0) and a
major bump after it (`bifrost.security` 1.4.1 → 2.0.0). The rules release CI
smoke test now uses the checksum-pinned Linux v0.15.0 binary instead of v0.14.2.

### C# CodeQL ports and Rust security policies for rules 0.9.0

Bifrost 0.15.0 adds C# `comparison`, `binary_expression` and `lock` rows, and
local and parameter reference bindings (bifrost-dev#8308). These made five
CodeQL C# queries expressible. `rules/v0.8.0` was already tagged without them,
so they ship in the minor release `rules/v0.9.0`, and the new policies bump
`bifrost.csharp-codeql-quality` from 0.4.0 to 0.5.0. Like 0.8.0, the release
requires Bifrost 0.15.0 and depends exactly on `packs/v0.8.0`:

| Policy | CodeQL query |
| --- | --- |
| `incomplete-parity-check` | `Likely Bugs/BadCheckOdd.ql` |
| `class-name-comparison` | `Bad Practices/ErroneousClassCompare.ql` |
| `empty-lock-statement` | `Likely Bugs/Statements/EmptyLockStatement.ql` |
| `self-assignment` | `Likely Bugs/SelfAssignment.ql`, locals and parameters only |
| `calls-unmanaged-code` | `Bad Practices/CallsUnmanagedCode.ql` |

`recursive-equals-call` now selects the calls an `Equals` body makes
(bifrost-packs#149), instead of the calls that reach it. Each fixture README
records CodeQL parity, the 0.15.0 run and the known limits.

Pack 0.5.0 also carries bifrost-packs#207. That PR adds `lock-this`,
`nested-if-statements` and `misleading-indentation`, and corrects
`rethrown-exception-variable` and `static-array` against CodeQL's tests.

These queries stay blocked on 0.15.0. StringBuilderInLoop needs a loop-body
entry point. EmptyInterface needs an
interface declaration kind. ConfusingMethodNames needs case folding.
ComplexCondition needs a transitive parent relation. NullArgumentToEquals now
binds in the engine, but the BCL model does not yet declare
`System.Object.Equals(object)`.

`bifrost.security` 2.1.0 adds two opt-in Rust policies (bifrost-packs#113),
so `rules/v0.9.0` carries them too:

| Policy | What it reports |
| --- | --- |
| `rust.unsound-send-sync-impl` (CWE-362) | An `unsafe impl Send` or `Sync` whose stored parameters lack the needed bound |
| `rust.callback-after-invalid-state` (CWE-908, CWE-457, CWE-415) | Caller-supplied code dominated by `set_len`, `assume_init` or a similar invalid-state API, as a panic-safety review warning |

Both declare only capabilities that Bifrost 0.15.0 advertises. The callback
policy matches APIs by name, so it is a review heuristic, and it does not match
unqualified imported pointer APIs (bifrost-dev#6247).

The 0.7.0 release notes follow.

`packs/v0.7.0` is a minor release. `bifrost.python-performance-summaries`
1.1.0 activates on `cpython >=3.10.0, <3.15.0` instead of exactly 3.13.5.
Bifrost derives the toolchain from the `requires-python` lower bound, so the
exact pin left ordinary projects without the reviewed effects, and the Python
performance loop arms stayed structured-open. The summaries, IDs, provenance
and notice are unchanged. Every other job and recipe and the 0.14.0 generator
are unchanged. The C# BCL and System.Web declaration models added since 0.6.1
remain source-only.

`rules/v0.7.0` is a minor release. It adds ten C# CodeQL ports
(`bifrost.csharp-codeql-quality` 0.3.0) and restores the `requests.get` and
`requests.post` name arm of `bifrost.performance.network-call-in-loop`
(`bifrost.code-smells` 4.0.1), whose effect-proven arm alone reported a
complete run with no findings for calls into workspace wrappers. It depends
exactly on `packs/v0.7.0`, which was published first.

Open limits stay explicit: a workspace that passes `sys.modules` to a call
leaves every reviewed standard-library summary unproven (BrokkAi/bifrost-dev#8107),
projects below CPython 3.10 activate no Python standard-library model, and
`json` and `re` performance effects are not native.

The [v0.14.2 release checks](qualification/v0142-public-release.md) record
the previous releases' identities and the exact engine profile's acceptance of
packs 0.6.1.

The original preparation plan remains below as historical context. It records
the planned order before `packs/v0.6.1` was published; its unreleased
`rules/v0.5.2` follow-up is superseded as described above.

## Previous release preparation

Published `packs/v0.6.0`, `rules/v0.5.0`, `packs/v0.5.0`, `rules/v0.4.0`,
`packs/v0.4.0`, `rules/v0.3.1`, `packs/v0.3.0` and `rules/v0.2.1` remain
immutable. Bifrost v0.14.0 rejects
`packs/v0.4.0` because its generated productions use semantic-model schema 16,
not the current schema 17. Their artifact integrity does not establish consumer
behavior or complete analysis. Earlier published streams, including
`packs/v0.2.1` and `rules/v0.1.4`, remain immutable as well.

The proposed patch `rules/v0.5.1` keeps the 238 policy source files, their IDs
and the exact dependency on `bifrost.public.packs@0.6.0`. Twenty-seven
policies in the C#, Java, JavaScript, Python and security packs (each bumped
one patch version) stop requiring synonym capability names that engines
advertised only for compatibility (bifrost-packs#109). Each synonym becomes the
canonical name it stood for, or is dropped when another listed capability
already covers what the policy uses:

| Synonym | Replacement |
| --- | --- |
| `control-flow` | `semantic-control-flow` (JavaScript `control-relations`); `python-cfg` (Python rule steps) |
| `type-hierarchy`, `exception-hierarchy` | `python-class-hierarchy` (Python); dropped for C#, whose caught-type relation belongs to `failure-handler-state` |
| `binding-resolution` | `lexical-environment` |
| `literal-value-matching`, `python-syntax-diagnostics` | dropped; `structural-match` covers value and node-kind matching |
| `expression-kind-facts`, `member-resolution`, `generic-type-facts` | dropped; `language-rule-facts` or `structural-match` covers them |
| `local-value-flow` | dropped; `python-cfg` or `python-call-relations` covers it |
| `exact-value-identity` | dropped; `exact-call-target`, `actual-to-formal-binding` and `semantic-model-provenance` cover it |

Every replacement is advertised by Bifrost v0.14.0, so no policy asks more of
a consumer and admission there is unchanged; an engine that stops advertising
the synonyms keeps admitting these policies. `bifrost.cpp-jsf.av-rule-159`
(`bifrost.cpp-jsf` 0.1.1) now selects the unary member `operator&`, which has
no declared parameters because the implicit object is not one, instead of the
binary member `operator&`. This restores the policy's stated unary address-of
scope and changes its findings; free-function overloads remain out of its
scope.

The published `packs/v0.6.0` is a minor successor to
`packs/v0.5.0`. Its native recipe adds one authored job,
`bifrost.python-performance-summaries` 1.0.0: reviewed CPython 3.13.5 declared
performance effects that the Python arms of the `bifrost.performance` loop
policies read. The pinned producer requires a complete pack envelope around
complete summaries, so the envelope is complete, and one-argument
`pickle.dumps(obj)` and `pickle.loads(data)` summaries sit beside the
full-signature ones because the engine matches summaries by call arity. The
source catalog also extends the CPython 3.13.5 runtime-base model with
`unittest.TestCase`, `MutableMapping` and `threading.Thread` ancestry and adds
declared effects to the CPython golden and Python security-sink summary
sources; the recipe does not select those, so they are not native additions.
Every other job and recipe, and the generator, are unchanged from 0.5.0. The
stream delivers eight reviewed direct result-use model families, two Go
standard-library `os` model outputs, `bifrost.php-builtin` (854 rejects and
partial completeness in a local generation, as in 0.5.0; the CI generation
report remains the release record) and the new performance model, and
preserves the full generated bundle, including schema-8 and schema-17 content.
No complete PHP runtime coverage is claimed (see the
[PHP pack notes](../semantic-packs/php/README.md)).

The recipe uses public generator-only source
`c11a13ffa03ebea154f587b899954e412b5b871e`, version `0.14.0`, with Rust
`1.99.1`. `native-generation.json` pins its source archive and Cargo.lock; the
build receipt must pin the actual generator executable. This source preparation
is not a qualified or published engine release.

Generated schema-8 native content declares actual schema and toolchain
compatibility. The producer rejects an inner engine-version requirement instead
of stripping it; historical schemas retain their original requirements. The
publication guard independently checks the generated payload. Compatibility
neither implies complete analysis in a particular run nor qualifies behavior.

The published minor `rules/v0.5.0` keeps the 238 policy source files and their
IDs and changes the consumer requirements of twenty existing policies. The
Python arms of the ten `bifrost.performance` loop policies now report a call
only when a reviewed model declares that exact operation's effect, so they
require `exact-call-target`, `semantic-model-declared-effects` and
`exhaustive-effect-coverage` (`bifrost.code-smells` 4.0.0); a call with no
exact model stays structured-open instead of matching by name. With Bifrost
0.14.0 and `packs/v0.6.0`, `time.sleep`, `subprocess.run`, `pickle.dumps(obj)`
and `pickle.loads(data)` resolve to declared effects. `json.dumps`,
`json.loads` and `re.compile` stay open because their effects live in source
models that no native recipe delivers, and `list.sort`, buffered reads,
`sqlite3.Cursor.execute` and `HTTPConnection.request` stay open because 0.14.0
does not resolve those calls to an exact target. The ten
`bifrost.effects` selected-boundary policies import their declaration selection
from `.bifrost/effect-boundaries/<language>-network-io.rqlp`, require
`declaration-selection-imports` and are opt-in (`bifrost.effects` 2.0.0): a host
supplies that document and selects them by ID. The release depends exactly on
`bifrost.public.packs@0.6.0`. The retired Go race analysis remains excluded.
Keep separate integrity, compatibility, completeness and runtime behavior
evidence; none of these metadata changes qualify an engine candidate.
The narrow dynamic-evaluation smoke does not qualify the entire policy set.

## Legacy baseline

Historical generator and release records are retained separately from the next
stream's pins.

The published `packs/v0.2.0` release contains 8 native model entries using
schema 8 from public
Bifrost tooling version `0.13.0` at source
`948f6700d2e668ee830aa42abf7ed4151d5bf560`. Its historical source archive, lockfile, Rust toolchain and build receipt
retain their recorded pins; the current generation config selects the successor.
Its source archive pins the authored inputs present at commit
`8711584116169d94475cc8dd4a18caebd5a9e8e4`; it does not contain the later Go,
Rust, Python, or expanded typeshed additions. Its native integrity is separate
from consumer behavior, which remains pending;
inspect actual schemas in the exact archive.

Concurrent legacy releases `rules/v0.1.1` and `packs/v0.1.1` were published
from `28babf267ce4602549588082d5801d78ba549edf`. They retain contract schema 1,
engine range `>=0.12.0, <0.12.1`, and pending qualification. Their manifests and
assets remain immutable. The `rules/v0.1.3` release remains the historical
105-rule, 113-content stream; the published `rules/v0.1.4` release also remains immutable.

The historical native-publication-blocker.json remains attributed to the earlier
public 0.12.0 generator and its eight gated descriptors.

The legacy `rules/v0.1.0` stream contains the exact 49 policies (four native
catalogs) from public Bifrost `v0.11.5`, commit
`4ec4489e850b809c9cc7750e4c450c7560c45de0`. The repository's larger policy
copy remains available for authoring. The legacy `packs/v0.1.0` archive is the
upstream `bifrost-semantic-packs-v0.11.5.tar.gz` (SHA-256
`d16f94892ddd01cf9e1a2e77f4bda48fe09720f9b3bab7d1b41efd6413ebb3b1).
It preserves authored pack versions, generated production versions, and
`partial` completeness. Its release metadata uses the exact legacy engine range
`>=0.11.5, <0.11.6` and legacy qualification rules. Those values and semantics
remain unchanged for v1 manifests.

For new pack artifacts, `semantic_model_read` and `release_index` are the
relevant release-schema axes; the manifest records the exact values found in the
generated content when known. Do not fill in unknown future schema values from
the generator version. Per-content completeness remains explicit, including
`partial`.

The existing release baseline remains available for historical baseline builds and
continues to pin source commits, policy files, and the native archive checksum.
The current rules stream is selected from the content lock; release-building
joins the `content-lock.json` header and its `content-lock/` shards into the
single-file lock, computes its aggregate, and verifies its locked bytes and
archive contents. The archived `content-lock.json` keeps the single-file format,
and `content_origin.lock_sha256` is the digest of that joined lock, so sharding
the authoring lock changes no archive bytes and needs no stream version bump.
Contributors regenerate shards with `scripts/content.py lock`; see
[Locking content](../README.md#locking-content). Manual dispatch stages raw
generation evidence. A stream tag can publish after the exact dependency and
verified-integrity checks; schema-2 behavior may remain pending or limited.
Consumer capability and behavior proof remains required before default
selection or a consumer cutover.

See [the shared contract](../release-contract/README.md) for schema 1 and 2
selection semantics, and [generation](generation.md) for the generator pin,
integrity evidence, and behavioral limits.

Smoke evidence is also retained in `smoke-evidence.zip`, including exact zero-byte logs that GitHub cannot accept as standalone release assets. The ZIP has stable member ordering, timestamps, and permissions. The `rules/v0.1.2` publication attempt passed packaging and dependency verification but failed uploading an empty log; it has no published release.
