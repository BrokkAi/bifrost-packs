# Shopify app rule leads (PHP and TypeScript)

Rule leads mined on 2026-11-29 for Shopify apps built on PHP (Laravel) and
TypeScript (Remix, React Router, Express, Next.js). Sources:

- Fix commits and repository security advisories from roughly 2023 to
  November 2026 in Kyon147/laravel-shopify (with osiset/laravel-shopify
  history), Shopify/shopify-api-php, phpclassic/php-shopify,
  Shopify/shopify-app-js, Shopify/shopify-app-template-react-router,
  Shopify/shopify-app-template-remix, Shopify/hydrogen, Shopify/cli and the
  community template kinngh/shopify-nextjs-prisma-app.
- Two repository advisories: GHSA-vj26-42vf-4x4v (laravel-shopify,
  cross-store authorization bypass and billing manipulation) and
  GHSA-3h8r-q86m-44c7 (shopify-app-js, App Proxy HMAC validation). The global
  advisory database lists no newer `@shopify/*` or composer advisory for these
  packages.
- Shopify's published app requirements on shopify.dev: authorization-code
  grant, ID tokens, webhook verification, app proxy authentication,
  compliance webhooks, API versioning, iframe protection, billing and GraphQL
  Admin errors.

Each lead is filed as one issue and is a queued research candidate, not a rule
or a vulnerability report. A lead was kept only when it points to a fix
commit, an advisory, or an explicit Shopify requirement with a doc link. The
issues hold the pre-fix files and lines, the theoretical policy, the
qualification cases and the required capabilities.

