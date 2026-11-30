#!/usr/bin/env python3
"""Rerun research/kotlin-scala-jdk/probe/run.py sections on Bifrost 0.15.5, resumably.

usage: python3 -I research/kotlin-scala-jdk/recheck_0155.py REPO BIFROST OUT_DIR VARIANT [BUNDLE]

VARIANT "recorded": the original environment (open packs disabled, workspace
JDK declarations). VARIANT "bundle": the same probe with the packs bundle
supplied and open packs enabled. VARIANT "bundle-build": the bundle variant
plus a build.sbt (Scala 2.13.16) and build.gradle.kts (Kotlin 2.2.20), so the
scala-library and kotlin-stdlib packs can activate. Each section is saved as
its own JSON file and skipped when it already exists. Each Bifrost call gets a
fresh HOME and cache. The probe's own run.py checks the 0.15.0 build identity,
so this wrapper reuses its functions instead of its main().
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

repo, binary, out, variant = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
bundle = sys.argv[5] if len(sys.argv) > 5 else None
out.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("ksrun", repo / "research/kotlin-scala-jdk/probe/run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

jdk = Path.home() / ".sdkman/candidates/java/21.0.8-tem"
base_env = dict(os.environ, JAVA_HOME=str(jdk), PATH=f"{jdk}/bin:{os.environ['PATH']}",
                BIFROST_SEMANTIC_PACK_DOWNLOAD="off", BIFROST_WORKSPACE_SEMANTIC_MODELS="on")
base_env.pop("BIFROST_OPEN_PACKS_DISABLE", None)
if variant == "recorded":
    base_env["BIFROST_OPEN_PACKS_DISABLE"] = "1"
else:
    base_env["BIFROST_OPEN_SEMANTIC_PACK_BUNDLE"] = bundle

scratch = Path(tempfile.mkdtemp(prefix=f"ks-{variant}-", dir=out))
orig_bifrost = run.subprocess.run


def fresh_env():
    """Return the variant environment with a fresh HOME and cache root."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=scratch))
    return dict(base_env, HOME=str(home), BIFROST_CACHE_ROOT=str(home / "cache"))


def bifrost(binary_, root, *args):
    """Run Bifrost like run.bifrost, but with a fresh HOME and cache per call."""
    done = orig_bifrost([binary_, "--root", str(root), *args], capture_output=True,
                        env=fresh_env(), check=False, timeout=1800)
    return done.returncode, done.stdout


run.bifrost = bifrost
root = scratch / "probe"
shutil.copytree(run.HERE, root, ignore=shutil.ignore_patterns("run.py"))
models = root / ".bifrost/semantic-models"
models.mkdir(parents=True)
shutil.copy(run.DECLS, models / run.DECLS.name)
if variant == "bundle-build":
    (root / "build.sbt").write_text('scalaVersion := "2.13.16"\n')
    (root / "build.gradle.kts").write_text(
        'plugins { kotlin("jvm") version "2.2.20" }\nrepositories { mavenCentral() }\n'
        'dependencies { implementation("org.jetbrains.kotlin:kotlin-stdlib:2.2.20") }\n'
        'kotlin { jvmToolchain(21) }\n')

sections = {}
for lang, name in run.LANGS.items():
    sections[f"dispatch.{lang}"] = lambda l=lang, n=name: run.dispatch_table(binary, root, l, f"bind/{l}/{n}")
for lang, name in run.STDLIB.items():
    sections[f"stdlib_dispatch.{lang}"] = lambda l=lang, n=name: run.dispatch_table(binary, root, l, f"bind/{l}/{n}")
for lang in ("kotlin", "scala"):
    sections[f"call_binding_diagnostics.{lang}"] = lambda l=lang: run.binding_diagnostics(binary, root, l)
for lang in run.LANGS:
    sections[f"getenv_exec.{lang}"] = lambda l=lang: run.policy_run(binary, root, l)

for key, fn in sections.items():
    dest = out / f"{variant}.{key}.json"
    if dest.exists():
        print("skip", key, flush=True)
        continue
    try:
        result = fn()
    except (subprocess.TimeoutExpired, json.JSONDecodeError, KeyError) as exc:
        result = {"error": repr(exc)}
    dest.write_text(json.dumps(result, indent=1) + "\n")
    print("done", key, json.dumps(result)[:300], flush=True)
shutil.rmtree(scratch, ignore_errors=True)
