# Python web-server declaration packs

`bifrost.python-aiohttp-web-3-0-0-declarations` 0.1.0 declares the part of the
aiohttp server API that
`bifrost.security.python.aiohttp-static-follow-symlinks-affected-version` uses
(BrokkAi/bifrost-packs#440, CVE-2024-23334). It activates on `pkg:pypi/aiohttp`
`>=3.0.0, <3.9.2`, the releases whose static route serves files outside its
directory when `follow_symlinks` is on. Its record ids carry the range
(`member.python.aiohttp-web-3-0-0.<...>`).

It declares:

- the `aiohttp.web` module and its `static(prefix, path, **kwargs)` route
  definition (from 3.1.0);
- `aiohttp.web_app.Application` (alias `aiohttp.web.Application`), its
  keyword-only constructor (declared as `**kwargs`, because its set of keywords
  changed over 3.x) and `router`;
- `aiohttp.web_urldispatcher.UrlDispatcher.add_static(prefix, path, *, name=,
  expect_handler=, chunk_size=, show_index=, follow_symlinks=,
  append_version=)`, the same at every tag from 3.0.0 to 3.9.1.

`Application.router` is a read-only property that returns the application's
`UrlDispatcher`. A declared property carries no type on Bifrost 0.16.0 and
0.17.0, so `router` is declared as an instance field of that type, which is what
a caller observes. A call through it binds to `add_static`, but only with
declared proof (see the rule).

The pack declares the `aiohttp.web` module, not `aiohttp`, so it does not
collide with the client packs in `../http-client/`, which declare `aiohttp` on
3.12.8 and later.

`research/python-aiohttp-static/genpacks.py` writes the pack, and `--check`
fails when it is stale. `--verify-source <aiohttp clone>` checks every 3.x tag
before 3.9.2 (47 tags, 0 mismatches):
- the `add_static`, `Application.__init__`, `router` and `web_routedef.static`
  signatures;
- that the containment check runs only when `follow_symlinks` is off;
- that 3.9.2 no longer gates the check.

Releases before 3.0.0 are not claimed. It has its own job in
`native-generation.json`, and `packs/v0.25.0` delivers it.
