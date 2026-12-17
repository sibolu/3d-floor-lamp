"""
Headless FreeCAD build script for the Modular Lantern Floor Lamp.

Usage:
    FREECAD_USER_HOME=/tmp/fc_home HOME=/tmp/fc_home \\
        /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_all.py

Or simply:
    make parts
    make test-kit
"""

import os
import sys
import time
import argparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import FreeCAD
import Part
import MeshPart

from params import (
    PRINTER_BED_XY,
    PRINTER_MAX_Z,
    STL_LINEAR_DEFLECTION,
    STL_ANGULAR_DEFLECTION,
    TEST_STUB_BODY_HEIGHT,
)
from parts.base import build_base
from parts.lid import build_lid
from parts.shaft import build_shaft_segment
from parts.top_connector import build_top_connector
from parts.fit_test_kit import (
    build_test_thread_male,
    build_test_thread_female,
    build_test_havsris_gauge,
)


STEP_DIR = os.path.join(REPO_ROOT, "exports", "step")
STL_DIR = os.path.join(REPO_ROOT, "exports", "stl")
FCSTD_DIR = os.path.join(REPO_ROOT, "exports", "fcstd")


def ensure_dirs():
    for d in (STEP_DIR, STL_DIR, FCSTD_DIR):
        os.makedirs(d, exist_ok=True)


def validate_and_export(name: str, shape: Part.Shape, doc: FreeCAD.Document):
    """Validate manifold solid, check P2S print envelope, and export STEP, STL, FCStd."""
    t0 = time.time()
    if shape.isNull():
        raise RuntimeError(f"[{name}] Generated shape is null!")
    if not shape.isValid():
        raise RuntimeError(f"[{name}] Generated shape failed OpenCASCADE validity check!")
    if len(shape.Solids) != 1:
        raise RuntimeError(f"[{name}] Expected 1 solid, got {len(shape.Solids)}!")

    # Tessellate first so we check exact physical mesh dimensions (OpenCASCADE
    # B-spline control-pole BoundBoxes on helical faces can slightly over-report)
    mesh = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=STL_LINEAR_DEFLECTION,
        AngularDeflection=STL_ANGULAR_DEFLECTION,
        Relative=False,
    )
    bb = mesh.BoundBox
    dx, dy, dz = bb.XLength, bb.YLength, bb.ZLength
    vol_cm3 = shape.Volume / 1000.0
    # Rough PLA estimate at ~55% effective solid (4 walls + 15-20% gyroid, 1.24 g/cm3)
    est_g = vol_cm3 * 1.24 * 0.55

    if dx > PRINTER_BED_XY or dy > PRINTER_BED_XY or dz > PRINTER_MAX_Z:
        raise RuntimeError(
            f"[{name}] Exceeds Bambu Lab P2S 256 mm^3 build volume: "
            f"{dx:.1f} x {dy:.1f} x {dz:.1f} mm"
        )

    # Export STEP (recommended for Bambu Studio)
    step_path = os.path.join(STEP_DIR, f"{name}.step")
    shape.exportStep(step_path)

    # Export high-res binary STL
    stl_path = os.path.join(STL_DIR, f"{name}.stl")
    mesh.write(stl_path)

    # Add to individual FCStd document (remove existing first so FreeCAD won't emit .FCBak files)
    fcstd_path = os.path.join(FCSTD_DIR, f"{name}.FCStd")
    if os.path.exists(fcstd_path):
        os.remove(fcstd_path)
    part_doc = FreeCAD.newDocument(name)
    obj = part_doc.addObject("Part::Feature", name)
    obj.Shape = shape
    part_doc.recompute()
    part_doc.saveAs(fcstd_path)
    FreeCAD.closeDocument(part_doc.Name)

    # Also add to combined assembly-parts doc (laid out neatly for inspection)
    comb_obj = doc.addObject("Part::Feature", name)
    comb_obj.Shape = shape

    dt = time.time() - t0
    print(
        f"  [OK] {name:<22s} | {dx:5.1f} x {dy:5.1f} x {dz:5.1f} mm | "
        f"vol={vol_cm3:6.1f} cm3 (~{est_g:4.0f}g) | {mesh.CountFacets:6d} tris | {dt:.1f}s"
    )


def verify_thread_mate(male_shape: Part.Shape, female_shape: Part.Shape):
    """Verify zero solid-to-solid interference when male & female threads seat flush."""
    fem_mated = female_shape.copy()
    fem_mated.translate(FreeCAD.Vector(0, 0, TEST_STUB_BODY_HEIGHT))
    overlap = male_shape.common(fem_mated)
    overlap_vol = overlap.Volume if not overlap.isNull() else 0.0
    print(f"  [CHECK] Thread flush-mate interference volume: {overlap_vol:.6f} mm3")
    if overlap_vol > 1e-2:
        raise RuntimeError(
            f"Thread interference detected ({overlap_vol:.3f} mm3)! Check thread_utils.py."
        )


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--only", default=None, help="Optional filter: fit_test_kit")
    args, _ = parser.parse_known_args(sys.argv[1:])

    ensure_dirs()
    t_start = time.time()
    print("=== Building Modular Lantern Floor Lamp (FreeCAD headless) ===")

    builders = [
        ("base", build_base),
        ("lid_half_print_2x", build_lid),
        ("shaft_segment_print_7x", build_shaft_segment),
        ("top_connector", build_top_connector),
        ("test_thread_male", build_test_thread_male),
        ("test_thread_female", build_test_thread_female),
        ("test_havsris_gauge", build_test_havsris_gauge),
    ]

    if args.only == "fit_test_kit":
        builders = [b for b in builders if b[0].startswith("test_")]

    comb_doc = FreeCAD.newDocument("lantern_floor_lamp_all")
    built = {}
    for name, fn in builders:
        shape = fn()
        built[name] = shape
        validate_and_export(name, shape, comb_doc)

    if "test_thread_male" in built and "test_thread_female" in built:
        verify_thread_mate(built["test_thread_male"], built["test_thread_female"])

    comb_doc.recompute()
    comb_path = os.path.join(FCSTD_DIR, "lantern_floor_lamp_all.FCStd")
    if os.path.exists(comb_path):
        os.remove(comb_path)
    comb_doc.saveAs(comb_path)
    FreeCAD.closeDocument(comb_doc.Name)

    print(f"=== Done in {time.time() - t_start:.1f}s ===")


if __name__ in ("__main__", "build_all"):
    main()
