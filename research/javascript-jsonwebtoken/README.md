# jsonwebtoken verify calls that do not pin the algorithms (#472)

`genpacks.py` writes the four packs in `semantic-packs/npm/jsonwebtoken/` (see
that directory's README) and the two rules
`rules/bifrost.security/policies/{javascript,typescript}/jsonwebtoken-verify-algorithms-not-pinned.rqlp`.
They differ only in the language: one query with both languages has about 430
pattern nodes, and Bifrost 0.16.0 and 0.17.0 refuse a query with more than
256.
Edit the script, not its outputs; `--check` fails when they are stale.

## Placement

The packs and the rule are public: third-party npm packs serve an open
benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

## What the rule covers

The configuration part of #472, in JavaScript and TypeScript:

- on jsonwebtoken `>=4.0.0, <9.0.0`, a `verify` call with no
  `options.algorithms`: no third argument, an inline callback as the third
  argument, or an inline options object with no `algorithms` property of
  its own, or with `algorithms: null`
  (CVE-2022-23540, CVE-2022-23541, CVE-2022-23539);
- on `>=4.0.0, <10.0.0`, an `algorithms` array literal that contains `"none"`,
  in an options object with no spread (a later spread may replace the list).
  The value must be the array itself: `list.filter((a) => a !== "none")`
  names `"none"` only to drop it, and `"none"` must be an element of the
  array, not inside a conditional element. The key argument must not be a
  nonempty string literal: with a nonempty key jsonwebtoken rejects unsigned tokens
  whatever the list says, so `"none"` matters only when the key, a variable
  or key callback, is empty at run time.

It is an `assertion` rule, like the urllib3 TLS rule: each arm is a
`resolved-call` on an exact pack member with a `call-shape` on the call's own
arguments. A shorthand `{ algorithms }` is an identifier inside the object,
not a keyed property, so the rule looks for both. A `match` policy cannot use `resolved-call` on Bifrost 0.16.0 and
0.17.0 ("analysis-only query values are not positive match-policy terminal
domains"). The rule does not follow values, so the options must be an object
literal in the call.

## Not covered

- Options held in a variable, returned by a helper, or spread from another
  object (`{ ...base }`): not reported, so a clean run does not show that the
  list is pinned. The issue asks for these to stay incomplete; a structural
  rule cannot mark them so.
- An `algorithms` list built elsewhere and passed by name: treated as pinned.
- The taint variant (fields of `jwt.decode(token)` used for authorization
  without a verify on the same token): it needs branch sinks.
- `express-jwt`, `jose`, `jws` and hand-written verifiers.
- Projects locked only by Yarn (`yarn.lock` is not activation evidence), and
  `jsonwebtoken` versions before 4.0.0.
