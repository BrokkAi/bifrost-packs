# Handlebars and ejs template source (#470)

`genpacks.py` writes `semantic-packs/npm/handlebars/javascript/` and
`semantic-packs/npm/ejs/javascript/` (see those directories' READMEs). The
rule is `rules/bifrost.security/policies/javascript/process-input-to-template-engine-source.rqlp`.

## Placement

The packs and the rule are public because they serve an
open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

## Version gates

ejs runs `<% %>` blocks as JavaScript, by design, so an attacker-written
template is code on every release. The ejs pack covers the releases where its
signatures hold, and its sink has no gate.

Handlebars compiles a template inside a sandbox that is meant to hold, and
treats escapes as vulnerabilities. Every release before 4.7.10 has a
published one that runs code from the template text, according to OSV
(checked 2026-12-15):

- CVE-2019-20920 (`lookup` helper, d5413781), fixed in 4.5.3;
- CVE-2021-23369 (strict-mode lookups, b6d3de71), fixed in 4.7.7;
- CVE-2026-33937, CVE-2026-33938 and CVE-2026-33940 (AST type confusion),
  fixed in 4.7.9;
- CVE-2026-106445 and CVE-2026-106446, fixed in 4.7.10.

No escape is known in 4.7.10, the latest release. So, as with lodash's deep
setters (#466), Handlebars gets an affected pack (`>=3.0.2, <4.7.10`, ids
carrying `-3-0-2`) and a fixed one (`>=4.7.10, <5.0.0`). The rule names
only the affected members. A template an attacker writes for 4.7.10 can
still emit unescaped HTML with `{{{ }}}`, but that is an XSS concern, not
code execution, and is out of this rule's scope.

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
