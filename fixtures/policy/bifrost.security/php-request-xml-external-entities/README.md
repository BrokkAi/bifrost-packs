# PHP request XML parsed with external entities fixture

Qualifies `bifrost.security.php.request-xml-external-entities` for the
runtime-version-independent part of BrokkAi/bifrost-packs#310 (CVE-2023-3823,
[GHSA-3qrf-m4j2-pcrr](https://github.com/php/php-src/security/advisories/GHSA-3qrf-m4j2-pcrr)).
The sources are `$_GET`, `$_POST`, `$_REQUEST`, `$_COOKIE` and
`file_get_contents('php://input')`. The sinks are the XML argument of
`simplexml_load_string`, `new SimpleXMLElement`, `DOMDocument::loadXML` and
`XMLReader::XML` when the options turn on entity substitution or external-DTD
loading. The global-state part of the CVE needs runtime and loaded-extension
evidence and is not covered.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-xml-summaries` (`semantic-packs/php/xml/`) comes from the
native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-simplexml` | `simplexml_load_string` with one dangerous flag: `php://input`, through `trim`, a named `options:` argument, the integers `2` and `0x2`, and a named `filename:` on the body source | 5 definite (lines 5, 11, 16, 21, 26), `proven_by_summary` |
| `positive-flag-union` | `LIBXML_NONET \| LIBXML_NOENT \| LIBXML_NOCDATA`; `$extra \| LIBXML_NOENT` | 2 definite (lines 5, 10), `inconclusive`: an operator leaves PHP procedure semantics unproven (bifrost-dev#4679) |
| `positive-xmlreader` | `XMLReader::XML`, static and on an instance | 3 definite (lines 5, 11, 17), `inconclusive`: methods are not certified families (bifrost-dev#21451), and `read()` has no summary |
| `possible-dom-and-constructor` | `DOMDocument::loadXML`, `new SimpleXMLElement` | 3 possible (lines 8, 15, 20), `inconclusive`: dispatch is not proven (bifrost-dev#21451) |
| `near-miss` | default options, `LIBXML_NONET \| LIBXML_NOCDATA`, `0`, `LIBXML_NOENT \| LIBXML_NO_XXE`, a constant document with `LIBXML_NOENT` and with variable options, a project class's `loadXML`, a namespaced `simplexml_load_string`, `loadXML` and `XMLReader::XML` with `LIBXML_NONET` | 0, `proven_by_summary` |
| `unknown-computed-options` | options from a parameter, a local, a property, a project constant, `getenv`, a conditional, a masked expression, a project constant named `LIBXML_PARSE_OPTIONS` alone and in a union, the save option `LIBXML_NOXMLDECL`, the integer `8388610` and `LIBXML_NOENT \| 8388608` (libxml before 2.13 ignores that bit), the string `'2'` alone and in a union, the array element `$flags[2]` in a union, the float `2.0` | 0, `inconclusive`: one "candidate selection is undecided" gap on each of the 16 calls |
| `unknown-call-spelling` | `loadXml` and `SimpleXML_Load_String` (bifrost-dev#18357, #18312), and `flags:` named on a method (bifrost-dev#21452) | 0, `inconclusive`: one binding gap on each of the 3 calls |

The `unknown-` cases contain real vulnerabilities. They pin that the engine
says it can't decide them. Move a call to a positive case once it binds.

## Validation

Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`, archive
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`), evaluation date
`2026-12-14`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh cache per run.

The bundle holds the packs that `packs/v0.23.0` delivers: the `packs/v0.22.0`
native bundle (`bifrost.public.packs-0.22.0-native.tar.gz`, SHA-256
`8b43a6a4b83742225b50ee4845890bf7cb7aa23b838345845b1612173d93b36a`) with
`bifrost.php-builtin` 2026.12.14 (shard
`68bb147728db1779c5290b343f98ade296538ebdf04c9c0f12db1855d8c90122`),
`bifrost.php-xml-summaries` 0.3.0 and `bifrost.php-network-summaries` 0.2.0. The
released `bifrost-semantic-pack` 0.15.5 (archive SHA-256
`5d14ed6bb2d35c6804817527d8ece3223d2ee282ec01244e0947e6c10837f76d`) generated
them in linux/amd64 Docker. The workspaces hold no copy of the summary packs, so
the cases test the delivered ones. Every case matches the table.

Comparison runs on the same engine, made with a workspace copy of the summary
pack:

- With the unchanged `packs/v0.22.0` bundle, `positive-simplexml` and
  `near-miss` are `not_run`: the parser locators do not resolve, because that
  pack has no XML stubs. The rule does not report a false clean.
- Without `bifrost.php-xml-summaries`, `positive-simplexml` is inconclusive with
  its five findings as possible, and `near-miss` is inconclusive with none.
- The nine `php-request-input-to-proc-open-command` cases and the seven
  `php-network-effect-boundary` cases give the same outcome and the same
  findings with the old and the new `bifrost.php-builtin`. Only the resolved
  policy hash in the taint findings differs.

## Known limits

- The XML must be a string. `simplexml_load_file`, `DOMDocument::load` and
  `XMLReader::open` take a file or URL (BrokkAi/bifrost-packs#316).
- Entity loading turned on without an option is not checked:
  `DOMDocument::$substituteEntities`, `$resolveExternals` and
  `$validateOnParse`, and `XMLReader::setParserProperty`.
- `Dom\XMLDocument::createFromString` and `XMLReader::fromString` (PHP 8.4) are
  not sinks.
- A parser called through a `use function … as` or `use … as` alias is not a
  candidate. Nothing in the report says so.
- `LIBXML_*` names are matched by name, not resolved to PHP's constant. A
  namespace that declares its own `LIBXML_NO_XXE` or `LIBXML_NONET`, or a
  polyfill that defines `LIBXML_NO_XXE` as 0 on an older PHP, can hide a
  finding (bifrost-dev#21487).
- Framework request objects are not sources.
