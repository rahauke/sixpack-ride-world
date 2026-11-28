"""Shared helpers for the Sixpack Ride world catalog: load, save, sign, verify."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "catalog.json"
SIGNATURE = ROOT / "catalog" / "catalog.json.sig"
SCHEMA = ROOT / "catalog" / "catalog.schema.json"
PUBLIC_KEY = ROOT / "catalog" / "public_key.txt"
PRIVATE_KEY = Path(os.environ.get("SIXPACK_KEY", Path.home() / ".sixpack" / "catalog_key.pem"))

MAX_ASSET = 2 * 1024**3 - 1  # GitHub release asset limit: < 2 GiB


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def catalog_bytes(cat: dict) -> bytes:
    """Exact bytes written to disk and signed. Sorted packages keep diffs small."""
    cat = dict(cat)
    cat["packages"] = sorted(cat["packages"], key=lambda p: p["id"])
    return (json.dumps(cat, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def save_catalog(cat: dict) -> bytes:
    data = catalog_bytes(cat)
    CATALOG.write_bytes(data)
    return data


def validate(cat: dict) -> list[str]:
    import jsonschema

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    errors = [f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}" for e in validator.iter_errors(cat)]
    ids = [p["id"] for p in cat.get("packages", [])]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"duplicate package id: {dup}")
    return errors


def sign(data: bytes) -> None:
    from cryptography.hazmat.primitives import serialization

    if not PRIVATE_KEY.exists():
        raise SystemExit(f"Signing key not found: {PRIVATE_KEY}\nRun: python tools/keygen.py")
    key = serialization.load_pem_private_key(PRIVATE_KEY.read_bytes(), password=None)
    SIGNATURE.write_text(base64.b64encode(key.sign(data)).decode("ascii") + "\n", encoding="ascii")


def verify_signature(data: bytes) -> str:
    """Returns 'ok', 'no-key' or raises SystemExit on a bad signature."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    if not PUBLIC_KEY.exists():
        return "no-key"
    if not SIGNATURE.exists():
        raise SystemExit("catalog.json.sig missing (public key exists, so the catalog must be signed)")
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(PUBLIC_KEY.read_text().strip()))
    try:
        pub.verify(base64.b64decode(SIGNATURE.read_text().strip()), data)
    except InvalidSignature:
        raise SystemExit("INVALID signature: catalog.json does not match catalog.json.sig")
    return "ok"
