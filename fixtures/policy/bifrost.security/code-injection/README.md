# C# code injection fixture

The positive public-BCL source reaches the CodeDom source argument; constant
source and an unrelated same-named method are same-shaped near misses. Provenance is
CodeQL `csharp/ql/src/Security Features/CWE-094/CodeInjection.ql` at
`ae741615f3e178ce61289a651790dc67fcc18e19`.

## Transformations (`transform/`)

`transform/Program.cs` trims the untrusted source (line 10) and puts it into a
source template with `String.Replace` (line 15). `.bifrostignore` keeps this
workspace out of the parent run. The `System.String` summaries come from
`bifrost.csharp.bcl-result-use-obligations`, which only activates with restored
`Microsoft.NETCore.App.Ref` net8.0 evidence. Up to 1.0.0 (`packs/v0.19.0` and
earlier) those summaries were complete with no transfers; 1.0.1 carries the
receiver, and the `newValue` of `Replace`, to the result. The case carries a
copy of 1.0.1 in `.bifrost/semantic-models`.

On Bifrost `v0.15.5` (build identity `5fddba999212cb83f5e44a7df5675bb13de4e83b`)
with the `packs/v0.19.0` native bundle, evaluation date 2026-11-30, the case is
`inconclusive (partial_discovery)` with 0 findings, with or without the copy:
there is no restore evidence, so the pack does not activate and the `Trim` and
`Replace` calls have unknown dispatch. The case guards the transformation path:
it must never become a clean run with no finding. A restored net8.0 project
does not help yet, because the CodeDom sink receiver then no longer resolves.
The parent workspace still gives 1 definite finding (line 10),
`proven_by_summary`.
