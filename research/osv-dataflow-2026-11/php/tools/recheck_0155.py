#!/usr/bin/env python3
"""Rerun the PHP OSV data-flow probe cases on Bifrost 0.15.5, resumably.

usage: python3 -I research/osv-dataflow-2026-11/php/tools/recheck_0155.py REPO BIFROST OUT_DIR VARIANT
       [--bundle DIR] [--superglobal] LEAD|LEAD/CASE ...

VARIANT names the output directory. Without --bundle, open packs are disabled
(the recorded research variant). With --bundle, the bundle is supplied,
`.php-version` 8.3.0 is written and the research declaration shard is dropped
(the recorded --production variant). --superglobal replaces each
`request_param('x')` call with `$_GET['x']` and the request-param source with a
`$_GET` identifier source, as the shipped proc_open rule selects it.

Each case runs from the same copied root as tools/run_probe.py, with a fresh
HOME and cache, and its report is saved before the next case starts. Cases
whose report exists are skipped.
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

args = sys.argv[1:]
repo, binary, out, variant = Path(args[0]), args[1], Path(args[2]), args[3]
rest = args[4:]
bundle = None
if "--bundle" in rest:
    i = rest.index("--bundle")
    bundle = rest[i + 1]
    del rest[i:i + 2]
superglobal = "--superglobal" in rest
rest = [r for r in rest if r != "--superglobal"]

tool = repo / "research/osv-dataflow-2026-11/php/tools/run_probe.py"
spec = importlib.util.spec_from_file_location("phprun", tool)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

dest_dir = out / variant
dest_dir.mkdir(parents=True, exist_ok=True)
work = Path(tempfile.mkdtemp(prefix="php-", dir=out))
root = work / "probe"
shutil.copytree(run.PROBE, root)
env = dict(os.environ, BIFROST_WORKSPACE_SEMANTIC_MODELS="on", BIFROST_SEMANTIC_PACK_DOWNLOAD="off")
env.pop("BIFROST_OPEN_PACKS_DISABLE", None)
if bundle:
    env["BIFROST_OPEN_SEMANTIC_PACK_BUNDLE"] = bundle
    (root / ".php-version").write_text("8.3.0\n", encoding="utf-8")
    model_path = root / ".bifrost/semantic-models/bifrost.research.php-osv-dataflow-probe.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    model["shards"] = [s for s in model["shards"] if s["payload"]["kind"] != "declaration_facts"]
    model_path.write_text(json.dumps(model, indent=1), encoding="utf-8")
else:
    env["BIFROST_OPEN_PACKS_DISABLE"] = "1"

if superglobal:
    for php in root.rglob("*.php"):
        text = php.read_text(encoding="utf-8")
        php.write_text(re.sub(r"request_param\('([a-z]+)'\)", r"$_GET['\1']", text), encoding="utf-8")
    old = '(rql :schema-version 1 (language php (call-sites-to :proof proven (enclosing-decl (function :name "request_param")))))\n        :bind return-value'
    new = '(rql :schema-version 1 (language php (identifier :name "_GET")))\n        :bind matched-value'
    for policy in (root / ".bifrost/policies").glob("*.rqlp"):
        text = policy.read_text(encoding="utf-8")
        policy.write_text(text.replace(old, new), encoding="utf-8")

cases = []
for item in rest:
    if "/" in item:
        cases.append(item)
    else:
        cases.extend(f"{item}/{d.name}" for d in sorted((root / item).iterdir())
                     if d.is_dir() and not d.name.startswith("."))

for case in cases:
    dest = dest_dir / (case.replace("/", "__") + ".json")
    if dest.exists():
        print("skip", case, flush=True)
        continue
    lead = case.split("/")[0]
    policy = f".bifrost/policies/{lead}.rqlp"
    cwd = root
    if lead.startswith("engine-"):
        # Engine repros are their own roots with one policy and no models.
        cwd = root / lead
        policy = str(next((cwd / ".bifrost/policies").glob("*.rqlp")).relative_to(cwd))
        case_src = case.split("/", 1)[1]
    else:
        case_src = case
    home = Path(tempfile.mkdtemp(prefix="home-", dir=work))
    proc = subprocess.run(
        [binary, "--policy", "--no-builtin-policies", "--no-incremental", "--root", ".",
         "--format", "json", "--sources", case_src, "--policy-file", policy],
        cwd=cwd, env=dict(env, HOME=str(home), BIFROST_CACHE_ROOT=str(home / "cache")),
        capture_output=True, text=True, timeout=1800,
    )
    try:
        entry = run.summarize(json.loads(proc.stdout))
    except json.JSONDecodeError:
        entry = {"error": proc.stderr[-800:]}
    entry["exit_code"] = proc.returncode
    (dest_dir / (case.replace("/", "__") + ".report.json")).write_text(proc.stdout, encoding="utf-8")
    dest.write_text(json.dumps(entry, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(home, ignore_errors=True)
    print(case, json.dumps(entry)[:400], flush=True)
shutil.rmtree(work, ignore_errors=True)
