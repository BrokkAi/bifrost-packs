"""Pin the Rust standard-library transfer summaries and their native job.

These checks pin source shape. The runtime evidence is the probe run recorded
in tests/cases/rust-std-transfers/README.md.
"""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = "semantic-packs/rust-codeql-parity/bifrost.rust-std-transfers.json"
SPEC_PATH = "semantic-packs/rust-codeql-parity/rust-std-transfers.spec.json"
IO_WRITE_PATH = "semantic-packs/rust-codeql-parity/bifrost.rust-std-io-write.json"
# bifrost.rust-stdlib (nightly-2026-08-24) declares core.result.Result.Ok under this id.
RESULT_OK_DECL = "member.593c436f45bdfb0723c1654b44557afc46096c2941607dcb171927fea64b05d9"
RESULT_OK_PATH = [{"variant": {"declaration": RESULT_OK_DECL}}, {"tuple": 0}]
CODEQL_REV = "1be292a1e54696ca543b4ad0f9b4537b9687caa7"
SHARED_IO_WRITE_TYPES = ("type.rust-sql.std", "type.rust-codeql.std-primitive", "type.rust-codeql.std-primitive-str")
RECEIVER_TO_RETURN = {"input": {"kind": "receiver"}, "exit_kind": "normal", "output": {"kind": "normal_return"}}


