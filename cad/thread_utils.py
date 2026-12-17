"""
Robust, support-free 45-degree trapezoidal helical thread generator for FreeCAD.

Both male and female threads maintain exact 45-degree flanks (dz/dr = 1.0) so
they print cleanly without supports on FDM printers, with uniform normal and
radial clearance controlled by `THREAD_CLEARANCE` in `params.py`.

Helices are phase-referenced to `z_shoulder` and rotated by a fixed seam offset
(13 deg) to avoid OpenCASCADE coincident seam-edge degeneracies with revolved
cylinders (whose seam sits at 0 deg).
"""

import math
import FreeCAD
import Part

from params import (
    THREAD_PITCH,
    THREAD_MALE_CREST_FLAT,
    THREAD_MALE_ROOT_D,
    THREAD_MALE_MAJOR_D,
    THREAD_CLEARANCE,
)

# Rotate all helical sweeps off the 0-deg XZ seam of revolved cylinders while
# keeping male and female threads identically clocked to each other.
THREAD_SEAM_OFFSET_DEG = 13.0


def _make_trapezoid_helix_solid(
    r_inner: float,
    r_outer: float,
    pitch: float,
    z_start: float,
    z_end: float,
    axial_flat_inner: float,
    axial_flat_outer: float,
) -> Part.Shape:
    """Sweep an exact 45-deg trapezoidal profile along a right-hand helix."""
    total_height = z_end - z_start
    helix = Part.makeHelix(pitch, total_height, r_inner, 0.0, False)
    helix.translate(FreeCAD.Vector(0, 0, z_start))

    half_in = axial_flat_inner / 2.0
    half_out = axial_flat_outer / 2.0

    p1 = FreeCAD.Vector(r_inner, 0.0, z_start - half_in)
    p2 = FreeCAD.Vector(r_outer, 0.0, z_start - half_out)
    p3 = FreeCAD.Vector(r_outer, 0.0, z_start + half_out)
    p4 = FreeCAD.Vector(r_inner, 0.0, z_start + half_in)

    wire = Part.makePolygon([p1, p2, p3, p4, p1])
    solid = Part.Wire(helix).makePipeShell([wire], True, True)
    solid.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), THREAD_SEAM_OFFSET_DEG)
    return solid


def make_chamfered_cylinder(
    radius: float,
    z_bottom: float,
    z_top: float,
    chamfer_bottom: float = 0.0,
    chamfer_top: float = 0.0,
) -> Part.Shape:
    """Create a solid cylinder with optional 45-deg chamfers at bottom and top."""
    pts = [FreeCAD.Vector(0.0, 0.0, z_bottom)]
    if chamfer_bottom > 0.0:
        pts.append(FreeCAD.Vector(max(0.1, radius - chamfer_bottom), 0.0, z_bottom))
        pts.append(FreeCAD.Vector(radius, 0.0, z_bottom + chamfer_bottom))
    else:
        pts.append(FreeCAD.Vector(radius, 0.0, z_bottom))

    if chamfer_top > 0.0:
        pts.append(FreeCAD.Vector(radius, 0.0, z_top - chamfer_top))
        pts.append(FreeCAD.Vector(max(0.1, radius - chamfer_top), 0.0, z_top))
    else:
        pts.append(FreeCAD.Vector(radius, 0.0, z_top))

    pts.append(FreeCAD.Vector(0.0, 0.0, z_top))
    pts.append(pts[0])

    face = Part.Face(Part.makePolygon(pts))
    return face.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0)


