# Java ZIP entry path traversal (zip slip) fixture

Qualifies `bifrost.security.java.zip-entry-path-traversal` for
BrokkAi/bifrost-packs#303 (CVE-2025-70952, pf4j `Unzip.extract`): an archive
entry name used as the path of a file write without a containment check. The
policy is opt-in. Every member binds through the generated JDK shard, so the
fixture needs no dependencies and no workspace semantic models.

The source is the return value of `ZipEntry.getName()`, which `JarEntry`
inherits. The name is followed through `new File(File, String)`,
`new File(String, String)`, `new File(String)`, `Path.resolve`,
`Path.normalize`, `Paths.get`, `Path.of`, `File.toPath`, `Path.toFile`, the
canonical and absolute forms (`getCanonicalPath`, `getCanonicalFile`,
`getAbsolutePath`, `getAbsoluteFile`, `toAbsolutePath`, `toRealPath`),
`File.getPath`, `Path.toString` and string concatenation into the path of
`new FileOutputStream`, `new FileWriter` (one argument, or charset and append),
`Files.copy(InputStream, Path)`, `Files.newOutputStream`,
`Files.write(Path, byte[])`, `Files.writeString` and `Files.newBufferedWriter`
(with or without a charset).
`File.getName()` keeps only the last name element, so it ends the flow.

A write is left out when the method, constructor or lambda around it:

