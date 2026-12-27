# Public C# and Rust CodeQL security fixtures

The C# fixtures exercise the five public BCL-backed injection policies. The Rust fixture covers the non-HTTPS URL literal rule, which classifies string values structurally and requires no third-party semantic models.

`signedxml-embedded-key-trust` is not a CodeQL port. It qualifies the
version-independent part of the .NET CVE lead BrokkAi/bifrost-packs#154 against
the reviewed `bifrost.dotnet.security-cryptography-xml-csharp` model.

`xmldocument-url-resolver` is not a CodeQL port either. It qualifies the
XmlDocument part of the stdlib candidate
`dotnet-xmlreader-external-dtd-resolution` against the reviewed
`bifrost.dotnet.system-xml-csharp` model.

`regex-pattern-injection` and `dataset-read-xml-external-location` are not
CodeQL ports. They qualify the version-independent parts of the .NET CVE leads
BrokkAi/bifrost-packs#263 (CVE-2019-0820) and #262 (CVE-2020-1147) against the
reviewed `bifrost.dotnet.system-text-regularexpressions-csharp` and
`bifrost.dotnet.system-data-csharp` models.

`go-gob-decode-network-input` is not a CodeQL port. It qualifies the
version-independent part of the Go CVE lead BrokkAi/bifrost-packs#192 against
the reviewed `bifrost.go.stdlib.net` and `bifrost.go.stdlib.encoding-gob`
models.

`go-network-read-all-unbounded` is not a CodeQL port either. It qualifies the
version-independent part of the Go CVE lead BrokkAi/bifrost-packs#252 against
the reviewed `bifrost.go.stdlib.net`, `bifrost.go.stdlib.compress-gzip` and
`bifrost.go.stdlib.io` models.

`java-objectinputstream-read-without-filter` is not a CodeQL port. It
qualifies the version-independent part of the Java CVE lead
BrokkAi/bifrost-packs#301 (CVE-2026-41586) against the generated JDK members
for `java.io.ObjectInputStream`. On Bifrost 0.16.0 every run is inconclusive
and every finding is `possible`; see its `README.md`.

`python-http-client-tls-verification` is not a CodeQL port. It qualifies the
version-independent part of the Python HTTP-client lead BrokkAi/bifrost-packs#427
(CWE-295): four opt-in rules, one each for requests, httpx, aiohttp and urllib3,
against the reviewed declarations in `semantic-packs/python/http-client/`.

`python-aiohttp-redirect-credential-forwarding` qualifies BrokkAi/bifrost-packs#424
(CVE-2026-34518, CVE-2026-47265, CVE-2026-54276) on Bifrost 0.16.0 and 0.17.0:
an aiohttp call that sends a cookie, a proxy credential or a digest credential
to a redirect's new origin, on a pinned aiohttp release that does so (opt-in).
It needs the four aiohttp version-range packs. See its `README.md`.

The Rust SAST fixtures cover unsafe marker impl bounds and caller-supplied calls after invalid-state APIs. Their isolated positive and near-miss crates are fresh public sources. See each `expectations.json` and `scripts/rust-sast-gate.py`. All 37 cases pass on public Bifrost 0.15.0; see `docs/qualification/rust-sast.json`.

`cargo-ssh-git-host-key-unverified` qualifies the Rust CVE lead
BrokkAi/bifrost-packs#60 (CVE-2022-46176). It needs Bifrost 0.15.3, which
accepts its empty `required_capabilities` list, Cargo and `rust-toolchain`
dependency evidence and TOML configuration facts, and no semantic models. Its
16 cases include four where the toolchain or lockfile is unknown, and those
must stay inconclusive. See its `README.md` and
`docs/qualification/rust-cargo-ssh-git.json`.

`python-process-input-to-urlopen` and `python-process-input-to-webbrowser-open`
are not CodeQL ports. They qualify the version-independent parts of the Python
CVE leads BrokkAi/bifrost-packs#270 and #272 against the reviewed
`bifrost.python-process-inputs`, `bifrost.python-stdlib-api-declarations` and
`bifrost.python-security-sink-summaries` models.

`python-process-input-to-venv-create` is not a CodeQL port either. It
qualifies the version-independent part of the Python CVE lead
BrokkAi/bifrost-packs#355 (CVE-2024-9287) against the same reviewed models,
which now declare and summarize `venv.create`.

