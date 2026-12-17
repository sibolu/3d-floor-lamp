# Modular Lantern Floor Lamp (Screw-Storage Base)

Parametric FreeCAD CAD project that converts MakerWorld's **[Pendant Lamp Shade | 18cm Lantern, Perforated Design (`1018026`)](https://makerworld.com/en/models/1018026-pendant-lamp-shade-18cm-lantern-perforated-design#profileId-998708)** into a tall, modular standing floor lamp with:

* **Fully hidden cord routing** — wide `36 mm` clear internal bore lets a pre-wired **IKEA HAVSRIS (`804.900.52`)** US plug and inline switch drop straight down through the hollow shaft and snap into a recessed underside exit channel (no cutting or rewiring AC mains).
* **Dual-purpose weighted screw-storage base (`244 mm Ø`)** — 6 radial top-opening compartments (~1.7 L total) that hold heavy screws, bolts, nuts, and washers for rock-solid low-center-of-gravity stability, hidden beneath two flush-fitting half-moon lids that lift straight off from the top without rotating the base or removing the shaft.
* **Modular height tuning** — identical `215 mm` net-height threaded shaft segments (`241 mm` total Z height, sized for the **Bambu Lab P2S `256 × 256 × 256 mm`** bed) using coarse, 100% support-free `45°` M44×5 threads.

![Base and Flush Half-Moon Lids](docs/previews/01_base_and_lids.png)
![Modular Hollow Shaft and Top Connector](docs/previews/02_shaft_and_top_connector.png)
![Quick-Print Fit-Test Kit](docs/previews/03_fit_test_kit.png)

---

## Required Hardware & Companion MakerWorld Models

