# Java ObjectInputStream read without a filter fixture

Qualifies the version-independent part of the Java CVE lead
BrokkAi/bifrost-packs#301 (CVE-2026-41586, fabric-sdk-java). The
`java.io.ObjectInputStream` documentation and JEP 290 put the defence against
hostile serialized data in an `ObjectInputFilter` set on the stream before its
first read. So a stream whose `readObject()` or `readUnshared()` runs before
`setObjectInputFilter` is reported on every JDK. The library's affected-version
part is not checked.

The policy is a typestate. Its subject is the result of
`ObjectInputStream(InputStream)`. `setObjectInputFilter(ObjectInputFilter)`
moves the stream from `unfiltered` to `filtered`, and `readObject()` or
`readUnshared()` while it is still `unfiltered` is the error. All four calls
bind with `:proof declared` to the generated JDK members. Those member IDs are
the same on Temurin 17.0.16 and 21.0.8.

The policy runs with `:unmodeled require-model`, so an unmodeled call before
the read keeps the stream's finding only when the engine can prove the
call can't reach the stream. That proof needs a fresh subject. The reviewed
`bifrost.jdk-object-input-stream-summaries` pack
([semantic-packs/jvm/object-input-stream](../../../../semantic-packs/jvm/object-input-stream/README.md))
gives the constructor an allocation of its result, and Bifrost with
[bifrost-dev#14546](https://github.com/BrokkAi/bifrost-dev/pull/14546) uses it
to make each constructed stream fresh
([bifrost-dev#14542](https://github.com/BrokkAi/bifrost-dev/issues/14542)).
The native bundle delivers the pack from `packs/v0.16.0` on, so the workspaces
don't carry a copy: on 0.16.0 a workspace copy displaces the bundled one and
leaves `java.io.ObjectInputStream` unresolved
([#666](https://github.com/BrokkAi/bifrost-packs/issues/666)). Without the
pack, or on an older engine, the stream in a method with an unmodeled call or a
second stream before the read reports nothing.

The policy is opt-in (`"activation": "opt-in"`). It does not run by default.

**Every run is inconclusive, and every finding is `possible`.** The findings
carry `typestate-external-call`, and the run reports `partial_discovery`
([bifrost-dev#10001](https://github.com/BrokkAi/bifrost-dev/issues/10001),
related to [#9431](https://github.com/BrokkAi/bifrost-dev/issues/9431)).

## Cases

- **Positives** (`src/ois/Channels.java`): a stream read with no filter, the
  same in one chained expression, a filter set only after the first read, an
  unmodeled call (`System.err.println`) between construction and the read, two
  streams read with no filter in one method, the unfiltered second of two
  streams whose first is filtered, `readUnshared()` with no filter, and caller
  bytes read in a try-with-resources stream with no filter.
- **Near misses** (`src/ois/Channels.java`): a filter set before the first
  read, a stream that is created but never read, the filtered first of two
  streams, a filter set before the read with an unmodeled call after it, a
  filter set before `readUnshared()`, an allow-list filter on a
  try-with-resources stream, and a stream that only reads primitives.
- **Incomplete** (`incomplete/`): the stream escapes to a helper that sets
  the filter. `.bifrostignore` keeps this workspace out of the parent run.

## Validation

Released Bifrost 0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin`, archive
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`) with
the `packs/v0.22.0` native bundle (SHA-256
`8b43a6a4b83742225b50ee4845890bf7cb7aa23b838345845b1612173d93b36a`) in
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`, evaluation date `2026-12-13`. Each run used
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental`, `--sources src` and a fresh `BIFROST_CACHE_DIR`. The
authored policy hash is
`47a775adfb248658784651b0f4aacea26d494c638f91141c60a0d4d075089e3c`.

- This directory, Temurin 21.0.8 and 17.0.16: inconclusive
  (`partial_discovery`), with 9 findings, all `possible`:
  `src/ois/Channels.java:13`, `:18`, `:25`, `:47`, `:55`, `:56`, `:66`, `:81`
  and `:95`. No near miss produces a finding.
- `incomplete/`, Temurin 21.0.8: inconclusive (`partial_discovery`), no finding.
- This directory, JetBrains Runtime 25.0.2: only `:13`, `:18`, `:25`, `:81` and
  `:95`. The summary pack stops before JDK 22, so a stream with an unmodeled
  call or a second stream before its read reports nothing.
- JDK 25 without a `jmods` directory (Temurin 25.0.1): no finding. Bifrost
  0.16.0 binds no JDK call there
  ([bifrost-dev#21444](https://github.com/BrokkAi/bifrost-dev/issues/21444)).

## Known limits

- Only `ObjectInputStream(InputStream)` creates a subject. A subclass
  constructor, the protected no-argument constructor, and streams returned by
  helpers are not tracked.
- `defaultReadObject()` and `readFields()` are not events.
- A read through the `ObjectInput` interface is not an event.
- A process-wide filter (`ObjectInputFilter.Config.setSerialFilter`,
  `jdk.serialFilter`, a filter factory) is deployment knowledge that the
  policy can't see. Those streams are still reported for review.
- The policy does not judge whether a filter set with `setObjectInputFilter`
  is strict enough.
