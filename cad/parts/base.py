"""
Weighted screw-storage lamp base (244 mm OD x 68 mm drum height, 98 mm w/ male thread).

Features:
- 6 radial top-opening compartments (~1.7 L total) that also serve as structural gussets
- Recessed flush shelf at Z = 63 mm so two half-moon lids sit completely flat at Z = 68 mm
- Central hollow column with 36 mm clear vertical bore + underside snap-in cord exit channel
- 6 stick-on felt/rubber foot pad recesses on bottom face (aligned with radial gussets)
"""

import math
import FreeCAD
import Part

from params import (
    BASE_OD,
    BASE_HEIGHT,
    BASE_COLLAR_HEIGHT,
    BASE_BOTTOM_CHAMFER,
    BASE_TOP_BEVEL,
    BASE_OUTER_WALL,
    BASE_RIM_BEZEL,
    BASE_FLOOR_THICKNESS,
    BASE_HUB_OD,
    BASE_DIVIDER_COUNT,
    BASE_DIVIDER_THICK,
    BASE_BIN_SCOOP_CHAMFER,
    CORD_CHANNEL_WIDTH,
    CORD_CHANNEL_DEPTH,
    CORD_CLIP_PINCH,
    FOOT_PAD_COUNT,
    FOOT_PAD_DIAMETER,
    FOOT_PAD_DEPTH,
    FOOT_PAD_RING_RADIUS,
    LID_THICKNESS,
    SHAFT_OD,
    SHAFT_EDGE_BEVEL,
    BORE_DIAMETER,
    THREAD_MALE_ROOT_D,
    THREAD_MALE_LENGTH,
    THREAD_RELIEF_HEIGHT,
    THREAD_LEAD_CHAMFER,
    THREAD_TENON_TIP_CHAMFER,
    THREAD_BORE_TOP_CHAMFER,
)
from thread_utils import make_male_thread_ridge


