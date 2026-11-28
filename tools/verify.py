"""Check catalog.json: schema, duplicate IDs, signature. Used locally and by GitHub Actions.

    python tools/verify.py            # schema + signature
    python tools/verify.py --online   # also checks that every first URL answers (HEAD) with the right size
"""
import sys
import urllib.request

from catalog_lib import CATALOG, load_catalog, validate, verify_signature


def head_size(url: str) -> int | None:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "sixpack-verify"})
    with urllib.request.urlopen(req, timeout=30) as r:
        size = r.headers.get("Content-Length")
        return int(size) if size else None


def main() -> None:
    cat = load_catalog()
    errors = validate(cat)
    if errors:
        print("Catalog errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    sig = verify_signature(CATALOG.read_bytes())
    print(f"Schema OK, {len(cat['packages'])} packages.")
    print("Signature OK." if sig == "ok" else "No public key yet - signature not checked (run tools/keygen.py).")

    if "--online" in sys.argv:
        bad = 0
        for p in cat["packages"]:
            try:
                size = head_size(p["urls"][0])
                if size is not None and size != p["size"]:
                    print(f"  SIZE MISMATCH {p['id']}: catalog {p['size']}, server {size}")
                    bad += 1
            except Exception as exc:  # noqa: BLE001
                print(f"  NOT REACHABLE {p['id']}: {exc}")
                bad += 1
        print("All URLs reachable." if not bad else f"{bad} problem(s).")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
