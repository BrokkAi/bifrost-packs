# Generation and qualification

Public semantic-pack sources and generation recipes are authored in this
repository. Bifrost owns the compiler, installer, catalog and activation code.
The engine copy remains for existing embedded sources and focused fixtures;
new public content belongs here. Storing authoring content does not select it
for a release or enable it in a scanner.

## Legacy built-in packs

The published `packs/v0.8.0` added 36 direct jobs after the twelve of
`packs/v0.7.0`, one for each public pack that Bifrost's legacy embedded
registry (`BIFROST_EMBEDDED_PACKS`) provides and the 0.7.0 bundle did not
ship (bifrost-dev#4438). These are the Go standard-library, concurrency and
testify packs, the Node `child_process` and Buffer packs, and the Python
os-command, security-sink and stdlib-api packs. Their authored models move
from schema 2 or 4 to the version-independent schema 8 by removing
`compatibility.bifrost`, as the Go `os` models did; shard payloads,
identities, provenance, licenses and completeness are unchanged. Each spec
names one or more representative lookups taken from the model's own
declarations or summaries, and pins the artifact URL to the migration commit.

The published `packs/v0.8.0` kept six built-in packs source-only: Lombok,
Getset, Scala case-class, Python process-inputs and the two Node runtime-values
packs. They carry only `rules` or `runtime_values` records. Their jobs, added
after 0.8.0, use the `rule` and `runtime_exposure` measurement lookups from
bifrost-dev#8324, which still require each lookup to resolve at least one
record. They need the Bifrost 0.15.0 generator pin below and its release index
schema 4. The published `packs/v0.9.0` ships them, built by the released
0.15.0 producer binary. Its bundle index lists 62 packs, including all 46
`pack_id` values under `crates/bifrost-semantic-packs/embedded/` on
bifrost-dev master, and records no rejects for the six.

The 13 Go declaration models among those jobs mark every function and
method member `callable_family_complete` (#213). Go has no overloading, so a
declared package function, or a method on its receiver type, is its whole
callable family. Without the flag, Bifrost 0.15.0 refuses a `resolved-call`
to `net.Dial`, `os.Open` or `sync.Mutex.Lock` as
`qualified-call-locator-partial`. Each pack takes a minor version, and its
spec pins the commit that made the change. Pack completeness stays
`partial`, because the packages are not fully enumerated. Fields, receivers,
identities and provenance are unchanged. The schema-2 errgroup and embed
declaration models are not jobs and are left as they were.

## Python web-request jobs

Five authored jobs deliver the reviewed Flask, Werkzeug and Django request-read
models from `semantic-packs/python/web-request/` (all 0.1.0, Apache-2.0). Their
shards activate on `pkg:pypi/flask`, `pkg:pypi/werkzeug` and `pkg:pypi/django`
version ranges, so they stay inactive until a workspace pins one of those
distributions and the engine is Bifrost 0.15.4 or later (bifrost-dev#14581). The
specs pin commit `b208ba26f90c74652eee6ace2418b5b75250f4d3`. `packs/v0.17.0` is
the first packs release that delivers them. The rules that use them,
`python.flask-request-to-urlopen` and `python.django-request-to-urlopen`, were
opt-in through `rules/v0.18.1` and run by default from `rules/v0.19.0`. A
default run needs an engine that reports a taint rule whose source identities
are absent as not run, not failed (bifrost-dev#15470, fixed by
bifrost-dev#15505). Bifrost 0.15.5 carries that fix: in a Python repository with
neither framework, both rules report `not_run` on 0.15.5 and `failed` on 0.15.4.
A rules release that runs them by default therefore needs Bifrost 0.15.5.

## Python HTTP-client, untrusted-parsing, Node zlib and fetch jobs

Eight authored jobs deliver packs that `packs/v0.17.0` shipped source-only.
All of them set `safety.review_required: false`.

| Jobs | Packs | Spec commit |
| --- | --- | --- |
| `python-httpx-declarations`, `python-aiohttp-declarations`, `python-urllib3-declarations` | `bifrost.python-{httpx,aiohttp,urllib3}-declarations` 0.1.0 (#493) | `03088bb6a8e0519b55bceab2d35be1ef0445da66` |
| `python-untrusted-parsing-declarations`, `python-untrusted-parsing-summaries` | `bifrost.python-untrusted-parsing-declarations` and `-summaries` 0.1.0 (#492) | `a60010e105d843765019f2e8a088e0531b66aaac` |
| `node-zlib-javascript-declarations`, `node-zlib-javascript-summaries` | `bifrost.node-zlib-javascript-declarations` and `-summaries` 0.1.0 (#486) | `507dfebabc0baded936250a5466159adf7a05839` |
| `web-network-javascript` | `bifrost.web-network-javascript` 1.1.0 | `c74a25cf1f0e53542c02d8bc644bf27a144232f1` |

The HTTP-client shards activate only on pinned `pkg:pypi/httpx`, `aiohttp` and
`urllib3` versions. The untrusted-parsing shards activate on CPython toolchains,
the summaries only on 3.13.5. The Node and fetch shards have no package or
toolchain condition. `bifrost.web-network-javascript` moves from schema 2 to the
version-independent schema 8 by removing `compatibility.bifrost`, as the legacy
built-in packs did; its shards, identities and version are unchanged.

Four source-only packs stay out:

- `bifrost.python-requests-declarations`: its two `Session.get` shards activate
  on narrower requests ranges than its shared shard. The 0.15.3 producer
  requires every shard of an authored model to repeat the spec's activation
  exactly, so the pack must be restructured before it can be a job.
- `bifrost.rust-core-logging` and its companion `bifrost.rust-std-io-write`:
  both are schema 44 (`target_independent`), which the 0.15.3 producer does not
  read. They become jobs with the 0.15.5 producer; see
  [Bifrost 0.15.5 producer and authoring pin](#bifrost-0155-producer-and-authoring-pin).
- `bifrost.node-fs-javascript-declarations` and `-summaries` set
  `review_required: true`; changing that flag needs an owner decision.

The rules that use these packs stay opt-in.

## Go gob jobs and net interface summaries

Two authored jobs follow the legacy set: `go-stdlib-encoding-gob-declarations`
and `go-stdlib-encoding-gob` (`bifrost.go.stdlib.encoding-gob-declarations` and
`bifrost.go.stdlib.encoding-gob`, both 0.1.0, BSD-3-Clause, go1.26.0
provenance). They declare `NewDecoder`, `NewEncoder`, `Register`,
`RegisterName` and the pointer-receiver `Decoder` and `Encoder` methods, each a
complete callable family. The summaries cover the same calls except
`Decoder.Decode` and `Decoder.DecodeValue`.
`bifrost.go.stdlib.net` moves to 2.1.0. It adds complete summaries for the
`net.Conn` and `net.Listener` members other than `Read` and `Write`, and those
summaries claim `covers_overrides`. On Bifrost 0.15.1 a call through a
model-declared interface closes only through such a summary (bifrost-dev#9053).
The specs pin commit `3745e66f03f8599337aa2d72b58c43611414d37e`, except the
gob summaries spec, which pins `9849718fe0945d4c77011b28616b8f3ad375ba05`.
`tests/test_go_gob_native_jobs.py` pins the jobs. The policy
`bifrost.security.go.gob-decode-network-input` depends on all four Go net and
gob packs.

The semantic-model schema has no transfer output for a write through a pointer
argument. A complete `Decode` summary with no transfers would claim that
decoding writes nothing into its argument, so `Decode` and `DecodeValue` stay
unmodeled. A `require-model` policy that sees a decode is therefore
inconclusive. A summary pack's `complete` envelope covers the summaries it
contains: Bifrost rejects complete summaries in a partial envelope
(`summary.completeness_exceeds_pack`).

## Go gzip and io jobs

Four authored jobs follow the gob jobs: `go-stdlib-compress-gzip`,
`go-stdlib-compress-gzip-declarations`, `go-stdlib-io` and
`go-stdlib-io-declarations` (`bifrost.go.stdlib.compress-gzip`,
`bifrost.go.stdlib.compress-gzip-declarations`, `bifrost.go.stdlib.io` and
`bifrost.go.stdlib.io-declarations`, all 0.1.0, BSD-3-Clause, go1.26.0
provenance). They declare `gzip.NewReader`, `Reader.Close`,
`Reader.Multistream`, `io.ReadAll`, `io.Copy` and `io.LimitReader`, each a
complete callable family. The summaries cover the same calls except `io.Copy`,
whose write into `dst` the schema cannot express, as with gob `Decode`. The
specs pin commit `65b68f55b537ab77b7ecd8569b0c838aac9be0ea`.
`tests/test_go_read_all_native_jobs.py` pins the jobs. The policy
`bifrost.security.go.network-read-all-unbounded` depends on the Go net, gzip
and io packs. The io declarations pack does not yet declare the `io.Reader`
family of interfaces that #209 asks for.

## Go struct field declarations

`bifrost.go.stdlib.net-http-declarations` 3.3.0 and
`bifrost.go.stdlib.net-url-declarations` 3.2.0 declare every exported field of
`http.Request`, `http.Response` and `url.URL` in Go 1.26.0. Before this, `Request` had
only `FormValue` and `URL` had only `Scheme`: the models were written by hand for one
rule at a time and no check compared a declared struct with its Go source. The new job
`go-stdlib-crypto-tls-declarations` (`bifrost.go.stdlib.crypto-tls-declarations` 0.1.0)
does the same for `tls.Config` and `tls.ConnectionState`. The HTTP pack also declares
`http.Header` with its methods, and `Request.Context`, `WithContext` and `Clone`.

Members that Go added after a pack's floor are in later shards, which the specs pin
with `shard_activation_pins`; see `semantic-packs/go/go-stdlib-floor-applicability.md`.
The specs pin commit `1767db2d39f9aad1b7b86279b0a2a111a2c9face`.
`tests/test_go_struct_field_declarations.py` pins the field lists.

On released Bifrost 0.17.3, keys in struct literals such as
`&tls.Config{InsecureSkipVerify: true}` and `&http.Request{Header: h}` now resolve to
one exact member, and `h.Get` on an `http.Header` parameter resolves to
`net/http.Header.Get`; both were open before. These limits are in the engine and do not
change:

- `state-events-of` still reports `field_memory/unknown/ExactFieldLayout` for
  `req.Host = x` and `req.Header.Get(...)`. Go lowering emits that gap for every
  imported field, and flow state does not read the declarations.
- The receiver in `req.Header.Get(...)` is still unproven, because it is a field read.

Structs that these packs declare without all their exported fields:
`os/exec.ExitError` (`Stderr` and the embedded `*os.ProcessState`) and
`compress/gzip.Reader` (the embedded `Header`). `http.Client`, `Server`, `Transport` and
`Cookie`, `exec.Cmd`, `os.PathError`, `io.LimitedReader`, `sql.DBStats` and the `sql.Null*`
types, and the `encoding/json` error types are not declared at all.

## Python performance summaries 1.2.0

`bifrost.python-performance-summaries` 1.2.0 (#168) adds declared effects for
`json.loads` (parsing), `json.dumps` (serialization) and `re.compile` (regex
compile), and fills the `pickle.loads` and `pickle.dumps` call arities that 1.1.0
skipped. Before it, a loop that called one of them made `parsing-in-loop`,
`serialization-in-loop` or `regex-compile-in-loop` inconclusive
(`CalleeUnmodeled`), because those effects were only in the golden-core and
3.13.5-only security-sink models, which the native release does not ship to
other interpreters.

Bifrost binds a Python summary on owner, member and the call site's argument
count, and a target's path and symbol must be unique. So each supported call
arity has its own summary, named after the stub's leading parameters, for
example `json.loads(s, *, cls)` for any one-keyword call. Arities run from the
leading positional parameters through every named keyword in the pinned
typeshed stub (`json.loads` 1 to 7, `json.dumps` 1 to 10, `re.compile` 1 and 2,
`pickle.loads` 1 to 5, `pickle.dumps` 1 to 4). A call with extra `**kwds`
beyond those stays unmodeled and open. The identities are unchanged across
CPython 3.10 to 3.14 in that stub (`json.loads` gains `array_hook` only in
3.15). On a 3.13.5 workspace the security-sink pack's `re.compile(pattern,
flags)` summary is active too, and the run stays complete.
Taint rules read these summaries too. A `complete` summary with no transfers
claims that nothing reaches the return value, and that cut the flow in
`urlopen(json.loads(sys.argv[1]))`, reporting it clean. 1.2.0 therefore declares
input-to-return transfers on every summary whose result carries input data:
all parameters for `json` and `pickle`, the pattern for `re.compile` (as the 3.13.5
security-sink summary declares, so the two agree), the iterable for `sorted`,
`args` for `subprocess.run`, and the receiver for buffered `read` and
`sqlite3.Cursor.execute`. 1.1.0 already had that gap for `pickle.loads`.
`fixtures/policy/bifrost.code-smells/python-performance-stdlib-models/` holds
the positives, the near misses and the taint pass-through case. The job, spec and activation range are
otherwise unchanged; the spec's artifact URL pins the model commit.

## Previous native packaging repair

The published `packs/v0.7.0` keeps the generator, the twelve direct jobs and the
five recipes of `packs/v0.6.1`. Only the `python-performance-summaries` input
changes: its model is 1.1.0 and activates on `cpython >=3.10.0, <3.15.0`. The
companion rules 0.7.0 updates the exact packs dependency. The published 0.6.1
plan is described in the [release repair plan](result-use-native-release.md).

## Bifrost 0.15.0 generator and authoring pin

After `packs/v0.8.0` and `rules/v0.8.0`, the generator moves to Bifrost
0.15.0, and CI uses its released binaries instead of compiling them, which took
up to an hour per job. `native-generation.json` pins the prebuilt producer
`bifrost-semantic-pack-v0.15.0-x86_64-unknown-linux-gnu.tar.gz` from the
`v0.15.0` release of public commit `fc4a2da2b78c938e811c496b3c21e5b02f415048`
(archive SHA-256
`825294fb3ddda0c97c44c222b544b451818f04dd11817dcd79069d1c856bac79`, executable
SHA-256 `d6c19acdcbf37d495e4c0b3f7490746e6235da3522aba5deba4c78f904312031`).
Without `build` metadata, `native_generation.py` treats it as prebuilt: it
checks the executable hash and takes no build receipt. `policy-authoring.json`
separately pins the released `bifrost` CLI that checks every locked policy
identity, with the build identity it reports
(`09a2503c5f7ced1630a9e3c445ead53dfc5925e8`). `native_generation.py` still accepts a source-built
configuration with `build` metadata and a build receipt, but CI no longer
compiles one, so the producer build cache (`native_generator_cache.py`) is
removed. Producers from 0.15.0 can write
release index schema 4 (bifrost-dev#8336), so `native_generation.py` and
`native_release.py` accept index schema 3 or 4 and each content declares the
index schema its bundle actually has. Engines that read only schema 3 skip a
schema-4 release during selection. The released v0.15.0 CLI reproduced all 254
locked authoring identities unchanged. The published 0.8.0 releases stay
immutable and keep the 0.14.0 generator they were built with.

After `packs/v0.9.0`, both pins move to the v0.15.1 release (public commit
`04fdd17d2606d13a7a5f13b012bfbe3ad9729d1e`). The producer is
`bifrost-semantic-pack-v0.15.1-x86_64-unknown-linux-gnu.tar.gz` (archive
SHA-256 `8989298644bda041997308823122f904291a22010d93359ed3580053aa052f8e`,
executable SHA-256
`7322cdbd653830aaba349c9a278eceb97573965739b2845412a3074080b6acc2`). The
authoring CLI reports build identity `90d820b9ee3b1bcca9e3dd2a049b1b51dc854b69`.
The released v0.15.1 CLI reproduced all 264 locked authoring identities
unchanged. Its pack-engine profile advertises the same capability names as
0.15.0. The published `packs/v0.9.0` keeps the 0.15.0 producer it was built
with.

After `packs/v0.12.0`, the authoring CLI pin and the rules smoke test move to
the v0.15.2 release (public commit `75e40e74aae46ba90cc675dd95ee46f57ffab727`):
`bifrost-v0.15.2-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
`cd659db91ac5c42cbba94ba9fa52a54f5c2fe56b6e7368368fd4ef99c1bd09d7`, executable
SHA-256 `3fd1cc9c81543103f290449549b51f08c803814ecd4aeb9998cde7394d87a6fe`,
build identity `340cbbdcea3fc565f6ea8066084ed24962c369d3`). The released
v0.15.2 CLI reproduced all 278 locked authoring identities unchanged, and its
pack-engine profile advertises the same capability names as 0.15.1. The native
producer stays at 0.15.1 until a packs release needs the 0.15.2 producer.

The authoring CLI pin then moves to the v0.15.3 release (public commit
`f7e104a77b4f869f342dd73af0cc622c4a1a0584`):
`bifrost-v0.15.3-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
`d170344aa72a9fdc12d070ecc4e2435bb3e2fad911fe6ddb298976c994928df4`, executable
SHA-256 `cec64c7da4980684ac1cb68f005b50a51f3ac4a2ff563cb8638723a26ef0b050`,
build identity `cc7ebd1676e002b657e10304cfd977bc289e25ed`). The released
v0.15.3 CLI reproduced all 288 locked authoring identities unchanged. v0.15.3
is the first release whose `python-documentation` rows carry `test_scope` and
`entry_point` (bifrost-dev#11705). The rules smoke test in `pack-release.yml`
moves to v0.15.3 with `rules/v0.16.0`, the first rules release that needs it.

The native producer moves to the v0.15.3 release as well (#311):
`bifrost-semantic-pack-v0.15.3-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
`62a133b303783b51072433a933235172c4cbdb5baa6180c14a4dcdae91fd0379`, executable
SHA-256 `31fd713a01021de631c95841c61327f1cb066ecb1e123992af39dc7b4205710f`),
public commit `f7e104a77b4f869f342dd73af0cc622c4a1a0584`. The 0.15.2 and later
producers contain bifrost-dev#9337, so `bifrost.php-builtin` gets
`callable_family_complete` certification: the pinned phpstorm-stubs slice
regenerates as shard
`4d5075c28ba2aafa4b56205874648b8e33a15f04c6094fa680ddff832194a803`, and with it
a `proc_open` sink binds as complete. With the 0.15.1 shard `e8e6ad9c…`, which
has no certified records, it can never complete.

The authoring CLI pin moves to the v0.15.4 release (public commit
`6c889183c1b0e81c74aa80f6d362bc547315b99b`, build identity
`ea8da845e8d702206a9acc0c6f28d8bd18fa71c0`):
`bifrost-v0.15.4-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
`067bdf199dc1e389f25f35a0a30f8fd24ead29668419df2d2b74c5da5f6ec747`, executable
SHA-256 `9375d159a40f1e3f36fdfc0b53af079e863692f8c6b438e31fa5d4665efc48a3`).
The released v0.15.4 CLI reproduced all 294 locked authoring identities
unchanged. The rules smoke test in `pack-release.yml` moves to v0.15.4 with
`rules/v0.17.0`, the first rules release qualified on it.

The native producer moves to the v0.15.4 release:
`bifrost-semantic-pack-v0.15.4-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
`49926bc351762fcf77a8bbe320d6c50dc1af557b4289c15c38bd754da868fe13`, executable
SHA-256 `b715444f05b70f155f692a4ee5d8139766ecb84b3cfb961125569f3148ba830a`),
public commit `6c889183c1b0e81c74aa80f6d362bc547315b99b`. It writes native bundle
index schema 5, which adds verified `input_slots` to generated productions. The
release contract now accepts schemas 3, 4 and 5. Engines that read only schemas
3 and 4 refuse a schema 5 bundle.

That pin was withdrawn before any release used it, and the native producer is
back on v0.15.3. On released Bifrost 0.15.4, a 0.15.4-produced bundle loaded
through `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`, the route open-pack acquisition
exports, panics during Java analysis (`generated production digest`). The same
bundle runs after `install-semantic-packs`, and the 0.15.3-produced bundle runs
through both. Do not move the producer past v0.15.3 until an engine release
fixes this. The contract keeps accepting schema 5 for that later move.

## Bifrost 0.15.5 producer and authoring pin

Bifrost 0.15.5 fixes the Java panic (bifrost-dev#15349), so both pins move to
the v0.15.5 release. Its binaries report build identity
`5fddba999212cb83f5e44a7df5675bb13de4e83b`, the public projection of
2026-11-27, while the `v0.15.5` tag points at the later projection
`cfe20b4efbea5039625983bf82baf1dd9dc76e89`. Fixes merged in bifrost-dev after
that build identity's source cut are not in the release.

- Authoring CLI (`policy-authoring.json`):
  `bifrost-v0.15.5-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
  `58830a5e4c8d9ecb5cac2951ad373ea5c4ad42c2c48e3ef8fe031bcb3ef6fba7`, executable
  SHA-256 `4fa82752c5370062e7319afa565424e038d0f08760860b7ca9da7092524d192f`).
  The released 0.15.5 CLI reproduces all 314 locked authoring identities
  unchanged.
- Native producer (`native-generation.json`):
  `bifrost-semantic-pack-v0.15.5-x86_64-unknown-linux-gnu.tar.gz` (archive
  SHA-256 `5d14ed6bb2d35c6804817527d8ece3223d2ee282ec01244e0947e6c10837f76d`,
  executable SHA-256
  `df661aa250dcf23040c9985d19b31a8addd719ca842740e14235716a8116ea35`). It
  writes index schema 5. Against the `packs/v0.18.0` bundle, the same 85 packs
  are listed and seven get new manifests, the same seven as the withdrawn
  0.15.4 pin: `bifrost.jdk`, `bifrost.rust-stdlib` (model schema 45, now with
  `inherent_impl_bounds`), `bifrost.php-builtin`, `bifrost.python-stdlib`,
  `bifrost.kotlin-stdlib`, `bifrost.scala-library` and
  `bifrost.typescript-stdlib`, plus the generated `bifrost.external.java`.

**Consumer requirement.** Released Bifrost 0.15.4 refuses the whole
0.15.5-produced bundle (`unknown field inherent_impl_bounds` in
`bifrost.rust-stdlib`); 0.15.5 installs it. A packs release built by this
producer is a minor release that requires Bifrost 0.15.5. Because 0.15.4 never
loads it, the 0.15.4 Java panic cannot reach 0.15.4 users through it.

**Qualification.** All 320 policy fixtures were run on released 0.15.5 (macOS
arm64, JDK 21.0.8, through `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`) with
`packs/v0.18.0` and with the 0.15.5-produced bundle from the native-packs
workflow. 319 give the same completion, reasons and findings.
`ctor-initialization/app` differs: with `packs/v0.18.0` on 0.15.5 it is
inconclusive (`code_query`) and loses its finding, while with the
0.15.5-produced bundle it is complete with its one finding, as on 0.15.4. A
rules release that requires 0.15.5 should therefore depend on a packs release
from this producer. No Java fixture panics.

**Rust logging packs.** The 0.15.5 producer reads schema 44, so
`bifrost.rust-core-logging` 0.2.0 and `bifrost.rust-std-io-write` 0.6.0 become
direct jobs, pinned to the commits that last changed them (`ab3ecee0` and
`3074c8dd`). Both keep `review_required: false`. They are what the opt-in
`rust.cleartext-logging` rule needs. With them added, the bundle lists 87 packs
and no other pack changes. On 0.15.5 the five Rust policy fixtures give the same
results as without them, and the cleartext-logging cases, run from the bundle
alone with no workspace models or `packs.json`, give the same findings and
completions as with both models installed in the workspace (see
`tests/cases/rust-cleartext-logging/README.md`). The rule stays opt-in.

## Rust std transfer summaries job

`rust-std-transfers` delivers `bifrost.rust-std-transfers` 0.1.0, the five
CodeQL `1be292a1` transfer rows for `str::parse`, `Result::unwrap`,
`unwrap_or`, `unwrap_or_default` and `fs::Metadata::is_dir`. The spec pins the
commit that last changed the model. `tests/test_rust_std_transfers.py` pins the
job.

The summaries target the pack's own declarations, not the generated
`bifrost.rust-stdlib` locators (`core.json` / `std.json` `#member.<hash>`). On
released 0.15.5 and 0.16.0, summaries that target those locators are loaded
but never applied to an ordinary method call: the call stays `external ...
transfers require an applicable summary`. Declarations named by the std path
that the stdlib lists as an alias (`std.primitive.str.parse`,
`std.result.Result.unwrap`, `std.fs.Metadata.is_dir`) are matched to the
stdlib member and its summary is applied, as `bifrost.rust-std-io-write`
already does for `str::trim`. The `std`, `std.primitive` and
`std.primitive.str` records are byte-identical copies of the io-write ones.

Two engine limits shape the model. A summary whose input reads a variant
field (`Result::Ok(0)` on the receiver) is selected but kept partial
("retains unknown effects", bifrost-dev#20699), so the unwrap family reads the
whole receiver and over-reports a `Result` whose only sensitive part is its
`Err` payload;
`parse` still writes only `Ok(0)`, the stdlib's
`member.593c436f…` variant. On 0.15.5, method dispatch on `Result` is open, so
only `parse` and `is_dir` bind there.

## Rust process-input and std::process jobs

Three authored jobs follow `rust-std-io-write`:

- `rust-std-sql-taint` delivers `bifrost.rust-std-sql-taint` 0.2.0, the
  reviewed `std::env` and `Stdin::read_line` sources and the `unwrap` and
  `Args::nth` carriers. It was model schema 2 with `compatibility.bifrost`,
  which the authored-job preflight and the 0.15.5 producer do not take; 0.2.0
  is schema 8 without that field, as `bifrost.web-network-javascript` did.
  Its shards, IDs and facts are unchanged. It is delivered first because the
  Rust taint rules that use std sources read it.
- `rust-std-process` delivers `bifrost.rust-std-process` 0.1.0 (schema 32),
  the `std::process::Command` declarations and summaries that
  `rust.command-line-injection` needs.
- `rust-std-fs` delivers `bifrost.rust-std-fs` 0.1.0 (schema 32), the 24
  `std::fs` path-injection sinks and the `std::path::Path::{new, join,
  with_file_name, to_path_buf}` summaries that `rust.path-injection` needs. Its
  model is `Apache-2.0 AND MIT` and ships the CodeQL notice.

All three keep `review_required: false`, use their own notice files, and pin the
commit that last changed their model. They activate without a toolchain
condition, like `bifrost.rust-core-logging` and `bifrost.rust-std-io-write`,
rather than on `rust =1.100.0-nightly` like `bifrost.rust-std-deref-summaries`.
The review asked for the deref-summaries bound. It was tested and not taken:
with `rust =1.100.0-nightly` activation, released 0.15.5 reports
`bifrost.rust-std-process` incompatible ("no activation evidence names
toolchain rust") on a workspace without a matching `rust-toolchain.toml`, and
the rule is `not_run` (`qualified-call-locator-zero`). Without the bound the
same bundle gives the positive fixture's findings (six definite, two
possible) from the released packs alone, as with workspace models. Bifrost 0.16.0 would select the bounded pack
approximately, but only alongside the approximately selected
`bifrost.rust-stdlib`, where the rule binds no endpoints (see the fixture
README). The models describe target-independent public APIs; their Rust 1.100
provenance is recorded in the notices.

The released 0.15.5 producer generates all three jobs with no rejected
entries (Linux x86_64 under Docker, checksum-pinned binary). Merged into the
`packs/v0.19.0` bundle they make 90 packs. CI's native-packs `generate` job on
the pull request remains the authority for the full plan. Both rules stay
opt-in.

## urllib3 version-range jobs

Five authored jobs follow `python-urllib3-declarations`:
`python-urllib3-2-0-0-declarations`, `-2-0-6-`, `-2-0-7-`, `-2-2-2-` and
`-2-5-0-` deliver `bifrost.python-urllib3-2-0-0-declarations` 0.1.0 for urllib3
`>=2.0.0, <2.0.6`, `-2-0-6-` 0.2.0 for `>=2.0.6, <2.0.7`, `-2-0-7-` 0.1.0 for
`>=2.0.7, <2.2.2`, `-2-2-2-` 0.2.0 for `>=2.2.2, <2.5.0` and `-2-5-0-` 0.1.0
for `>=2.5.0, <2.7.0`. `-2-2-2-` 0.1.0 covered `>=2.2.2, <2.7.0`; #445 split
off 2.5.0, the first release whose `PoolManager` constructor `retries` governs
redirects (CVE-2025-50181). A packs release must deliver `-2-2-2-` 0.2.0 and
`-2-5-0-` together, or 2.5.0 to 2.6.x lose the urllib3 rules. `-2-0-6-` 0.1.0
covered `>=2.0.6, <2.2.2`; #749 split off 2.0.6, the last release that sends
a request body to the target of a 303 redirect (CVE-2023-45803). The
existing job now delivers `bifrost.python-urllib3-declarations` 0.2.0, which
narrows its activation from `>=2.0.0, <2.9.0` to `>=2.7.0, <2.9.0` and adds
the request members. Its 0.1.0 records keep their IDs. All six declare the
same members; their record IDs carry the range, which is how
`python.urllib3-redirect-credential-forwarding-affected-version` (#423) tells
an affected urllib3 release from a fixed one. Together they cover 2.0.0 up to
2.9.0, as 0.1.0 did, so the TLS rule binds on the same releases.

They are five packs, not one pack with five shards: the released 0.15.5 and
0.16.0 producers both refuse a model whose shards activate on different
ranges ("authored semantic model shards must repeat the pinned activation
exactly"). The ranges don't overlap, because two selected packs that declare
the same class make its locators ambiguous. A packs release must deliver all
five together. Shipping the new packs while a bundle still has urllib3 0.1.0
would make 2.0.x to 2.6.x ambiguous for both urllib3 rules (not run, not a
false clean).

`research/python-urllib3-redirect/genpacks.py` writes the models and specs
from the released 0.1.0 model; `--check` reports stale output. The released
0.15.5 producer generates all four jobs with no rejected entries (Linux x86_64
under Docker, checksum-pinned binary), and `merge` combines them. CI's
native-packs `generate` job on the pull request remains the authority for the
full plan. Each spec pins the commit that added its model.

## aiohttp version-range jobs

Three authored jobs follow `python-aiohttp-declarations`:
`python-aiohttp-3-12-8-declarations`, `-3-13-4-` and `-3-14-0-` deliver
`bifrost.python-aiohttp-3-12-8-declarations`, `-3-13-4-` and `-3-14-0-` 0.1.0
for aiohttp `>=3.12.8, <3.13.4`, `>=3.13.4, <3.14.0` and `>=3.14.0, <3.14.1`.
The existing job now delivers `bifrost.python-aiohttp-declarations` 0.2.0,
which narrows its activation from `>=3.14.0, <3.15.0` to `>=3.14.1, <3.15.0`
and adds `DigestAuthMiddleware`. Its 0.1.0 records keep their IDs. All four
declare the same members; their record IDs carry the range, which is how
`python.aiohttp-redirect-credential-forwarding-affected-version` (#424) tells
an affected aiohttp release from a fixed one. Together they cover 3.12.8 up
to 3.15.0, so `aiohttp-tls-verification-disabled` binds on every release it
bound before and now also on 3.12.8 to 3.13.x.

They are four packs for the reason the urllib3 packs are, and a packs release
must deliver all four together: a bundle that still has aiohttp 0.1.0 beside
the 3.14.0 pack would make 3.14.0 ambiguous for both aiohttp rules (not run,
not a false clean). `research/python-aiohttp-redirect/genpacks.py` writes the
models and specs from the released 0.1.0 model; `--check` reports stale
output. The released 0.15.5 producer generates all four jobs with no rejected
entries (Linux x86_64 under Docker, checksum-pinned binary), and `merge`
combines them. CI's native-packs `generate` job on the pull request remains
the authority for the full plan. Each spec pins the commit that added its
model.

## PHP builtin XML extensions

`semantic-packs/php/phpstorm-stubs-2026.8.29.json` pins six more stub files from
the same phpstorm-stubs revision and archive: `SimpleXML/SimpleXML.php`,
`dom/dom.php`, `dom/dom_c.php`, `dom/dom_n.php`, `libxml/libxml.php` and
`xmlreader/xmlreader.php` (#310, part of #318). The source-set digest moves to
`a2ca3edc…fd70` and the pack version from 2026.9.4 to 2026.12.13; the spec keeps
its file name. The recipe script is unchanged.

The released 0.15.5 producer (Linux x86_64 under Docker, checksum-pinned
binary) generates 5,736 records with 1,113 rejects, all warnings, where 2026.9.4
has 4,992 records and 854 rejects. Every old record keeps its ID and content.
A local test bundle, the released `packs/v0.22.0` bundle with this pack swapped
in for the old one, passes `verify`; the released bundle itself is unchanged. CI's native-packs `generate` job on the pull request remains
the authority for the full plan.

## PHP builtin filter extension

The same spec pins `filter/filter.php` as its 72nd stub file (#309, part of
#318). The source-set digest moves to `bb7211e3…339f` and the pack version from
2026.12.13 to 2026.12.14. The released 0.15.5 producer, run as in the previous
section, generates 5,743 records with the same 1,113 rejects. The seven new
records are the `filter_*` functions. The other 5,736 keep their IDs and
content, except for the source-set digest in their locator path. A local test
bundle, `packs/v0.22.0` with this pack swapped in, passes `verify`.

## PHP builtin cURL extension

The same spec pins `curl/curl.php`, `curl/curl_d.php` and
`curl/CURLStringFile.php`, 75 stub files in all (#512, #515, part of #501). The
source-set digest moves to `a69fa751…3cea` and the pack version from 2026.12.14 to
2026.12.15. The released 0.15.5 producer, run as in the previous section,
generates 5,802 records with 1,149 rejects, all warnings: 59 more records and 36
more rejects than 2026.12.14. The records are the `curl_*` functions and the cURL
classes. The `CURLOPT_*` constants are written with `define()`, for which the
producer publishes nothing. A local test bundle, `packs/v0.23.0` with this pack
swapped in, passes `verify`.

## PHP XML and network summary jobs

Two authored jobs, `php-xml-summaries` and `php-network-summaries`, deliver the
summaries that the PHP request rules of #309, #310, #314 and #316 read. Their
specs are `semantic-packs/php/php-{xml,network}-summaries.spec.json`.
`packs/v0.23.0` is the first packs release with them. Both models are schema 8
with no activation condition, like `bifrost.php-builtin`, and set
`safety.review_required: false`. The released 0.15.5 producer generates 33 and 12
records with no rejects.

Before this, both packs were source-only at 0.2.0 and 0.1.0. As a native pack,
a complete summary with no declared effect tells a network-effect policy that the
call does no network access. A test bundle with those versions turned
`bifrost.effects.php.selected-boundary-no-network-io` from inconclusive to
complete with no finding on `file_get_contents`, `fopen`, `fsockopen`,
`stream_socket_client` and `simplexml_load_file` of a remote address. 0.3.0 and
0.2.0 declare a `possible` `bifrost.network_io` effect on each builtin that can
open a URL or a socket, and the policy reports those calls.
`finding-stream-url` in `fixtures/policy/bifrost.effects/php-network-effect-boundary`
pins this. The value transfers are unchanged.

`bifrost.php-process-summaries` 0.1.0 stayed source-only in `packs/v0.23.0`.

## PHP process and data summary jobs

Two more authored jobs, `php-process-summaries` (0.2.0) and `php-data-summaries`
(0.1.0), deliver summaries for the PHP `proc_open`, shell command and
`unserialize` rules (#311, #502, #513). They come after `packs/v0.23.0`. The
released 0.15.5 producer generates both with no rejects.

- 0.1.0 of the process pack had `proc_open` only and was never native, so the
  released `request-input-to-proc-open-command` rule reported possible findings
  and ended inconclusive. 0.2.0 adds `exec`, `shell_exec`, `system`, `passthru`,
  `popen` and `escapeshellcmd`.
- The data pack models the decoding functions on the way to `unserialize`.
- Every function that starts a command declares a `possible` `bifrost.network_io`
  effect. Without it the PHP no-network boundary turns from
  inconclusive to complete with no finding on `shell_exec('curl ...')`.
  `finding-child-process` in
  `fixtures/policy/bifrost.effects/php-network-effect-boundary` pins this.
- `exec` with an `$output` argument has no summary, because a summary can't
  describe a value written to an argument (bifrost-dev#19233).
- Functions that take a callback, such as `call_user_func` and `usort`, and
  `unserialize`, which can call magic methods, have no summary on purpose. A
  complete summary would hide a flow through the called code. `escapeshellarg` has
  none either, because quoting alone doesn't prove a command safe.

## PHP file summaries and curl network summaries

One new authored job, `php-file-summaries` (0.1.0), and a new version of
`php-network-summaries` (0.3.0) deliver the summaries for the PHP file-path and
curl rules (#514, #515). Both come after `packs/v0.23.0`. The network pack names
the curl stubs, so it needs `bifrost.php-builtin` 2026.12.15 or later in the same
bundle.

- The file pack models `basename`, `realpath`, `readfile`, `file`, `copy` and
  `move_uploaded_file`. `unlink`, `rename` and `file_put_contents` already have
  summaries in the result-use pack.
- The network pack adds `get_headers`, `curl_init` and `curl_exec`. Its 0.2.0
  summaries are unchanged.
- `readfile`, `file`, `copy`, `get_headers` and `curl_exec` declare a `possible`
  `bifrost.network_io` effect. `tests/test_php_summary_native_jobs.py` pins which
  summaries declare it.
- `curl_setopt` and `curl_setopt_array` have no summary on purpose: they change the
  handle they get, which a summary can't describe, and a complete summary without
  that output would hide the URL from a later `curl_exec`.

## Network effects on native summaries

A complete native summary that declares no `bifrost.network_io` effect tells
`bifrost.effects.*.selected-boundary-no-network-io` that the call does no network
access. #692 checked every native summary pack for that gap in each language that
has the policy, on released 0.16.0. Eight packs change after `packs/v0.23.0`; their
specs pin commit `15771b6abf1aa28f477a8cbdd5ebe66f618aab2a`.

| Language | Result | Packs changed |
| --- | --- | --- |
| Go | complete with no finding on `net`, `net/http` server, `io.ReadAll` and `gzip.NewReader` calls | `bifrost.go.stdlib.net` 3.2.0, `-net-http` 3.2.0, `-io` 0.4.0, `-compress-gzip` 0.4.0, `-encoding-gob` 0.4.0 |
| PHP | complete with no finding on six stream and path builtins | `bifrost.php.result-use-obligations` 1.1.0 |
| Python | complete with no finding on `urlopen`, on CPython 3.13.5 only | `bifrost.python-security-sink-summaries` 0.7.0 |
| Java, Kotlin, Scala | complete with no finding on `new ObjectInputStream(stream)` | `bifrost.jdk-object-input-stream-summaries` 0.2.0 |
| C, C++, C#, Ruby, Rust, JavaScript, TypeScript | no probed network call ends complete without a finding; most are inconclusive | none |

Use `definite` when every execution uses the network, and `possible` when the
argument or receiver decides. Leave the effect off a summary that only reads local
state, parses text or wraps a stream without reading it, such as `Conn.RemoteAddr`,
`url.Parse`, `io.LimitReader` and `gob.NewDecoder`. Two active summaries of one
procedure that disagree about declared effects are both ignored. So `urlopen` is
`definite`, as in the source-only `bifrost.web-network-python`, although a `file:`
URL stays local. The default `bifrost.performance.network-call-in-loop` accepts only
`definite` effects and now also reports `urlopen` in a loop on CPython 3.13.5, where
it ended complete with no finding.

`tests/test_network_effect_summaries.py` pins which operations declare the effect.
The runtime cases are in `fixtures/policy/bifrost.effects`. Starting a child
process is not a network effect; #697 holds that question and the summaries whose
calls 0.16.0 does not resolve. The PHP summaries of functions that run a shell command
are the exception: they declare a `possible` effect, because they are new and an
undeclared one would turn an inconclusive boundary run into a clean one.

## Bifrost 0.16.0 authoring pin; producer held on 0.15.5

The authoring CLI moves to the released Bifrost v0.16.0. Its binaries report
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`, the projection just
before the `v0.16.0` tag (`6a26189b`). `candidate/v0.16.0-rc` differs from that
cut only by a launcher-checksum commit.

- Authoring CLI (`policy-authoring.json`):
  `bifrost-v0.16.0-x86_64-unknown-linux-gnu.tar.gz` (archive SHA-256
  `d2dda80875df29a5ecf8c1710a9608ebb4353ea595d80dd070db8073d2f39af3`,
  executable SHA-256
  `ea62c461e7a769830d890978f34656280b7f53bab3e4b1bf31df006fb81fdc09`).
  Released 0.16.0 reproduces all 314 locked authoring identities unchanged.
- Native producer (`native-generation.json`): stays on the 0.15.5 producer
  above. The 0.16.0 producer
  (`bifrost-semantic-pack-v0.16.0-x86_64-unknown-linux-gnu.tar.gz`, archive
  SHA-256 `10a9edf40e091c4ff21eccd12cb67e5efdf3756fa9ab7cc8f9d5721cb4635026`)
  refuses `bifrost.scala-library` 2.13.16 as not activation-ready (partial
  completeness with `reject_count=2`), which 0.15.5 accepts with five warnings
  (bifrost-dev#20684). Packs built by 0.15.5 load on both 0.15.5 and 0.16.0.
  The producer moves once a release fixes #20684; until then the
  producer-only gains for Rust (`0.16.0+rust-pack-18`) and Ruby model schema 49
  are not delivered.

**Consumer requirement.** Policies may now use 0.16.0-only RQL. The first is
`identical-conditional-branches` (`branch_relation.run_start_ordinal`), which
0.15.5 refuses as invalid, so a rules release containing it requires Bifrost
0.16.0. No engine capability names that field (bifrost-dev#20695), so the
requirement is stated in the release notes. The rules release smoke test runs
on 0.16.0.

## Pinned native candidate

The published `packs/v0.6.0`, `rules/v0.5.0`, `packs/v0.5.0`, `rules/v0.4.0`,
`packs/v0.4.0`, `rules/v0.3.1`, `packs/v0.3.0` and `rules/v0.2.1` releases
remain immutable. `packs/v0.6.0` keeps the 0.5.0 jobs and recipes and adds the
authored `bifrost.python-performance-summaries` job; `rules/v0.5.0` and the
proposed `rules/v0.5.1` depend on it.
The proposed next `packs/v0.6.0` recipe builds the public
`bifrost-semantic-pack` producer version `0.14.0` from public source
`c11a13ffa03ebea154f587b899954e412b5b871e`, the projection of the Bifrost
v0.14.0 release candidate, with Rust `1.99.1`.
`native-generation.json` pins the source archive SHA-256, Cargo.lock SHA-256,
source revision and toolchain. The build receipt records the actual executable
SHA-256. These are generator provenance; this public source has not thereby
become a qualified or published engine release.

The plan contains eleven direct jobs: eight reviewed result-use models, the
Go standard-library `os` procedure result-contract and declarations models, and
the reviewed Python performance summaries. It
retains five recipes: four existing native recipes plus the existing pinned PHP
builtin recipe. That recipe builds `bifrost.php-builtin` from
`semantic-packs/php/phpstorm-stubs-2026.8.29.json`, pinned to phpstorm-stubs
revision `748ab87d16253a5b5d648b5fe4dae1ff4152bb03` and its recorded source-set
digest. It is distinct from the PHP result-use model among the eight direct jobs.
The source specification and model bytes are unchanged. The existing PHP pack
notes describe a prior partial output with 852 rejects (warnings) for the pinned
source set. A local two-run generation with the selected 0.14.0 generator
produced a partial `bifrost.php-builtin` with 854 rejects, the same count as the
published `packs/v0.4.0` and `packs/v0.5.0`; the CI generation report remains the release record
and must stay explicit. This bounded declaration slice does
not claim complete PHP runtime coverage. See the
[PHP pack notes](../semantic-packs/php/README.md). The successor also preserves
the full generated bundle, including schema-8 and schema-17 content. Generation,
integrity, compatibility and consumer behavior remain separate outcomes, and
behavior qualification remains pending.

The refreshed producer retains Scala declarations whose repeated parameters
span multiple parameter lists, but withholds the unrepresentable executable
signature and its flows. The native artifact retains a scoped warning and
partial completeness. Successful generation and schema compatibility do not
turn that bounded result into complete analysis.

The eight reviewed result-use specs and two Go `os` specs use the
version-independent schema-8 native compatibility shape and retain their
activation, artifact, toolchain, target, configuration and provenance pins. The
Go migration changes only each model schema label from 2 to 8 and removes its
`compatibility.bifrost` predicate; all shard payload bytes, toolchains, IDs,
provenance, completeness and BSD-3-Clause licensing remain intact. The two Go
models are explicit direct jobs, not recipe outputs or copied embedded assets.
This source preparation does not establish a generated candidate. The producer
and reader enforce compatibility by actual schemas; legacy artifacts keep their
original engine gates. Models outside the selected jobs remain retained in the
source catalog and require separate producer and consumer qualification when
used. Never lower a schema label or remove fields to fit this release.

The earlier public `62fc36c09ddb96746e716c1c3456a99957521d91` generation
produced model schemas 2 and 5 with engine gates. The historical
[native publication blocker](native-publication-blocker.json) describes those
bytes; it is not evidence about the new candidate. Inspect the exact new archive
before claiming its actual schemas or version-independent eligibility.

Run from a clean committed pack checkout with the exact source-built executable:

```sh
python3 -B release-contract/native_generation.py --root . \
  --config native-generation.json --binary /absolute/path/bifrost-semantic-pack \
  --build-receipt /absolute/scratch/generator-build.json --output /absolute/scratch/native
python3 -B release-contract/native_release.py --root . \
  --config release-config.packs.json --version 0.6.0 \
  --archive /absolute/scratch/native/native.tar.gz \
  --receipt /absolute/scratch/native/generation.json --output /absolute/scratch/dist
```

Every language is generated in two fresh scratch roots. Partial and merged
bundles are verified, and native content must match between runs.
`measurements.json` records observed timing data and is excluded from content
comparison. Both original measurement records are retained; timings are not
rewritten and the full archives are not claimed to reproduce byte for byte.
`generation.json` binds the exact pack source commit, configuration, executable,
input plan and archive. Metadata binds that receipt and the archive.

CI caches the producer by source archive, lock and toolchain pins. It also caches
upstream inputs by the recipe/specification hashes; every reused input must pass
its own pinned checksum, so a pull request may start from main's latest input set
when its own hashes differ. Pushes to main save both caches, since a pull request
can restore only what its own merge ref or main saved. `SEMANTIC_PACK_SOURCE_CACHE` provides the same verified
input reuse locally. It does not permit network-free consumer acceptance to rely
on the generator's source cache. Consumer offline reuse has its own selected
release receipt and isolated runtime cache.

Generation, byte integrity, format compatibility and consumer behavior are
separate outcomes. The current narrow Python dynamic-evaluation smoke does not
qualify the historical 49-policy baseline, the current rule inventory, or a complete
cross-language pack set. Preserve `partial`, unsupported and incomplete results.
Empty findings with incomplete coverage cannot become a clean result.

Manual dispatch stages generation evidence. A stream tag still invokes
`native_release.py` and the fail-closed publication guard, which reject remaining
inner engine gates. A successful integrity run does not authorize a tag or
publication. The release contract permits pending behavior with verified integrity;
engine/library witnesses and live external-content/offline Docker acceptance
remain required before claiming a qualified consumer tuple or default cutover.
The pack prerequisite may retain pending behavior after its exact archive,
receipt, checksum and dependency guards pass; this does not authorize engine
default activation or its final proof gates.

The authored unittest assertion input retains its upstream CPython v3.13.5
provenance and notice. Its engine-version keys were removed from both the
selected authored model and its generation spec for the native migration. The
authored model uses schema 8, whose compatibility shape supports this omission; the
spec pins the exact bifrost-packs artifact commit and SHA-256. Assertion shards,
toolchain requirements and activation conditions are unchanged. Historical
embedded and published payloads retain their original compatibility metadata.

The reviewed TypeScript String input separates its four ES5 methods from
`trimStart` and `trimEnd`, whose TypeScript 7.0.2 declarations are in
`lib/lib.es2019.string.d.ts`. The full ES2019 selection includes ES5 and
activates all six summaries and their declarations; ES5 alone activates only
the four ES5 methods. The direct generation measurement selects ES2019 and
queries all six methods. This source correction still requires fresh native
generation and engine behavior qualification.