def make_male_thread_ridge(
    z_shoulder: float,
    z_thread_bottom: float,
    z_thread_top: float,
    lead_chamfer: float = 2.0,
    bottom_fade: float = 1.5,
) -> Part.Shape:
    """
    Build the external (male) 45-deg helical thread ridge, phase-referenced to
    `z_shoulder` and clipped cleanly to [z_thread_bottom, z_thread_top].
    """
    r_root = THREAD_MALE_ROOT_D / 2.0
    r_major = THREAD_MALE_MAJOR_D / 2.0
    overlap = 0.5
    r_inner = r_root - overlap

    outer_span = THREAD_MALE_CREST_FLAT
    inner_span = outer_span + 2.0 * (r_major - r_inner)
    assert inner_span < THREAD_PITCH - 0.15, (
        f"Male thread inner_span ({inner_span:.2f}) too close to pitch ({THREAD_PITCH:.2f})"
    )

    # Start helix at exact integer pitch below z_shoulder for deterministic phase alignment
    z_helix_start = z_shoulder - THREAD_PITCH
    z_helix_end = z_thread_top + THREAD_PITCH

    helix_solid = _make_trapezoid_helix_solid(
        r_inner=r_inner,
        r_outer=r_major,
        pitch=THREAD_PITCH,
        z_start=z_helix_start,
        z_end=z_helix_end,
        axial_flat_inner=inner_span,
        axial_flat_outer=outer_span,
    )

    envelope = make_chamfered_cylinder(
        radius=r_major + 0.1,
        z_bottom=z_thread_bottom,
        z_top=z_thread_top,
        chamfer_bottom=bottom_fade,
        chamfer_top=lead_chamfer,
    )
    clipped = helix_solid.common(envelope)
    return clipped.Solids[0]


def cut_female_thread(
    body: Part.Shape,
    z_pocket_bottom: float,
    z_pocket_top: float,
    entry_chamfer: float = 1.5,
) -> Part.Shape:
    """
    Cut the internal (female) 45-deg threaded pocket into `body`, phase-referenced
    to `z_pocket_bottom` (the mating shoulder) with uniform normal & radial clearance.
    Cuts the core cavity and helical groove sequentially for 100% OpenCASCADE robustness.
    """
    c = THREAD_CLEARANCE
    r_minor = THREAD_MALE_ROOT_D / 2.0 + c
    r_major = THREAD_MALE_MAJOR_D / 2.0 + c

    # 1. Core minor-diameter cavity with 45-deg bottom entry bevel
    pts = [
        FreeCAD.Vector(0.0, 0.0, z_pocket_bottom - 0.5),
        FreeCAD.Vector(r_minor + entry_chamfer, 0.0, z_pocket_bottom - 0.5),
        FreeCAD.Vector(r_minor + entry_chamfer, 0.0, z_pocket_bottom),
        FreeCAD.Vector(r_minor, 0.0, z_pocket_bottom + entry_chamfer),
        FreeCAD.Vector(r_minor, 0.0, z_pocket_top),
        FreeCAD.Vector(0.0, 0.0, z_pocket_top),
        FreeCAD.Vector(0.0, 0.0, z_pocket_bottom - 0.5),
    ]
    core_cavity = Part.Face(Part.makePolygon(pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # 2. Exact 45-deg helical groove cutter (phase-referenced to z_pocket_bottom)
    half_f_outer = (THREAD_MALE_CREST_FLAT / 2.0) + c * (math.sqrt(2.0) - 1.0) + 0.05
    overlap = 0.4
    r_inner = r_minor - overlap
    outer_span = 2.0 * half_f_outer
    inner_span = outer_span + 2.0 * (r_major - r_inner)
    assert inner_span < THREAD_PITCH - 0.15, (
        f"Female groove inner_span ({inner_span:.2f}) too close to pitch ({THREAD_PITCH:.2f})"
    )

    z_helix_start = z_pocket_bottom - THREAD_PITCH
    z_helix_end = z_pocket_top + THREAD_PITCH

    helix_groove = _make_trapezoid_helix_solid(
        r_inner=r_inner,
        r_outer=r_major,
        pitch=THREAD_PITCH,
        z_start=z_helix_start,
        z_end=z_helix_end,
        axial_flat_inner=inner_span,
        axial_flat_outer=outer_span,
    )

    # Stop 0.2 mm below z_pocket_top to prevent coplanar top-face degeneracy
    envelope = make_chamfered_cylinder(
        radius=r_major + 0.1,
        z_bottom=z_pocket_bottom - 0.5,
        z_top=z_pocket_top - 0.2,
        chamfer_bottom=0.0,
        chamfer_top=1.5,
    )
    clipped_groove = helix_groove.common(envelope).Solids[0]

    return body.cut(core_cavity).cut(clipped_groove)