`csharp-webassembly-debugging-affected-version` is not a CodeQL port. It
qualifies the affected-version part of the .NET CVE lead
BrokkAi/bifrost-packs#167 (CVE-2026-96230) against the new
`bifrost.dotnet.aspnetcore-webassembly-server-csharp` and
`bifrost.dotnet.aspnetcore-hosting-csharp` models. The version gate comes from
restored NuGet evidence.

`ruby-network-xml-to-rexml`, `ruby-network-input-to-net-imap` and
`ruby-network-input-to-gem-installer` qualify the Ruby CVE leads
BrokkAi/bifrost-packs#363 and #364 (rexml), #368 and #369 (net-imap), and the
version-independent install part of #286 (RubyGems) against the new
`bifrost.ruby.rexml`, `bifrost.ruby.net-imap` and
`bifrost.ruby.rubygems-installer` models and the reviewed
`bifrost.web-network-ruby` source. The rexml and net-imap gates come from
Gemfile.lock. All of these cases run on Bifrost 0.15.2.

`javascript-process-input-to-fs-path`,
`javascript-process-input-to-child-process-command` and
`javascript-process-input-to-vm-code` qualify the path-traversal,
command-injection and code-injection parts of the Node core lead
BrokkAi/bifrost-packs#393 on Bifrost 0.15.3. Each has a positive and near-miss
workspace and an `incomplete/` workspace that must stay inconclusive. The
command fixture also has an `uncovered/` workspace for `execFile` with an
argument array, which runs no shell and is not a sink. See each `README.md`.

`javascript-process-input-to-lodash-template-source` and
`javascript-process-input-to-lodash-property-path` qualify the lodash leads
BrokkAi/bifrost-packs#465 and #466 on Bifrost 0.16.0 and 0.17.0. Each has
`affected-4-17-15`, `middle-4-17-20` and `fixed-4-17-21` workspaces with a
`package-lock.json`, an `unlocked` workspace with none (0 findings, not clean)
and a `per-method` workspace for the unmodeled `lodash/<method>` modules. The
property-path finding names the sink of the locked lodash's range.
`javascript-process-input-to-lodash-template-variable` qualifies the #465
options case: `options.variable` on lodash 4.6.0 to 4.17.20, through a field
sink port, with `affected-4-17-15`, `affected-4-17-20`, `fixed-4-17-21` and
`unlocked` workspaces. See each `README.md`.

`javascript-jsonwebtoken-verify-algorithms-not-pinned` qualifies the
configuration part of BrokkAi/bifrost-packs#472 (jsonwebtoken `verify` with no
`algorithms`, or with `"none"`) on Bifrost 0.16.0 and 0.17.0, with
`jsonwebtoken-8-5-1` (affected), `jsonwebtoken-9-0-2` (fixed: only `"none"` is
reported) and `unlocked` (no lockfile: 0 findings, not clean) workspaces in
JavaScript and TypeScript.

`python-process-input-to-pickle-loaders` qualifies the three
BrokkAi/bifrost-packs#446 rules (an `os.environ` or `sys.argv` path loaded by
`joblib.load`, `pandas.read_pickle` or `numpy.load` with pickle allowed) on
Bifrost 0.16.0 and 0.17.0, with `legacy-pins`, `current-pins` and `unpinned`
workspaces. See its `README.md`.

`python-urllib3-303-redirect-body` qualifies BrokkAi/bifrost-packs#749
(CVE-2023-45803: urllib3 before 1.26.18 and 2.0.7 sends the request body to the
target of a 303 redirect) for both urllib3 rules on Bifrost 0.16.0 and 0.17.0,
with `affected-1-26-17`, `affected-2-0-6`, `fixed-1-26-18`, `fixed-2-0-7` and
`unpinned` workspaces. See its `README.md`.

`python-requests-proxy-credentials-redirect` qualifies
BrokkAi/bifrost-packs#751 (CVE-2023-32681: requests before 2.31.0 sends an
authenticated proxy's `Proxy-Authorization` header to an HTTPS redirect target)
on Bifrost 0.16.0 and 0.17.0, with `affected-2-28-2`, `uv-lock-2-30-0`
(`uv.lock`), `fixed-2-31-0` and `unpinned` workspaces. See its `README.md`.

