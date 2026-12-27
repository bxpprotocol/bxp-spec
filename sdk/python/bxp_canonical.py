"""
Canonical JSON for BXP hashes (SPEC.md 5.5.1a), following RFC 8785 (JCS):
keys sorted by UTF-16 code units, no whitespace, raw UTF-8 strings, and numbers
written as ECMAScript writes them (12.0 -> 12). Python and TypeScript must
produce the same bytes; conformance/canonical_json.json holds the shared cases.
"""

import hashlib
import json
import math
from decimal import Decimal


def _number(x: float) -> str:
    if not math.isfinite(x):
        raise ValueError("NaN and Infinity cannot be hashed")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    _, digit_tuple, exponent = Decimal(repr(abs(x))).as_tuple()
    digits = "".join(map(str, digit_tuple))
    point = len(digits) + exponent          # position of the decimal point
    digits = digits.rstrip("0")
    k = len(digits)
    if k <= point <= 21:
        return sign + digits + "0" * (point - k)
    if 0 < point <= 21:
        return sign + digits[:point] + "." + digits[point:]
    if -6 < point <= 0:
        return sign + "0." + "0" * -point + digits
    mantissa = digits[0] + ("." + digits[1:] if k > 1 else "")
    return f"{sign}{mantissa}e{point - 1:+d}"


def canonical_json(obj) -> str:
    if obj is None or obj is True or obj is False or isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, int):
        return int.__repr__(obj)
    if isinstance(obj, float):
        return _number(obj)
    if isinstance(obj, dict):
        items = sorted(((str(k), v) for k, v in obj.items()),
                       key=lambda kv: kv[0].encode("utf-16-be", "surrogatepass"))
        return "{" + ",".join(
            json.dumps(k, ensure_ascii=False) + ":" + canonical_json(v) for k, v in items) + "}"
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(map(canonical_json, obj)) + "]"
    return json.dumps(str(obj), ensure_ascii=False)


def _sha(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def canonical_hash(obj) -> str:
    return _sha(canonical_json(obj))


def hash_matches(obj, claimed: str) -> bool:
    """True for the canonical hash, or the pre-2.2 Python form so old data still verifies."""
    try:
        if claimed == canonical_hash(obj):
            return True
    except ValueError:
        pass
    return claimed == _sha(json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str))
