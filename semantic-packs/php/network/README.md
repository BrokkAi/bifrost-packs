# PHP URL and socket summaries

`bifrost.php-network-summaries` 0.3.0 is a pack with reviewed
procedure summaries for the PHP builtin functions on the path from a request
value to a fetched URL or a socket host. The `request-url-to-stream-open`
(BrokkAi/bifrost-packs#309), `request-host-to-socket`
(BrokkAi/bifrost-packs#314) and `request-url-to-curl` (BrokkAi/bifrost-packs#515)
security policies use them. The declarations come
from the `bifrost.php-builtin` native pack, which has no summaries; `filter_var`
needs version 2026.12.14 or later, and the curl functions 2026.12.15 or later.

## Reviewed claims

The claims follow the PHP manual page of each function. Each supported argument
count has its own summary.

| Target | Arguments | Transfer |
| --- | --- | --- |
| `filter_var` | 1 to 2 | value to the result |
| `parse_url` | 1 to 2 | URL to the result |
| `in_array` | 2 to 3 | none |
| `fopen` | 2 to 4 | filename to the returned stream |
| `fsockopen` | 1 to 2 | host name to the returned stream |
| `stream_socket_client` | 1 | address to the returned stream |
| `get_headers` | 1 to 3 | URL to the returned headers |
| `curl_init` | 0, 1 | URL to the returned handle |
| `curl_exec` | 1 | handle to the response |

- `filter_var` returns its value, converted or unchanged, or `false` or `null`
  when the filter fails. The summary is the same for every filter. A policy
  decides which filters make a value harmless; `FILTER_VALIDATE_URL` does not.
  The third argument can hold a default that becomes the result, or a callback
  that computes it, so calls with one have no summary and stay incomplete.
- The streams carry their location because whoever chooses the location chooses
  the content. `bifrost.php-xml-summaries` models `file_get_contents` the same
  way, so this pack does not repeat it.
- `in_array` returns only a boolean.
- `fsockopen` with three or more arguments and `stream_socket_client` with two
  or more write an error message into a by-reference argument. That message can
  hold the host name. The schema has no output for a by-reference argument, so
  these calls have no summary and stay incomplete (BrokkAi/bifrost-dev#19233).

- `curl_init` returns a handle that carries its URL, and `curl_exec` returns the
  response, which carries the handle, because whoever chooses the URL chooses
  the response. `curl_setopt` and `curl_setopt_array` change the handle they get,
  and the schema has no output for that, so they have no summary and stay
  incomplete.
- 0.3.0 adds `get_headers`, `curl_init` and `curl_exec` (#515). The 0.2.0
  summaries are unchanged.

The summaries of `fopen`, `fsockopen`, `stream_socket_client`, `get_headers` and
`curl_exec` also declare a
`possible` `bifrost.network_io` effect, because the argument decides whether the
call leaves the machine. Without it, a complete summary would tell a
network-effect policy that the call does no network access. File access is not
recorded.

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. The native job `php-network-summaries` delivers it from
`packs/v0.23.0` on (0.3.0 from the next packs release); its spec is `semantic-packs/php/php-network-summaries.spec.json`.
