# Handlebars and ejs template source (#470)

`genpacks.py` writes `semantic-packs/npm/handlebars/javascript/` and
`semantic-packs/npm/ejs/javascript/` (see those directories' READMEs). The
rule is `rules/bifrost.security/policies/javascript/process-input-to-template-engine-source.rqlp`.

## Placement

The packs and the rule are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

## Why no version split

ejs runs `<% %>` blocks as JavaScript, by design. Handlebars compiles a
template to a function inside a sandbox that keeps being escaped: CVE-2019-20920
(`lookup` helper, d5413781), CVE-2021-23369 (strict-mode lookups, b6d3de71)
and CVE-2026-33937. An attacker-written template is unsafe on every release of
both, so unlike lodash's deep setters (#466) there is no fixed range to tell
apart. Each pack covers the releases where its signatures hold.

## Version facts (checked 2026-12-15 against git tags and the npm registry)

- handlebars: `hb.compile = function(input, options)` from 1.1.0 and
  `hb.precompile = function(input, options)` from 3.0.2, through 4.7.10 (the
  latest). The pack starts at 3.0.2.
- ejs: `compile(template, opts)` from 2.3.1 and `render(template, d, o)` from
  2.5.1, through 7.0.2 (the latest). From 4.0.1 the package publishes
  `lib/esm/ejs.js` with only a default export, beside `lib/cjs/ejs.js`.

## Real projects (Bifrost 0.16.0)

Each probe copy adds `engines.node` `22.11.0`, which the Node runtime model
needs.

- express-generator (ejs 2.6.2 pinned, no lockfile in the repository): the
  probe copy adds a `package-lock.json` locking the five declared
  dependencies. The repository's `.gitignore` lists `package-lock.json`, and
  the engine skips ignored files, so the probe also drops that line. Then the
  ejs pack activates and `ejs.render(contents, locals, {...})` at
  `bin/express-cli.js:401` binds to `render-3`. 0 findings, 5.5 s CPU: the
  template text is read from the generator's own `templates/` files.
- plop (Yarn Berry lockfile): the lockfile is read, but it locks handlebars at
  both 4.7.7 and 4.7.8, and a pack does not activate on a package locked at
  more than one version. 0 findings, 13 s CPU, inconclusive. Its
  `handlebars.compile(template)` compiles plopfile templates, not process
  arguments.

## Not done

- `Handlebars.create()` environments: the call's result is an untyped object,
  so its `compile` doesn't bind to a module member.
- `registerPartial`, `ejs.renderFile` and Express views take a file or a
  registered name rather than template text.
- pug, nunjucks and other engines.
- Native packaging of the two packs.
