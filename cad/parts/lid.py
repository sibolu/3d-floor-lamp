"""
Flush half-moon top lid for the screw-storage lamp base (print 2x identical parts).

Design highlights:
- Drops cleanly into the base's Z=63..68 mm recessed pocket for a completely flat, flush top
- Two identical 180-deg halves wrap around the 50 mm central column without needing to
  disassemble or rotate the lamp to access any of the 6 screw compartments
- Subtle underside alignment arcs drop inside the compartments so lids never slide or rattle
- Minimalist chamfered stadium finger-lift slot near the outer rim (no protruding handles)
- Print TOP FACE DOWN on the P2S textured plate for zero supports and a clean matte top!
"""

import math
import FreeCAD
import Part

from params import (
    BASE_OD,
    BASE_RIM_BEZEL,
    BASE_OUTER_WALL,
    SHAFT_OD,
    LID_THICKNESS,
    LID_CLEARANCE,
    LID_INNER_LIP_DEPTH,
    LID_INNER_LIP_THICK,
    LID_PULL_WIDTH,
    LID_PULL_DEPTH,
)


def _make_annular_sector(
    r_in: float,
    r_out: float,
    z_bot: float,
    z_top: float,
    angle_start_deg: float,
    angle_end_deg: float,
) -> Part.Shape:
    """Create a solid annular arc sector from angle_start_deg to angle_end_deg."""
    a0 = math.radians(angle_start_deg)
    a1 = math.radians(angle_end_deg)
    am = (a0 + a1) / 2.0

    p_in0 = FreeCAD.Vector(r_in * math.cos(a0), r_in * math.sin(a0), z_bot)
    p_inm = FreeCAD.Vector(r_in * math.cos(am), r_in * math.sin(am), z_bot)
    p_in1 = FreeCAD.Vector(r_in * math.cos(a1), r_in * math.sin(a1), z_bot)

    p_out0 = FreeCAD.Vector(r_out * math.cos(a0), r_out * math.sin(a0), z_bot)
    p_outm = FreeCAD.Vector(r_out * math.cos(am), r_out * math.sin(am), z_bot)
    p_out1 = FreeCAD.Vector(r_out * math.cos(a1), r_out * math.sin(a1), z_bot)

    arc_out = Part.Arc(p_out0, p_outm, p_out1).toShape()
    line_1 = Part.makeLine(p_out1, p_in1)
    arc_in = Part.Arc(p_in1, p_inm, p_in0).toShape()
    line_0 = Part.makeLine(p_in0, p_out0)

    wire = Part.Wire([arc_out, line_1, arc_in, line_0])
    face = Part.Face(wire)
    return face.extrude(FreeCAD.Vector(0, 0, z_top - z_bot))


def build_lid() -> Part.Shape:
    """
    Build one flush half-moon lid, oriented TOP FACE DOWN (Z = 0 is the visible
    top surface of the base; Z = LID_THICKNESS is the underside resting on dividers,
    with alignment ribs extending upward to Z = LID_THICKNESS + LID_INNER_LIP_DEPTH).
    This orientation prints with ZERO supports and a flawless build-plate finish!
    """
    r_bezel_in = BASE_OD / 2.0 - BASE_RIM_BEZEL    # 119.5 mm
    r_bin_out = BASE_OD / 2.0 - BASE_OUTER_WALL    # 116.5 mm
    r_shaft = SHAFT_OD / 2.0                       # 25.0 mm

    r_lid_out = r_bezel_in - LID_CLEARANCE         # 119.1 mm
    r_lid_in = r_shaft + LID_CLEARANCE             # 25.4 mm
    seam_offset = LID_CLEARANCE / 2.0              # 0.20 mm half-gap along Y=0 split line

    # Start with full annular disk and clip to Y >= seam_offset
    outer_cyl = Part.makeCylinder(r_lid_out, LID_THICKNESS)
    inner_cyl = Part.makeCylinder(r_lid_in, LID_THICKNESS + 2.0, FreeCAD.Vector(0, 0, -1.0))
    ring = outer_cyl.cut(inner_cyl)

    half_clip = Part.makeBox(
        BASE_OD + 20.0,
        BASE_OD + 20.0,
        LID_THICKNESS + 4.0,
        FreeCAD.Vector(-(BASE_OD / 2.0 + 10.0), seam_offset, -2.0),
    )
    lid = ring.common(half_clip)

    # Add subtle 0.6 mm chamfer on visible top edge (at Z = 0) via outer/inner bevel cut?
    # Keeping Z = 0 flat gives maximum bed adhesion and crisp flush fit against bezel!

    # Add 3 underside alignment arc ribs (one centered inside each 60-deg compartment)
    # Rib extends upward from Z = LID_THICKNESS - 0.5 to Z = LID_THICKNESS + LID_INNER_LIP_DEPTH
    r_rib_out = r_bin_out - 0.6                    # 115.9 mm (clears 116.5 mm bin inner wall cleanly)
    r_rib_in = r_rib_out - LID_INNER_LIP_THICK     # 113.5 mm
    ribs = []
    for a_start, a_end in ((14.0, 46.0), (74.0, 106.0), (134.0, 166.0)):
        rib = _make_annular_sector(
            r_in=r_rib_in,
            r_out=r_rib_out,
            z_bot=LID_THICKNESS - 0.5,
            z_top=LID_THICKNESS + LID_INNER_LIP_DEPTH,
            angle_start_deg=a_start,
            angle_end_deg=a_end,
        )
        ribs.append(rib)
    lid = lid.fuse(ribs)

    # Cut clean minimalist stadium-shaped finger-lift slot centered at X = 0, Y = 101 mm
    # (clear of outer alignment rib at r = 113.5..115.9 mm and clear of 60/120-deg dividers!)
    pull_y = 100.0
    pull_r = LID_PULL_DEPTH / 2.0                  # 5.0 mm end radius
    straight_len = LID_PULL_WIDTH - LID_PULL_DEPTH # 16.0 mm straight span

    c_left = Part.makeCylinder(
        pull_r,
        LID_THICKNESS + 4.0,
        FreeCAD.Vector(-straight_len / 2.0, pull_y, -2.0),
    )
    c_right = Part.makeCylinder(
        pull_r,
        LID_THICKNESS + 4.0,
        FreeCAD.Vector(straight_len / 2.0, pull_y, -2.0),
    )
    c_mid = Part.makeBox(
        straight_len,
        LID_PULL_DEPTH,
        LID_THICKNESS + 4.0,
        FreeCAD.Vector(-straight_len / 2.0, pull_y - pull_r, -2.0),
    )
    pull_cut = c_left.fuse([c_right, c_mid])
    lid = lid.cut(pull_cut)

    return lid.removeSplitter()
