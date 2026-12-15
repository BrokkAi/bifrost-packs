# Java default DocumentBuilderFactory XXE fixture

Qualifies `bifrost.security.java.document-builder-factory-xxe` for
BrokkAi/bifrost-packs#306 (CVE-2026-54082): a `DocumentBuilder` from a JDK
`DocumentBuilderFactory` that still resolves DTDs and external entities. The
policy is opt-in. Every member binds through the generated JDK shard, so the
fixture needs no dependencies and no workspace semantic models.

The factory is the typestate subject, from `newInstance()`,
`newDefaultInstance()`, `newNSInstance()` or `newDefaultNSInstance()`.
`newDocumentBuilder()` is reported unless, at that point, one of these holds:

- `setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)`;
- `setFeature` with `XMLConstants.FEATURE_SECURE_PROCESSING` (or its URI) and
  `true`;
- `setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "")`;
- `setFeature` with `external-general-entities` and
  `external-parameter-entities` set to `false`, and
  `nonvalidating/load-external-dtd` set to `false`.

Each defense is tracked on its own, so a later call that turns one back off
(`disallow-doctype-decl` set to `false`, `ACCESS_EXTERNAL_DTD` set to another
value, an entity feature set back to `true`) undoes it, and the factory is
still safe if another defense holds. An explicit `ACCESS_EXTERNAL_DTD` value
overrides secure processing in either order on JDK 21.0.8, so secure
processing counts only while that attribute has no explicit value, and
`ACCESS_EXTERNAL_DTD` set to `""` stays safe when secure processing is turned
off later.

On the JDK 21.0.8 built-in parser, each of these stops a document from reading
a local file through an external entity and from fetching an external DTD.
With only the two entity features off, the parser still fetches a DTD named in
`<!DOCTYPE r SYSTEM "...">`, so the last form needs all three settings. Turning
off only general entities is not enough (the parser still fetches a
parameter-entity DTD), and neither is `load-external-dtd` alone or
`setExpandEntityReferences(false)`.

A feature name or value, or an `ACCESS_EXTERNAL_DTD` value, that isn't a
literal moves the factory to an undecided state that is never reported.
`newInstance(String, ClassLoader)` names its implementation and is not a
subject. A builder that only calls `newDocument()` in the same expression
parses nothing and is not reported.

## Cases

- **`positive/`**, each reported:
  - `FormReader.java:10`: `DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(..)`,
    the shape of `GFPDAcroForm.getdynamicRender` before the CVE fix.
  - `FormReader.java:14`: `newDefaultInstance()`, builder returned.
  - `FormReader.java:18`: `newNSInstance()`, builder stored in a local and
    then parsed (the veraPDF code is this form).
  - `FormReader.java:24`: `newDefaultNSInstance()`, `parse(InputStream, String)`.
  - `FormReader.java:29`: the factory stored in a local whose first call is
    `newDocumentBuilder()`.
- **`not-tracked/`**: ten factories that are configured and still unsafe
  (`setNamespaceAware` and other setters only; general entities off but
  parameter entities on; `disallow-doctype-decl` set to `false`;
  `load-external-dtd` off; secure processing off with external DTDs allowed;
  `disallow-doctype-decl` set to `true` and then `false`; `ACCESS_EXTERNAL_DTD`
  set to `""` and then `"all"`; both entity features off and then general
  entities back on; secure processing on and then `ACCESS_EXTERNAL_DTD` set to
  `"all"`; both entity features off with external DTD loading still on).
  Each should be reported. Bifrost 0.16.0 and 0.17.0 lose the factory at its
  first setter call ("subject access path unavailable at observation") and
  report none of them: BrokkAi/bifrost-dev#21755.
- **`near-miss/`**, no findings: each hardening form above, secure processing
  turned off again while `disallow-doctype-decl` still holds,
  `ACCESS_EXTERNAL_DTD` set to `""` before secure processing is turned off, a hardening call
  in a `try` that rethrows, `newInstance(String, ClassLoader)` (in a local and
  chained), a chained builder used only for `newDocument()`, and a workspace
  `XmlFactory` with the JDK's method names.
- **`unknown/`**, no findings: a feature name in a constant, a feature value
  from a parameter, an `ACCESS_EXTERNAL_DTD` value from a parameter, hardening in a helper method, and a hardening call in a
  `try` whose `catch` only logs. The last one is unsafe when `setFeature`
  throws; the rule does not report it.

Because of bifrost-dev#21755, only three `near-miss/` cases are evidence today:
the chained `newInstance(String, ClassLoader)`, the chained `newDocument()`
and the workspace look-alike. The others, and every `unknown/` case, report
nothing because the factory is lost at its first setter call, not because
the automaton accepted them. They are here so the rule is checked when that
issue is fixed.

The four workspaces are side by side, not nested.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`), JDK Temurin
21.0.8, evaluation date `2026-12-15`. The packs are `packs/v0.23.0` as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`. Each workspace ran on its own as a git
repository, with `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

| Workspace | 0.16.0 | 0.17.0 |
| --- | --- | --- |
| `positive/` | 5 possible | 5 possible |
| `not-tracked/` | none | none |
| `near-miss/` | none | none |
| `unknown/` | none | none |

Every run is inconclusive (`partial_discovery`). Findings are possible
(bifrost-dev#9431).

Real projects, same setup. Each was cut down to the files that use
`DocumentBuilderFactory`, with a pom that has no dependencies:

- joychou/java-sec-code `4711f4e`: 3 findings on both releases.
  `XXE.java:240` (`/DocumentBuilder/vuln`, parses the request body) is a true
  XXE. `SafeDomainParser.java:33` and `:89` parse an XML file from the
  application's own class path with a default factory: right about the
  factory, but the input is not attacker-controlled. `XXE.java:292` (XInclude
  enabled, default factory) is missed because of bifrost-dev#21755. The two
  hardened handlers report nothing.
- OWASP WebGoat `f45c6f3` (`ChainedXmlService`) and SasanLabs VulnerableApp
  `e2897ed` (`XXEVulnerability`): both factories are hardened with secure
  processing and an empty `ACCESS_EXTERNAL_DTD`; no finding. Both configure
  the factory first, so this is not evidence (bifrost-dev#21755).
- Apache Derby `4253dcf`, whole tree, 0.17.0 only: no finding, 1713 s of CPU.
  Four of its factories, two of them chained, are in build tools that extend Ant's `Task`, which is
  not in the tree, so Bifrost won't bind `DocumentBuilderFactory` there
  ("supertype is unresolved and may declare a member type
  DocumentBuilderFactory"). The chained factory in
  `LuceneSupportTest.parseXMLDocument` (a test that parses its own output) is
  not reported either, and the run's diagnostics don't name that file.
- veraPDF validation-model, before and after the CVE fix (`cacd9436`): no
  finding. Its veraPDF dependencies are `1.31.0-SNAPSHOT` builds that are not
  in Maven Central, so neither the full module nor a cut-down copy binds
  `DocumentBuilderFactory`. `positive/` holds the same form instead.
