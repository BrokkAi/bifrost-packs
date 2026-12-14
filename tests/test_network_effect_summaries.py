"""Pin which native summaries must declare a network effect (#692).

A complete native summary without a declared effect tells a network-effect
policy that the call does no network access. These checks pin source shape; the
runtime evidence is the fixtures under fixtures/policy/bifrost.effects.
tests/test_php_summary_native_jobs.py covers the PHP XML and network packs.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures/policy/bifrost.effects"
POLICIES = ROOT / "rules/bifrost.effects/policies"
POLICY = "selected-boundary-no-network-io.rqlp"
DEFINITE = "definite"
POSSIBLE = "possible"
# Native job -> summary symbol without its parameter list -> certainty. Every
# other summary of these packs must stay free of the effect.
NETWORK = {
    "go-stdlib-net": {
        "net.Dial": POSSIBLE,
        "net.DialTimeout": POSSIBLE,
        "net.Listen": POSSIBLE,
        "net.Conn.Close": POSSIBLE,
        "net.Listener.Accept": POSSIBLE,
        "net.Listener.Close": POSSIBLE,
    },
    "go-stdlib-net-http": {
        "net/http.Get": DEFINITE,
        "net/http.ListenAndServe": DEFINITE,
        "net/http.Serve": POSSIBLE,
    },
    "go-stdlib-net-url": {},
    "go-stdlib-io": {"io.ReadAll": POSSIBLE},
    "go-stdlib-compress-gzip": {"compress/gzip.NewReader": POSSIBLE},
    "go-stdlib-encoding-gob": {
        "encoding/gob.Encoder.Encode": POSSIBLE,
        "encoding/gob.Encoder.EncodeValue": POSSIBLE,
    },
    "php-result-use": {
        f"_php_global_.{name}": POSSIBLE
        for name in ("file_put_contents", "fwrite", "fclose", "unlink", "rename", "mkdir")
    },
    "python-security-sink-summaries": {
        "urllib.request.urlopen": DEFINITE,
        "smtplib.SMTP.login": POSSIBLE,
        "ftplib.FTP.login": DEFINITE,
        "_socket.socket.recv": POSSIBLE,
        "socket.socket.bind": POSSIBLE,
    },
    "jdk-object-input-stream-summaries": {"java.io.ObjectInputStream.<init>": POSSIBLE},
}


def _load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class NetworkEffectSummaryTests(unittest.TestCase):
    def test_exactly_the_reviewed_operations_declare_network_io(self):
        jobs = {job["name"]: job["artifact"] for job in _load("native-generation.json")["jobs"]}
        for name, expected in NETWORK.items():
            with self.subTest(job=name):
                declared = {}
                for shard in _load(jobs[name])["shards"]:
                    for summary in shard["payload"].get("summaries", []):
                        symbol = summary["target"]["symbol"].partition("(")[0]
                        for effect in summary.get("declared_effects", []):
                            if effect["id"] == "bifrost.network_io":
                                self.assertEqual(effect["timing"], "immediate")
                                declared.setdefault(symbol, set()).add(effect["certainty"])
                self.assertEqual(declared, {symbol: {certainty} for symbol, certainty in expected.items()})

    def test_every_arity_of_a_network_operation_declares_it(self):
        jobs = {job["name"]: job["artifact"] for job in _load("native-generation.json")["jobs"]}
        for name, expected in NETWORK.items():
            for shard in _load(jobs[name])["shards"]:
                for summary in shard["payload"].get("summaries", []):
                    if summary["target"]["symbol"].partition("(")[0] in expected:
                        with self.subTest(job=name, summary=summary["id"]):
                            ids = [effect["id"] for effect in summary.get("declared_effects", [])]
                            self.assertIn("bifrost.network_io", ids)

    def test_fixtures_run_the_shipped_policy_on_the_delivered_packs(self):
        documents = sorted(FIXTURES.glob("*/*/.bifrost/effect-boundaries/*-network-io.rqlp"))
        self.assertEqual(len(documents), 9)
        for document in documents:
            workspace = document.parents[2]
            language = document.name.removesuffix("-network-io.rqlp")
            with self.subTest(workspace=workspace.relative_to(FIXTURES).as_posix()):
                self.assertEqual(
                    (workspace / ".bifrost/policies" / POLICY).read_bytes(),
                    (POLICIES / language / POLICY).read_bytes(),
                )
                # A workspace copy would hide a gap in the bundled pack.
                self.assertFalse((workspace / ".bifrost/semantic-models").exists())


if __name__ == "__main__":
    unittest.main()
