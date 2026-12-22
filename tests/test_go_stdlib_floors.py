"""Go stdlib source and shard selectors admit the audited release floors."""

import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FLOORS = {
    "bytes": "1.0.0", "database-sql": "1.0.0",
    "encoding-gob": "1.0.0", "encoding-pem": "1.0.0", "log": "1.0.0",
    "net": "1.0.0", "net-http": "1.0.0", "net-url": "1.0.0",
    "path-filepath": "1.0.0", "crypto-x509": "1.1.0",
    "compress-gzip": "1.4.0", "crypto-tls": "1.15.0", "errors": "1.13.0", "io": "1.16.0",
    "os": "1.16.0", "sync-atomic": "1.23.0", "testing": "1.18.0",
}
# Shards for members that Go added after the pack's floor. The suffix is the first
# release that has every member in the shard.
LATER_SHARDS = {
    "net-http-declarations": ["1.8.0", "1.14.0", "1.23.0"],
    "net-url-declarations": ["1.15.0", "1.19.0"],
    "crypto-tls-declarations": ["1.21.0", "1.23.0", "1.25.0", "1.26.0"],
}


def _activation(floor: str) -> list:
    return [{"toolchain": {"name": "go", "version": f">={floor}, <2.0.0"}}]


class GoStdlibFloorTests(unittest.TestCase):
    def test_spec_and_every_model_shard_match_audited_floor(self):
        specs = list((ROOT / "semantic-packs/go").glob("go-stdlib-*.spec.json"))
        self.assertEqual(len(specs), 29)
        for path in specs:
            with self.subTest(spec=path.name):
                spec = json.loads(path.read_text())
                model_path = ROOT / "semantic-packs/models" / spec["artifact"]["file_name"]
                raw = model_path.read_bytes()
                model = json.loads(raw)
                name = model["pack_id"].removeprefix("bifrost.go.stdlib.").removesuffix("-declarations")
                req = f">={FLOORS[name]}, <2.0.0"
                toolchains = [{"name": "go", "requirement": req}]
                activation = _activation(FLOORS[name])
                later = LATER_SHARDS.get(model["pack_id"].removeprefix("bifrost.go.stdlib."), [])
                self.assertEqual(spec["compatibility"]["toolchains"], toolchains)
                self.assertEqual(model["compatibility"]["toolchains"], toolchains)
                self.assertEqual(spec["activation"], activation)
                shards = model["shards"]
                self.assertGreater(len(shards), len(later))
                base = shards[: len(shards) - len(later)]
                for shard in base:
                    self.assertEqual(shard["activation"], activation)
                for shard, floor in zip(shards[len(base):], later):
                    minor = floor.split(".")[1]
                    self.assertEqual(shard["id"], f"{base[0]['id']}.go1-{minor}")
                    self.assertEqual(shard["activation"], _activation(floor))
                self.assertEqual(spec["pack_version"], model["version"])
                self.assertEqual(spec["artifact"]["sha256"], hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    unittest.main()
