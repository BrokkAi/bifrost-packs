# Loop-invariant work in Java, JavaScript, TypeScript and Rust

Policies: `bifrost.performance.parsing-in-loop`,
`bifrost.performance.serialization-in-loop` and
`bifrost.performance.file-read-in-loop` (#774). The Python cases are in
[`python-performance-stdlib-models`](../python-performance-stdlib-models/README.md).

Expected findings, all `possible`:

| File | Parsing | Serialization | File read |
| --- | --- | --- | --- |
| `Loops.java` | 15, 16, 26 | 17 | 18, 19, 20 |
| `loops.js` | 6, 7, 16, 28, 35, 155, 178, 188 | 22, 42, 179 | 8, 9, 180 |
| `loops.ts` | 6, 7, 16, 28, 35, 155, 178, 188 | 22, 42, 179 | 8, 9, 180 |
| `src/lib.rs` | 7 to 11, 24, 149 | 12 to 14, 150 | 15, 16, 151 |

Everything else after "Near misses from here on" must stay unreported: the loop's own iterable, input taken from the loop variable, input that is reassigned, changed or grown in the loop, an invariant option or callback beside an input that changes, a path joined from a row, a charset or a read size that changes, a reused Rust read buffer, a call inside a `return`, a callback, a loop over an inline list of at most eight elements, an object that takes its own serialization or loses a member, and a `while` or `loop` that polls a file.

An input that the loop sets by destructuring (`[kind, body] = row`, `({ text: body } = row)`, `(kind, body) = row`, `Pair { kind, body } = pair`) must stay unreported too. Before `bifrost.code-smells` 5.0.2 they were reported, because Bifrost's value-origin assertion does not count such an assignment (BrokkAi/bifrost-dev#23897). A loop that destructures *other* names is still reported.

Validation, on the released Bifrost 0.16.0 and 0.17.4: every run ends **complete** with exactly the findings above.

Known limits:
- A compound input (`self.text`, `pathFor(item)`, `text.trim()`) is never reported.
- Serialization is not reported when the loop also writes a member or an element, or appends to a collection, unless the call adds the serialization itself to a collection with a usual output name, such as `out` or `results`. RQL cannot tie the change to one name.
- In Rust, parsing and serialization are not reported in a loop that borrows anything with `&mut`.
- A line inside a block comment that reads like a mutation or a `&mut` borrow counts as one.
- A call whose other arguments are not constants, such as `JSON.parse(text, revive)`, is not reported. In Python, a keyword argument that names a class, as in `cls=Encoder`, counts as a constant.
- A loop over a small collection that has a name, as in `for (const kind of kinds)`, is not left out. Assertions in one policy report independently, so the rule cannot ask for a loop-independent input and a large collection together.
- A call inside a `return` is reported when a loop in the same `return` holds another call of that kind.
- `toml::from_str(&toml)`, where the input has the module's own name, is not reported: Bifrost does not expose the borrowed operand as an argument node, so the rule finds it by name.
- A loop variable named `open`, and a read through a raw file descriptor (`open(fd, "rb", closefd=False)`, `fs.readFileSync(fd)`), can be reported.
- An input that the loop only reads in a destructuring assignment, as in `[kind, body] = [text, row]`, is not reported. Nor is one that an outer loop destructures and an inner loop uses unchanged.
- A JavaScript loop's own target is reported when it is an existing variable, as in `for (body of rows)`. This is the same engine gap (BrokkAi/bifrost-dev#23897), and RQL has no role for the target.
- In JavaScript and TypeScript, serialization is not reported in a loop that holds an array destructuring (`const [kind, body] = row`): its `[` reads as an element write.
