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
# Smallest argument count at which the call can reach the network.
NETWORK_FROM_ARITY = {
    "_php_global_.file_get_contents": 1,
    "_php_global_.fopen": 2,
    "_php_global_.fsockopen": 1,
    "_php_global_.stream_socket_client": 1,
    "_php_global_.get_headers": 1,
    "_php_global_.curl_exec": 1,
    # Stream wrappers such as http:// open a URL.
    "_php_global_.readfile": 1,
    "_php_global_.file": 1,
    "_php_global_.copy": 2,
    "_php_global_.simplexml_load_file": 1,
    "_php_global_.simplexml_load_string": 3,
    "SimpleXMLElement.__construct": 2,
    "DOMDocument.load": 1,
    "DOMDocument.loadXML": 1,
    "XMLReader.open": 1,
    "XMLReader.XML": 3,
    # A child process can use the network.
    "_php_global_.proc_open": 3,
    "_php_global_.exec": 1,
    "_php_global_.shell_exec": 1,
    "_php_global_.system": 1,
    "_php_global_.passthru": 1,
    "_php_global_.popen": 2,
}
NO_NETWORK = {
    "_php_global_.filter_var",
    "_php_global_.parse_url",
    "_php_global_.in_array",
    "DOMDocument.__construct",
    "_php_global_.escapeshellcmd",
    "_php_global_.base64_decode",
    "_php_global_.urldecode",
    "_php_global_.rawurldecode",
    "_php_global_.stripslashes",
    "_php_global_.hex2bin",
    "_php_global_.json_decode",
    "_php_global_.curl_init",
    "_php_global_.basename",
    "_php_global_.realpath",
    "_php_global_.move_uploaded_file",
}
KINDS = ("xml", "network", "process", "data", "file")


def _load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class PhpSummaryNativeJobTests(unittest.TestCase):
    """Verify the delivered PHP summary packs."""

    def test_every_pack_is_a_native_job(self):
        jobs = {job["name"]: job for job in _load("native-generation.json")["jobs"]}
        for kind in KINDS:
            self.assertEqual(jobs[f"php-{kind}-summaries"], {
                "name": f"php-{kind}-summaries",
                "spec": f"semantic-packs/php/php-{kind}-summaries.spec.json",
                "artifact": f"semantic-packs/php/{kind}/bifrost.php-{kind}-summaries.json",
            })

    def test_network_capable_builtins_declare_the_effect(self):
        seen = set()
        for kind in KINDS:
            model = _load(f"semantic-packs/php/{kind}/bifrost.php-{kind}-summaries.json")
            for summary in model["shards"][0]["payload"]["summaries"]:
                name = summary["target"]["symbol"].split("(")[0]
                seen.add(name)
                with self.subTest(summary=summary["id"]):
                    self.assertIn(name, NO_NETWORK | set(NETWORK_FROM_ARITY))
                    opens = summary["target"]["parameter_count"] >= NETWORK_FROM_ARITY.get(name, 99)
                    self.assertEqual(summary["declared_effects"], NETWORK_IO if opens else [])
        self.assertEqual(seen, NO_NETWORK | set(NETWORK_FROM_ARITY))

    def test_calls_with_hidden_flows_have_no_summary(self):
        """A complete summary of these would let a taint run end clean too early."""
        hidden = {
            "_php_global_.unserialize",  # magic methods receive the data
            "_php_global_.escapeshellarg",  # quoting alone doesn't prove safety
            "_php_global_.call_user_func",
            "_php_global_.usort",
            "_php_global_.curl_setopt",  # changes the handle it gets
            "_php_global_.curl_setopt_array",
        }
        for kind in KINDS:
            model = _load(f"semantic-packs/php/{kind}/bifrost.php-{kind}-summaries.json")
            for summary in model["shards"][0]["payload"]["summaries"]:
                target = summary["target"]
                name = target["symbol"].split("(")[0]
                with self.subTest(summary=summary["id"]):
                    self.assertNotIn(name, hidden)
                    # exec writes the output to its second argument.
                    if name == "_php_global_.exec":
                        self.assertEqual(target["parameter_count"], 1)


if __name__ == "__main__":
    unittest.main()