`python-aiohttp-static-follow-symlinks` qualifies the aiohttp configuration
variant of BrokkAi/bifrost-packs#440 (CVE-2024-23334: a static route with
`follow_symlinks` on aiohttp before 3.9.2) on Bifrost 0.16.0 and 0.17.0, with
`affected-3-9-1`, `poetry-lock-3-8-6`, `fixed-3-9-2` and `unpinned` workspaces.
See its `README.md`.
`python-process-input-to-aiohttp-cookie-jar-load` qualifies the caller variant
of BrokkAi/bifrost-packs#441 (an `os.environ` or `sys.argv` path unpickled by
aiohttp `CookieJar.load`) on Bifrost 0.16.0 and 0.17.0, with `affected-3-13-3`,
`affected-3-7-4` (`uv.lock`), `fixed-3-14-0` and `unpinned` workspaces. See its
`README.md`.

`javascript-process-input-to-tar-extract-file` qualifies the caller variant of
BrokkAi/bifrost-packs#483 (a `process.argv` archive path as node-tar
`options.file`) on Bifrost 0.16.0 and 0.17.0, with `affected-6-1-0`,
`affected-7-5-24`, `current-8-1-9` (reported only with `preservePaths`) and
`unlocked` workspaces. See its `README.md`.

`javascript-process-input-to-axios-undici-url` qualifies the
version-independent part of BrokkAi/bifrost-packs#478 (axios and undici request
URLs) on Bifrost 0.16.0 and 0.17.0, with `axios-1-7-9`, `axios-0-26-1` and
`undici-6-21-0` workspaces, a `direct-call` one for the `axios(url)` and
`axios.create()` forms that bind to no model, and an `unlocked` one with no
lockfile (0 findings, not clean).

`javascript-process-input-to-template-engine-source` qualifies
BrokkAi/bifrost-packs#470 (Handlebars and ejs template text) on Bifrost 0.16.0
and 0.17.0, with `handlebars-4-7-8` (affected), `handlebars-4-7-10` (fixed,
0 findings), `ejs-3-1-10` and `ejs-7-0-2` (ESM)
workspaces and an `unlocked` one with no lockfile (0 findings, not clean).

`javascript-file-content-to-unbounded-decompression` qualifies the
version-independent part of BrokkAi/bifrost-packs#291 (CVE-2024-22025) on
Bifrost 0.15.4: an `fs.readFileSync` buffer that reaches a `zlib`
convenience method called without options, which has no `maxOutputLength`
limit. It needs the new source-only `bifrost.node-zlib-javascript-*` packs.
It has `incomplete/` and `uncovered/` workspaces. See its `README.md`.

`javascript-process-input-to-fetch-url` qualifies the global `fetch` part of
BrokkAi/bifrost-packs#478 (CVE-2025-27152) on Bifrost 0.15.4: a
`process.argv` value that reaches the URL of `fetch(input)` or
`fetch(input, init)`. The one-argument form needs
`bifrost.web-network-javascript` 1.1.0. It has `incomplete/` and `inline/`
workspaces. See its `README.md`.

`php-request-input-to-proc-open-command` qualifies the version- and
OS-independent part of BrokkAi/bifrost-packs#311 (CVE-2024-1874). It needs a
`bifrost.php-builtin` pack generated by `bifrost-semantic-pack` 0.15.2 or
later and the reviewed `bifrost.php-process-summaries`. See its `README.md`.

`php-request-xml-external-entities` qualifies the runtime-version-independent
part of BrokkAi/bifrost-packs#310 (CVE-2023-3823) on Bifrost 0.16.0: request XML
parsed with `LIBXML_NOENT` or an external-DTD flag. It needs
`bifrost.php-builtin` 2026.12.13 or later, which adds the XML extensions, and
the reviewed `bifrost.php-xml-summaries`. It has `possible-` and `unknown-`
workspaces. See its `README.md`.

`php-request-url-to-xml-loader` qualifies the runtime-version-independent part
of BrokkAi/bifrost-packs#316 (CVE-2025-1219) on Bifrost 0.16.0: a request value
that chooses the file or URL an XML loader opens. It has the same model needs as
`php-request-xml-external-entities`, and `possible-` and `unknown-` workspaces.
See its `README.md`.

`php-request-url-to-stream-open` qualifies the runtime-version-independent part
of BrokkAi/bifrost-packs#309 (CVE-2024-5458) on Bifrost 0.16.0: a request value
that chooses the URL or file that `file_get_contents` or `fopen` opens, also
after `FILTER_VALIDATE_URL`. It needs `bifrost.php-builtin` 2026.12.14 or later,
which adds `filter_var`, and the reviewed `bifrost.php-network-summaries` and
`bifrost.php-xml-summaries`. See its `README.md`.

