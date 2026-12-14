"""Pin the native PHP summary jobs and the network effects they must declare.

A complete native summary without a declared effect tells a network-effect
policy that the call does no network access. These checks pin source shape; the
runtime evidence is the `finding-stream-url` case in
fixtures/policy/bifrost.effects/php-network-effect-boundary.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
NETWORK_IO = [{"id": "bifrost.network_io", "timing": "immediate", "certainty": "possible"}]
# Smallest argument count at which the builtin can open a URL or a socket.
NETWORK_FROM_ARITY = {
    "_php_global_.file_get_contents": 1,
    "_php_global_.fopen": 2,
    "_php_global_.fsockopen": 1,
    "_php_global_.stream_socket_client": 1,
    "_php_global_.simplexml_load_file": 1,
    "_php_global_.simplexml_load_string": 3,
    "SimpleXMLElement.__construct": 2,
    "DOMDocument.load": 1,
    "DOMDocument.loadXML": 1,
    "XMLReader.open": 1,
    "XMLReader.XML": 3,
}
NO_NETWORK = {
    "_php_global_.filter_var",
    "_php_global_.parse_url",
    "_php_global_.in_array",
    "DOMDocument.__construct",
}


def _load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class PhpSummaryNativeJobTests(unittest.TestCase):
    """Verify the delivered PHP summary packs."""

    def test_both_packs_are_native_jobs(self):
        jobs = {job["name"]: job for job in _load("native-generation.json")["jobs"]}
        for kind in ("xml", "network"):
            self.assertEqual(jobs[f"php-{kind}-summaries"], {
                "name": f"php-{kind}-summaries",
                "spec": f"semantic-packs/php/php-{kind}-summaries.spec.json",
                "artifact": f"semantic-packs/php/{kind}/bifrost.php-{kind}-summaries.json",
            })

    def test_network_capable_builtins_declare_the_effect(self):
        seen = set()
        for kind in ("xml", "network"):
            model = _load(f"semantic-packs/php/{kind}/bifrost.php-{kind}-summaries.json")
            for summary in model["shards"][0]["payload"]["summaries"]:
                name = summary["target"]["symbol"].split("(")[0]
                seen.add(name)
                with self.subTest(summary=summary["id"]):
                    self.assertIn(name, NO_NETWORK | set(NETWORK_FROM_ARITY))
                    opens = summary["target"]["parameter_count"] >= NETWORK_FROM_ARITY.get(name, 99)
                    self.assertEqual(summary["declared_effects"], NETWORK_IO if opens else [])
        self.assertEqual(seen, NO_NETWORK | set(NETWORK_FROM_ARITY))


if __name__ == "__main__":
    unittest.main()
