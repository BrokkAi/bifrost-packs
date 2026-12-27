# Bifrost 0.17.2 as packs producer and consumer (2026-12-17)

A qualification probe of released Bifrost 0.17.2 for two roles:
- as the native packs producer, in place of `bifrost-semantic-pack` 0.15.5;
- as a consumer of rules 0.24.0 + packs 0.25.0.

No pin changed. All binaries are checksum-verified release archives. Runs used JDK 21.0.8, the bundle passed through `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`, and an empty `HOME`.

## Producer: hold at 0.15.5

The 0.17.2 producer generates every spec job and recipe except `bifrost.scala-library`, which it refuses for incomplete loss accounting (bifrost-dev#20684, open). The index schema is still 5. Index entries gain a `loss_report` field, so released Bifrost 0.15.5 refuses the bundle; 0.16.0 and later install it. The minimum consumer would be 0.16.0.

The move is blocked by bifrost-dev#22041: the regenerated `bifrost.jdk` pack is now `complete`, with 0 rejects, but its member ids change. 17 of the JDK `member.<sha256>` locators pinned by six JVM security rules no longer resolve:
- `document-builder-factory-xxe` (positive fixture 5 → 0 findings);
- `zip-entry-path-traversal` (positive 17 → 13);
- `request-parameter-to-jndi-lookup`, `-ldap-filter`, `-objectinputstream` and `-processbuilder`.

Moving needs a stable-id fix in the engine, or a rules release that re-pins these locators together with the packs release.

The rest of the bundle:
- 132 of the 139 index entries are byte-identical;
- kotlin-stdlib, php-builtin and rust-stdlib are re-modelled;
- the Rust `ctor-initialization` and `incomplete` injection fixtures gain findings.

## Ruby schema-2 packs (#760)

Both the 0.15.5 and 0.17.2 producers generate `bifrost.ruby.rubygems-installer` and `bifrost.web-network-ruby`, whose shards share one activation. Both refuse `bifrost.ruby.json`: "shards must repeat the pinned activation exactly". The blockers are this repository's authored-input test, which allows schemas 8 to 45, and the multi-range shards in ruby.json, net-imap and rexml. The producer version is not one of them.

## Consumer 0.17.2 with rules 0.24.0 and packs 0.25.0

Across the 564 policy fixtures, compared with 0.16.0:

| Change | Fixtures | Engine issue |
|---|---|---|
| Default-on `python-shared-class-attribute-mutation` loses every finding in a project with a nested class whose decorated method assigns the attribute | fixture 10 → 0 | bifrost-dev#22034 (P0) |
| Ruby `network-input-to-gem-installer` loses its findings | 2 → 0 | bifrost-dev#22050 (P0) |
| Ruby net-imap and rexml findings drop from `definite` to `possible`, and the runs end `inconclusive` | 8 cases | #21894 (by design) |
| Go network effect boundary can't end `complete` (since 0.17.1) | 2 cases | bifrost-dev#22051 (P2) |
| PHP code at file scope is analyzed; every `unknown-file-scope` case now reports | 8 cases | bifrost-dev#21540 (fixed) |
| JS fs-path rules end `proven_by_summary` | 2 cases | |
| Ruby json `incomplete/string-eval` reports | 0 → 6 | bifrost-dev#21878 (fixed) |

No Java fixture changes. Catalog load with the rules 0.24.0 content takes about 0.8 s of CPU on 0.17.2, against about 3 s on 0.16.0.

0.17.1 has none of the regressions above and already carries the catalog speed-up.