1. **Cord Set:** [IKEA HAVSRIS Cord Set with Switch, White (`804.900.52`)](https://www.ikea.com/us/en/p/havsris-cord-set-with-switch-white-80490052/) (US E26 threaded socket + screw-on shade ring, 4.7 m cord).
2. **Lamp Shade:** [Pendant Lamp Shade | 18cm Lantern, Perforated Design (`1018026`)](https://makerworld.com/en/models/1018026-pendant-lamp-shade-18cm-lantern-perforated-design#profileId-998708) — *Tip: At 100% scale, use a slim tubular LED bulb (e.g. T10/T45 E26 LED); or scale the shade to ~120–127% for a standard A19 LED bulb.*
3. **Shade Collar:** [Cordset Holder E27 for Pendant Lamps (`959771`)](https://makerworld.com/en/models/959771) by `<ms/>` — sandwiches Model `1018026`'s rim onto the HAVSRIS threaded socket barrel. *(Note: US makers reported scaling `959771` to ~106% in X/Y for US E26 socket threads—verify against your HAVSRIS barrel before final assembly.)*
4. **LED Bulb Only:** Use a cool-running **LED bulb** (4–10W). Never use incandescent or halogen bulbs with PLA/PETG printed shades.
5. **Optional:**
   * 6× 3/4" (19–20 mm) stick-on felt or silicone furniture pads (recessed pockets built into the base underside).
   * 2× M3×6 mm screws (optional anti-spin set screws for the top socket cradle).

---

## Modular Height Guide

Each shaft segment adds **`215 mm` (`21.5 cm`)** of vertical height.

| Shaft Segments | Height to Top of Connector | Shade Bottom (approx.) | Shade Top (18 cm / 127% scaled) | Notes |
| :---: | :---: | :---: | :---: | :--- |
| **6×** | 142.8 cm | ~144 cm | ~162 / 167 cm | Eye-level for a 152 cm user |
| **7× *(Recommended)*** | **164.3 cm** | **~165 cm** | **~183 / 188 cm** | **Safely above a 152 cm user's head/eyes** |
| **8×** | 185.8 cm | ~187 cm | ~205 / 210 cm | Extra-tall corner uplight |

---

## Parts & Print Settings (Bambu Lab P2S — `256 mm³`)

Import the **`.step`** files from [`exports/step/`](exports/step/) directly into **Bambu Studio** (STEP keeps cylindrical threads and curves mathematically smooth rather than faceted). High-resolution `.stl` files are also provided in [`exports/stl/`](exports/stl/).

**All parts print with ZERO supports.**

| File (`exports/step/`) | Qty | Footprint (mm) | Orientation | Recommended Settings | Est. Filament |
| :--- | :---: | :---: | :--- | :--- | :---: |
| `test_thread_male.step` | 1 | `50 × 50 × 34` | Flat base down | 0.20 mm layer, 4 walls, 15% gyroid | ~10 g |
| `test_thread_female.step` | 1 | `50 × 50 × 35` | Flat base down | 0.20 mm layer, 4 walls, 15% gyroid | ~15 g |
| `test_havsris_gauge.step` | 1 | `114 × 114 × 12` | Flat on bed | 0.20 mm layer, 3 walls, 15% infill | ~45 g |
| `base.step` | 1 | `244 × 244 × 98` | Flat bottom down | 0.20 mm layer, **4–5 walls**, 20% gyroid | ~550–680 g |
| `lid_half_print_2x.step` | **2** | `238 × 119 × 7` | **As exported (top face down!)** | 0.20 mm layer, 3 walls, 15% gyroid | ~70 g × 2 |
| `shaft_segment_print_7x.step` | **7** | `50 × 50 × 241` | Female end down, male thread up | 0.20 mm layer, **4 walls**, 15% gyroid, 5 mm outer brim | ~95 g × 7 |
| `top_connector.step` | 1 | `52 × 52 × 66` | Female end down | 0.20 mm layer, **4 walls**, 20% gyroid *(PETG recommended)* | ~35 g |

> **Print tips:**
> * **`lid_half_print_2x.step`** is intentionally exported **top-face-down** so the visible top surface gets a uniform matte textured-PEI finish and the underside alignment ribs print upward with zero supports. Both lids fit side-by-side on a single P2S plate.
> * **`shaft_segment_print_7x.step`**: Add a **5 mm outer brim** in Bambu Studio for tall 241 mm bed stability. Use **4 wall loops** so the threaded sections print nearly solid for maximum stiffness.
> * **Material:** Matte PLA or PLA+ works great for the base, lids, and shaft segments. Using **PETG** (or PLA with a cool LED bulb) is ideal for `top_connector.step` right around the E26 socket.

---

## Step 1: Print the 30-Minute Fit-Test Kit First!

Before printing the full lamp, print the three `test_*.step` files:

1. **Thread Test (`test_thread_male` + `test_thread_female`):**
   * Screw them together. They should engage smoothly and tighten flush at the outer `50 mm` shoulder.
   * Too tight or too loose? Edit `THREAD_CLEARANCE` in [`cad/params.py`](cad/params.py) (default `0.30 mm`, adjust by `±0.05 mm`) and run `make all`.
2. **HAVSRIS Bore & Socket Gauge (`test_havsris_gauge`):**
   * **0-notch hole (`36.0 mm`):** Drop your IKEA HAVSRIS US plug and inline switch straight through to verify full clearance.
   * **Socket cradle holes** — test which fits the lower smooth barrel of your HAVSRIS E26 socket snugly:
     * **1 edge notch:** `40.5 mm`
     * **2 edge notches:** `41.8 mm` *(current default `TOP_SOCKET_CRADLE_ID`)*
     * **3 edge notches:** `43.0 mm`
   * If a different size fits better, update `TOP_SOCKET_CRADLE_ID` (or `BORE_DIAMETER`) in [`cad/params.py`](cad/params.py) and run `make all`.

---

## Step 2: Assembly

1. **Load & pad the base:** Stick 6× 19–20 mm felt/silicone pads into the bottom recesses of `base`. Fill the 6 radial compartments with your heavy screws/bolts/nuts/washers, then drop both `lid_half_print_2x` halves into the flush top recess.
2. **Assemble the shaft:** Screw your `shaft_segment_print_7x` pieces together hand-tight (start with 7 segments), screw the column onto the base, and screw `top_connector` onto the top segment.
3. **Route the IKEA HAVSRIS cord:**
   * Feed the **US plug + inline switch** straight down from the top of `top_connector`, down the `36 mm` bore, and out the bottom center of `base`.
   * Press the cord firmly into the underside rear exit channel (past the two snap-in retention nubs) so the base sits completely flat.
4. **Seat the socket & mount Model `1018026`:**
   * Press the lower housing of the HAVSRIS E26 socket firmly down into `top_connector`'s cradle cup (optionally tighten 1–2 M3×6 screws into the side pilot holes to lock against rotation).
   * Sandwich Model `1018026` **inverted** (smaller mounting end at the bottom, wider mouth facing up toward the ceiling) using `<ms/>`'s E27 Cordset Holder (`959771`) over the protruding HAVSRIS threaded barrel, and tighten the HAVSRIS screw-on shade ring from above.
   * Screw in a cool-running LED bulb!

---

## Repository Layout & Parametric Rebuild

```text
3d-floor-lamp/
├── Makefile                  # `make all`, `make parts`, `make test-kit`, `make previews`
├── README.md
├── cad/
│   ├── params.py             # Single source of truth for all dimensions & tolerances (mm)
│   ├── thread_utils.py       # Exact 45-deg support-free trapezoidal thread generator
│   ├── build_all.py          # Headless FreeCAD builder + P2S envelope & interference checks
│   ├── render_previews.py    # Headless matplotlib 3D + cross-section preview renderer
│   └── parts/
│       ├── base.py
│       ├── lid.py
│       ├── shaft.py
│       ├── top_connector.py
│       └── fit_test_kit.py
├── exports/
│   ├── step/                 # Recommended for Bambu Studio
│   ├── stl/                  # Universal mesh fallback
│   └── fcstd/                # Native FreeCAD files (editable in FreeCAD GUI)
└── docs/
    └── previews/             # Verification renders
```

To customize any dimension in [`cad/params.py`](cad/params.py) and regenerate all exports locally using FreeCAD:

```bash
make all
```
