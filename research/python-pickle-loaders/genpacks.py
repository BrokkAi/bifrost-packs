"""Generate the numpy, pandas and joblib pickle-loader declaration packs (BrokkAi/bifrost-packs#446).

`numpy.load` (with `allow_pickle=True`, the default before numpy 1.16.3,
CVE-2019-6446), `pandas.read_pickle` and `joblib.load` reconstruct Python
objects with pickle from the file they are given. Whoever picks or writes that
file runs code in the process.

Each library gets one single-shard declarations pack and one summaries pack
per signature range: the pinned pack
producer refuses an authored model whose shards activate on different ranges.
Record ids carry the range (`member.python.numpy-1-10-0.numpy.load`), so a rule
can tell numpy releases whose `allow_pickle` defaults to True from later ones.
The summaries packs give each loader a complete summary (an escape of the file
argument, no transfers); without it the taint run stays incomplete at the sink.
`--verify-source` parses the loader at every release tag of each range and
checks its formals, and for numpy the `allow_pickle` default.

Usage:
  python3 research/python-pickle-loaders/genpacks.py [--check]
  python3 research/python-pickle-loaders/genpacks.py --verify-source <dir with numpy, pandas and joblib clones>
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/python/pickle-loaders"
OBJ = {"kind": "named", "name": "builtins.object"}

NUMPY_LOAD = "file,mmap_mode=,allow_pickle=,fix_imports=,encoding="
NUMPY_LOAD_HEADER = NUMPY_LOAD + ",*,max_header_size="
READ_PICKLE = "filepath_or_buffer,compression="
READ_PICKLE_STORAGE = READ_PICKLE + ",storage_options="
JOBLIB_LOAD = "filename,mmap_mode="
JOBLIB_LOAD_ORDER = JOBLIB_LOAD + ",ensure_native_byte_order="

# library: (package, module, function, source paths, tag pattern, ranges)
# range: (rid, version range, low, high (exclusive), signature, numpy allow_pickle default)
LIBRARIES = {
    "numpy": ("pkg:pypi/numpy", "numpy", "load", ["numpy/lib/npyio.py", "numpy/lib/_npyio_impl.py"],
              r"v\d+\.\d+\.\d+", [
                  ("numpy-1-10-0", ">=1.10.0, <1.16.3", (1, 10, 0), (1, 16, 3), NUMPY_LOAD, True),
                  ("numpy-1-16-3", ">=1.16.3, <1.23.5", (1, 16, 3), (1, 23, 5), NUMPY_LOAD, False),
                  ("numpy-1-23-5", ">=1.23.5, <2.6.0", (1, 23, 5), (2, 6, 0), NUMPY_LOAD_HEADER, False),
              ]),
    "pandas": ("pkg:pypi/pandas", "pandas", "read_pickle", ["pandas/io/pickle.py"], r"v\d+\.\d+\.\d+", [
        ("pandas-1-0-0", ">=1.0.0, <1.2.0", (1, 0, 0), (1, 2, 0), READ_PICKLE, None),
        ("pandas-1-2-0", ">=1.2.0, <3.2.0", (1, 2, 0), (3, 2, 0), READ_PICKLE_STORAGE, None),
    ]),
    "joblib": ("pkg:pypi/joblib", "joblib", "load", ["joblib/numpy_pickle.py"], r"\d+\.\d+(?:\.\d+)?", [
        ("joblib-0-7-0", ">=0.7.0, <1.5.0", (0, 7, 0), (1, 5, 0), JOBLIB_LOAD, None),
        ("joblib-1-5-0", ">=1.5.0, <1.7.0", (1, 5, 0), (1, 7, 0), JOBLIB_LOAD_ORDER, None),
    ]),
}
# Loaders that fetch a URL argument (pandas resolves http(s), ftp and fsspec URLs through its
# common I/O layer), so their complete summaries must declare a possible network effect: a
# summary without it would let an effect-boundary policy pass a call that reaches the network.
# joblib.load and numpy.load open local files only.
URL_LOADERS = {"pandas"}
# Release tags each range was verified at, first and last (filled by --verify-source runs; see README).
REVIEWED = {
    "numpy-1-10-0": ("v1.10.0", "v1.16.2"),
    "numpy-1-16-3": ("v1.16.3", "v1.23.4"),
    "numpy-1-23-5": ("v1.23.5", "v2.5.5"),
    "pandas-1-0-0": ("v1.0.0", "v1.1.5"),
    "pandas-1-2-0": ("v1.2.0", "v3.1.2"),
    "joblib-0-7-0": ("0.7.0", "1.4.2"),
    "joblib-1-5-0": ("1.5.0", "1.6.0"),
}


def params(spec):
    out, kw_only = [], False
    for item in spec.split(","):
        if item == "*":
            kw_only = True
            continue
        entry = {"name": item.rstrip("="), "type": dict(OBJ)}
        if item.endswith("="):
            entry["optional"] = True
        if kw_only:
            entry["passing_mode"] = "named_only"
        out.append(entry)
    return out


def build(library, rng):
    package, module, function, paths, _, _ = LIBRARIES[library]
    rid, version, _, _, sig, _ = rng
    first, last = REVIEWED[rid]
    type_id = f"type.python.{rid}"
    return {
        "schema_version": 16,
        "pack_id": f"bifrost.python-{rid}-declarations",
        "version": "0.1.0",
        "producer": {"name": "bifrost-reviewed-python-models", "version": "0.1.0"},
        "language": "python",
        "ecosystem": "python",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": f"{library} source ({' or '.join(paths)})",
            "revision": f"{library} {first} to {last}, every release tag between",
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.python-{rid}",
            "activation": [{"package": {"name": package, "version": version}, "targets": [],
                            "configurations": []}],
            "payload": {
                "kind": "declaration_facts",
                "types": [{"id": type_id, "name": module, "type_kind": "module", "visibility": "public",
                           "aliases": [module],
                           "locator": {"kind": "artifact", "path": f"{module}/__init__.py", "symbol": module}}],
                "members": [{
                    "id": f"member.python.{rid}.{module}.{function.replace('_', '-')}",
                    "owner": type_id,
                    "name": function,
                    "member_kind": "function",
                    "visibility": "public",
                    "is_static": True,
                    "callable_family_complete": True,
                    "signature": {"parameters": params(sig), "returns": dict(OBJ)},
                    "locator": {"kind": "artifact", "path": paths[-1],
                                "symbol": f"{module}.{function}({', '.join(sig.split(','))})"},
                }],
                "relations": [],
            },
        }],
    }


def build_summaries(library, rng):
    """A complete summary for the loader, so taint discovery is complete at the sink.

    The loader's only modelled effect is an escape of the file argument. It has no
    normal-return transfer: the loaded object comes from the file's bytes, not
    from the path value.
    """
    declarations = build(library, rng)
    member = declarations["shards"][0]["payload"]["members"][0]
    _, module, function, _, _, _ = LIBRARIES[library]
    rid = rng[0]
    formals = []
    for parameter in member["signature"]["parameters"]:
        formal = {"name": parameter["name"]}
        if parameter.get("optional"):
            formal["optional"] = True
        formals.append(formal)
    pack = {key: value for key, value in declarations.items() if key != "shards"}
    pack["schema_version"] = 14
    pack["pack_id"] = f"bifrost.python-{rid}-summaries"
    pack["completeness"] = "complete"
    pack["shards"] = [{
        "id": f"summaries.python-{rid}",
        "activation": declarations["shards"][0]["activation"],
        "payload": {"kind": "procedure_summaries", "summaries": [{
            "id": f"summary.python.{rid}.{module}.{function.replace('_', '-')}",
            "target": {"path": member["locator"]["path"], "symbol": member["locator"]["symbol"],
                       "has_receiver": False, "parameter_count": len(formals), "formals": formals},
            "completeness": "complete",
            "covers_overrides": False,
            "locations": [],
            "transfers": [],
            "effects": [{"kind": "escape", "event": f"python.{module}.{function}.{formals[0]['name']}",
                         "input": {"kind": "parameter", "ordinal": 0}}],
            **({"declared_effects": [{"id": "bifrost.network_io", "timing": "immediate", "certainty": "possible"}]}
               if library in URL_LOADERS else {}),
        }]},
    }]
    return pack


def outputs():
    for library, (_, _, _, _, _, ranges) in LIBRARIES.items():
        for rng in ranges:
            for pack in (build(library, rng), build_summaries(library, rng)):
                yield PACK_DIR / f"{pack['pack_id']}.json", json.dumps(pack, indent=2) + "\n"


def source_sig(node):
    args = node.args
    first_default = len(args.args) - len(args.defaults)
    out = [a.arg + ("=" if i >= first_default else "") for i, a in enumerate(args.args)]
    if args.vararg:
        out.append("*" + args.vararg.arg)
    elif args.kwonlyargs:
        out.append("*")
    out += [a.arg + "=" for a in args.kwonlyargs]
    if args.kwarg:
        out.append("**" + args.kwarg.arg)
    return ",".join(out)


def tag_key(tag):
    return tuple(int(x) for x in re.findall(r"\d+", tag)[:3]) + (0,) * (3 - len(re.findall(r"\d+", tag)[:3]))


def verify_source(clones):
    bad = []
    for library, (_, module, function, paths, pattern, ranges) in LIBRARIES.items():
        clone = str(Path(clones) / library)
        tags = subprocess.run(["git", "-C", clone, "tag"], check=True, capture_output=True, text=True).stdout.split()
        tags = sorted((t for t in tags if re.fullmatch(pattern, t)), key=tag_key)
        for rid, _, low, high, sig, pickle_default in ranges:
            in_range = [t for t in tags if low <= tag_key(t) < high]
            if (in_range[0], in_range[-1]) != REVIEWED[rid]:
                bad.append(f"{rid}: tags {in_range[0]} to {in_range[-1]}, REVIEWED says {REVIEWED[rid]}")
            for tag in in_range:
                node = None
                for path in paths:
                    shown = subprocess.run(["git", "-C", clone, "show", f"{tag}:{path}"], capture_output=True,
                                           text=True)
                    if shown.returncode == 0:
                        node = next((n for n in ast.parse(shown.stdout).body
                                     if isinstance(n, ast.FunctionDef) and n.name == function), None)
                        if node:
                            break
                if node is None:
                    bad.append(f"{tag}: {module}.{function} not found")
                    continue
                if source_sig(node) != sig:
                    bad.append(f"{tag}: {module}.{function}({source_sig(node)}) differs from {rid}")
                if pickle_default is not None:
                    names = [a.arg for a in node.args.args]
                    default = node.args.defaults[names.index("allow_pickle") - (len(names) - len(node.args.defaults))]
                    if not (isinstance(default, ast.Constant) and default.value is pickle_default):
                        bad.append(f"{tag}: allow_pickle default is not {pickle_default}")
            print(f"{rid}: {len(in_range)} tags ({in_range[0]} to {in_range[-1]})")
    for line in bad:
        print(line)
    print(f"{len(bad)} mismatches")
    return not bad


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return 0 if verify_source(argv[1]) else 1
    stale = []
    for path, text in outputs():
        if argv[:1] == ["--check"]:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    if stale:
        print("stale: " + ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