`php-request-host-to-socket` qualifies the runtime-version-independent part of
BrokkAi/bifrost-packs#314 (CVE-2025-1220) on Bifrost 0.16.0: a request value that
chooses the host of `fsockopen` or `stream_socket_client`, also after a
comparison of its `parse_url` result. It needs the reviewed
`bifrost.php-network-summaries`. See its `README.md`.

`php-request-value-to-include-path` qualifies BrokkAi/bifrost-packs#505 on
Bifrost 0.16.0 and 0.17.0: a request value that chooses the file of `include`,
`include_once`, `require` or `require_once`. The sink is the value inside the
include operand, because the construct is not a call. See its `README.md`.

`php-request-value-to-file-path` qualifies BrokkAi/bifrost-packs#514 on Bifrost
0.16.0 and 0.17.0: a request value or an uploaded file's `full_path` that chooses the
path of `readfile`, `file`, `file_put_contents`, `unlink`, `copy`, `rename` or
`move_uploaded_file`. It needs the reviewed `bifrost.php-file-summaries` and the
PHP result-use pack. See its `README.md`.

`php-request-url-to-curl` qualifies BrokkAi/bifrost-packs#515 on Bifrost 0.16.0
and 0.17.0: a request value that chooses the URL of `curl_init`, `curl_setopt`
with `CURLOPT_URL`, `curl_setopt_array` or `get_headers`. It needs
`bifrost.php-builtin` 2026.12.15 or later, for the curl stubs, and
`bifrost.php-network-summaries` 0.3.0. See its `README.md`.

`php-unserialize-without-allowed-classes` qualifies BrokkAi/bifrost-packs#503 on
Bifrost 0.16.0: a call to the global `unserialize` that allows objects of every
class. It needs no semantic pack and has `unknown-` workspaces. See its
`README.md`.

`php-request-value-to-unserialize` qualifies BrokkAi/bifrost-packs#502,
`php-request-input-to-shell-command` #513 and
`php-request-value-chooses-callback` #522, on Bifrost 0.16.0: request values that
reach `unserialize`, a shell command, or the callback of functions such as
`call_user_func`. They need the native packs after `packs/v0.23.0` and have
`unknown-` workspaces. See the `README.md` of each.

`php-dynamic-code-evaluation` qualifies BrokkAi/bifrost-packs#506 on Bifrost
0.16.0: `eval` and the global `create_function` with code that is not constant.
It needs no semantic pack and has `unknown-` workspaces. See its `README.md`.

`php-curl-tls-verification-disabled` and `php-stream-tls-verification-disabled`
qualify BrokkAi/bifrost-packs#512 on Bifrost 0.16.0: a curl option or a stream
context option with a literal value that turns TLS certificate checks off. They
need no semantic pack and have `unknown-` workspaces. See their `README.md` files.

`php-single-pass-traversal-removal` qualifies BrokkAi/bifrost-packs#523 on Bifrost
0.16.0: a `str_replace`, `str_ireplace` or `preg_replace` that removes `../` once.
It needs no semantic pack and has `unknown-` workspaces. See its `README.md`.

`ruby-network-input-to-net-imap-host` qualifies BrokkAi/bifrost-packs#284
(CVE-2026-42245): a `Net::HTTP.get` body that chooses the server of
`Net::IMAP.new` on an affected net-imap. It needs Bifrost 0.15.3, which binds
keyword arguments to model members, and `bifrost.ruby.net-imap` 0.2.0 or later. See its
`README.md`.

