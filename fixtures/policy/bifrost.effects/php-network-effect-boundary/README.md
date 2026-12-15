# PHP network-effect boundary (`curl_exec`)

Fixtures for `bifrost.effects.php.selected-boundary-no-network-io`, the PHP row
of the network-effect boundary family (BrokkAi/bifrost-dev#3387, row #3460).
Each case directory is a workspace: its `.bifrost/policies/` copy is the
shipped specialization with the declaration selection configured to the
namespace function `App\total`, and its `.bifrost/semantic-models/` copy is
`semantic-packs/web-network/php/bifrost.web-network-php.json` byte for byte.

The reviewed model declares `bifrost.network_io` on the cURL builtin
`curl_exec` at written arity one, as a member of PHP's global-namespace
scaffold (`_php_global_.curl_exec`), and declares `curl_init` effect-free so a
handle allocation does not leave coverage open. The call site binds that
identity through PHP's own function lookup, never by spelling: an unqualified
call tries the caller's namespace first and reaches the global builtin only
when the workspace declares no function of that name there.

Validated with released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) and 0.17.0 (build identity
`3613a7a03138a7d5a94f00d4daed4d5af57936b2`) and the `packs/v0.23.0` native bundle.
Both give the results in this table. Configured policy hash:
`6de4652e2275829eea9f131d8bc81cda319fa738c9f15e9783bbd4c2e397e4ca`.

```bash
bifrost --root fixtures/policy/bifrost.effects/php-network-effect-boundary/<case> \
  --no-builtin-policies \
  --policy-file .bifrost/policies/selected-boundary-no-network-io.rqlp \
  --format json
```

| Case | Exit | Completion | Findings | Witness |
| --- | --- | --- | --- | --- |
| `finding` | 1 | complete | 1, `PriceCalculator.php:10` | `App.total -> App.record -> App.deliver -> _php_global_.curl_exec/1` |
| `direct` | 1 | complete | 1, `PriceCalculator.php:8` | `App.total -> _php_global_.curl_exec/1` (written `\curl_exec`) |
| `recursion` | 1 | complete | 1, `PriceCalculator.php:6` | `App.total -> App.accumulate -> App.record -> App.deliver -> _php_global_.curl_exec/1` |
| `finding-stream-url` | 1 | complete | 1 possible, `PriceCalculator.php:7` | `App.total -> _php_global_.file_get_contents/1` (see below) |
| `corrected` | 0 | complete | 0 | the caller owns the transfer; the boundary reaches only `sum_lines` |
| `near-miss-namespaced-curl-exec` | 0 | complete | 0 | `curl_exec` resolves to the userland `App\curl_exec` |
| `near-miss-uncalled-helper` | 0 | complete | 0 | `deliver` reaches the builtin, but nothing selected calls it |
| `unresolved` | 2 | inconclusive (`capability_incomplete`) | 0 | `\Vendor\Billing\dispatch` has no definition and no model |

`finding-stream-url` was added on released Bifrost 0.16.0 with the native
`bifrost.php-xml-summaries` 0.3.0 from `packs/v0.23.0`. That pack and
`bifrost.php-network-summaries` 0.2.0 declare a `possible` `bifrost.network_io`
effect on the builtins that can open a URL or a socket: `file_get_contents`,
`fopen`, `fsockopen`, `stream_socket_client`, `simplexml_load_file`,
`DOMDocument::load`, `DOMDocument::loadXML`, `XMLReader::open`, and the XML string
parsers when they get options. A native summary without that effect would turn
this case from inconclusive into a clean run. Known limit: the effect doesn't
depend on the argument, so a boundary that only reads a local file with
`file_get_contents` is reported too.

Both 0.16.0 and 0.17.0 report a finding from a `possible` effect as `possible`,
because the policy sets `treat-may-as-finding`. Without it, 0.17.0 withholds the
finding and the run ends inconclusive (#708).

The corrected verdict depends on exhaustive coverage. Out-of-tree probes on
Bifrost 0.14.0: the `finding` tree without the model, a `curl_exec` call
written at arity two, and the `corrected` tree with its loop replaced by the
unmodeled builtins `array_sum(array_column(...))` each end inconclusive
(exit 2) with no finding. A second activated pack that also publishes the
`_php_global_` scaffold does not change the `finding` result.
