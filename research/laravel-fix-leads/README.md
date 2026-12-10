# Laravel ecosystem fix-history leads

Rule leads mined on 2026-11-29 from public fix commits and GitHub security
advisories of laravel/framework, laravel/socialite, laravel/reverb,
laravel/pulse, laravel/laravel, livewire/livewire, filamentphp/filament and
the Laravel applications BookStack, firefly-iii, pixelfed, koel, akaunting,
bagisto, invoiceninja and snipe-it. The window is roughly 2023 to November
2026, plus older fixes linked from GHSA advisories. Each lead is filed as one
issue. The issues hold the fix commits, the pre-fix files and lines, the
theoretical policy, the qualification cases and the required capabilities.
They are research candidates, not rules, and nothing here was run through an
analyzer.

Kinds: **(a)** a pattern a general PHP rule should catch anywhere; **(b)** a
misuse of a Laravel, Eloquent, Blade, Livewire or Passport API, which needs a
semantic model of the framework. No Laravel semantic model exists in this
repository yet, so whether each (b) model is open or premium is an open-core
classification decision (see #393). A lead with an existing rule names a
shipped rule that would plausibly fire on the pre-image but does not, because
of its language list or a missing model.

Four leads duplicated plain-PHP issues filed in parallel and were closed. Their
fix commits are recorded as comments on the generic issue instead: #583 on
#503 (`unserialize` without `allowed_classes`), #592 on #508 (non-cryptographic
token randomness), #596 on #509 (non-constant-time secret comparison) and #604
on #525 (loose `in_array`). The Laravel leads that overlap a generic issue
(#575, #576, #580, #581, #582, #589, #607) name it in their body and cover only
the framework API.

| Issue | Category | Kind | Source (evidence) | Fix commit(s) | Existing rule | Contract |
| --- | --- | --- | --- | --- | --- | --- |
| [#572](https://github.com/BrokkAi/bifrost-packs/issues/572) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@6feaff1e` | none | Model user-controlled strings compiled by Blade::render and Blade::compileString |
| [#573](https://github.com/BrokkAi/bifrost-packs/issues/573) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@df0ee602` | none | Model user text rendered by Str::markdown or Parsedown without html_input and allow_unsafe_links hardening |
| [#574](https://github.com/BrokkAi/bifrost-packs/issues/574) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@674b837f`, `grokability/snipe-it@bd70366e`, `grokability/snipe-it@2c302d91` | none | Model whole-request arrays mass-assigned into Eloquent models with sensitive fillable columns |
| [#575](https://github.com/BrokkAi/bifrost-packs/issues/575) | security | (b) Laravel API misuse | firefly-iii, snipe-it | `grokability/snipe-it@d30b73d9`, `grokability/snipe-it@2af0c237`, `firefly-iii/firefly-iii@8662dfa4` | none | Model request, Referer and RelayState values that reach Laravel redirects, including through url.intended |
| [#576](https://github.com/BrokkAi/bifrost-packs/issues/576) | security | (b) Laravel API misuse | bagisto, filament, framework, pixelfed, snipe-it | `laravel/framework@45287fb2`, `bagisto/bagisto@767d3fc5`, `pixelfed/pixelfed@623f03bb`, `grokability/snipe-it@23feb64b`, `filamentphp/filament@efa041ae` | none | Model request and stored values printed through Blade raw echo, HtmlString and HTML-building helpers |
| [#577](https://github.com/BrokkAi/bifrost-packs/issues/577) | security | (b) Laravel API misuse | framework | `laravel/framework@8dbb08bc`, `laravel/framework@d0954f45` | none | Model request values of unchecked type used as where() values and credential lookups |
| [#578](https://github.com/BrokkAi/bifrost-packs/issues/578) | security | (b) Laravel API misuse | framework | `laravel/framework@344fcc35` | none | Model request values used as column names, sort keys and JSON paths in Laravel query builder calls |
| [#579](https://github.com/BrokkAi/bifrost-packs/issues/579) | security | (b) Laravel API misuse | framework | `laravel/framework@09bf1457`, `laravel/framework@eaca1cb1` | none | Model request values passed to query limit, offset and page size without int cast or bound |
| [#580](https://github.com/BrokkAi/bifrost-packs/issues/580) | security | (b) Laravel API misuse | framework | `laravel/framework@50a7970e` | none | Model request-chosen relation and method names passed to Eloquent with, load and dynamic calls |
| [#581](https://github.com/BrokkAi/bifrost-packs/issues/581) | security | (b) Laravel API misuse | koel, pixelfed | `koel/koel@81b79b9b`, `pixelfed/pixelfed@3d82a8e8` | none | Model user and remote URLs fetched by the Laravel Http client, Guzzle and file_get_contents after url-rule-only validation |
| [#582](https://github.com/BrokkAi/bifrost-packs/issues/582) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@372e74aa`, `grokability/snipe-it@abc4363e` | none | Model route, request and imported file names that reach Laravel Storage paths and file builtins |
| [#583](https://github.com/BrokkAi/bifrost-packs/issues/583) (closed, see #503) | security | (a) general PHP | framework, reverb | `laravel/reverb@9ec26f8f`, `laravel/framework@c37133b8`, `laravel/framework@cf7e5070` | `bifrost.correctness.unsafe-deserialization` | Model unserialize of Redis, cache and process-output payloads without allowed_classes |
| [#584](https://github.com/BrokkAi/bifrost-packs/issues/584) | security | (b) Laravel API misuse | akaunting, bagisto | `bagisto/bagisto@2cfca100`, `bagisto/bagisto@ce5b5d66`, `bagisto/bagisto@82501026`, `akaunting/akaunting@e5cdc172` | none | Model escaped Blade echoes of user data inside Vue-compiled markup (client-side template injection) |
| [#585](https://github.com/BrokkAi/bifrost-packs/issues/585) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@8bc7d50e`, `grokability/snipe-it@ded6515c`, `grokability/snipe-it@374f426f` | none | Report Laravel authorize() checked against the model class when the loaded instance is in scope |
| [#586](https://github.com/BrokkAi/bifrost-packs/issues/586) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@69c50aa2` | none | Report a controller action that skips the authorization every sibling action performs |
| [#587](https://github.com/BrokkAi/bifrost-packs/issues/587) | security | (a) general PHP | akaunting, snipe-it | `grokability/snipe-it@7b7d2c87`, `grokability/snipe-it@f1defc5c`, `akaunting/akaunting@54478d1a` | none | Report stored user text written to CSV exports without formula escaping |
| [#588](https://github.com/BrokkAi/bifrost-packs/issues/588) | security | (b) Laravel API misuse | laravel, snipe-it | `grokability/snipe-it@0c4768fd`, `laravel/laravel@f6f772ba` | none | Report Laravel apps that build absolute emailed links from the request Host without TrustHosts or a forced root URL |
| [#589](https://github.com/BrokkAi/bifrost-packs/issues/589) | security | (b) Laravel API misuse | bagisto, snipe-it | `bagisto/bagisto@b2b1cf62`, `grokability/snipe-it@0d870d54` | none | Report route-supplied record IDs loaded and acted on without an ownership scope or policy check |
| [#590](https://github.com/BrokkAi/bifrost-packs/issues/590) | security | (b) Laravel API misuse | filament, pulse | `laravel/pulse@d1a5bf2e`, `filamentphp/filament@f7b1faa9` | none | Report Livewire public methods and unlocked public properties that expose server-only behaviour to the client |
| [#591](https://github.com/BrokkAi/bifrost-packs/issues/591) | security | (b) Laravel API misuse | pixelfed | `pixelfed/pixelfed@7e47d6dc` | none | Report Passport-guarded API actions that never check token scopes |
| [#592](https://github.com/BrokkAi/bifrost-packs/issues/592) (closed, see #508) | security | (a) general PHP | socialite | `laravel/socialite@2ef13bae` | none | Report security tokens derived from time(), uniqid(), mt_rand() or a hash of known values |
| [#593](https://github.com/BrokkAi/bifrost-packs/issues/593) | security | (a) general PHP | filament | `filamentphp/filament@87ff60ad`, `filamentphp/filament@b6bde857` | none | Report one-time recovery and TOTP codes accepted without being consumed |
| [#594](https://github.com/BrokkAi/bifrost-packs/issues/594) | security | (b) Laravel API misuse | filament | `filamentphp/filament@7f3e6ffb` | none | Report single-use codes consumed by read-check-write without a row lock or atomic update |
| [#595](https://github.com/BrokkAi/bifrost-packs/issues/595) | security | (b) Laravel API misuse | bagisto, firefly-iii | `firefly-iii/firefly-iii@14cdce11`, `firefly-iii/firefly-iii@518b4ba5`, `bagisto/bagisto@265aa14d` | none | Report Laravel GET routes bound to controller actions that delete or update records |
| [#596](https://github.com/BrokkAi/bifrost-packs/issues/596) (closed, see #509) | security | (a) general PHP | framework, reverb, socialite | `laravel/reverb@43a5c0a9`, `laravel/socialite@db6ec2ee`, `laravel/framework@1c3a4241` | none | Report HMAC signatures, OAuth state and bypass secrets compared with === instead of hash_equals |
| [#597](https://github.com/BrokkAi/bifrost-packs/issues/597) | security | (b) Laravel API misuse | snipe-it | `grokability/snipe-it@a6dfd67c` | none | Report uploaded files stored on a public disk under the client-supplied name or extension |
| [#598](https://github.com/BrokkAi/bifrost-packs/issues/598) | security | (b) Laravel API misuse | BookStack, bagisto, snipe-it | `grokability/snipe-it@e929b31f`, `BookStackApp/BookStack@ae155d67`, `bagisto/bagisto@7b6b1dd6` | none | Report uploaded files served from the app origin as inline or unvalidated content |
| [#599](https://github.com/BrokkAi/bifrost-packs/issues/599) | performance | (b) Laravel API misuse | akaunting, koel, pixelfed | `akaunting/akaunting@dd712619`, `pixelfed/pixelfed@cd873c89`, `koel/koel@988b207d` | none | Report sum, avg, count and pluck on a loaded Eloquent collection where the query could aggregate |
| [#600](https://github.com/BrokkAi/bifrost-packs/issues/600) | correctness | (b) Laravel API misuse | bagisto, pixelfed | `bagisto/bagisto@52dc140a`, `pixelfed/pixelfed@aa314f4d`, `pixelfed/pixelfed@9a26e276` | none | Report Eloquent find-then-create sequences not backed by a unique index or atomic upsert |
| [#601](https://github.com/BrokkAi/bifrost-packs/issues/601) | correctness | (b) Laravel API misuse | pixelfed | `pixelfed/pixelfed@fbd5726d`, `pixelfed/pixelfed@b8b38bba` | none | Report offset-paged chunk() whose callback deletes or updates the filtered rows |
| [#602](https://github.com/BrokkAi/bifrost-packs/issues/602) | performance | (b) Laravel API misuse | BookStack, akaunting, invoiceninja | `BookStackApp/BookStack@90a80705`, `invoiceninja/invoiceninja@1ae86f5d`, `akaunting/akaunting@a3ffdfcb` | none | Report lazy relation reads on each element of a loaded collection without eager loading |
| [#603](https://github.com/BrokkAi/bifrost-packs/issues/603) | correctness | (b) Laravel API misuse | koel, snipe-it | `grokability/snipe-it@258813d8`, `koel/koel@6f05f8dd` | none | Report env() reads in application code and views that return null under config:cache |
| [#604](https://github.com/BrokkAi/bifrost-packs/issues/604) (closed, see #525) | correctness | (a) general PHP | framework, snipe-it | `laravel/framework@e8420dbf`, `laravel/framework@0e554c0d`, `grokability/snipe-it@bceb28dc` | none | Report non-strict in_array and array_search used as allowlist or validation checks |
| [#605](https://github.com/BrokkAi/bifrost-packs/issues/605) | correctness | (b) Laravel API misuse | BookStack, bagisto | `BookStackApp/BookStack@47fd578e`, `bagisto/bagisto@b9cd1c56` | none | Report Eloquent sequences of dependent writes not wrapped in DB::transaction |
| [#606](https://github.com/BrokkAi/bifrost-packs/issues/606) | correctness | (b) Laravel API misuse | invoiceninja, pixelfed | `invoiceninja/invoiceninja@fa807ffc`, `pixelfed/pixelfed@6e7419bb`, `pixelfed/pixelfed@8258a5a5` | none | Report member access on belongsTo/hasOne relations that are nullable or point at soft-deleted models |
| [#607](https://github.com/BrokkAi/bifrost-packs/issues/607) | performance | (b) Laravel API misuse | akaunting, pixelfed | `pixelfed/pixelfed@b52c3d76`, `pixelfed/pixelfed@c4e5b96d`, `akaunting/akaunting@a3ffdfcb` | `bifrost.performance.database-call-in-loop` | Report Eloquent and query-builder calls run once per element |
| [#608](https://github.com/BrokkAi/bifrost-packs/issues/608) | correctness | (b) Laravel API misuse | invoiceninja, pixelfed | `invoiceninja/invoiceninja@4dcdb074`, `pixelfed/pixelfed@114dfdce` | none | Report queued jobs, mail and file moves issued before the transaction commits |
| [#609](https://github.com/BrokkAi/bifrost-packs/issues/609) | correctness | (b) Laravel API misuse | pixelfed, snipe-it | `pixelfed/pixelfed@5654ab6c`, `grokability/snipe-it@f0cd161d` | `bifrost.correctness.contradictory-condition` | Report === against a literal whose type cannot match an Eloquent cast or env() result |
| [#610](https://github.com/BrokkAi/bifrost-packs/issues/610) | correctness | (b) Laravel API misuse | bagisto, pixelfed | `pixelfed/pixelfed@8fa18ff8`, `bagisto/bagisto@1098d843` | `bifrost.correctness.resource-lifecycle` | Report DB::beginTransaction paths that return without rollBack or commit in finally |
| [#611](https://github.com/BrokkAi/bifrost-packs/issues/611) | performance | (b) Laravel API misuse | akaunting, pixelfed | `pixelfed/pixelfed@c4e5b96d`, `akaunting/akaunting@18ce3105` | none | Report whole-table loads iterated for writes instead of cursor, lazyById or chunkById |

## Considered and not filed

- `validate()` whose result is discarded before `$request->all()` is used: no fix commit in these histories. It is a sanitizer and near miss in #574.
- Raw SQL built from interpolated request input (`whereRaw`, `DB::raw`): the app hits were refactors, not fixes. #578 covers identifier injection, which has framework fix evidence.
- Signed URL checks whose result is ignored, and Carbon mutation of a shared instance: no qualifying fix commit.
- Queue job serialization, timezone handling, `->first()` without a null check and cache-key collisions: only single or app-specific examples.
- Framework-internal fixes that only a dependency version check could catch: Livewire CVE-2025-54068 and CVE-2024-47823 internals, Laravel CVE-2025-27515 (file validation), CVE-2024-52301 (`register_argc_argv`), and the Filament column XSS advisories. The caller-facing part of CVE-2024-47823 is #597.
- Bagisto 3f294b48 ("SSTI in reporting") shows only an array lookup by request key. Bagisto 380c045e (installer routes) is specific to that installer.
- Some advisory commit references point at unrelated commits (for example snipe-it f4cac963, bagisto 8076c708, firefly-iii a85b6420). The issues cite the commits whose diffs show the fix.

## Recall input

Each cited fix commit has one line in the local recall-pass input (`laravel.jsonl`: repository, full SHA, lead issue, CWE, non-test PHP files changed, and the existing rule expected to fire). The pre-images are the parents of those commits.
