# Python tarfile extraction without a filter (#62)

BrokkAi/bifrost-packs#62 asks for a rule for CVE-2007-4559. `tarfile.TarFile.extract` and `extractall` on an untrusted archive write member paths with `..`, absolute paths and links unless an extraction filter confines them. No rule ships yet. Neither released Bifrost can give the exact identity of these methods on the receivers real code uses, and the issue rules out a method-name match. The engine gap is BrokkAi/bifrost-dev#21805 (P1).

## Version context

- Python 3.12 added the `filter` argument and `TarFile.extraction_filter` (PEP 706). 3.8.17, 3.9.17, 3.10.12 and 3.11.4 backported both.
- Up to 3.13, an omitted filter means `fully_trusted`, the old behavior. 3.12 and 3.13 also emit a `DeprecationWarning`.
- Python 3.14 changes the default to `data`, so on 3.14 an omitted filter is confined.
- So a rule needs the interpreter version as well as the call. The typeshed pack `bifrost.python-stdlib` 2026.10.7 has one shard for `>=3.10.0, <3.15.0`, so its identities don't separate 3.14 from older versions.
- `zipfile.ZipFile.extract` and `extractall` already drop `..` and absolute parts of member names, and don't create links. They are not part of this lead.

## Probes

Released v0.16.0 (build `e9c1103f2e2af93cd645de4d832b74bd80131016`) and v0.17.0, evaluation date 2026-12-15, with the native bundle CI built from `main` at `9db66b39`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on` and download off. The `pyproject.toml` pins CPython 3.13.5. Both releases give the same results.

`probe/exact` runs `resolved-call.rqlp` (`:proof exact`) over `app.py`:

| Call | Bound exactly |
| --- | --- |
| `ftp = ftplib.FTP(); ftp.login(...)` (control) | yes, `app.py:25` |
| `t = tarfile.TarFile(...); t.extractall(...)` | no |
| `z = zipfile.ZipFile(...); z.extractall(...)` | no |
| `tar = tarfile.open(...); tar.extractall(...)` | no |
| chained `tarfile.open(...).extractall(...)` | no |
| `re.compile(...)` then `.search(...)` (control for bifrost-dev#16194) | no |
| `logging.getLogger(...).info(...)` | no |

Neither of the following changes any row:
- a workspace declaration pack (`gen_declarations.py`), which gives `tarfile.open` and `TarFile.__enter__` the exact return class `tarfile.TarFile`;
- a complete summary pack (`gen_summaries.py`), which covers `tarfile.open`, the constructors, `__enter__` (receiver to return), `extract`, `extractall` and `getmembers`.

The tarfile sites stay `partial_discovery` with these call-binding refusals:
- external boundary with unknown dynamic-dispatch evidence;
- `missing-declaration-type-property` on a `with` target;
- `python_provider_open`.

`probe/shapes` runs `candidates-of.rql` (selected candidates of the `extract` and `extractall` member occurrences):

| Shape | Candidate |
| --- | --- |
| `with tarfile.open(p) as tar` | none, and no diagnostic |
| `tar = tarfile.open(p)` | none |
| `tarfile.TarFile.open(p)` | none |
| `with tarfile.TarFile(p) as tar` | none |
| `tarfile.open(p).extractall(...)` | `tarfile.open`: the receiver's callee, not the member |
| `zipfile.ZipFile(p)` assigned | `zipfile.ZipFile.extractall` |
| `with zipfile.ZipFile(p) as z` | none |
| `TarFile(p)` assigned, `extract` in a loop | `tarfile.TarFile.extract` |
| `tarfile.open(p, "r:gz")` assigned, `filter="data"` | none |

`candidates-of` rows have no filterable field with the candidate's name, and their id fields are null. So even the shapes that resolve can't be told apart from another class's `extract`. `candidate-target` gives no rows for external candidates.

## What a rule needs

A rule becomes possible once bifrost-dev#21805 lands: exact binding for constructor and factory receivers and for `with` targets, or a candidate-name field.

The rule would then:
- report `extract` and `extractall` with no `filter` keyword, or with `fully_trusted` / `tarfile.fully_trusted_filter`;
- not report `data`, `tar` or a callable filter;
- not report code that assigns `extraction_filter` on the instance or class.

The positive and near-miss sketches in the issue still apply. A lexical member check (`os.path.commonprefix` over `getmembers()`) is not confinement against links, so it can make a site undecided but not clean.

It also needs CPython version evidence to separate 3.14+ (default `data`) from older interpreters. Without that evidence, the run can't call an omitted filter unsafe.
