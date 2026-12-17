"""Pin the reviewed java.util collection summaries and their delivery.

These checks pin source content and the native job. Runtime behavior was
qualified on the bifrost-dev collection goldens; see the pack README.
"""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACK = "semantic-packs/jvm/collections/bifrost.jdk-collection-summaries.json"
SPEC = "semantic-packs/jvm/jdk-collection-summaries.spec.json"
FLOWS = "semantic-packs/jdk-collections/bifrost.jdk-collection-flows.json"


def _summaries():
    pack = json.loads((ROOT / PACK).read_text())
    [shard] = pack["shards"]
    return pack, {summary["target"]["symbol"]: summary for summary in shard["payload"]["summaries"]}


class JdkCollectionSummariesTests(unittest.TestCase):
    def test_every_collection_flow_member_has_a_whole_object_summary(self):
        # A flow member without a summary runs unmodeled: optimistic modeling
        # drops its taint and paranoid modeling re-taints every bound read.
        _, summaries = _summaries()
        flows = json.loads((ROOT / FLOWS).read_text())
        members = set()
        for shard in flows["shards"]:
            payload = shard["payload"]
            owners = {kind["id"]: kind["name"] for kind in payload.get("types", [])}
            for member in payload.get("members", []):
                members.add(f"{owners[member['owner']]}.{member['locator']['symbol']}")
        self.assertTrue(members)
        self.assertLessEqual(members, set(summaries))

    def test_summaries_move_elements_in_and_reads_out(self):
        pack, summaries = _summaries()
        self.assertNotIn("bifrost", pack["compatibility"])
        self.assertFalse(pack["safety"]["review_required"])
        receiver = {"kind": "receiver"}
        result = {"kind": "normal_return"}

        def flows(symbol):
            summary = summaries[symbol]
            self.assertEqual(summary["completeness"], "complete")
            return [(transfer["input"], transfer["output"]) for transfer in summary["transfers"]]

        element = {"kind": "parameter", "ordinal": 0}
        self.assertIn((element, receiver), flows("java.util.ArrayList.add(java.lang.Object)"))
        self.assertEqual(flows("java.util.ArrayList.get(int)"), [(receiver, result)])
        # The index is not data, and size() returns no element.
        self.assertNotIn((element, result), flows("java.util.List.get(int)"))
        self.assertEqual(flows("java.util.List.size()"), [])
        key, value = element, {"kind": "parameter", "ordinal": 1}
        put = flows("java.util.HashMap.put(java.lang.Object,java.lang.Object)")
        self.assertIn((key, receiver), put)
        self.assertIn((value, receiver), put)
        self.assertEqual(flows("java.util.Map.containsKey(java.lang.Object)"), [])
        # Key hashing and element equality run user code; the summaries must
        # leave those callbacks open rather than certify the call as inert.
        for symbol in ("java.util.HashMap.put(java.lang.Object,java.lang.Object)",
                       "java.util.List.remove(java.lang.Object)"):
            with self.subTest(symbol=symbol):
                self.assertIn("unknown_call", [effect["kind"] for effect in summaries[symbol]["effects"]])
        self.assertFalse(any(summary.get("covers_overrides") for summary in summaries.values()))
        for owner in ("java.util.ArrayList", "java.util.HashMap"):
            with self.subTest(owner=owner):
                constructor = summaries[f"{owner}.<init>()"]
                self.assertEqual([effect["kind"] for effect in constructor["effects"]], ["allocation"])
                self.assertEqual(constructor["transfers"], [])

    def test_native_job_pins_the_reviewed_source(self):
        spec = json.loads((ROOT / SPEC).read_text())
        source = (ROOT / PACK).read_bytes()
        pack = json.loads(source)
        self.assertEqual(spec["artifact"]["sha256"], hashlib.sha256(source).hexdigest())
        self.assertTrue(spec["artifact"]["url"].endswith("/" + PACK))
        self.assertEqual(spec["kind"], {"artifact_kind": "authored_semantic_model"})
        self.assertEqual(spec["activation"], pack["shards"][0]["activation"])
        jobs = json.loads((ROOT / "native-generation.json").read_text())["jobs"]
        self.assertEqual([job for job in jobs if job["name"] == "jdk-collection-summaries"],
                         [{"name": "jdk-collection-summaries", "spec": SPEC, "artifact": PACK}])


if __name__ == "__main__":
    unittest.main()
