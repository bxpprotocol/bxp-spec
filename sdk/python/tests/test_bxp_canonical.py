import json
from pathlib import Path

from bxp_canonical import canonical_hash, canonical_json, hash_matches

CASES = json.loads((Path(__file__).parents[3] / "conformance" / "canonical_json.json")
                   .read_text(encoding="utf-8"))


def test_shared_cases():
    for case in CASES:
        assert canonical_json(case["input"]) == case["canonical"]
        assert canonical_hash(case["input"]) == case["sha256"]


def test_nested_tampering_changes_the_hash():
    record = {"agents": [{"value": 5}]}
    before = canonical_hash(record)
    record["agents"][0]["value"] = 500
    assert not hash_matches(record, before)


def test_pre_2_2_python_hashes_still_verify():
    import hashlib
    record = {"value": 12.0, "unit": "µg/m³"}
    old = json.dumps(record, sort_keys=True, separators=(",", ":"))
    assert hash_matches(record, "sha256:" + hashlib.sha256(old.encode()).hexdigest())


def test_binary_payload_uses_the_same_bytes_as_typescript():
    from bxp_binary import encode_bxp_binary

    raw = encode_bxp_binary({"value": 12.0, "unit": "µg/m³"})
    assert raw[32:] == '{"unit":"µg/m³","value":12}'.encode()