Placement: every lead needs a third-party model (Laravel, Blade, Remix, React
Router, Next.js, the Shopify PHP and Node SDKs). No Shopify model exists in
this repository or in bifrost-premium-packs, and the premium Packagist and npm
ecosystem reviews do not cover Shopify. The open or premium choice is an
open-core classification decision (#393). #548 shares its state round-trip
contract with the premium `league/oauth2-client` lead.

Counts: 9 PHP, 8 TypeScript and 7 that span both languages (16 leads apply to
PHP, 15 to TypeScript). The kinngh template and part of the Shopify/cli
evidence are JavaScript; the policies apply to JavaScript and TypeScript alike.

| Issue | Language | Category | Evidence | Kind | Existing rule | Contract |
| --- | --- | --- | --- | --- | --- | --- |
| [#536](https://github.com/BrokkAi/bifrost-packs/issues/536) | PHP | tenant isolation | GHSA-vj26-42vf-4x4v, [laravel-shopify@8d978f27](https://github.com/Kyon147/laravel-shopify/commit/8d978f27eb2f24550b49cbbb64d193753be361ab) | taint | none | Model tenant shop lookups keyed by request input instead of the authenticated shop |
| [#538](https://github.com/BrokkAi/bifrost-packs/issues/538) | PHP | authentication | GHSA-vj26-42vf-4x4v, [laravel-shopify@8d978f27](https://github.com/Kyon147/laravel-shopify/commit/8d978f27eb2f24550b49cbbb64d193753be361ab) | structural | none | Model authentication middleware that skips verification on a request-URI substring |
| [#539](https://github.com/BrokkAi/bifrost-packs/issues/539) | PHP | billing | GHSA-vj26-42vf-4x4v, [laravel-shopify@8d978f27](https://github.com/Kyon147/laravel-shopify/commit/8d978f27eb2f24550b49cbbb64d193753be361ab), [laravel-shopify@da9aa337](https://github.com/Kyon147/laravel-shopify/commit/da9aa33795276361345b5e62e0dafb53689b802e) | typestate | none | Model billing callbacks that activate a charge_id without reading back its status and terms |
| [#541](https://github.com/BrokkAi/bifrost-packs/issues/541) | PHP | authentication | [laravel-shopify@2dbbbef6](https://github.com/Kyon147/laravel-shopify/commit/2dbbbef6eacb4ce5ef53c3d612408d3691ee61af), [laravel-shopify@8d978f27](https://github.com/Kyon147/laravel-shopify/commit/8d978f27eb2f24550b49cbbb64d193753be361ab) | taint | none | Model Auth::login of a shop resolved from request input without a verified session token |
| [#542](https://github.com/BrokkAi/bifrost-packs/issues/542) | PHP | XSS | [laravel-shopify@e8199ac4](https://github.com/Kyon147/laravel-shopify/commit/e8199ac427085a9f6e428bf2f51dfcafe8184280) | taint | none | Model Blade raw output ({!! !!}) of URLs inside inline scripts |
| [#544](https://github.com/BrokkAi/bifrost-packs/issues/544) | PHP | open redirect | [laravel-shopify@7a18babd](https://github.com/Kyon147/laravel-shopify/commit/7a18babd83820b5ea76882c52009d6b886ad4436) | taint | none | Model request-controlled redirect targets in Shopify auth and billing flows |
| [#545](https://github.com/BrokkAi/bifrost-packs/issues/545) | PHP | webhook/HMAC | [osiset/laravel-shopify@10493370](https://github.com/osiset/laravel-shopify/commit/1049337063f5d656b44b03fd8a7e41c110c4223b) | comparison sink | none (JS/TS counterpart #292) | Model webhook, app proxy and session-token signatures compared without hash_equals |
| [#546](https://github.com/BrokkAi/bifrost-packs/issues/546) | PHP | OAuth/shop validation | [laravel-shopify@da91520c](https://github.com/Kyon147/laravel-shopify/commit/da91520c629350bdbbdaf41a046f8e06d5c0ea8b) | taint + sanitizer | none | Model request shop hostnames used without the anchored myshopify.com check |
| [#548](https://github.com/BrokkAi/bifrost-packs/issues/548) | PHP | OAuth/shop validation | shopify.dev authorization-code grant | typestate | none (premium league/oauth2-client lead is adjacent) | Model OAuth callbacks that exchange the code without checking state against the stored nonce |
| [#549](https://github.com/BrokkAi/bifrost-packs/issues/549) | PHP+TS | webhook/HMAC | [laravel-shopify@39a1a2f3](https://github.com/Kyon147/laravel-shopify/commit/39a1a2f32af34feb811e40a56a0e7ce773bd3957), [laravel-shopify@6b3b16ef](https://github.com/Kyon147/laravel-shopify/commit/6b3b16ef2b788298e2ad518ef73bd1725c537895), [shopify-app-js@66754635](https://github.com/Shopify/shopify-app-js/commit/6675463592123ac8f4d0151edf0600ebbc6bd3cd) | structural value flow | none | Model query HMAC messages rebuilt with form encoding (http_build_query, URLSearchParams.toString) |
| [#551](https://github.com/BrokkAi/bifrost-packs/issues/551) | PHP+TS | webhook/HMAC | [shopify-nextjs-prisma-app@dabfa7d9](https://github.com/kinngh/shopify-nextjs-prisma-app/commit/dabfa7d9a7b990fe4c0c44cb297459497a4fbdd5) | taint (provenance) | none | Model webhook HMACs computed over a re-serialized body instead of the raw request body |
| [#552](https://github.com/BrokkAi/bifrost-packs/issues/552) | PHP+TS | API usage | [laravel-shopify@44db4be3](https://github.com/Kyon147/laravel-shopify/commit/44db4be34af9b24bf99407481a0c81674b6fe1c5) | result-use obligation | none | Model GraphQL Admin mutation results used without reading userErrors |
| [#554](https://github.com/BrokkAi/bifrost-packs/issues/554) | PHP+TS | authentication | [shopify-nextjs-prisma-app@dabfa7d9](https://github.com/kinngh/shopify-nextjs-prisma-app/commit/dabfa7d9a7b990fe4c0c44cb297459497a4fbdd5) | typestate | none (#472 covers jsonwebtoken algorithm choice) | Model session-token JWTs trusted without signature, exp/nbf and aud checks |
| [#555](https://github.com/BrokkAi/bifrost-packs/issues/555) | PHP+TS | API lifecycle | [shopify-api-php@a30842cd](https://github.com/Shopify/shopify-api-php/commit/a30842cdb0f35f84833025d524321f98026f487f), [shopify-app-js@7ff44673](https://github.com/Shopify/shopify-app-js/commit/7ff44673c55254109456c00429eb826e5380a2fd), [laravel-shopify@72b75c7d](https://github.com/Kyon147/laravel-shopify/commit/72b75c7d5fd1ca77f63f1cae86cd1ad0aaa4ddd8) | configuration | none | Model Admin API version pins that are unstable, floating or past the support window |
| [#557](https://github.com/BrokkAi/bifrost-packs/issues/557) | PHP+TS | API lifecycle | [laravel-shopify@4f360b05](https://github.com/Kyon147/laravel-shopify/commit/4f360b05501d6917516e920ecfff57573eafa0d2), [shopify-app-js@c60ed9b4](https://github.com/Shopify/shopify-app-js/commit/c60ed9b4ccce1d381e5ce2684dd45dc19ba9a9eb) | structural | none | Model REST Admin API calls in apps that must use the GraphQL Admin API |
| [#558](https://github.com/BrokkAi/bifrost-packs/issues/558) | PHP+TS | webhook/HMAC | [shopify-nextjs-prisma-app@dabfa7d9](https://github.com/kinngh/shopify-nextjs-prisma-app/commit/dabfa7d9a7b990fe4c0c44cb297459497a4fbdd5), [shopify-app-js@9d0fc6fb](https://github.com/Shopify/shopify-app-js/commit/9d0fc6fb2ffa172eca086f2000e9712f43b5ef23), [shopify-api-php@4529f102](https://github.com/Shopify/shopify-api-php/commit/4529f102c04a9e4e04246c0a1f5b183c4186d0a0) | project obligation | none | Model missing mandatory compliance webhook handlers and non-401 responses to invalid webhook HMACs |
| [#560](https://github.com/BrokkAi/bifrost-packs/issues/560) | TypeScript | webhook/HMAC | GHSA-3h8r-q86m-44c7, [shopify-app-js@857c5986](https://github.com/Shopify/shopify-app-js/commit/857c59861ede50be81c1219abd75950be59ce54d), [shopify-app-js@d282da59](https://github.com/Shopify/shopify-app-js/commit/d282da59f41c6c30b086caffbd1f2278bb4385ae) | taint (parameter confusion) | none | Model app proxy requests verified on a collapsed query while handlers read duplicate parameters |
| [#561](https://github.com/BrokkAi/bifrost-packs/issues/561) | TypeScript | webhook/HMAC | [shopify-app-js@857c5986](https://github.com/Shopify/shopify-app-js/commit/857c59861ede50be81c1219abd75950be59ce54d), [shopify-app-js@d282da59](https://github.com/Shopify/shopify-app-js/commit/d282da59f41c6c30b086caffbd1f2278bb4385ae) | structural + taint | none | Model freshness and limit checks that pass when a request value parses to NaN |
| [#563](https://github.com/BrokkAi/bifrost-packs/issues/563) | TypeScript | open redirect | [shopify-app-js@1a6c3bf9](https://github.com/Shopify/shopify-app-js/commit/1a6c3bf98d406871801031fe6c07bd59e9448a67), [hydrogen@d3b86395](https://github.com/Shopify/hydrogen/commit/d3b863951dde8dc47c2caddf14c6f29bfec22ce3) | structural sanitizer validity | none (#473 names the correct sanitizer) | Model same-origin redirect checks that accept protocol-relative paths |
| [#564](https://github.com/BrokkAi/bifrost-packs/issues/564) | TypeScript | open redirect | [shopify-app-js@e084f75c](https://github.com/Shopify/shopify-app-js/commit/e084f75cedf8e3fcd96173006a4114369c894884), [shopify-app-js@22b7744e](https://github.com/Shopify/shopify-app-js/commit/22b7744ebdf319bdfd600e7fe57a7d4df97abe7b) | taint | none (#473 covers express res.redirect) | Model request-controlled redirect targets in Remix and React Router Shopify apps |
| [#565](https://github.com/BrokkAi/bifrost-packs/issues/565) | TypeScript | embedded-app headers | [shopify-app-js@8c177655](https://github.com/Shopify/shopify-app-js/commit/8c1776558f7da197bab2ddced12dba1367c907bb), [shopify-nextjs-prisma-app@dabfa7d9](https://github.com/kinngh/shopify-nextjs-prisma-app/commit/dabfa7d9a7b990fe4c0c44cb297459497a4fbdd5) | taint | none | Model the request shop parameter in Content-Security-Policy frame-ancestors and Link headers without sanitizeShop |
| [#567](https://github.com/BrokkAi/bifrost-packs/issues/567) | TypeScript | secrets/logging | [shopify-app-js@8689457d](https://github.com/Shopify/shopify-app-js/commit/8689457d81534f896dd3efa6633934716ed49458), [shopify-app-js@d7be864a](https://github.com/Shopify/shopify-app-js/commit/d7be864ada393dc3c30e66e36bec4d657e2357ee), [shopify-app-js@2134336f](https://github.com/Shopify/shopify-app-js/commit/2134336fc3790b4c8208279dc7bcb6510888f7e6) | taint | gap: bifrost.security.rust.cleartext-logging is Rust-only | Model Shopify access tokens, OAuth bodies and credential headers reaching logs |
| [#568](https://github.com/BrokkAi/bifrost-packs/issues/568) | TypeScript | secrets/logging | [shopify-app-js@6c95ae1e](https://github.com/Shopify/shopify-app-js/commit/6c95ae1ed2975610b0f72971bba05b5fe15bb992) | configuration (key reuse) | none | Model the Shopify app secret reused as a cookie or session signing key |
| [#569](https://github.com/BrokkAi/bifrost-packs/issues/569) | TypeScript | API usage | [cli@e06668f0](https://github.com/Shopify/cli/commit/e06668f0f6513b60cc037f4a327ad97b3e8dbed8), [cli@323f3323](https://github.com/Shopify/cli/commit/323f33238897988db3df19833498bc8188358fa5), [cli@5117a7f6](https://github.com/Shopify/cli/commit/5117a7f6d67bbc7ee605b0d5b5e81b57fc0c1cec) | structural | none (network-call-in-loop is adjacent; Python #437) | Model Shopify GraphQL throttling detected only by HTTP 429, and Retry-After seconds used as milliseconds |

## Existing rules and gaps

None of the 43 shipped rules that declare PHP or TypeScript (rules 0.18.1,
packs 0.18.0) should plausibly fire on the pre-images of these fixes:

- #567: the only cleartext-logging rule is
  `bifrost.security.rust.cleartext-logging`, which is Rust-only.
- #545: the JavaScript/TypeScript form of the comparison is #292; no PHP
  counterpart exists.
- #544, #563, #564: the open-redirect leads #473 (express) and #267 (ASP.NET
  Core) are not shipped rules.
- #541: #3 covers a verifier result that does not gate session issuance.
  #541 is the case with no verifier on the path at all.

## Analyzer capabilities that block several leads

- A Laravel request source model, route-to-middleware binding, and Auth/Guard
  and Eloquent sinks: #536, #538, #539, #541, #544, #546, #548.
- Raw versus parsed request-body provenance (Fetch `Request`, Express, Next.js
  API routes, Laravel `getContent`): #551, #549.
- Remix and React Router `loader`/`action` entry points, with the Fetch
  `Request` as a source: #560, #563, #564, #565, #554.
- Parsing GraphQL documents held in constant strings or tagged templates
  (operation type, selection set): #552, #569, #539.
- A Blade template frontend that tracks HTML and JavaScript context and binds
  view data to template variables: #542, #544.
- Configuration reading for `shopify.app.toml` and Laravel config arrays, plus
  a commit-derived reference date: #555, #558, #557.
- A comparison-operator sink that joins both operands' provenance: #545,
  #561, and #292.

## Considered and not filed

- Webhook idempotency (`X-Shopify-Webhook-Id`, `X-Shopify-Event-Id`).
  Shopify documents it, but no fix commit was found. A rule would need effect
  analysis of each handler.
- Hydrogen storefront caching of personalized responses (a16b67b0, 1d8f2e3d,
  b2d03565) and cart-ID provenance (8aeb3728). These concern storefronts, not
  apps, and are Hydrogen-internal.
- Library-internal session-storage bugs (shopify-app-js 258ced15, 69b6d145)
  and laravel-shopify Referer-HMAC handling (90d71bd, fd52580). No caller-side
  rule could express them.
- Hydrogen CVE-2022-29230 and koa-shopify-auth CVE-2020-8176. Both are
  outside the window and in retired packages.
- Billing `isTest` left on in production. No fix commit was found.

No analyzer was run. The recall pass uses one JSON line per cited fix commit,
kept outside this repository.