`ruby-network-input-to-json-object-creation` qualifies BrokkAi/bifrost-packs#227
(CVE-2020-10663): a `Net::HTTP.get` body that reaches `JSON.load`,
`JSON.restore`, `JSON.unsafe_load`, or `JSON.parse` with `create_additions: true`.
It needs `bifrost.ruby.json` 0.2.0, which `packs/v0.26.0` delivers (#760). Each
case carries a copy until that release is published.
A `Gemfile.lock` on json 3.x leaves the calls unresolved, not reported. See its
`README.md`.

`python-flask-request-sources` and `python-django-request-sources` are for the
opt-in Flask and Django request-to-`urlopen` policies of bifrost-dev#14549.
They need the source-only packs in `semantic-packs/python/web-request/`, which
activate from lockfile or pinned-requirement `pkg:pypi` evidence on Bifrost 0.15.4
or later (bifrost-dev#14581). The stdlib `urlopen` sink also needs the open packs.
See each `README.md` for the results on the 0.15.4 release.

`python-flask-request-to-parse-qs` and `python-flask-request-to-decompress`
qualify the Python HTTP fix-history leads BrokkAi/bifrost-packs#436
(`parse_qs` without `max_num_fields`) and #435 (one-shot decompression with no
output bound) on Bifrost 0.15.4. They reuse the Flask request sources above and
need the source-only packs in `semantic-packs/python/untrusted-parsing/`. See
each `README.md`.

`python-predictable-temporary-path` qualifies the Python HTTP fix-history lead
BrokkAi/bifrost-packs#443 (requests CVE-2026-25645) on Bifrost 0.15.4. It needs
only the typeshed stdlib pack from the open bundle. See its `README.md`.

`python-incomplete-url-alias-sanitization` qualifies #663: a URL or host stored in
a local and then checked with an unanchored host literal (opt-in). It needs no
semantic model. See its `README.md`.

`python-flask-request-in-assert` qualifies BrokkAi/bifrost-packs#433 (aiohttp
CVE-2025-69227): a Flask request value that reaches an `assert` statement (opt-in).
It needs only the Flask and Werkzeug request packs. See its `README.md`.

`python-netloc-split-as-host` qualifies BrokkAi/bifrost-packs#425 (requests
CVE-2024-47081) on Bifrost 0.16.0: a host taken from the `netloc` of a parsed URL
by splitting at a colon (default). It needs no semantic pack and has an `unknown`
workspace. See its `README.md`.

`java-request-parameter-to-objectinputstream` qualifies BrokkAi/bifrost-packs#671
on Bifrost 0.16.0 and 0.17.0: request parameter bytes that reach
`ObjectInputStream.readObject()` (opt-in). It needs the servlet API and JDK shards
only. See its `README.md`.

`java-http-response-to-objectinputstream` qualifies BrokkAi/bifrost-packs#302
(CVE-2026-40859, JDK part) on Bifrost 0.16.0 and 0.17.0: an HTTP response body
that reaches `ObjectInputStream.readObject()` (opt-in). It needs the JDK shard
only. See its `README.md`.

`java-zip-entry-path-traversal` qualifies BrokkAi/bifrost-packs#303 on Bifrost
0.16.0 and 0.17.0: a ZIP entry name used as the path of a file write without a
containment check (zip slip, opt-in). It needs the JDK shard only. A write
whose constructor argument is a `new` expression or reads `File.separator` is
not tracked yet (bifrost-dev#21767). See its `README.md`.

`java-document-builder-factory-xxe` qualifies BrokkAi/bifrost-packs#306 on
Bifrost 0.16.0 and 0.17.0: a `DocumentBuilder` from a JDK `DocumentBuilderFactory`
that still resolves external entities (opt-in). It needs the JDK shard only.
Factories configured before `newDocumentBuilder()` are not tracked yet
(bifrost-dev#21755). See its `README.md`.

`java-request-parameter-to-ldap-filter` qualifies BrokkAi/bifrost-packs#27 and
#300 on Bifrost 0.16.0 and 0.17.0: a request parameter in the filter of a JNDI
`DirContext.search` call (opt-in). It needs the servlet API and JDK shards only.
See its `README.md`.

`java-request-parameter-to-jndi-lookup` qualifies BrokkAi/bifrost-packs#304
(CVE-2026-50632, JDK part) on Bifrost 0.16.0 and 0.17.0: a request parameter
used as a JNDI lookup name (opt-in). It needs the servlet API and JDK shards
only. See its `README.md`.

`java-request-parameter-to-processbuilder` qualifies BrokkAi/bifrost-packs#307
(CVE-2026-40047, JDK part) on Bifrost 0.16.0 and 0.17.0: request input in the
arguments of `ProcessBuilder(String...)` and `command(String...)` (opt-in). It
needs the servlet API and JDK shards only. See its `README.md`.

`java-servlet-parameter-to-jdbc` covers the `getParameter` source of
`servlet-parameter-to-jdbc` against the published `javax.servlet-api` 4.0.1 JAR
(BrokkAi/bifrost-packs#395). See its `README.md`.
