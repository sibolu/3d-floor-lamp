"""
Top Socket Connector: joins the modular hollow shaft to an upright IKEA HAVSRIS (804.900.52)
E26 pendant cord set so MakerWorld Model 1018026 (with <ms/>'s E27 Cordset Holder 959771)
clamps cleanly on top using the HAVSRIS's own screw-on shade ring.

Features:
- Bottom female M44x5 thread screws flush onto the uppermost shaft segment
- Full 36 mm clear vertical bore passes the HAVSRIS plug & inline switch straight down
- Flared 52 mm OD architectural neck cradling the HAVSRIS E26 lower socket body
- 3 subtle internal centering crush ribs + 2 optional M3 anti-spin set-screw holes
"""

import math
import FreeCAD
import Part

from params import (
    SHAFT_OD,
    SHAFT_EDGE_BEVEL,
    BORE_DIAMETER,
    THREAD_FEMALE_DEPTH,
    THREAD_ENTRY_CHAMFER,
    THREAD_MALE_ROOT_D,
    THREAD_CLEARANCE,
    TOP_CONN_OD,
    TOP_CONN_HEIGHT,
    TOP_SOCKET_CRADLE_ID,
    TOP_SOCKET_CRADLE_DEPTH,
    TOP_CRUSH_RIB_COUNT,
    TOP_CRUSH_RIB_HEIGHT,
    TOP_CRUSH_RIB_WIDTH,
    TOP_SET_SCREW_DIA,
)
from thread_utils import cut_female_thread


def build_top_connector() -> Part.Shape:
    """Build the shaft-to-HAVSRIS E26 socket top connector."""
    r_shaft = SHAFT_OD / 2.0                       # 25.0 mm
    r_top_od = TOP_CONN_OD / 2.0                   # 26.0 mm
    r_bore = BORE_DIAMETER / 2.0                   # 18.0 mm
    r_fem_minor = THREAD_MALE_ROOT_D / 2.0 + THREAD_CLEARANCE  # 20.8 mm
    r_cradle = TOP_SOCKET_CRADLE_ID / 2.0          # 20.9 mm

    h_total = TOP_CONN_HEIGHT                      # 66.0 mm
    z_cradle_floor = h_total - TOP_SOCKET_CRADLE_DEPTH  # 42.0 mm
    z_flare_bot = 30.0
    z_flare_top = z_cradle_floor

    # 45-deg internal taper from female pocket minor radius (20.8) down to clear bore (18.0)
    dr_taper = max(0.0, r_fem_minor - r_bore)
    z_taper_top = THREAD_FEMALE_DEPTH + dr_taper   # ~31.3 mm

    bev = SHAFT_EDGE_BEVEL
    top_bev = 1.2
    cradle_lead = 1.0

    # Revolved main hollow connector body (100% support-free!)
    pts = [
        # Bottom mating shoulder -> bottom bevel
        FreeCAD.Vector(r_fem_minor, 0.0, 0.0),
        FreeCAD.Vector(r_shaft - bev, 0.0, 0.0),
        FreeCAD.Vector(r_shaft, 0.0, bev),
        # Lower cylindrical collar -> subtle architectural flare -> upper socket cup OD
        FreeCAD.Vector(r_shaft, 0.0, z_flare_bot),
        FreeCAD.Vector(r_top_od, 0.0, z_flare_top),
        FreeCAD.Vector(r_top_od, 0.0, h_total - top_bev),
        FreeCAD.Vector(r_top_od - top_bev, 0.0, h_total),
        # Top rim -> lead-in chamfer into socket cradle cup
        FreeCAD.Vector(r_cradle + cradle_lead, 0.0, h_total),
        FreeCAD.Vector(r_cradle, 0.0, h_total - cradle_lead),
        # Socket cradle cylindrical wall down to socket support ledge
        FreeCAD.Vector(r_cradle, 0.0, z_cradle_floor),
        # Horizontal support ledge -> 36 mm clear vertical bore
        FreeCAD.Vector(r_bore, 0.0, z_cradle_floor),
        FreeCAD.Vector(r_bore, 0.0, z_taper_top),
        # 45-deg expansion back to female thread minor diameter
        FreeCAD.Vector(r_fem_minor, 0.0, THREAD_FEMALE_DEPTH),
        FreeCAD.Vector(r_fem_minor, 0.0, 0.0),
    ]

    conn = Part.Face(Part.makePolygon(pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Cut standard female thread at bottom
    conn = cut_female_thread(
        conn,
        z_pocket_bottom=0.0,
        z_pocket_top=THREAD_FEMALE_DEPTH,
        entry_chamfer=THREAD_ENTRY_CHAMFER,
    )

    # Fuse 3 subtle internal centering crush ribs inside socket cradle
    ribs = []
    rib_z0 = z_cradle_floor + 1.0
    rib_z1 = h_total - cradle_lead - 1.5
    rib_h = rib_z1 - rib_z0
    for i in range(TOP_CRUSH_RIB_COUNT):
        angle_deg = i * (360.0 / TOP_CRUSH_RIB_COUNT) + 30.0
        # Slight overlap into cradle wall (1.0 mm) for clean boolean fuse
        rib = Part.makeBox(
            TOP_CRUSH_RIB_HEIGHT + 1.0,
            TOP_CRUSH_RIB_WIDTH,
            rib_h,
            FreeCAD.Vector(r_cradle - TOP_CRUSH_RIB_HEIGHT, -TOP_CRUSH_RIB_WIDTH / 2.0, rib_z0),
        )
        rib.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), angle_deg)
        ribs.append(rib)
    conn = conn.fuse(ribs)

    # Cut 2 optional M3 self-tapping anti-spin set-screw holes horizontally along +/-X at mid-cradle
    z_screw = z_cradle_floor + TOP_SOCKET_CRADLE_DEPTH / 2.0
    screw_hole = Part.makeCylinder(
        TOP_SET_SCREW_DIA / 2.0,
        TOP_CONN_OD + 4.0,
        FreeCAD.Vector(-(r_top_od + 2.0), 0.0, z_screw),
        FreeCAD.Vector(1, 0, 0),
    )
    conn = conn.cut(screw_hole)

    return conn.removeSplitter()
