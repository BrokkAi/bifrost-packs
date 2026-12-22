"""Native jobs for the packs Bifrost still embeds as its legacy built-in registry.

Bifrost-dev#4438 retires the embedded registry once releases deliver the same
public packs. These checks pin which of those packs are native jobs. They do
not establish runtime behavior.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCE_COMMIT = "ad82cdd4e2a21d463d0122ebaf006e5c2ccf87d7"
GO_TOOLCHAIN_SOURCE_COMMIT = "241a7b537cb219fcb239cf7d01cae05d6cbd5c44"
# The Go declaration models moved here when they gained callable_family_complete (#213).
GO_DECLARATIONS_COMMIT = "f9c42f6854fff105e78bb961e7a56c56c63744e3"
# The rule-only and runtime-value-only models were migrated in a later commit.
RULE_ONLY_SOURCE_COMMIT = "825d2bcb1de3aea097b1149ae13ece24d920898c"
# bifrost.go.stdlib.net 2.1.0 added net.Conn and net.Listener summaries (#192).
GO_NET_INTERFACE_SUMMARIES_COMMIT = "3745e66f03f8599337aa2d72b58c43611414d37e"
# net-http-declarations 3.3.0 and net-url-declarations 3.2.0 declare struct fields.
GO_STRUCT_FIELDS_COMMIT = "1767db2d39f9aad1b7b86279b0a2a111a2c9face"
GO_STRUCT_FIELDS_JOBS = {"go-stdlib-net-http-declarations", "go-stdlib-net-url-declarations"}
# These summaries gained declared network effects (#692).
NETWORK_EFFECTS_COMMIT = "15771b6abf1aa28f477a8cbdd5ebe66f618aab2a"
NETWORK_EFFECT_JOBS = {"go-stdlib-net", "go-stdlib-net-http", "python-security-sink-summaries"}
FIRST_JOB = 12
# Authored jobs that are not legacy built-ins; pinned by test_go_gob_native_jobs,
# test_go_read_all_native_jobs, test_go_struct_field_declarations,
# test_jdk_object_input_stream_summaries,
# test_jdk_collection_summaries and
# test_authored_native_generation_inputs.
AUTHORED_AFTER_LEGACY = {
    "go-stdlib-crypto-tls-declarations",
    "go-stdlib-database-sql-declarations",
    "rust-std-deref-summaries",
    "jdk-object-input-stream-summaries",
    "jdk-collection-summaries",
    "ruby-core-collections",
    "ruby-json",
    "ruby-net-imap",
    "ruby-rexml",
    "ruby-rubygems-installer",
    "web-network-ruby",
    "go-stdlib-encoding-gob",
    "go-stdlib-encoding-gob-declarations",
    "go-stdlib-compress-gzip",
    "go-stdlib-compress-gzip-declarations",
    "go-stdlib-io",
    "go-stdlib-io-declarations",
    "python-flask-request-declarations",
    "python-werkzeug-request-declarations",
    "python-werkzeug-request-summaries",
    "python-django-request-declarations",
    "python-django-request-summaries",
    "python-httpx-declarations",
    "python-aiohttp-declarations",
    "python-aiohttp-3-12-8-declarations",
    "python-aiohttp-3-13-4-declarations",
    "python-aiohttp-3-14-0-declarations",
    "python-urllib3-declarations",
    "python-urllib3-2-0-0-declarations",
    "python-urllib3-2-0-6-declarations",
    "python-urllib3-2-0-7-declarations",
    "python-urllib3-2-2-2-declarations",
    "python-urllib3-2-5-0-declarations",
    "python-untrusted-parsing-declarations",
    "python-untrusted-parsing-summaries",
    "node-zlib-javascript-declarations",
    "node-zlib-javascript-summaries",
    "web-network-javascript",
    "npm-axios-0-19-0-javascript-declarations",
    "npm-axios-javascript-declarations",
    "npm-ejs-javascript-declarations",
    "npm-handlebars-3-0-2-javascript-declarations",
    "npm-handlebars-javascript-declarations",
    "npm-lodash-4-6-0-javascript-declarations",
    "npm-lodash-4-17-19-javascript-declarations",
    "npm-lodash-javascript-declarations",
    "npm-undici-javascript-declarations",
    "npm-jsonwebtoken-4-0-0-javascript-declarations",
    "npm-jsonwebtoken-javascript-declarations",
    "npm-jsonwebtoken-4-0-0-typescript-declarations",
    "npm-jsonwebtoken-typescript-declarations",
    "npm-tar-3-0-0-javascript-declarations",
    "npm-tar-javascript-declarations",
    "python-aiohttp-cookie-jar-3-0-0-declarations",
    "python-requests-2-7-0-declarations",
    "python-urllib3-1-26-0-declarations",
    "python-urllib3-1-26-18-declarations",
    "python-aiohttp-web-3-0-0-declarations",
    "python-joblib-0-7-0-declarations",
    "python-joblib-0-7-0-summaries",
    "python-joblib-1-5-0-declarations",
    "python-joblib-1-5-0-summaries",
    "python-numpy-1-10-0-declarations",
    "python-numpy-1-10-0-summaries",
    "python-numpy-1-16-3-declarations",
    "python-numpy-1-16-3-summaries",
    "python-numpy-1-23-5-declarations",
    "python-numpy-1-23-5-summaries",
    "python-pandas-1-0-0-declarations",
    "python-pandas-1-0-0-summaries",
    "python-pandas-1-2-0-declarations",
    "python-pandas-1-2-0-summaries",
    "rust-core-logging",
    "rust-std-io-write",
    "rust-std-transfers",
    "rust-std-sql-taint",
    "rust-std-process",
    "rust-std-fs",
    "php-xml-summaries",
    "php-network-summaries",
    "php-process-summaries",
    "php-data-summaries",
    "php-file-summaries",
}

# Embedded pack IDs delivered by these jobs; Go os and the JDK and Python str
# result-use packs were already native before this set.
DELIVERED = {
    "bifrost.go.concurrency",
    "bifrost.go.concurrency-declarations",
    "bifrost.go.stdlib.bytes-declarations",
    "bifrost.go.stdlib.crypto-x509",
    "bifrost.go.stdlib.crypto-x509-declarations",
    "bifrost.go.stdlib.encoding-pem",
    "bifrost.go.stdlib.encoding-pem-declarations",
    "bifrost.go.stdlib.errors",
    "bifrost.go.stdlib.errors-declarations",
    "bifrost.go.stdlib.log",
    "bifrost.go.stdlib.log-declarations",
    "bifrost.go.stdlib.net",
    "bifrost.go.stdlib.net-declarations",
    "bifrost.go.stdlib.net-http",
    "bifrost.go.stdlib.net-http-declarations",
    "bifrost.go.stdlib.net-url",
    "bifrost.go.stdlib.net-url-declarations",
    "bifrost.go.stdlib.path-filepath",
    "bifrost.go.stdlib.sync-atomic",
    "bifrost.go.stdlib.sync-atomic-declarations",
    "bifrost.go.stdlib.testing",
    "bifrost.go.testify.assert",
    "bifrost.go.testify.assert-declarations",
    "bifrost.go.testify.require",
    "bifrost.go.testify.require-declarations",
    "bifrost.node-buffer-javascript-declarations",
    "bifrost.node-buffer-typescript-declarations",
    "bifrost.node-child-process-javascript-declarations",
    "bifrost.node-child-process-javascript-summaries",
    "bifrost.node-child-process-typescript-declarations",
    "bifrost.node-child-process-typescript-summaries",
    "bifrost.python-os-command-declarations",
    "bifrost.python-os-command-summaries",
    "bifrost.python-security-sink-declarations",
    "bifrost.python-security-sink-summaries",
    "bifrost.python-stdlib-api-declarations",
}

# These carry only rules or runtime values. They need a producer with the rule
# and runtime-exposure measurement lookups (bifrost-dev#8324).
RULE_ONLY = {
    "bifrost.java.lombok",
    "bifrost.rust.getset",
    "bifrost.scala.case-class",
    "bifrost.python-process-inputs",
    "bifrost.node-runtime-values-javascript",
    "bifrost.node-runtime-values-typescript",
}
RULE_ONLY_LOOKUPS = {"rule", "runtime_exposure"}


def _load(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class LegacyBuiltinNativeJobTests(unittest.TestCase):
    """Pin the delivered built-in packs, including the rule-only ones."""

    def test_every_delivered_builtin_pack_is_a_version_independent_job(self):
        jobs = [
            job for job in _load("native-generation.json")["jobs"][FIRST_JOB:]
            if job["name"] not in AUTHORED_AFTER_LEGACY
        ]
        self.assertEqual(len(jobs), len(DELIVERED | RULE_ONLY))
        seen = set()
        for job in jobs:
            with self.subTest(job=job["name"]):
                spec = _load(job["spec"])
                model_bytes = (ROOT / job["artifact"]).read_bytes()
                model = json.loads(model_bytes)
                seen.add(model["pack_id"])
                self.assertEqual(spec["pack_id"], model["pack_id"])
                self.assertGreaterEqual(model["schema_version"], 8)
                self.assertNotIn("bifrost", model["compatibility"])
                self.assertEqual(spec["artifact"]["sha256"], hashlib.sha256(model_bytes).hexdigest())
                if job["name"] in NETWORK_EFFECT_JOBS:
                    commit = NETWORK_EFFECTS_COMMIT
                elif job["name"] in GO_STRUCT_FIELDS_JOBS:
                    commit = GO_STRUCT_FIELDS_COMMIT
                elif job["name"].startswith("go-stdlib-"):
                    commit = GO_TOOLCHAIN_SOURCE_COMMIT
                elif model["pack_id"] in RULE_ONLY:
                    commit = RULE_ONLY_SOURCE_COMMIT
                elif job["name"].startswith("go-") and job["name"].endswith("-declarations"):
                    commit = GO_DECLARATIONS_COMMIT
                elif job["name"] == "go-stdlib-net":
                    commit = GO_NET_INTERFACE_SUMMARIES_COMMIT
                else:
                    commit = SOURCE_COMMIT
                if model["schema_version"] == 8:
                    self.assertEqual(
                        spec["artifact"]["url"],
                        f"https://github.com/BrokkAi/bifrost-packs/blob/{commit}/{job['artifact']}",
                    )
                self.assertTrue(spec["measurement_queries"])
                if model["pack_id"] in RULE_ONLY:
                    kinds = {query["kind"] for query in spec["measurement_queries"]}
                    self.assertLessEqual(kinds, RULE_ONLY_LOOKUPS)
        self.assertEqual(seen, DELIVERED | RULE_ONLY)


if __name__ == "__main__":
    unittest.main()
