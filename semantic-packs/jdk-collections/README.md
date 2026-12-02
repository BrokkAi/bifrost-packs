# JDK collection-flow models

`bifrost.jdk-collection-flows` carries CSMI `collection-flow` 0.1.0 contracts
for `java.util` containers. With these contracts the engine can track taint
per map key and per list position instead of tainting the whole container
([BrokkAi/bifrost-dev#10989](https://github.com/BrokkAi/bifrost-dev/issues/10989)).
Without them, the engine keeps whole-object collection taint. Tracking issue:
[BrokkAi/bifrost-packs#336](https://github.com/BrokkAi/bifrost-packs/issues/336).

The pack is hand-authored from the Java SE API specification. It declares the
modeled members and attaches one `collection_flows` row to each one. When the
pack is active, each declaration composes with the matching declaration in the
JDK artifact, and the engine finds the row through that composed member.

## Coverage

All 24 rows have `coverage: complete`. The 12 map rows are Keyed rows for both
`java.util.Map<K, V>` and `java.util.HashMap<K, V>`: the receiver shape is
`keyed{key: K, value: V}`. The 12 list rows are Sequence rows for both
`java.util.List<E>` and `java.util.ArrayList<E>`: the receiver shape is
`sequence{element: E}`. `receiverSubstitution` binds the type parameters from
the receiver's type arguments.

The pack declares `completeness: complete` for the members it lists, like the
other curated JDK packs. A `jdk` pack that declares `partial` without
extraction accounting is not activation-ready, and the engine then refuses
every candidate for the JDK dependency, including `bifrost.jdk` itself.

Every member claims `callable_family_complete`. The engine keys a callable
family by owner, name, receiver form and arity. Each listed map member is the
only member of its family on `java.util.Map` and on `java.util.HashMap` in
Java SE 17 and 21. For example, `remove(Object)` and `remove(Object, Object)`
are different families. On `java.util.List` and `java.util.ArrayList`,
`remove(int)` and `remove(Object)` form one family, so the pack declares both.
`remove(Object)` has no row: it removes the first equal element, whose
position is not known, and a call without a row keeps the whole list on its
ordinary summaries. The extracted `bifrost.jdk` pack is partial, so
without this claim the engine treats each composed member's family as
uncertified and does not use its collection-flow row.

| Member | Transfers |
| --- | --- |
| `put(K, V)` | parameter 0 → receiver . entry{key: parameter 0} . entry-key; parameter 1 → receiver . entry{key: parameter 0} . entry-value; old receiver . entry{key: parameter 0} . entry-value → result |
| `putIfAbsent(K, V)` | Same transfers as `put` |
| `get(Object)` | receiver . entry{key: parameter 0} . entry-value → result |
| `getOrDefault(Object, V)` | receiver . entry{key: parameter 0} . entry-value → result; parameter 1 → result |
| `remove(Object)` | old receiver . entry{key: parameter 0} . entry-value → result |
| `containsKey(Object)` | none: the boolean result carries no key or value content |

List rows use the `element{index}` projection and a `sequenceEffect`. An input
projection indexes the list before the call, and an output projection indexes
it after the call.

| Member | Transfers | Sequence effect |
| --- | --- | --- |
| `add(E)` | parameter 0 → receiver . element{last} | insert at the last position |
| `add(int, E)` | parameter 1 → receiver . element{parameter 0} | insert at parameter 0 |
| `get(int)` | receiver . element{parameter 0} → result | none |
| `set(int, E)` | parameter 1 → receiver . element{parameter 0}; old receiver . element{parameter 0} → result | replace at parameter 0 |
| `remove(int)` | old receiver . element{parameter 0} → result | remove parameter 0 |
| `size()` | none: the int result carries no element content | none |

A transfer source is an input root, so it reads the receiver as it was before
the call. That lets `put`, `putIfAbsent` and `remove` return the previous value.

## Limitations

- CSMI collection-flow 0.1 transfers only add content. A row cannot say that
  `remove` deletes an entry or that `put` replaces the previous value. The
  rows are therefore a sound over-approximation: a value stays reachable at its
  key after it is removed or replaced.
- `putIfAbsent` stores only when the key is absent or maps to `null`. The
  profile has no conditional transfer, so the row states the unconditional
  store, the same as `put`.
- Other overloads and members are not modeled, for example `remove(Object,
  Object)`, `putAll`, `compute*`, `merge`, `keySet`, `values`, `entrySet` and
  `forEach`. They are separate callable families, so the
  `callable_family_complete` claims above do not cover them.
- The list rows need the collection-flow sequence shape, `element`
  projection and `sequenceEffect` from bifrost-dev#10989. A Bifrost release
  without them rejects this pack, so the list rows must not reach a native
  release recipe before that engine release.
- Other list members are not modeled, for example `addAll`, `clear`,
  `removeIf`, `subList`, `iterator` and `listIterator`. A call to any of them
  keeps the whole list on its ordinary summaries.
- The engine reads these rows through its closed-container proof
  (bifrost-dev#10989). That proof applies the rows on a real JDK only after
  the engine keeps a curated member's family claim through composition and
  accepts entry-key transfers. Until that engine change lands, the pack
  activates but changes no result. It is not in a native release recipe.

## Validation

The list rows use the sequence shape that bifrost-dev#10989 adds to the
collection-flow profile, so a released `bifrost-semantic-pack` rejects this
revision. They were checked with the bifrost-dev branch
`dave/10989-list-index-precision-8a3f2d`: the engine compiles and activates the
pack on the OWASP BenchmarkJava harness, and its own golden
`java-composed-list-indexes` uses rows of the same shape. Re-run the checks
below with the first Bifrost release that contains #10989.

The map rows were validated as follows.

`bifrost-semantic-pack validate`, `lint` and `compile` accept the native
pack (bifrost-dev `3d74223afcb`). The CLI has no native-to-CSMI export
subcommand, so the rows were exported with the engine's
`export_authored_csmi_pack` and checked with `bifrost-semantic-pack
csmi-check`. That check passes structural, semantic and integrity validation,
and the collection-flow profile is structurally valid. It reports
`interpretable: false` only because the CLI checks with no supported
vocabularies. A deliberately broken projection fails with
`semantic.collection_flow_projection_shape`.

At that revision, the generic exporter cannot export this pack unchanged:

- It copies the native `callable` and `receiverSubstitution.declaration` IDs
  as they are, instead of remapping them to the exported CSMI symbols. The
  check used a local exporter patch that remaps both.
- It emits a `named` reference to a type the pack does not declare, such as
  `java.lang.Object` or `boolean`, without defining that symbol. The check
  used a validation-only copy of the pack that also declares those two types.
  The flow rows were unchanged.

Each member carries `receiver: {}`, because the exporter and the CSMI
receiver roots need an instance receiver.