- normalizes a `Path` (`normalize` or `toRealPath`) and calls `startsWith`
  with an argument that is not a literal (`startsWith("META-INF")` filters
  entries and doesn't count);
- takes a canonical path (`getCanonicalPath` or `getCanonicalFile`), calls
  such a `startsWith`, and either appends a separator (`File.separator`,
  `File.separatorChar`, or a `"/"` or `"\\"` literal) or compares `Path`s
  from `getCanonicalFile().toPath()`; or
- calls a check whose name says so: `isInside`, `ensureWithin`,
  `isContained`, `checkContainment`, `validateTraversal`, `zipSlip`,
  `isChild`, `isSubPath`, or a name that starts with validate, verify, check,
  assert, sanitize or secure and names a path, destination, target or
  extraction (`validateExtractPath`). `contains`, `validateEntry`,
  `checkFileExists` and `ensureParentDir` don't count.

Entry names read in such a method are not sources either, so a guarded
extraction loop that hands the `File` to a write helper in another method is
not reported. The return value of a call whose name says it checks containment
(`checkDestinationForTraversal(dir, file)`) is clean in the caller, which
covers wrappers such as zt-zip's `makeDestinationFile`.

These calls are matched by name, and which paths they compare is not checked:
a taint sanitizer can't clear the `File` or `Path` that a later write uses. A
canonical-path prefix check without the separator is reported: an entry named
`../dest-evil/x` passes `startsWith("/srv/dest")` and lands in a sibling
directory. That is the pf4j code before the CVE fix, and the junrar
CVE-2026-41245 shape.

Because the guard is a method-level approximation, a method that normalizes one
path and calls `startsWith` on another value (an entry-name prefix filter with
a variable prefix, say) is not reported, and neither is one that compares
normalized paths as strings (`toString().startsWith(..)`, the second `unknown/`
case). The rule is opt-in for this reason.

Other known limits, not modeled: a symbolic link inside the destination that points
outside it passes a normalized `startsWith` check (only `toRealPath` on the
target resolves it); and `File.getName()` of an entry named `..` is still `..`,
which escapes if the code then uses it as a directory.

## Cases

- **`positive/`**, each reported:
  - `PluginUnzip.java:27`: the pf4j loop, `new File(destination, entry.getName())` written with `FileOutputStream`.
  - `PluginUnzip.java:39`: `ZipFile.entries()`, `Path.resolve`, `Files.copy(InputStream, Path)`.
  - `PluginUnzip.java:46`: `resolve(..).normalize()` with no prefix check, `Files.newOutputStream`.
  - `PluginUnzip.java:54`: `destination + File.separator + entry.getName()` in a local.
  - `PluginUnzip.java:61`: `new FileOutputStream(destination + "/" + entry.getName())`.
  - `PluginUnzip.java:68`: `JarInputStream.getNextJarEntry()`, `Paths.get(dest, name)`, `Files.write`.
  - `PluginUnzip.java:77`: `startsWith(root)` on a `Path` that was not normalized.
  - `PluginUnzip.java:89`: `getCanonicalPath().startsWith(base)` with no
    trailing separator, in a method that also calls `destination.toPath()` for
    something else (pf4j before the fix).
  - `CopyHelper.java:22`: a write after `ensureParentDir(file)`, which only
    creates the parent directory.
  - `CopyHelper.java:31`: a write after `validateEntry(entry)`, which checks
    the entry's size, not its path.
  - `CopyHelper.java:50`: an unchecked loop that passes the `File` to a copy
    helper; reported in the helper.
  - `FilteredUnzip.java:22`: a normalized path after a `startsWith("META-INF")`
    filter.
  - `FilteredUnzip.java:33`: a write after a `contains(".txt")` filter.
  - `FilteredUnzip.java:42`: `getCanonicalPath()` of the entry file used as the
    write path.
  - `FilteredUnzip.java:50`, `:53` and `:54`: `new FileWriter(File, Charset, boolean)`,
    `Files.writeString(Path, CharSequence, Charset)` and
    `Files.newBufferedWriter(Path, Charset)`.
- **`not-tracked/`**: four writes that should be reported and aren't, because
  the constructor doesn't bind on 0.16.0 or 0.17.0 (BrokkAi/bifrost-dev#21767):
  `new FileOutputStream(dest + File.separator + name)` and
  `new File(dest + File.separator + name)` (a JDK static field in the
  argument), `new FileWriter(file, false)`, and
  `new FileOutputStream(new File(destination, entry.getName()))` (a `new`
  expression as the argument). The last is a common zip slip shape; the same
  code with the `File` in a local is reported.
- **`near-miss/`**, no findings: `resolve(..).normalize()` then
  `startsWith(base)`; `getCanonicalPath().startsWith(base + File.separator)`;
  the same with a `"\\"` separator; `getCanonicalFile().toPath().startsWith(..)`;
  a containment helper (`ensureInside`); in `GuardedCopy.java`, a write after
  `validateExtractPath(destination, file)` (pf4j after the fix), a loop that
  checks the file with `checkDestinationForTraversal` and one that gets it from
  a `makeDestinationFile` wrapper, both writing through a copy helper; an
  entry name that is only logged; `File.getName()` of the entry name; and a
  workspace class with a `getName()` method.
- **`unknown/`**, no findings: a containment check in a helper the write's
  method calls through `isInside`, and a normalized `Path` compared through
  `toString().startsWith(..)` without a separator. The second is unsafe; the
  rule counts it as a guard because the calls are matched by name.

With the guards taken out of the policy (the method guard, the source guard and
the helper sanitizer), the five guarded `SafeUnzip.java` writes (`:20`, `:32`,
`:45`, `:57`, `:64`) and the three `GuardedCopy.java` flows (`:28`, and `:52`
from both callers) are reported on 0.17.0, and so are both `unknown/` cases.
Their results come from the guards and not from a lost binding.

The four workspaces are side by side, not nested.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`), JDK Temurin
21.0.8, evaluation date `2026-12-15`. The packs are `packs/v0.23.0` as
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`. Each workspace ran on its own as a git
repository, with `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

| Workspace | 0.16.0 | 0.17.0 |
| --- | --- | --- |
| `positive/` | 17 possible | 17 possible |
| `not-tracked/` | none | none |
| `near-miss/` | none | none |
| `unknown/` | none (complete) | none (complete) |

The `positive/`, `not-tracked/` and `near-miss/` runs are inconclusive
(`partial_discovery`). Findings are possible (bifrost-dev#9431). The `unknown/`
runs are complete because every write there is inside a guarded method, so no
sink is selected; that is not evidence of a safe program.

Real projects, same setup, whole trees:

- pf4j/pf4j before the CVE fix (`2ed63d1`, the parent of `20c2f80`): on
  0.17.0, 1 finding, `pf4j/src/main/java/org/pf4j/util/Unzip.java:99`, the
  `FileOutputStream` in `Unzip.extract`, which checks
  `getCanonicalPath().startsWith(destinationCanonicalPath)` without a
  separator. That is the CVE. On 0.16.0, no finding: call dispatch fails on
  this tree ("dispatch could not complete its selected definition lookup") and
  no JDK call in `Unzip` binds. The `maven-archetypes/` folder was removed
  first: its `package ${package}.hello;` templates make semantic resolution
  fail for the whole workspace on both releases (BrokkAi/bifrost-dev#21770).
- pf4j after the fix (`20c2f80`), same preparation: no finding on either
  release. `extract` calls `validateExtractPath`, which normalizes both paths
  and compares them with `Path.startsWith`.
- zeroturnaround/zt-zip `2bce0bc`: no finding on either release. Every
  extraction path goes through `checkDestinationFileForTraversal`, directly or
  through `makeDestinationFile`, and the write happens in `FileUtils.copy`. A
  version of the rule without the source guard and the helper sanitizer
  reported `FileUtils.java:54` there, which is a false positive.
