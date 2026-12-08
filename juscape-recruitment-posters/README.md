# JUSCAPE recruitment campaign: files

**Exports** (`export/`): five 1080 × 1350 PNGs for the Instagram feed, plus `contact-sheet.png`. Replace the `[... – confirm]` placeholders with real details before posting.

**Editable sources** (one folder per poster): `poster.html` is the source. Text, colours and placement are plain HTML/CSS.
1. Edit `NN-name/poster.html` in any text editor. Placeholders are the `[... – confirm]` strings.
2. Re-render: `python render.py NN-name` from this folder (needs Google Chrome). Writes `NN-name/poster.png`.

**Shared assets** (`_assets/`): recoloured logos, the world dot maps and the globe. `make_maps.py` redraws the maps and globe from hand-made outlines, so no map data was downloaded.
Destination photos are copies from the Juscape brochure library (credit-free), kept in `_assets/photos/` so the folder is self-contained.

Stock photos are in `_assets/source-photos/` with `LICENSE.txt` (Pexels License, no credit required). `make_cutout_poster2.py` rebuilds the poster-2 consultant cut-out (cropped above the belt so no brand logo shows); `make_cutouts.py` rebuilds the plane.

| # | Folder | Role |
|---|---|---|
| 1 | 01-holiday-consultants | Holiday Consultants |
| 2 | 02-holiday-consultants-destination | Holiday Consultants |
| 3 | 03-ticketing-staff | Ticketing Staff |
| 4 | 04-visa-consultants | Visa Consultants |
| 5 | 05-visa-consultants-dream | Visa Consultants |
| 6 | — | No brief received yet |