def build_base() -> Part.Shape:
    """Build the screw-storage weighted floor lamp base."""
    r_outer = BASE_OD / 2.0
    r_bezel_in = r_outer - BASE_RIM_BEZEL          # 119.5 mm (outer wall of lid recess)
    r_bin_out = r_outer - BASE_OUTER_WALL          # 116.5 mm (inner wall of bins -> 3.0 mm lid shelf)
    r_hub = BASE_HUB_OD / 2.0                      # 34.0 mm (inner wall of bins -> 9.0 mm lid shelf)
    r_shaft = SHAFT_OD / 2.0                       # 25.0 mm (collar OD matching shaft)
    r_bore = BORE_DIAMETER / 2.0                   # 18.0 mm (36 mm clear cord/plug bore)
    r_male_root = THREAD_MALE_ROOT_D / 2.0

    z_floor = BASE_FLOOR_THICKNESS                 # 12.0 mm
    z_shelf = BASE_HEIGHT - LID_THICKNESS          # 63.0 mm
    z_rim = BASE_HEIGHT                            # 68.0 mm
    z_collar = z_rim + BASE_COLLAR_HEIGHT          # 72.0 mm (shaft seats flush here)
    z_top = z_collar + THREAD_MALE_LENGTH          # 98.0 mm

    b_cham = BASE_BOTTOM_CHAMFER
    t_bev = BASE_TOP_BEVEL
    s_bev = SHAFT_EDGE_BEVEL
    lead = THREAD_LEAD_CHAMFER
    tip_cham = THREAD_TENON_TIP_CHAMFER
    bore_cham = THREAD_BORE_TOP_CHAMFER
    scoop_out = BASE_BIN_SCOOP_CHAMFER
    scoop_in = 3.0

    # Revolved profile: outer drum + bin annular cavity + central hub + collar + male tenon + clear bore
    pts = [
        # Underside inner bore edge -> outer bottom chamfer
        FreeCAD.Vector(r_bore, 0.0, 0.0),
        FreeCAD.Vector(r_outer - b_cham, 0.0, 0.0),
        FreeCAD.Vector(r_outer, 0.0, b_cham),
        # Outer drum wall -> top bezel
        FreeCAD.Vector(r_outer, 0.0, z_rim - t_bev),
        FreeCAD.Vector(r_outer - t_bev, 0.0, z_rim),
        FreeCAD.Vector(r_bezel_in, 0.0, z_rim),
        # Step down into recessed lid pocket & outer lid shelf
        FreeCAD.Vector(r_bezel_in, 0.0, z_shelf),
        FreeCAD.Vector(r_bin_out, 0.0, z_shelf),
        # Down into annular screw bin with scoop chamfers at bottom corners
        FreeCAD.Vector(r_bin_out, 0.0, z_floor + scoop_out),
        FreeCAD.Vector(r_bin_out - scoop_out, 0.0, z_floor),
        FreeCAD.Vector(r_hub + scoop_in, 0.0, z_floor),
        FreeCAD.Vector(r_hub, 0.0, z_floor + scoop_in),
        # Up central hub wall to inner lid shelf
        FreeCAD.Vector(r_hub, 0.0, z_shelf),
        # Step in to shaft collar diameter (50 mm OD)
        FreeCAD.Vector(r_shaft, 0.0, z_shelf),
        FreeCAD.Vector(r_shaft, 0.0, z_collar - s_bev),
        FreeCAD.Vector(r_shaft - s_bev, 0.0, z_collar),
        # Step in to male thread tenon root
        FreeCAD.Vector(r_male_root, 0.0, z_collar),
        FreeCAD.Vector(r_male_root, 0.0, z_top - tip_cham),
        FreeCAD.Vector(r_male_root - tip_cham, 0.0, z_top),
        # Top inner chamfer into vertical clear bore
        FreeCAD.Vector(r_bore + bore_cham, 0.0, z_top),
        FreeCAD.Vector(r_bore, 0.0, z_top - bore_cham),
        # Straight vertical bore down to bottom
        FreeCAD.Vector(r_bore, 0.0, 0.0),
    ]

    base = Part.Face(Part.makePolygon(pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Fuse 6 radial divider walls (structural gussets from hub to outer wall, Z = z_floor..z_shelf)
    # Placed at 0, 60, 120, 180, 240, 300 deg so 0/180 deg directly supports the split lid seam!
    div_len = (r_bin_out - r_hub) + 4.0  # 2 mm overlap into hub and outer wall for clean boolean
    div_height = z_shelf - z_floor + 2.0  # 2 mm overlap into floor
    dividers = []
    for i in range(BASE_DIVIDER_COUNT):
        angle_deg = i * (360.0 / BASE_DIVIDER_COUNT)
        box = Part.makeBox(
            div_len,
            BASE_DIVIDER_THICK,
            div_height,
            FreeCAD.Vector(r_hub - 2.0, -BASE_DIVIDER_THICK / 2.0, z_floor - 2.0),
        )
        box.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), angle_deg)
        dividers.append(box)

    base = base.fuse(dividers)

    # Fuse standard male thread onto top of central hub
    male_ridge = make_male_thread_ridge(
        z_shoulder=z_collar,
        z_thread_bottom=z_collar + THREAD_RELIEF_HEIGHT,
        z_thread_top=z_top,
        lead_chamfer=lead,
        bottom_fade=1.5,
    )
    base = base.fuse(male_ridge)

    # Cut open-bottom cord exit channel along -Y axis (from center bore out to rear perimeter)
    ch_w = CORD_CHANNEL_WIDTH
    ch_d = CORD_CHANNEL_DEPTH
    cord_channel = Part.makeBox(
        ch_w,
        r_outer + 5.0,
        ch_d + 0.5,
        FreeCAD.Vector(-ch_w / 2.0, -(r_outer + 5.0), -0.5),
    )
    # Gentle 45-deg cord bend relief bevel inside central hub where vertical bore meets channel roof
    # Hub extends to r = 34 mm, bore is at r = 18 mm -> safe 16 mm radial wall for a 6 mm bevel!
    bend_pts = [
        FreeCAD.Vector(-ch_w / 2.0, -r_bore + 1.0, ch_d - 0.5),
        FreeCAD.Vector(-ch_w / 2.0, -r_bore - 6.0, ch_d - 0.5),
        FreeCAD.Vector(-ch_w / 2.0, -r_bore + 1.0, ch_d + 6.5),
        FreeCAD.Vector(-ch_w / 2.0, -r_bore + 1.0, ch_d - 0.5),
    ]
    bend_face = Part.Face(Part.makePolygon(bend_pts))
    bend_relief = bend_face.extrude(FreeCAD.Vector(ch_w, 0.0, 0.0))

    base = base.cut(cord_channel.fuse(bend_relief))

    # Add subtle snap-in cord retention nubs along bottom edges of the cord channel
    # (Narrows mouth locally from 10.0 mm to 8.0 mm so thick cord snaps in and stays put)
    nubs = []
    for y_pos in (-55.0, -95.0):
        for side in (-1.0, 1.0):
            # Small chamfered prism protruding inward by CORD_CLIP_PINCH at Z = 0.8..3.0 mm
            x_wall = side * (ch_w / 2.0)
            x_tip = side * (ch_w / 2.0 - CORD_CLIP_PINCH)
            nub_pts = [
                FreeCAD.Vector(x_wall + side * 0.5, y_pos - 4.0, 0.6),
                FreeCAD.Vector(x_wall, y_pos - 4.0, 0.6),
                FreeCAD.Vector(x_tip, y_pos - 4.0, 1.6),
                FreeCAD.Vector(x_tip, y_pos - 4.0, 2.4),
                FreeCAD.Vector(x_wall, y_pos - 4.0, 3.4),
                FreeCAD.Vector(x_wall + side * 0.5, y_pos - 4.0, 3.4),
                FreeCAD.Vector(x_wall + side * 0.5, y_pos - 4.0, 0.6),
            ]
            nub_face = Part.Face(Part.makePolygon(nub_pts))
            nubs.append(nub_face.extrude(FreeCAD.Vector(0.0, 8.0, 0.0)))
    base = base.fuse(nubs)

    # Cut 6 stick-on felt/rubber foot pad recesses on underside (aligned with radial dividers,
    # naturally avoiding the -Y / 270-deg cord channel!)
    pad_cuts = []
    for i in range(FOOT_PAD_COUNT):
        angle_rad = math.radians(i * (360.0 / FOOT_PAD_COUNT))
        cx = FOOT_PAD_RING_RADIUS * math.cos(angle_rad)
        cy = FOOT_PAD_RING_RADIUS * math.sin(angle_rad)
        pad = Part.makeCylinder(
            FOOT_PAD_DIAMETER / 2.0,
            FOOT_PAD_DEPTH + 0.5,
            FreeCAD.Vector(cx, cy, -0.5),
            FreeCAD.Vector(0, 0, 1),
        )
        pad_cuts.append(pad)

    base = base.cut(pad_cuts)

    return base.removeSplitter()
