# Kotlin and Scala JDK leads on Bifrost 0.15.0

**Outcome: no Kotlin or Scala rule can ship on Bifrost 0.15.0.** This pass
covered the Kotlin and Scala rows of four JDK candidates in
[`research/stdlib/candidates.md`](../stdlib/candidates.md), plus the four
Scala standard-runtime leads tracked in
[#16](https://github.com/BrokkAi/bifrost-packs/issues/16). Every one of them
starts at a JDK or Scala standard-library call. On 0.15.0, no Kotlin or Scala
call to a JDK member gets a proven target, even with a JDK selected. The same
calls in a Java file in the same root do resolve. A rule that selected these
calls by spelling instead would be the name-based approximation the candidate
contracts rule out. So nothing is promoted to `rules/`, and the candidates
keep their `research-only` status.

The files under `probe/` are research inputs, not registered pack content.
They don't change locked policy or semantic-pack content.

## Recheck on Bifrost 0.15.5 (2026-11-30)

Every blocker these leads listed has since closed: bifrost-dev#9323, #9324 and
#9325, plus the follow-ups #9423, #9479 and #9995.

**Outcome: all eight leads stay blocked by the engine. They now depend on two
new issues and two that were already open.** Kotlin and Scala JDK constructors now bind the way Java's do, and so
do Kotlin statics. But the calls each lead depends on still don't select a
target, and the getenv-to-`Runtime.exec` port fails in both languages.

Engine: the official `v0.15.5` release,
`bifrost-v0.15.5-universal-apple-darwin.tar.gz`. Archive SHA-256
`686b1183f9e3a79ea7a94c9298f8bdbb70cb721f7efd4120a804a42fb2302600` matches
the release `.sha256`. Binary SHA-256
`a313a589abe5094f5692c23003e25b1e76803d81b6d91c4ca46ffadb82c2254a`, build
identity `5fddba999212cb83f5e44a7df5675bb13de4e83b`. Host JDK Temurin 21.0.8.
The probe inputs are unchanged. [`recheck_0155.py`](recheck_0155.py) reuses the
functions of `probe/run.py`, which still checks the 0.15.0 build identity. It
saves each section separately, and gives every Bifrost call a fresh `HOME` and
cache. It runs three variants:

- `recorded`: the original environment. Open packs are disabled and the
  workspace `bifrost.jdk-framework-decls` model is used.
- `bundle`: the published `packs/v0.19.0` native bundle
  (`bifrost.public.packs-0.19.0-native.tar.gz`, SHA-256
  `91d63f42af5cef991e065860dd047577a42eac957da8b6749a68aa1508e3b703`), with
  `bifrost.jdk` 21.0.8, `bifrost.kotlin-stdlib` 2.2.20 and
  `bifrost.scala-library` 2.13.16.
- `bundle-build`: the bundle plus a `build.sbt` (`scalaVersion := "2.13.16"`)
  and a `build.gradle.kts` (Kotlin 2.2.20, `jvmToolchain(21)`).

```sh
python3 -I research/kotlin-scala-jdk/recheck_0155.py "$PWD" "$BIFROST" "$OUT" recorded
python3 -I research/kotlin-scala-jdk/recheck_0155.py "$PWD" "$BIFROST" "$OUT" bundle \
  "$PACKS/bifrost-semantic-packs"
```

All three variants give the same rows. The one exception: with the bundle,
Kotlin `cipher.init(…)` and `target.toFile()` report 0 targets instead of 1,
with the same `unproven, open` outcome.

| Call shape | Java 0.15.5 | Kotlin 0.15.0 | Kotlin 0.15.5 | Scala 0.15.0 | Scala 0.15.5 |
| --- | --- | --- | --- | --- | --- |
| JDK constructor (`ZipInputStream`, `GCMParameterSpec`, `CipherInputStream`, `URL`, `SearchControls`) | resolved, exhaustive, 1 | unknown, 0 | **resolved, exhaustive, 1** | not a call site | **resolved, exhaustive, 1** |
| `FileOutputStream(target.toFile())` | resolved, exhaustive, 1 | unknown, 0 | ambiguous, 0 | not a call site | unknown, 0 (`target.toFile` has no row) |
| JDK static (`System.getenv`, `Cipher.getInstance`) | resolved, exhaustive, 1 | unproven, 1 | **resolved, exhaustive, 1** | unproven, 0 | unproven, 0 |
| `cipher.init(Cipher.DECRYPT_MODE, key, …)` | unproven, 1 | ambiguous, 0 | **unproven, 1** | unknown, 0 | unknown, 0 |
| `root.resolve(name)` | unproven, 1 | ambiguous, 0 | ambiguous, 0 | unproven, 1 | unproven, 1 |
| `ctx.search(String, String, SearchControls)` | unproven, 1 | ambiguous, 0 | ambiguous, 0 | unproven, 1 | unproven, 1 |
| Java getter as a property (`zis.nextEntry.name`, `entry.getName`) | n/a | not a call site | `zis.nextEntry` unproven, 1; `.name` has no row | not a call site | **`entry.getName` unproven, 1** |
| Scala `Process(command)`, `Regex.matches` | n/a | n/a | n/a | unknown, 0 | unknown, 0 |
| Scala `Process(command).!`, `"…".r` | n/a | n/a | n/a | not a call site | not a call site |

| getenv to `Runtime.exec` | 0.15.0 | 0.15.5 |
| --- | --- | --- |
| Java | inconclusive, 1 possible finding | same |
| Kotlin | inconclusive, 0 findings (`empty_selection`) | **failed**, `endpoint_role_unresolved`, exit 2. `exec(cmd)` stays unbound: `UnsupportedExternalSignatureType: The external declaration type term has no proven exact native substitution`. |
| Scala | inconclusive, 0 findings (`empty_selection`) | **failed**, `endpoint_role_unresolved`, exit 2 |

The Kotlin `java.lang` default-import diagnostic from 0.15.0 is gone. With
`build.sbt`, `(dependency-evidence)` publishes `org.scala-lang:scala-library`
`declared` `2.13.16`, which is the bifrost-dev#9325 fix. It publishes no
`scala` toolchain row, though. The `scala` on the host `PATH` is 3.8.4, so this
run can't show whether `bifrost.scala-library` activated. The Scala stdlib rows
don't change. A Maven `pom.xml` that declares scala-library 2.13.16 doesn't
change them either: `Process(command)` becomes `unproven` instead of `unknown`,
but still has 0 targets. These issues were filed from the results:

- [bifrost-dev#17165](https://github.com/BrokkAi/bifrost-dev/issues/17165)
  (P2): Kotlin overloaded JDK calls (`Path.resolve`, `DirContext.search`,
  `FileOutputStream(File)`) stay ambiguous, and `Runtime.exec(String)` is
  unbound.
- [bifrost-dev#17167](https://github.com/BrokkAi/bifrost-dev/issues/17167)
  (P2): Scala Java statics get 0 targets, `target.toFile` has no row, and
  scala-library calls stay unbound. It also asks what evidence selects
  `bifrost.scala-library`.
- Kotlin `.name` on a Java getter result is the open
  [bifrost-dev#10415](https://github.com/BrokkAi/bifrost-dev/issues/10415).
  Scala `Cipher.DECRYPT_MODE` is part of the open
  [bifrost-dev#8675](https://github.com/BrokkAi/bifrost-dev/issues/8675).

| Lead | 0.15.5 outcome | Open blockers |
| --- | --- | --- |
| jvm-zip-entry-containment | Blocked by engine | Kotlin: `Path.resolve` and `FileOutputStream(File)` are ambiguous (#17165), and `.name` has no row (#10415). Scala: `FileOutputStream(target.toFile)` is unknown (#17167). |
| jvm-jndi-filter-escaping | Blocked by engine | Kotlin: `DirContext.search` is ambiguous (#17165). The Scala row binds at Java's level (`unproven, 1`), but it can't be qualified until the Scala getenv port binds its source and sink (#17167), per the promotion criteria below. |
| jvm-aead-cipherinputstream-integrity | Blocked by engine | Kotlin: with the workspace declarations every call binds at Java's level. With the production `bifrost.jdk` pack, `cipher.init` has 0 targets (#17165), and the Kotlin getenv port still fails. Scala: `Cipher.getInstance` has 0 targets and `cipher.init` is unknown (#17167, #8675). |
| gcm-nonce-reuse-same-key | Blocked by engine | Same as the AEAD lead. Still proof-heavy for Java too. |
| lit-scala-03 `Regex` backtracking | Blocked by engine | `"…".r` is not a call site and `Regex.matches` is unknown (#17167). |
| lit-scala-05 `Process(String)` | Blocked by engine | `Process(command)` is unknown and `.!` is not a call site (#17167). |
| lit-scala-06 process-builder serialization gadget | Blocked by engine | sbt now publishes the declared scala-library version (#9325 is fixed). Scala calls into scala-library and JDK statics still don't bind (#17167). The audit finding is on Scala 3.8-RC1, and the bundle carries only scala-library 2.13. `ObjectInputStream.readObject` isn't in the probe. |
| lit-scala-08 `Parser.tokenize` | Blocked by engine | The same `Process(String)` gap (#17167). |

The sections below are the original 0.15.0 evaluation.

## Engine

Official `v0.15.0` release, `bifrost-v0.15.0-universal-apple-darwin.tar.gz`,
downloaded with `gh release download v0.15.0 --repo BrokkAi/bifrost`.

- Archive SHA-256: `c91c0bd38e4c6c0def86dc75acf8fa6d750b23a45894a28a76115fb8af034eda`. It matches the release `.sha256`.
- Binary SHA-256: `47e3e2da0a64ba65b447337b43952478deebbed7af3aa92d835d3a5ad458da96`.
- Build identity: `09a2503c5f7ced1630a9e3c445ead53dfc5925e8`, the `policy-authoring.json` pin. Model set `91461455dea3dccbaabba343d7c2fd639002cead21eca7c4786a0b03876fd013`.
- Host JDK 21.0.8. Runs report `matched toolchain jdk 21.0.8`.
- Environment: `BIFROST_OPEN_PACKS_DISABLE=1`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`.
- Workspace model: `semantic-packs/framework-decls/bifrost.jdk-framework-decls.json` 0.2.1, enabled through `probe/.bifrost/packs.json`.
- Evaluation date: 2026-11-03.

## Shared capability probes

The probes ran once per capability, and every lead below reuses the result.

### 1. Call binding to JDK members

`probe/bind/{java,kotlin,scala}/Calls.*` make the same JDK calls in each
language: ZIP entry reads, `Path.resolve`, `FileOutputStream`,
`Cipher.getInstance`/`init`, `GCMParameterSpec`, `CipherInputStream`,
`DirContext.search`, `URL.openConnection` and `System.getenv`. The table
shows `dispatch_outcome` for each call (outcome, coverage, target count).

| Call shape | Java | Kotlin | Scala |
| --- | --- | --- | --- |
| JDK constructor (`ZipInputStream(input)`, `CipherInputStream(…)`, `GCMParameterSpec(…)`, `URL(…)`) | resolved, exhaustive, 1 | unknown, open, 0 | not a call site (`new T(…)` produces no row) |
| JDK static (`System.getenv`, `Cipher.getInstance`) | resolved, exhaustive, 1 | unproven, open, 1 | unproven, open, 0 |
| Instance call, one overload (`zis.getNextEntry()`, `url.openConnection()`) | unproven, open, 1 | unproven, open, 1 | unproven, open, 1 |
| Overloaded instance call (`cipher.init(…)`, `ctx.search(…)`, `root.resolve(…)`) | unproven, open, 1 | ambiguous, open, 0 | `init`: unknown, open, 0; `search`/`resolve`: unproven, open, 1 |
| Java getter through language syntax (`zis.nextEntry.name`, `entry.getName`) | n/a | not a call site | not a call site |

`call-bindings` (`probe/queries/`) shows the cause for Kotlin, for example on
`Runtime.getRuntime().exec(cmd)`:

```
UnsupportedCallApplicability … spelling "exec"
UnsupportedExternalSignatureType: The external declaration type term has no proven exact native substitution
jvm-default-import-package-open: kotlin default import package `java.lang` has no selected source or classpath owner for `Runtime`
```

Kotlin treats `java.lang` as unowned even though the run selected the JDK.
Adding a Maven `pom.xml` (with `kotlin-maven-plugin`) or a
`build.gradle.kts` (with `jvmToolchain(21)`) doesn't change any row.
Reported as [bifrost-dev#9323](https://github.com/BrokkAi/bifrost-dev/issues/9323)
(Kotlin) and [bifrost-dev#9324](https://github.com/BrokkAi/bifrost-dev/issues/9324)
(Scala).

### 2. A shipped JDK taint rule, ported

`probe/.bifrost/policies/getenv-exec-{java,kotlin,scala}.rqlp` copies the
shipped `bifrost.security.java.system-getenv-to-runtime-exec` rule under a
research ID, changing only the selector language. It runs over
`probe/env/<language>/`, the same two-line flow in each language.

| Language | Completion | Findings |
| --- | --- | --- |
| Java | inconclusive (partial_discovery) | 1 possible, unproven, partial |
| Kotlin | inconclusive (partial_discovery) | 0; source and sink both `empty_selection` (`call_binding_selector_rejected`) |
| Scala | inconclusive (partial_discovery) | 0; source and sink both `empty_selection` (`call_binding_selector_rejected`) |

The Kotlin and Scala runs correctly stay inconclusive instead of reporting
clean. But they can't select the source or the sink, so the existing Java rule
can't be extended to these languages.

### 3. Kotlin and Scala standard libraries

`probe/bind/kotlin/Stdlib.kt` and `probe/bind/scala/Stdlib.scala` cover the
calls the Kotlin and Scala runtime leads start from. `runCatching`,
`Result.getOrElse` and `String.toByteArray` give unproven, open, 0 targets, and
`SecretKeySpec(…)` gives unknown, open, 0. In Scala, `Process(command)` and
`Regex.matches` give unknown, open, 0. `Process(command).!` and `"…".r` aren't
call sites. Both reported in bifrost-dev#9323 and #9324.

Dependency evidence and build-target ownership were also probed, in the
premium repository, because only library leads need them. Neither changes
any outcome here, since none of these leads is version-gated. Every JVM
analyzer reports `static dependency evidence is unavailable` for a Maven
`pom.xml` ([bifrost-dev#9325](https://github.com/BrokkAi/bifrost-dev/issues/9325)).

## Per-lead outcomes

The Java rows of the four JDK candidates weren't qualified here. They stay in
the [qualification queue](../stdlib/qualification-queue.md). The Java column
above shows that Java constructors and statics resolve, but instance calls stay
open-world, as the Java getenv baseline's partial finding also shows.

| Lead | Kotlin/Scala outcome | Blockers |
| --- | --- | --- |
| [jvm-zip-entry-containment](../stdlib/candidates.md#jvm-zip-entry-containment) | Blocked by engine | Kotlin and Scala `ZipInputStream`/`FileOutputStream` constructors don't bind. The `getName` read through property syntax isn't a call site. Overloaded `Path.resolve` is ambiguous in Kotlin. bifrost-dev#9323, #9324. |
| [jvm-jndi-filter-escaping](../stdlib/candidates.md#jvm-jndi-filter-escaping) | Blocked by engine | Kotlin `DirContext.search` is ambiguous with 0 targets, so the raw-filter overload can't be told apart from the filter-arguments overload. The Scala row is open. bifrost-dev#9323, #9324. |
| [jvm-aead-cipherinputstream-integrity](../stdlib/candidates.md#jvm-aead-cipherinputstream-integrity) | Blocked by engine | `CipherInputStream` and `GCMParameterSpec` constructors don't bind, `Cipher.getInstance` stays unproven, and `cipher.init` is ambiguous in Kotlin and unknown in Scala. So the AEAD transformation and the decrypt mode can't be tied to the stream. bifrost-dev#9323, #9324. |
| [gcm-nonce-reuse-same-key](../stdlib/candidates.md#gcm-nonce-reuse-same-key) | Blocked by engine | Has the same `Cipher`/`GCMParameterSpec` binding gaps, and is deferred as proof-heavy for Java too. bifrost-dev#9323, #9324. |
| lit-scala-03 `Regex` backtracking ([#16](https://github.com/BrokkAi/bifrost-packs/issues/16)) | Blocked by engine | `"…".r` isn't a call site, and `Regex.matches` gives unknown, 0 targets. A structural nested-quantifier match on a string literal can't prove the literal is compiled as a Scala `Regex`. bifrost-dev#9324. |
| lit-scala-05 `Process(String)` command text (#16) | Blocked by engine | `Process(command)` gives unknown, 0 targets, and `.!` isn't a call site. bifrost-dev#9324. |
| lit-scala-06 process-builder serialization gadget (#16) | Blocked by engine | Needs a bound `ObjectInputStream.readObject` entry point and the `scala-library` version, which doesn't publish ([bifrost-dev#9325](https://github.com/BrokkAi/bifrost-dev/issues/9325)). The audit finding is on Scala 3.8-RC1. bifrost-dev#9324. |
| lit-scala-08 `Parser.tokenize` uncaught `ParseException` (#16) | Blocked by engine | Has the same `Process(String)` binding gap. The exception path also needs a library-private exception type. bifrost-dev#9324. |

## Layout and reproduction

```
probe/
  .bifrost/packs.json                     enables bifrost.jdk-framework-decls for the jvm ecosystem
  .bifrost/policies/getenv-exec-*.rqlp    the shipped Java rule under research IDs, one per language
  bind/{java,kotlin,scala}/               the same JDK calls; Kotlin and Scala stdlib calls
  env/{java,kotlin,scala}/                getenv to Runtime.exec, one flow per language
  queries/call-bindings-*.rql             per-call binding diagnostics
  run.py                                  replays everything in a temporary root
```

Nothing was compiled or run. `run.py` copies the probe and the reviewed JDK
declaration pack into a temporary root, checks the build identity, and prints
the dispatch table, the binding diagnostics and the three policy runs as JSON:

```sh
BIFROST=/path/to/bifrost-v0.15.0/bifrost python3 -I research/kotlin-scala-jdk/probe/run.py
```

[`outcomes.json`](outcomes.json) records the engine identity, input hashes and
observations.

## Promotion criteria

- A Kotlin row can be qualified once bifrost-dev#9323 lands. Rerun
  `run.py`. Kotlin constructors and statics must reach `resolved, exhaustive`
  like Java, and the overloaded `init`/`search`/`resolve` calls must select one
  target. Then the Kotlin getenv probe must bind its source and sink. After
  that, write the rule with Kotlin positive and near-miss cases, including a
  local same-named class.
- A Scala row needs bifrost-dev#9324: `new T(…)`, parameterless and postfix
  members must be call sites with member identity. The same rerun then
  applies.
- The Scala runtime leads also need `scala-library` members to bind.
  lit-scala-06 also needs bifrost-dev#9325 for the library version.
