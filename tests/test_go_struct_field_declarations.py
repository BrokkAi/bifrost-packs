"""Pin the exported fields that the Go net/http, net/url and crypto/tls packs declare.

The first release of each field comes from Go's `api/go1*.txt` files. These checks
pin source inputs only; they do not establish runtime behavior.
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
# Every exported field in Go 1.26.0, by the Go release (1.N) of its shard; None is the base shard.
FIELDS = {
    "net-http": {
        "net/http.Request": {
            None: "Method URL Proto ProtoMajor ProtoMinor Header Body ContentLength TransferEncoding "
                  "Close Host Form MultipartForm Trailer RemoteAddr RequestURI TLS",
            8: "PostForm GetBody Cancel Response",
            23: "Pattern",
        },
        "net/http.Response": {
            None: "Status StatusCode Proto ProtoMajor ProtoMinor Header Body ContentLength "
                  "TransferEncoding Close Trailer Request",
            8: "Uncompressed TLS",
        },
    },
    "net-url": {
        "net/url.URL": {
            None: "Scheme Opaque User Host Path Fragment RawQuery",
            15: "RawPath ForceQuery RawFragment",
            19: "OmitHost",
        },
    },
    "crypto-tls": {
        "crypto/tls.Config": {
            None: "Rand Time Certificates NameToCertificate GetCertificate GetClientCertificate "
                  "GetConfigForClient VerifyPeerCertificate VerifyConnection RootCAs NextProtos "
                  "ServerName ClientAuth ClientCAs InsecureSkipVerify CipherSuites "
                  "PreferServerCipherSuites SessionTicketsDisabled SessionTicketKey "
                  "ClientSessionCache MinVersion MaxVersion CurvePreferences "
                  "DynamicRecordSizingDisabled Renegotiation KeyLogWriter",
            21: "UnwrapSession WrapSession",
            23: "EncryptedClientHelloConfigList EncryptedClientHelloRejectionVerify",
            25: "GetEncryptedClientHelloKeys EncryptedClientHelloKeys",
        },
        "crypto/tls.ConnectionState": {
            None: "Version HandshakeComplete DidResume CipherSuite NegotiatedProtocol "
                  "NegotiatedProtocolIsMutual ServerName PeerCertificates VerifiedChains "
                  "SignedCertificateTimestamps OCSPResponse TLSUnique",
            23: "ECHAccepted",
            25: "CurveID",
            26: "HelloRetryRequest",
        },
    },
}
METHODS = {
    "net/http.Request": {None: {"FormValue"}, 8: {"Context", "WithContext"}, 14: {"Clone"}},
    "net/http.Header": {None: {"Add", "Set", "Get", "Del", "Write", "WriteSubset"}, 14: {"Clone", "Values"}},
}


def _members(name: str):
    """Yield (owner name, 1.N shard or None, member) and check every owner is declared."""
    model = json.loads(
        (ROOT / f"semantic-packs/models/go-stdlib-{name}-declarations.json").read_text(encoding="utf-8")
    )
    owners = {row["id"]: row["name"] for shard in model["shards"] for row in shard["payload"]["types"]}
    for shard in model["shards"]:
        _, _, release = shard["id"].partition(".go1-")
        for member in shard["payload"]["members"]:
            yield owners[member["owner"]], int(release) if release else None, member


class GoStructFieldDeclarationTests(unittest.TestCase):
    def test_every_exported_field_is_declared_from_its_release(self):
        for name, structs in FIELDS.items():
            actual: dict = {}
            for owner, release, member in _members(name):
                if member["member_kind"] == "field":
                    actual.setdefault(owner, {}).setdefault(release, []).append(member["name"])
                    self.assertIn("returns", member["signature"], member["name"])
                    self.assertFalse(member["is_static"], member["name"])
            expected = {
                owner: {release: names.split() for release, names in tiers.items()}
                for owner, tiers in structs.items()
            }
            with self.subTest(pack=name):
                self.assertEqual(actual, expected)

    def test_request_and_header_methods_are_closed_families(self):
        actual: dict = {}
        for owner, release, member in _members("net-http"):
            if owner in METHODS and member["member_kind"] == "method":
                actual.setdefault(owner, {}).setdefault(release, set()).add(member["name"])
                self.assertIs(member["callable_family_complete"], True)
                # Request methods have pointer receivers; Header is a map with value receivers.
                self.assertIs(member["receiver"]["pointer"], owner == "net/http.Request")
        self.assertEqual(actual, METHODS)

    def test_member_ids_are_unique(self):
        for name in FIELDS:
            ids = [member["id"] for _, _, member in _members(name)]
            self.assertEqual(len(ids), len(set(ids)), name)


if __name__ == "__main__":
    unittest.main()
