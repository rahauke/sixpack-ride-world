"""Upload a world package to a GitHub Release and add it to the signed catalog.

Example (Windows, one line):
  python tools/publish.py --release detail-test-v1 --layer detail --tile 32N_E686_N5315
                          --platform win --version 1 --file D:\\SixpackPacks\\detail_32N_E686_N5315_win_v1.pak

Needs: GitHub CLI logged in (gh auth login), signing key (python tools/keygen.py).
Afterwards commit and push the catalog folder.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from blocked_content import find_blocked
CREDITS = Path(__file__).resolve().parent.parent / "CREDITS.txt"   # uploaded into every release next to the packages

from catalog_lib import MAX_ASSET, load_catalog, now_iso, save_catalog, sha256_file, sign, validate

DEFAULT_ATTRIBUTION = {
    "detail": ["Bayerische Vermessungsverwaltung CC BY 4.0 (verändert)", "OpenStreetMap contributors ODbL",
               "Modelle erstellt mit Meshy CC BY 4.0", "Mapillary contributors CC BY-SA 4.0 (measurements only)",
               "Quixel Megascans via Fab (Fab licence, use inside Sixpack Ride only)"],
    "basis": ["Copernicus DEM GLO-30", "OpenStreetMap contributors ODbL"],
    "map": ["OpenStreetMap contributors ODbL", "Bayerische Vermessungsverwaltung CC BY 4.0"],
    "track": ["OpenStreetMap contributors ODbL"],
}


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=check)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--release", required=True, help="release tag, e.g. detail-afterwork-v1")
    ap.add_argument("--layer", required=True, choices=["map", "basis", "detail", "track"])
    ap.add_argument("--tile", required=True, help="tile/block/region/track ID, e.g. 32N_E686_N5315")
    ap.add_argument("--platform", required=True, choices=["win", "mac", "ipad", "any"])
    ap.add_argument("--version", required=True, type=int)
    ap.add_argument("--file", required=True, type=Path, action="append",
                    help="package file; repeat for .utoc/.ucas companions (first file = main entry)")
    ap.add_argument("--depends-on", action="append", default=[], help="package id this one needs")
    ap.add_argument("--attribution", action="append", help="override default attribution lines")
    ap.add_argument("--dry-run", action="store_true", help="show what would happen, upload nothing")
    a = ap.parse_args()

    cat = load_catalog()
    repo = cat["repo"]
    files = [f.resolve() for f in a.file]
    for f in files:
        if not f.is_file():
            sys.exit(f"File not found: {f}")
        if f.stat().st_size > MAX_ASSET:
            sys.exit(f"{f.name} is {f.stat().st_size / 1024**3:.2f} GiB - GitHub allows < 2 GiB per file. "
                     "Split the package (e.g. smaller tiles or chunks).")
        if not all(c.isalnum() or c in "._-" for c in f.name):
            sys.exit(f"File name must only use letters, digits, '.', '_' or '-': {f.name}")
        blocked = find_blocked(f)
        if blocked:
            sys.exit(f"{f.name} contains '{blocked}' - this content is licensed for your own world only and "
                     "must not be published. Remove it first (extra_munich3d: MODE = 'remove'), cook again.")

    if not a.dry_run and shutil.which("gh") is None:
        sys.exit("GitHub CLI 'gh' not found. Install: winget install GitHub.cli, then gh auth login")

    entries = []
    for i, f in enumerate(files):
        suffix = "" if i == 0 else "_" + f.suffix.lstrip(".")
        pid = f"{a.layer}_{a.tile}{suffix}_{a.platform}_v{a.version}"
        print(f"Hashing {f.name} ...")
        entries.append({
            "id": pid,
            "layer": a.layer,
            "area": a.tile,
            "platform": a.platform,
            "version": a.version,
            "file_name": f.name,
            "size": f.stat().st_size,
            "sha256": sha256_file(f),
            "urls": [f"https://github.com/{repo}/releases/download/{a.release}/{f.name}"]
                    + [b.rstrip("/") + "/" + f.name for b in cat.get("mirror_bases", [])],
            "release": a.release,
            "depends_on": a.depends_on + ([entries[0]["id"]] if i else []),
            "attribution": a.attribution or DEFAULT_ATTRIBUTION[a.layer],
            "added": now_iso(),
        })

    for e in entries:
        print(f"  {e['id']}  {e['size'] / 1024**2:.1f} MB  sha256 {e['sha256'][:16]}...")

    if not CREDITS.is_file():
        sys.exit(f"{CREDITS} missing - every release must carry the attribution file.")

    if a.dry_run:
        print("Dry run - nothing uploaded, catalog unchanged.")
        return

    if gh("release", "view", a.release, "--repo", repo, check=False).returncode != 0:
        print(f"Creating release {a.release} ...")
        gh("release", "create", a.release, "--repo", repo, "--title", a.release,
           "--notes", "Sixpack Ride world packages. Licences and attribution: see CREDITS.txt in this release "
                   "(Bayerische Vermessungsverwaltung – www.geodaten.bayern.de, CC BY 4.0, verändert; © OpenStreetMap-Mitwirkende, ODbL).")
    for f in files + [CREDITS]:
        print(f"Uploading {f.name} ...")
        r = subprocess.run(["gh", "release", "upload", a.release, str(f), "--repo", repo, "--clobber"])
        if r.returncode != 0:
            sys.exit("Upload failed - catalog not changed. Run again to resume.")

    new_ids = {e["id"] for e in entries}
    cat["packages"] = [p for p in cat["packages"] if p["id"] not in new_ids] + entries
    cat["updated"] = now_iso()
    errors = validate(cat)
    if errors:
        sys.exit("Catalog would be invalid, not saved:\n  " + "\n  ".join(errors))
    sign(save_catalog(cat))
    print("Catalog updated and signed. Now: git add catalog && git commit -m \"...\" && git push")


if __name__ == "__main__":
    main()
