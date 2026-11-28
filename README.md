# Sixpack Ride – World

Public download store for the open world of the indoor cycling app **Sixpack Ride**.

This repository holds **only small files**: the package catalog, licences and the upload tools.
The world packages themselves (map, basis 3D, detail tiles) are attached to **GitHub Releases** of this
repository – never committed to Git.

**No personal data of riders is stored here or anywhere in this repository.**
Weight, heart rate, body measurements, ride files and names stay on the rider's own device.

## How it works

```
Windows PC (world workshop)                       GitHub (this repo)                    App
build + cook tile ──► tools/publish.py ──► Release asset (the package)
                                       └─► catalog/catalog.json + .sig (commit) ──► reads catalog
                                                                                 ──► downloads / streams packages
                                                                                 ──► checks SHA-256 + signature
```

- `catalog/catalog.json` – list of all packages with size, SHA-256 and download mirrors.
- `catalog/catalog.json.sig` – Ed25519 signature of `catalog.json`. The app only trusts a catalog with a valid
  signature, so mirrors (Hugging Face, Cloudflare R2, home PC) can be untrusted.
- `catalog/public_key.txt` – public key the app uses to check the signature.
- `catalog/catalog.schema.json` – structure of the catalog (checked automatically on every push).

## Layers

| Layer | Content | Unit |
|---|---|---|
| `map` | 2D map, road graph, addresses (PMTiles) | region |
| `basis` | coarse 3D everywhere | block 16 × 16 km |
| `detail` | full 3D along tracks | tile 2 × 2 km |
| `track` | GPX, ride profile, metadata | one track |

Tile IDs come from a global grid: `<UTM zone><N|S>_E<km>_N<km>` (south-west corner in km), e.g. `32N_E686_N5315`.

## Publishing a package (on the Windows PC)

One-time setup:
1. Install Python 3.11+ and the GitHub CLI (`winget install GitHub.cli`), then `gh auth login`.
2. `pip install -r tools/requirements.txt`
3. `python tools/keygen.py` – creates the signing key in `%USERPROFILE%\.sixpack\catalog_key.pem`
   (keep a backup offline, **never commit it**) and writes `catalog/public_key.txt`.

Each upload:
```
python tools/publish.py --release detail-test-v1 --layer detail --tile 32N_E686_N5315 ^
       --platform win --version 1 --file "D:\SixpackPacks\detail_32N_E686_N5315_win_v1.pak"
git add catalog && git commit -m "Add detail tile 32N_E686_N5315 (win v1)" && git push
```
`--dry-run` shows what would happen without uploading.

Check the catalog any time: `python tools/verify.py`

## Rules

- Files per release asset < 2 GiB, max. 1000 assets per release (GitHub limits). `publish.py` refuses larger files.
- Packages never go into Git itself (see `.gitignore`).
- Every package carries its data attribution (see `ATTRIBUTION.md`).
