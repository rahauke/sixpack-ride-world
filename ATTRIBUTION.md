# Attribution and licences

The world packages are built from the following open data. The app shows this attribution as well.

| Source | Used for | Licence |
|---|---|---|
| Bayerische Vermessungsverwaltung – www.geodaten.bayern.de (DGM1, DOM20, DOP20, LoD2, 3D mesh, Freizeitwege/Radwege) | terrain, aerial photos, buildings, surface model, cycling routes | CC BY 4.0 |
| © OpenStreetMap contributors – www.openstreetmap.org/copyright | roads, land use, forests, signs, lamps, power lines, inns | ODbL 1.0 |
| Mapillary contributors (street photos, only window-grid measurements of 22 facades at Isartor, no image pixels) | facade window layout | CC BY-SA 4.0 |
| Modelle erstellt mit Meshy (meshy.ai): chapel, barns, wayside cross, Marterl, wood store, silage bales | 3D models | CC BY 4.0 |
| Poly Haven | ground and facade textures | CC0 |
| Quixel Megascans via Fab © Epic Games | plants, trees, grass, surfaces | Fab licence (inside Sixpack Ride only) |
| Copernicus DEM GLO-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA | coarse terrain outside the detail area | Copernicus DEM licence |

## Notes

- Bavarian data: modified (converted into 3D models). The Bayerische Vermessungsverwaltung does not endorse Sixpack Ride.
  No CC BY-ND data (e.g. ALKIS Parzellarkarte) is used.
- `CREDITS.txt` (full text, German/English) is uploaded into every release by `tools/publish.py` and shown in the app
  under Mehr → Lizenzen & Credits.

- Road graph and other databases derived from OpenStreetMap are published under ODbL (share-alike).
- Cooked engine packages may contain third-party assets (e.g. Quixel Megascans via Fab) that are licensed for use
  **inside Sixpack Ride only**. They must not be extracted or reused.
- Software in `tools/` is MIT licensed (see `LICENSE`).