def _load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class RustStdTransfersTests(unittest.TestCase):
    """Verify the five reviewed Rust standard-library taint transfer summaries."""

    def setUp(self):
        self.pack = _load(PACK_PATH)
        shards = {shard["id"]: shard for shard in self.pack["shards"]}
        self.assertEqual(set(shards), {
            "declarations.bifrost.rust-std-transfers",
            "summaries.bifrost.rust-std-transfers",
        })
        self.declarations = shards["declarations.bifrost.rust-std-transfers"]["payload"]
        self.assertEqual(self.declarations["kind"], "declaration_facts")
        payload = shards["summaries.bifrost.rust-std-transfers"]["payload"]
        self.assertEqual(payload["kind"], "procedure_summaries")
        self.summaries = {s["target"]["symbol"]: s for s in payload["summaries"]}

    def test_pack_metadata_and_provenance(self):
        self.assertEqual(self.pack["pack_id"], "bifrost.rust-std-transfers")
        self.assertEqual(self.pack["version"], "0.1.0")
        self.assertEqual(self.pack["language"], "rust")
        self.assertEqual(self.pack["ecosystem"], "cargo")
        self.assertEqual(self.pack["license"], "MIT")
        self.assertEqual(self.pack["completeness"], "complete")
        self.assertEqual(self.pack["compatibility"], {"toolchains": []})
        self.assertFalse(self.pack["safety"]["generated_code_only"])
        self.assertFalse(self.pack["safety"]["review_required"])
        self.assertIn(CODEQL_REV, self.pack["provenance"]["revision"])
        source = self.pack["provenance"]["source"]
        for expected in (
            CODEQL_REV,
            "core.model.yml:131",
            "fs.model.yml:84",
            "rust.model.yml:4169,4172-4174",
            RESULT_OK_DECL,
        ):
            self.assertIn(expected, source)

    def test_shared_std_records_match_io_write(self):
        io_write = _load(IO_WRITE_PATH)
        io_types = {t["id"]: t for t in io_write["shards"][0]["payload"]["types"]}
        types = {t["id"]: t for t in self.declarations["types"]}
        for type_id in SHARED_IO_WRITE_TYPES:
            with self.subTest(type_id=type_id):
                self.assertEqual(types[type_id], io_types[type_id])

    def test_every_summary_targets_a_declared_complete_member(self):
        locators = {
            (m["locator"]["path"], m["locator"]["symbol"]): m for m in self.declarations["members"]
        }
        self.assertEqual(set(self.summaries), {
            "std.result.Result.unwrap",
            "std.result.Result.unwrap_or",
            "std.result.Result.unwrap_or_default",
            "std.fs.Metadata.is_dir",
            "std.primitive.str.parse",
        })
        for symbol, summary in self.summaries.items():
            with self.subTest(symbol=symbol):
                target = summary["target"]
                member = locators[(target["path"], symbol)]
                self.assertTrue(member["callable_family_complete"])
                self.assertNotIn("aliases", member)
                self.assertEqual(len(member["signature"]["parameters"]), target["parameter_count"])
                self.assertTrue(target["has_receiver"])
                self.assertEqual(summary["completeness"], "complete")
                # parse, unwrap_or_default and unwrap_or can run user FromStr,
                # Default and Drop code; only is_dir claims no heap or
                # concurrency effects.
                pure = symbol == "std.fs.Metadata.is_dir"
                self.assertEqual(summary.get("ordinary_heap_unchanged", False), pure)
                self.assertEqual(summary.get("no_concurrency_effects", False), pure)
                self.assertEqual(summary["effects"], [])
                self.assertNotIn("covers_overrides", summary)

    def test_str_parse_writes_result_ok_payload_only(self):
        self.assertEqual(self.summaries["std.primitive.str.parse"]["transfers"], [{
            "input": {"kind": "receiver"},
            "exit_kind": "normal",
            "output": {"kind": "normal_return", "path": RESULT_OK_PATH},
        }])

    def test_result_unwrap_family_reads_receiver(self):
        self.assertEqual(self.summaries["std.result.Result.unwrap"]["transfers"], [RECEIVER_TO_RETURN])
        self.assertEqual(self.summaries["std.result.Result.unwrap_or_default"]["transfers"], [RECEIVER_TO_RETURN])
        self.assertEqual(self.summaries["std.result.Result.unwrap_or"]["transfers"], [
            RECEIVER_TO_RETURN,
            {"input": {"kind": "parameter", "ordinal": 0}, "exit_kind": "normal", "output": {"kind": "normal_return"}},
        ])

    def test_metadata_is_dir_summary(self):
        self.assertEqual(self.summaries["std.fs.Metadata.is_dir"]["transfers"], [RECEIVER_TO_RETURN])

    def test_native_job_pins_source(self):
        spec = _load(SPEC_PATH)
        model_bytes = (ROOT / PACK_PATH).read_bytes()
        self.assertEqual(spec["pack_id"], self.pack["pack_id"])
        self.assertEqual(spec["pack_version"], self.pack["version"])
        self.assertEqual(spec["artifact"]["sha256"], hashlib.sha256(model_bytes).hexdigest())
        self.assertRegex(
            spec["artifact"]["url"],
            r"^https://github\.com/BrokkAi/bifrost-packs/blob/[0-9a-f]{40}/" + PACK_PATH + "$",
        )
        self.assertEqual(spec["provenance"], self.pack["provenance"])
        self.assertEqual(spec["license"], self.pack["license"])
        self.assertEqual(spec["safety"], self.pack["safety"])
        for notice in spec["notices"]:
            self.assertTrue((ROOT / "semantic-packs/rust-codeql-parity" / notice).is_file(), notice)
        jobs = _load("native-generation.json")["jobs"]
        self.assertEqual([job for job in jobs if job["name"] == "rust-std-transfers"], [{
            "name": "rust-std-transfers",
            "spec": SPEC_PATH,
            "artifact": PACK_PATH,
        }])

    def test_fixtures_exist(self):
        for rel in (
            "tests/cases/rust-std-transfers/README.md",
            "tests/cases/rust-std-transfers/std-transfers-probe.rqlp",
            "tests/cases/rust-std-transfers/parse-ok-positive/Cargo.toml",
            "tests/cases/rust-std-transfers/parse-ok-positive/src/lib.rs",
            "tests/cases/rust-std-transfers/parse-err-near-miss/Cargo.toml",
            "tests/cases/rust-std-transfers/parse-err-near-miss/src/lib.rs",
            "tests/cases/rust-std-transfers/err-payload-limit/Cargo.toml",
            "tests/cases/rust-std-transfers/err-payload-limit/src/lib.rs",
        ):
            self.assertTrue((ROOT / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
