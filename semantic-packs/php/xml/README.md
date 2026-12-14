# PHP XML parser summaries

`bifrost.php-xml-summaries` 0.1.0 is a source-only pack with reviewed procedure
summaries for the PHP calls on the path from a request body to an XML parser.
The `request-xml-external-entities` security policy uses them
(BrokkAi/bifrost-packs#310). The declarations come from the
`bifrost.php-builtin` native pack, version 2026.12.13 or later, which has no
summaries.

## Reviewed claims

The claims follow the PHP manual page of each function or method. Each
supported argument count has its own summary.

| Target | Arguments | Transfer |
| --- | --- | --- |
| `file_get_contents` | 1 to 5 | filename to the result |
| `simplexml_load_string` | 1 to 5 | data to the returned object |
| `SimpleXMLElement::__construct` | 1 to 5 | data to the new object |
| `DOMDocument::__construct` | 0 to 2 | version and encoding to the new object |
| `DOMDocument::loadXML` | 1 to 2 | source to the document (receiver) |
| `XMLReader::XML` | 1 to 3 | source to the returned reader |

- `file_get_contents` carries its filename to the result because whoever
  chooses the filename or URL chooses the content; with a `data:` URL the
  content is the filename itself.
- The class name, options and namespace arguments don't reach the result.
- The boolean result of `DOMDocument::loadXML` carries no document content.
- `XMLReader::XML` is declared static. Called on an instance, it loads that
  instance and returns a boolean. The static summary has no receiver, so it
  does not describe that write. A reader gives out content only after a call
  such as `read`, `expand` or `readOuterXml`. Those have no summary, so a flow
  through them is inconclusive, not clean.

The summaries describe value flow only. They don't record the file or network
access that a parser makes for an external entity.

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. It is source-only: no native release recipe
includes it yet.
