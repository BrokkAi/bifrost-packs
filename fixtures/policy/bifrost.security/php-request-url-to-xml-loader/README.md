# PHP request value that chooses an XML location fixture

Qualifies `bifrost.security.php.request-url-to-xml-loader` for the
runtime-version-independent part of BrokkAi/bifrost-packs#316 (CVE-2025-1219,
[GHSA-p3x9-6h7p-cgfc](https://github.com/php/php-src/security/advisories/GHSA-p3x9-6h7p-cgfc)).
The sources are `$_GET`, `$_POST`, `$_REQUEST` and `$_COOKIE`. The sinks are the
file name or URL of `simplexml_load_file`, `DOMDocument::load` and
`XMLReader::open`. The redirect charset bug itself needs PHP runtime version
evidence and is not covered.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-xml-summaries` (`semantic-packs/php/xml/`) comes from the
native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-simplexml` | `simplexml_load_file` with the request value directly, through `trim`, as a named `filename:`, inside a local path, and inside a URL with a fixed host | 5 definite (lines 5, 10, 15, 20, 25), `proven_by_summary` |
| `positive-local-variable` | `simplexml_load_file($url)` after `$url = trim($_POST['url'])` | 1 definite (line 6), `inconclusive`: a location in a variable is also undecided |
| `positive-xmlreader` | `XMLReader::open`, static and on an instance | 2 definite (lines 5, 11), `inconclusive`: methods are not certified families (bifrost-dev#21451) |
| `possible-dom` | `DOMDocument::load` with a request value twice, and once with a shipped path | 2 possible (lines 6, 14), none for the shipped path, `inconclusive`: dispatch is not proven (bifrost-dev#21451) |
| `near-miss` | a shipped path, a path from `__DIR__`, a request value that only picks from a fixed list, a project class's `load` and `open`, a namespaced `simplexml_load_file` | 0, `proven_by_summary` |
| `unknown-stored-configuration` | a configuration array element (all three loaders), a property that another method fills from `$_POST`, directly, through a local, through a local named `$trim` and through a function alias, a configured folder, a configuration entry picked by a request key, directly and through a method, a parameter, a project constant, one named `LIBXML_FEED_URL`, `getenv` | 0, `inconclusive`: one "candidate selection is undecided" gap on each of the 14 calls |
| `unknown-call` | `basename` on the value, an untyped receiver, the spelling `Load` (bifrost-dev#18357), `uri:` named on a method (bifrost-dev#21452) | 1 definite (line 5: `bifrost.php-file-summaries` from `packs/v0.24.0` passes the value through `basename`), `inconclusive`: gaps remain on all 4 calls |

The `unknown-` cases contain real vulnerabilities, such as `savedFeed` after
`saveFeed`. They pin
that the engine says it can't decide them.

## Validation

Same engine, bundle and settings as
[`php-request-xml-external-entities`](../php-request-xml-external-entities/README.md#validation),
evaluation date `2026-12-14`. Every case matches the table.

Comparison runs on the same engine, made with a workspace copy of the summary
pack:

- With the unchanged `packs/v0.22.0` bundle, `positive-simplexml` and
  `near-miss` are `not_run`: the loader locators do not resolve. The rule does
  not report a false clean.
- Without `bifrost.php-xml-summaries`, `positive-simplexml` is inconclusive with
  its five findings as possible.
- `bifrost.security.php.request-xml-external-entities` reports nothing on the
  positive and possible cases here, and this policy reports nothing on that
  policy's, so one call never gets both findings. No other PHP policy in this
  repository has a URL or path sink.
- The cases of `php-request-xml-external-entities` give the same results with
  `bifrost.php-xml-summaries` 0.2.0 as with 0.1.0.

## Known limits

- A request value inside a URL with a fixed host is reported, although the client
  can then change only the path or query on that host.
- A location in a variable, constant, property, array element or call result
  always leaves the run inconclusive, also when it is safe, because it may come
  from storage that the engine can't see. Literals, `__DIR__`, direct
  superglobal reads and `trim` of those don't. If no file in the
  run reads a request value, the run is complete: there is nothing to follow.
- `new SimpleXMLElement($url, 0, true)`, `DOMDocument::loadHTMLFile`, the schema
  and XInclude loaders, and the PHP 8.4 `XMLReader::fromUri` and
  `Dom\XMLDocument::createFromFile` are not sinks.
- Framework request objects are not sources.
