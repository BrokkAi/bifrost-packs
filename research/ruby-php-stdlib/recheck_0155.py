#!/usr/bin/env python3
"""Rerun the research/ruby-php-stdlib probe runs on Bifrost 0.15.5, resumably.

usage: python3 -I research/ruby-php-stdlib/recheck_0155.py REPO BIFROST OUT_DIR BUNDLE

Runs, each from a fresh copy of probe/ with a fresh HOME and cache:
- the four php-unserialize cases with open packs disabled (recorded research variant);
- the same four cases with the packs bundle (php-builtin selected through
  composer.json and .php-version, as the recorded "open packs enabled" row);
- the four cases with the bundle and the research declaration shard dropped
  ("bundle-nodecl"), so php-builtin supplies the only declarations;
- every ruby-bindings/*.rql query, open packs disabled (recorded) and with the bundle;
- the ruby-file-open/*.rql queries, open packs disabled, run with ruby-file-open/
  as the root and the probe's research models copied in. ruby-bindings/app.rb
  also calls eval, which opens workspace dispatch by design, so it cannot show
  whether File.open binds.
Each result is saved on its own and skipped when it already exists.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

repo, binary, out, bundle = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
probe = repo / "research/ruby-php-stdlib/probe"
out.mkdir(parents=True, exist_ok=True)
work = Path(tempfile.mkdtemp(prefix="rp-", dir=out))


def env_for(variant, home):
    """Return the environment of one variant with a fresh HOME and cache."""
    env = dict(os.environ, BIFROST_WORKSPACE_SEMANTIC_MODELS="on", BIFROST_SEMANTIC_PACK_DOWNLOAD="off",
               HOME=str(home), BIFROST_CACHE_ROOT=str(home / "cache"))
    env.pop("BIFROST_OPEN_PACKS_DISABLE", None)
    if variant == "research":
        env["BIFROST_OPEN_PACKS_DISABLE"] = "1"
    else:
        env["BIFROST_OPEN_SEMANTIC_PACK_BUNDLE"] = bundle
    return env


def policy_summary(report):
    """Reduce a policy report to completion, findings and the first diagnostics."""
    run = report["runs"][0]
    completion = run.get("completion", {})
    entry = {"completion": completion.get("type"), "reasons": completion.get("reasons", [])}
    if completion.get("unavailable_capabilities"):
        entry["unavailable"] = [f'{c["label"]}: {c["reason"]}'[:400] for c in completion["unavailable_capabilities"]]
    entry["findings"] = [
        f'{Path((f.get("primary") or {}).get("path", "?")).name}:{((f.get("primary") or {}).get("region") or {}).get("start_line")} '
        f'{f.get("certainty", {}).get("type")} {(f.get("proof") or {}).get("state")} {f.get("completeness", {}).get("type")}'
        for f in run.get("findings", [])
    ]
    entry["diagnostics"] = [str(d.get("message") or d)[:400] for d in run.get("diagnostics", [])[:4]]
    return entry


jobs = []
for variant in ("research", "bundle", "bundle-nodecl"):
    for case in ("positive", "allowed-classes-false", "near-miss-json", "namespaced-lookalike"):
        jobs.append((variant, "policy", f"php-unserialize/{case}"))
    for rql in sorted((probe / "ruby-bindings").glob("*.rql")) if variant != "bundle-nodecl" else []:
        jobs.append((variant, "query", f"ruby-bindings/{rql.name}"))
for rql in sorted((probe / "ruby-file-open").glob("*.rql")):
    jobs.append(("research", "file-open", f"ruby-file-open/{rql.name}"))

for variant, kind, item in jobs:
    dest = out / f"{variant}.{item.replace('/', '__')}.json"
    if dest.exists():
        print("skip", variant, item, flush=True)
        continue
    root = work / f"root-{variant}-{item.replace('/', '__')}"
    shutil.copytree(probe, root)
    if variant == "bundle-nodecl":
        model_path = root / ".bifrost/semantic-models/bifrost.research.php-stdlib-probe.json"
        model = json.loads(model_path.read_text(encoding="utf-8"))
        model["shards"] = [s for s in model["shards"] if s["payload"]["kind"] != "declaration_facts"]
        model_path.write_text(json.dumps(model, indent=1), encoding="utf-8")
    home = Path(tempfile.mkdtemp(prefix="home-", dir=work))
    cwd = root
    if kind == "file-open":
        cwd = root / "ruby-file-open"
        shutil.copytree(root / ".bifrost", cwd / ".bifrost")
        item = item.split("/", 1)[1]
    if kind == "policy":
        cmd = [binary, "--policy", "--no-builtin-policies", "--no-incremental", "--root", ".", "--format", "json",
               "--sources", item, "--policy-file", ".bifrost/policies/php-unserialize-network.rqlp"]
    else:
        cmd = [binary, "--root", ".", "--query-file", item]
    proc = subprocess.run(cmd, cwd=cwd, env=env_for(variant, home), capture_output=True, text=True, timeout=1800)
    try:
        data = json.loads(proc.stdout)
        entry = policy_summary(data) if kind == "policy" else data
    except (json.JSONDecodeError, KeyError, IndexError):
        entry = {"error": proc.stderr[-800:], "stdout": proc.stdout[-800:]}
    if isinstance(entry, dict):
        entry["exit_code"] = proc.returncode
    dest.write_text(json.dumps(entry, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(root, ignore_errors=True)
    shutil.rmtree(home, ignore_errors=True)
    print("done", variant, item, json.dumps(entry)[:300], flush=True)
shutil.rmtree(work, ignore_errors=True)
