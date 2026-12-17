# `python-shared-class-attribute-mutation` fixture

Exercises `bifrost.correctness.python-shared-class-attribute-mutation` (BrokkAi/bifrost-packs#450).

Validated with the released Bifrost 0.16.0 `aarch64-apple-darwin` binary (archive SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and the `packs/v0.23.0` bundle on 2026-12-14. Policy hash `e417821cb3f7b672849d39f9f5468b3115904cd651e1d9c2987f9b310ccc6110`. No semantic models are needed.

The run is `inconclusive` (`partial_discovery`, "occurrence target resolution is incomplete") with the definite findings below. Bifrost 0.16.0 selects the declaration of a class-body attribute read through `self` but calls the resolution incomplete (BrokkAi/bifrost-dev#21554), so any workspace where a method mutates one ends this way. The previous version of the rule gave no findings at all on 0.16.0.

- `positive.py:2` and `:3`: `NameValidator.defaultexcludelist` (list) and `defaultdeletechars` (set), extended
  and updated through `self` (the numpy pre-image shape).
- `positive.py:13`: `Router.routes = {}` with `self.routes.setdefault(...)`.
- `positive.py:20` and `:21`: `Report.rows` and `Report.totals`. The mutating calls carry unrelated members in their
  arguments, and `rows` is also read on the right-hand side of `self.last_rows = self.rows`, which is not a reassignment.
- `positive.py:33` and `:44`: `Table.columns` and `Sheet.cells`. A nested class assigns its own `self` attribute of the
  same name, in `Sheet` from a decorated method, which doesn't shadow this one.
- `inherited.py:2`, `:3` and `:5`: `Collector.rows`, `names` and `cells`, mutated through `self` in a subclass. In
  `GridCollector` a nested class assigns its own `cells`, which doesn't shadow the inherited one.

The near misses produce no findings:

- `near_miss.py`: an attribute copied onto the instance first (`self.excludes = list(self.excludes)`); tuple and
  frozenset attributes; mutation through `cls` in a classmethod; an attribute created in `__init__`; an annotated
  class attribute (`tags: list = []`); an `_instances` registry; a class attribute that is only an argument
  (`self.values.append(self.defaults)`); an attribute created again in `__init__` of a class with an unresolved base;
  and an attribute assigned in a method with an unresolved decorator.
- `inherited.py`: an inherited attribute that the subclass assigns in `__init__`; `self.__dict__.update(...)`; and an
  attribute that its own class also assigns in `__init__`, mutated in a subclass.

Two more workspaces pin the completion state (#683):

- `../python-shared-class-attribute-mutation-instance`: `complete`, no findings. Unresolvable method names, call
  arguments and right-hand-side reads don't affect the run.
- `../python-shared-class-attribute-mutation-unresolved`: `inconclusive`, no findings. `self.adapters` comes from a base
  class outside the workspace.

## Real code

Released 0.16.0, limited with `--sources` to the Python files the commit changed. Both repositories contain directory
symlinks, which make every run inconclusive on 0.16.0 (BrokkAi/bifrost-dev#20757), so each was also run from a clone with
`core.symlinks=false`. There are no findings in any run.

| Project | Before | After | After, without symlinks |
| --- | --- | --- | --- |
| `SpamScope/mail-parser@f903cd15d` | inconclusive: occurrence targets, symlinks | inconclusive: symlinks only | complete |
| `psf/requests@cd90742ed` | inconclusive: occurrence targets, symlinks | inconclusive: `self.adapters`, symlinks | inconclusive: `self.adapters` only |

Without symlinks, both were still inconclusive before the change. `self.adapters` (`sessions.py:897`) is an annotation-only
field, which 0.16.0 doesn't resolve (BrokkAi/bifrost-dev#21178, fixed after 0.16.0).

On Bifrost 0.15.4 an earlier version of the rule was `complete` with no findings on pingouin, PyPortfolioOpt,
backtesting.py, networkx and bifrost-service.

## Known edges

- The finding is the class attribute declaration, taken from the candidate the resolver selected for the mutation's
  `self.<name>` member. A mutated member it cannot resolve leaves the run inconclusive.
- An unresolved assignment target does not make the run inconclusive, because an assignment can only remove a finding. In
  a method with an unresolved decorator the resolver gives no candidate for it, so the attribute is then excluded by name.
- That exclusion also drops an outer class's attribute when the outer class has a decorated method that assigns any `self`
  attribute and a nested class has one that assigns an attribute of the same name (#690).
- Any assignment through `self` to the attribute, anywhere in the class, removes it, including `self.x += [...]`,
  which also mutates the shared list.
- Subscript stores (`self.x[k] = v`) and aliases (`d = self.x; d.add(...)`) are not selected.
- Names that contain `cache`, `registry`, `instances`, `handlers`, `hooks`, `plugins`, `subscribers`, `listeners`,
  `callbacks`, `observers` or `memo` are treated as deliberate shared state.

## Reproduce

```bash
cd fixtures/policy/bifrost.code-smells/python-shared-class-attribute-mutation
bifrost --root . --policy-file .bifrost/policies/python-shared-class-attribute-mutation.rqlp --format json --fail-on never --output report.json
```

The fixture copy of the policy must match `rules/bifrost.code-smells/policies/python-shared-class-attribute-mutation.rqlp`.
