"""
Modular hollow shaft segment (Option B: wide bore for pre-wired HAVSRIS cord).

Total print height = SHAFT_NET_HEIGHT + THREAD_MALE_LENGTH = 241.0 mm (fits 256 mm P2S).
Stack N identical segments to tune floor-lamp height in 215 mm increments
(7 segments -> ~163 cm to shade base, safely above a 152 cm user's eye line).
"""

import FreeCAD
import Part

from params import (
    SHAFT_OD,
    SHAFT_MID_ID,
    BORE_DIAMETER,
    SHAFT_NET_HEIGHT,
    SHAFT_EDGE_BEVEL,
    THREAD_MALE_ROOT_D,
    THREAD_MALE_LENGTH,
    THREAD_RELIEF_HEIGHT,
    THREAD_LEAD_CHAMFER,
    THREAD_TENON_TIP_CHAMFER,
    THREAD_BORE_TOP_CHAMFER,
    THREAD_FEMALE_DEPTH,
    THREAD_ENTRY_CHAMFER,
    THREAD_CLEARANCE,
)
from thread_utils import make_male_thread_ridge, cut_female_thread


def build_shaft_segment() -> Part.Shape:
    """Build one modular threaded hollow shaft segment (Z = 0 at bottom mating face)."""
    r_od = SHAFT_OD / 2.0
    r_mid_id = SHAFT_MID_ID / 2.0
    r_bore = BORE_DIAMETER / 2.0
    r_male_root = THREAD_MALE_ROOT_D / 2.0
    r_fem_minor = THREAD_MALE_ROOT_D / 2.0 + THREAD_CLEARANCE

    h_net = SHAFT_NET_HEIGHT
    h_total = h_net + THREAD_MALE_LENGTH
    bev = SHAFT_EDGE_BEVEL
    lead = THREAD_LEAD_CHAMFER
    tip_cham = THREAD_TENON_TIP_CHAMFER
    bore_cham = THREAD_BORE_TOP_CHAMFER

    # Smooth 45-deg internal transition from SHAFT_MID_ID to BORE_DIAMETER before male tenon
    dr_taper = max(0.0, r_mid_id - r_bore)
    z_taper_top = h_net - 2.0
    z_taper_bot = z_taper_top - dr_taper

    # Revolved main hollow profile (outer shaft + male tenon core + internal stepped bore)
    r_bot_inner = min(r_fem_minor, r_mid_id)

    pts = [
        # Bottom flat mating shoulder -> outer bottom bevel
        FreeCAD.Vector(r_bot_inner, 0.0, 0.0),
        FreeCAD.Vector(r_od - bev, 0.0, 0.0),
        FreeCAD.Vector(r_od, 0.0, bev),
        # Outer cylindrical wall up to top shoulder bevel
        FreeCAD.Vector(r_od, 0.0, h_net - bev),
        FreeCAD.Vector(r_od - bev, 0.0, h_net),
        # Step inward to male tenon root cylinder
        FreeCAD.Vector(r_male_root, 0.0, h_net),
        FreeCAD.Vector(r_male_root, 0.0, h_total - tip_cham),
        FreeCAD.Vector(r_male_root - tip_cham, 0.0, h_total),
        # Top inner chamfer into clear bore
        FreeCAD.Vector(r_bore + bore_cham, 0.0, h_total),
        FreeCAD.Vector(r_bore, 0.0, h_total - bore_cham),
        # Clear bore down through male tenon
        FreeCAD.Vector(r_bore, 0.0, z_taper_top),
        # 45-deg internal expansion to weight-saving middle bore
        FreeCAD.Vector(r_mid_id, 0.0, z_taper_bot),
        # Middle bore down to bottom (meets female pocket cleanly)
        FreeCAD.Vector(r_mid_id, 0.0, THREAD_FEMALE_DEPTH),
        FreeCAD.Vector(r_bot_inner, 0.0, THREAD_FEMALE_DEPTH),
        FreeCAD.Vector(r_bot_inner, 0.0, 0.0),
    ]

    # Remove consecutive duplicate points if any
    clean_pts = [pts[0]]
    for p in pts[1:]:
        if (p - clean_pts[-1]).Length > 1e-6:
            clean_pts.append(p)
    if (clean_pts[-1] - clean_pts[0]).Length > 1e-6:
        clean_pts.append(clean_pts[0])

    body = Part.Face(Part.makePolygon(clean_pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Fuse external male thread ridge onto upper tenon
    male_ridge = make_male_thread_ridge(
        z_shoulder=h_net,
        z_thread_bottom=h_net + THREAD_RELIEF_HEIGHT,
        z_thread_top=h_total,
        lead_chamfer=lead,
        bottom_fade=1.5,
    )
    body = body.fuse(male_ridge)

    # Cut internal female thread pocket at bottom
    body = cut_female_thread(
        body,
        z_pocket_bottom=0.0,
        z_pocket_top=THREAD_FEMALE_DEPTH,
        entry_chamfer=THREAD_ENTRY_CHAMFER,
    )

    return body.removeSplitter()
