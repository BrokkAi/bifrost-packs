# PHP XML parser summaries

`bifrost.php-xml-summaries` 0.3.0 is a pack with reviewed procedure
summaries for the PHP calls on the path from a request value to an XML parser or loader.
The `request-xml-external-entities` (BrokkAi/bifrost-packs#310) and
`request-url-to-xml-loader` (BrokkAi/bifrost-packs#316) security policies use
them. The declarations come from the
`bifrost.php-builtin` native pack, version 2026.12.13 or later, which has no
summaries.

## Reviewed claims

The claims follow the PHP manual page of each function or method. Each
supported argument count has its own summary.

| Target | Arguments | Transfer |
| --- | --- | --- |
| `file_get_contents` | 1 to 5 | filename to the result |
| `simplexml_load_string` | 1 to 5 | data to the returned object |
| `simplexml_load_file` | 1 to 5 | filename to the returned object |
| `SimpleXMLElement::__construct` | 1 to 5 | data to the new object |
| `DOMDocument::__construct` | 0 to 2 | version and encoding to the new object |
| `DOMDocument::loadXML` | 1 to 2 | source to the document (receiver) |
| `DOMDocument::load` | 1 to 2 | filename to the document (receiver) |
| `XMLReader::XML` | 1 to 3 | source to the returned reader |
| `XMLReader::open` | 1 to 3 | URI to the returned reader |

- `file_get_contents` carries its filename to the result because whoever
  chooses the filename or URL chooses the content; with a `data:` URL the
  content is the filename itself. The same holds for `simplexml_load_file`,
  `DOMDocument::load` and `XMLReader::open`.
- The class name, options and namespace arguments don't reach the result.
- The boolean results of `DOMDocument::loadXML` and `DOMDocument::load` carry no document content.
- `XMLReader::XML` and `XMLReader::open` are declared static. Called on an instance, it loads that
  instance and returns a boolean. The static summaries have no receiver, so they
  do not describe that write. A reader gives out content only after a call
  such as `read`, `expand` or `readOuterXml`. Those have no summary, so a flow
  through them is inconclusive, not clean.

The summaries also declare a `possible` `bifrost.network_io` effect where a call can
open a URL: `file_get_contents`, `simplexml_load_file`, `DOMDocument::load` and
`XMLReader::open` through their location; `simplexml_load_string`,
`SimpleXMLElement::__construct` and `XMLReader::XML` when they get options, which
can turn on external entities or a DTD; and `DOMDocument::loadXML` always,
because properties of the document can turn them on. Without the effect, a
complete summary would tell a network-effect policy that the call does no
network access. File access is not recorded.

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. The native job `php-xml-summaries` delivers it from
`packs/v0.23.0` on; its spec is `semantic-packs/php/php-xml-summaries.spec.json`.
