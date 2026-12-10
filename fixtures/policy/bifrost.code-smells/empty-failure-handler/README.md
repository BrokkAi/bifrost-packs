# `empty-failure-handler` fixture

Exercises `bifrost.correctness.empty-failure-handler` after the intent
exclusions from
[`research/default-rule-precision-2026-11`](../../../../research/default-rule-precision-2026-11/README.md).
Catch clauses that state an intent to ignore the failure are no longer
reported:

- a comment inside the clause;
- a caught-exception binding spelled `_`, `ignore`, `ignored`, `expected` or
  `tolerated`;
- a Python clause that names `ImportError` or `ModuleNotFoundError`, unless
  it also names `Exception` or `BaseException`;
- a Python clause that catches a single type, `FileNotFoundError`,
  `FileExistsError`, `ProcessLookupError` or a capitalized class name
  containing `NotFound`, and does not name `Exception`, `BaseException`,
  `OSError`, `IOError` or `EnvironmentError`. Removing a file that is already gone, creating one that
  already exists, or killing a process that has already exited reaches the
  state the caller asked for (BrokkAi/bifrost-dev#17681).

A `TODO`, `FIXME` or `XXX` comment in the clause marks the handling as
unfinished and keeps it reported, whatever the binding or caught type says.

The exclusions are pattern negations on each `catch` seed, such as
`(catch (not (has (identifier …))))`. They are not written as an `except` set
difference. A set difference is withheld as a whole when parser recovery
leaves any selected catch without a structural fact. An earlier draft written
that way passed this fixture but reported nothing on guava, which has one
recovered region.

Validated with the pinned Bifrost 0.15.5 `x86_64-unknown-linux-gnu` release
from `policy-authoring.json` (archive and executable SHA-256 checked) on
2026-12-03. On 2026-12-10, after the PEP 758 case was added, released 0.15.5
and 0.16.0 (`aarch64-apple-darwin`, archive SHA-256 checked) gave the same
result. No semantic models are needed. The run is `complete`, with no
diagnostics and 29 definite findings, all in the positive files:

- `positive.py:4`, `:11`, `:19`, `:26`, `:34`, `:43`, `:49`, `:56`: a bare
  `except`, `ValueError`, `KeyboardInterrupt`, an `OSError` clause whose only
  comment is a `TODO`, a `StopIteration` clause holding `...`, `except
  Exception` after a non-empty `ImportError` clause, an `ImportError`
  clause with a `TODO` comment, and `except (ImportError, Exception)`.
- `positive.py:63`, `:70`, `:77`, `:84`, `:92`, `:100`, `:107`, `:114`, `:121`, `:128`, `:136`, `:143`:
  `except OSError` around a `chmod`, `except (OSError, FileNotFoundError)`,
  `except (ProcessLookupError, Exception)`, an `errors.NotFound` clause with
  a `TODO` comment, a `FileNotFoundError` clause with a `FIXME` comment,
  `except RuntimeError as lastNotFoundError`, whose camelCase binding is not
  a class name, `except (FileNotFoundError, PermissionError)`, which also
  swallows permission failures, `except (errors.NotFound,
  ProcessLookupError)`, a tuple of absent-outcome types, and the Python 3.14
  unparenthesized form `except FileNotFoundError, PermissionError` (PEP 758),
  also with a backslash continuation before the comma or a parenthesized
  first type (`except (FileNotFoundError), ValueError`), and a list that
  starts with a call (`except get_error("a:b"), FileNotFoundError`).
- `positive.js:4`, `:10`, `:16`, `:24`: `catch (e) {}`, `catch {}`, a `TODO`
  comment, and a comment that sits after the closing brace.
- `positive.ts:4`, `:10`: `catch (e) {}` and `catch {}`.
- `Positive.java:5`, `:12`, `:20`: an empty clause, a clause whose only
  comment is a `FIXME`, and a clause whose binding is named `ignored` but
  whose comment is a `TODO`.

The near-miss files produce no findings. On the same fixture the policy
before the absent-outcome exclusion reports the 4 `near_miss.py` cases from
line 39 on, plus the same 29 positives. The policy before the intent
exclusions also reported the 15 earlier near misses:

- `near_miss.py`: `ImportError`, `ModuleNotFoundError` and
  `(ImportError, AttributeError)` fallbacks, a comment inside the clause, a
  trailing comment on the `except` line, and `except OSError as ignored`;
  from line 39, uncommented `FileNotFoundError`, `FileExistsError` and
  `ProcessLookupError` clauses, and `except
  client.exceptions.DBInstanceNotFoundFault` followed by an `else` that
  raises.
- `near_miss.js`: a line comment, a block comment, `catch (ignored)` and
  `catch (_)`.
- `near_miss.ts`: a comment and `catch (expected)`.
- `NearMiss.java`: a comment, and bindings named `ignored`, `tolerated` and
  `expected`.

## Known edges

- The comment must be inside the clause. A comment after the closing brace
  (`} catch {} // do nothing`) or above the `except` line is still reported,
  because it belongs to the enclosing statement.
- Any comment counts except `TODO`, `FIXME` and `XXX`, including lint
  directives such as `# noqa: PERF203`.
- The binding-name and `ImportError` checks match identifiers anywhere in the
  clause, because `catch` exposes no binding or caught-type role. The body is
  empty by then, so in practice that means the caught type and the binding.
  It also covers a C# exception filter variable (`catch (Exception ex) when
  (expected) {}`) and a perverse alias (`except Exception as ImportError:`).
  Neither appeared in the sample, and both are accepted as rare false
  negatives.
- Rust `Result::Err` and Go error/recover branches are seeded from callables,
  not clauses, so these exclusions don't apply to them. A Go branch whose only
  content is a comment is still reported.
- The absent-outcome exclusion applies only to a clause that catches one
  type. The clause exposes no caught-type role to require that every type
  in a tuple is an absent-outcome type, so any tuple stays reported, even
  `except (errors.NotFound, ProcessLookupError)`, rather than leaving out
  `except (FileNotFoundError, PermissionError)`. The unparenthesized
  Python 3.14 list `except FileNotFoundError, PermissionError:` (PEP 758)
  is not a collection literal either. So the exclusion requires the whole
  `except` header to be a single, optionally dotted, type name with an
  optional `as` binding, and keeps every other header reported, including
  PEP 758 lists, continued lines and parenthesized single types.
- The absent-outcome exclusion reads the caught type, not the operation in
  the `try` body, so `except FileNotFoundError: pass` around a read the
  caller needed is also left out. An empty handler there is as often an
  optional-file read as a lost requirement, and the clause exposes no
  `try`-body role to tell them apart.
- A PascalCase binding containing `NotFound` (`except RuntimeError as
  ErrNotFound`) also matches, like the binding-name and `ImportError`
  checks above. A camelCase binding such as `lastNotFoundError` does not.
- Broad `OSError` handlers around best-effort cleanup, such as `except
  OSError: pass` around `chmod`, `unlink` or `kill`, stay reported. Nothing in
  the clause distinguishes them from a swallowed I/O failure.
- Python `try`/`except`/`else` and Rust guarded or variant-narrowed `Err`
  arms (`Err(e) if e.kind() == ErrorKind::NotFound => {}`) need engine facts
  the rule cannot read yet, so this exclusion does not cover them.
- `KeyboardInterrupt` and `StopIteration` stay reported. Neither appeared as a
  deliberate empty handler in the labelled sample often enough to justify an
  exclusion.

## Reproduce

```bash
cd fixtures/policy/bifrost.code-smells/empty-failure-handler
bifrost --root . --no-builtin-policies --policy-file .bifrost/policies/empty-failure-handler.rqlp --format json --fail-on never
```

The fixture copy of the policy must match
`rules/bifrost.code-smells/policies/empty-failure-handler.rqlp`.
