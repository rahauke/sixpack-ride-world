"""Create the Ed25519 key pair that signs the catalog. Run once on the build PC.

Private key: %USERPROFILE%\\.sixpack\\catalog_key.pem (or $SIXPACK_KEY) – keep a backup offline, never commit.
Public key:  catalog/public_key.txt – committed, and built into the app.
"""
import base64
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from catalog_lib import PRIVATE_KEY, PUBLIC_KEY, load_catalog, save_catalog, sign


def main() -> None:
    if PRIVATE_KEY.exists() and "--force" not in sys.argv:
        raise SystemExit(f"Key already exists: {PRIVATE_KEY}\nUse --force only if you really want a NEW key "
                         "(old app versions will then reject the catalog).")
    key = Ed25519PrivateKey.generate()
    PRIVATE_KEY.parent.mkdir(parents=True, exist_ok=True)
    PRIVATE_KEY.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                              serialization.NoEncryption()))
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    PUBLIC_KEY.write_text(base64.b64encode(raw).decode("ascii") + "\n", encoding="ascii")
    sign(save_catalog(load_catalog()))
    print(f"Private key: {PRIVATE_KEY}  (BACK THIS UP, do not commit)")
    print(f"Public key:  {PUBLIC_KEY}")
    print("Catalog signed. Commit catalog/public_key.txt and catalog/catalog.json.sig.")


if __name__ == "__main__":
    main()
