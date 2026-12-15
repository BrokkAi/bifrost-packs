# Reviewed java.util collection summaries

`bifrost.jdk-collection-summaries` holds hand-reviewed, whole-object procedure
summaries for the `java.util.List`, `java.util.ArrayList`, `java.util.Map` and
`java.util.HashMap` members that `bifrost.jdk-collection-flows` models, plus the
no-argument `ArrayList` and `HashMap` constructors.

## What the summaries say

Each summary treats the collection as one object:

- Element and value arguments flow into the receiver: `add`, `set`, `put` and
  `putIfAbsent`. `put` and `putIfAbsent` also store the key, so a tainted key
  taints the map, as its key set can return it.
- Reads return what the collection holds: `get`, `getOrDefault` (or its
  default argument), `set`, `remove`, `put` and `putIfAbsent` return a stored
  element or value.
- Mutators keep the receiver's own taint (receiver to receiver).
- Index arguments, `size()`, `containsKey` and `List.remove(Object)` move no
  data: they return an `int` or a `boolean`.
- The two constructors are `allocation` effects, so each call returns a fresh
  collection.

- Members that run user code report it as an `unknown_call`: `Map` key
  operations call the key's `hashCode()` and `equals()` and the stored keys'
  `equals()`, and `List.remove(Object)` calls the argument's `equals()`. An
  effect policy, such as a no-network-I/O boundary, then stays open there
  instead of passing.

No summary claims `covers_overrides`. The summaries describe the JDK classes
and their documented contract, not every implementation: a custom `List`
whose `get(int)` derives its result from the index would break them. Calls
whose receiver is only known as `List` or `Map` therefore keep their
dynamic-dispatch residual.

## Why

The engine runs a call with no summary as unmodeled. Under `optimistic` call
modeling, taint through an ordinary `java.util` list or map was dropped. Under
`paranoid`, the unmodeled residual tainted every read, even where
`bifrost.jdk-collection-flows` had bound the call to an exact key or position
(BrokkAi/bifrost-dev#10989). The generated `bifrost.java-codeql-jdk-summaries`
pack carries these members, but it is source-only and covers far more of the
JDK, so these reviewed summaries ship on their own.

## Checks

The engine goldens `java-composed-list-indexes` and `java-composed-map-keys`
(BrokkAi/bifrost-dev) were run on real JDK workspaces, with these summaries
and the collection-flows pack as workspace models. Released Bifrost 0.16.0 on
Temurin 21.0.8 and 17.0.16 reproduces their expected findings under
`paranoid` and `optimistic` modeling. Without these summaries, `paranoid`
flags every read and `optimistic` reports none. Released Bifrost 0.15.5 loads
the pack and, with the `Map` rows, clears the map case.

The pack activates on JDK 17 through 21, the releases it was checked on. The
generator requires an upper bound, so a later JDK needs a new check and a
widened range.
