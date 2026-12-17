"""
Quick-print Fit-Test Kit (~30 min total print on Bambu Lab P2S):

1. `test_thread_male`: Short 34 mm stub of the exact shaft male thread & shoulder.
2. `test_thread_female`: Short 34 mm stub of the exact shaft female thread & shoulder.
   -> Screw them together to confirm smooth engagement and flush shoulder seating
      before printing 7 full shaft segments!
3. `test_havsris_gauge`: 12 mm thick gauge plate with 4 test holes:
   - 36.0 mm bore hole (verify HAVSRIS US plug & inline switch drop straight through!)
   - 40.5 mm socket hole (1 edge notch)
   - 41.8 mm socket hole (2 edge notches - current default TOP_SOCKET_CRADLE_ID)
   - 43.0 mm socket hole (3 edge notches)
"""

import FreeCAD
import Part

from params import (
    SHAFT_OD,
    SHAFT_EDGE_BEVEL,
    BORE_DIAMETER,
    THREAD_MALE_ROOT_D,
    THREAD_MALE_LENGTH,
    THREAD_RELIEF_HEIGHT,
    THREAD_LEAD_CHAMFER,
    THREAD_TENON_TIP_CHAMFER,
    THREAD_BORE_TOP_CHAMFER,
    THREAD_FEMALE_DEPTH,
    THREAD_ENTRY_CHAMFER,
    THREAD_CLEARANCE,
    TEST_STUB_BODY_HEIGHT,
    TEST_GAUGE_THICKNESS,
    TEST_SOCKET_SIZES,
)
from thread_utils import make_male_thread_ridge, cut_female_thread


def build_test_thread_male() -> Part.Shape:
    """Short male thread test stub with full mating shoulder and 36 mm bore."""
    r_od = SHAFT_OD / 2.0
    r_bore = BORE_DIAMETER / 2.0
    r_male_root = THREAD_MALE_ROOT_D / 2.0
    h_body = TEST_STUB_BODY_HEIGHT
    h_total = h_body + THREAD_MALE_LENGTH
    bev = SHAFT_EDGE_BEVEL
    lead = THREAD_LEAD_CHAMFER
    tip_cham = THREAD_TENON_TIP_CHAMFER
    bore_cham = THREAD_BORE_TOP_CHAMFER

    pts = [
        FreeCAD.Vector(r_bore, 0.0, 0.0),
        FreeCAD.Vector(r_od - bev, 0.0, 0.0),
        FreeCAD.Vector(r_od, 0.0, bev),
        FreeCAD.Vector(r_od, 0.0, h_body - bev),
        FreeCAD.Vector(r_od - bev, 0.0, h_body),
        FreeCAD.Vector(r_male_root, 0.0, h_body),
        FreeCAD.Vector(r_male_root, 0.0, h_total - tip_cham),
        FreeCAD.Vector(r_male_root - tip_cham, 0.0, h_total),
        FreeCAD.Vector(r_bore + bore_cham, 0.0, h_total),
        FreeCAD.Vector(r_bore, 0.0, h_total - bore_cham),
        FreeCAD.Vector(r_bore, 0.0, 0.0),
    ]
    stub = Part.Face(Part.makePolygon(pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )
    ridge = make_male_thread_ridge(
        z_shoulder=h_body,
        z_thread_bottom=h_body + THREAD_RELIEF_HEIGHT,
        z_thread_top=h_total,
        lead_chamfer=lead,
        bottom_fade=1.5,
    )
    return stub.fuse(ridge).removeSplitter()


def build_test_thread_female() -> Part.Shape:
    """Short female thread test sleeve with full mating shoulder and 36 mm bore."""
    r_od = SHAFT_OD / 2.0
    r_bore = BORE_DIAMETER / 2.0
    r_fem_minor = THREAD_MALE_ROOT_D / 2.0 + THREAD_CLEARANCE
    h_total = THREAD_FEMALE_DEPTH + 6.5
    bev = SHAFT_EDGE_BEVEL
    dr_taper = max(0.0, r_fem_minor - r_bore)

    pts = [
        FreeCAD.Vector(r_fem_minor, 0.0, 0.0),
        FreeCAD.Vector(r_od - bev, 0.0, 0.0),
        FreeCAD.Vector(r_od, 0.0, bev),
        FreeCAD.Vector(r_od, 0.0, h_total - bev),
        FreeCAD.Vector(r_od - bev, 0.0, h_total),
        FreeCAD.Vector(r_bore, 0.0, h_total),
        FreeCAD.Vector(r_bore, 0.0, THREAD_FEMALE_DEPTH + dr_taper),
        FreeCAD.Vector(r_fem_minor, 0.0, THREAD_FEMALE_DEPTH),
        FreeCAD.Vector(r_fem_minor, 0.0, 0.0),
    ]
    sleeve = Part.Face(Part.makePolygon(pts)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )
    return cut_female_thread(
        sleeve,
        z_pocket_bottom=0.0,
        z_pocket_top=THREAD_FEMALE_DEPTH,
        entry_chamfer=THREAD_ENTRY_CHAMFER,
    ).removeSplitter()


def build_test_havsris_gauge() -> Part.Shape:
    """
    2x2 stepped gauge plate testing:
      - (-28, +28): 36.0 mm bore pass-through (0 notches)
      - (+28, +28): 40.5 mm socket OD (1 notch on +X edge)
      - (-28, -28): 41.8 mm socket OD (2 notches on -X edge, current default)
      - (+28, -28): 43.0 mm socket OD (3 notches on +X edge)
    """
    plate_size = 114.0
    half = plate_size / 2.0
    h = TEST_GAUGE_THICKNESS

    # Rounded square plate
    plate = Part.makeBox(plate_size, plate_size, h, FreeCAD.Vector(-half, -half, 0.0))
    vertical_edges = [
        e for e in plate.Edges
        if abs(e.Vertexes[0].X - e.Vertexes[1].X) < 1e-4
        and abs(e.Vertexes[0].Y - e.Vertexes[1].Y) < 1e-4
    ]
    plate = plate.makeFillet(10.0, vertical_edges)

    # Four test holes
    holes_spec = [
        (-28.0,  28.0, BORE_DIAMETER),         # 36.0 mm plug/switch bore
        ( 28.0,  28.0, TEST_SOCKET_SIZES[0]),  # 40.5 mm (1 notch)
        (-28.0, -28.0, TEST_SOCKET_SIZES[1]),  # 41.8 mm (2 notches - default)
        ( 28.0, -28.0, TEST_SOCKET_SIZES[2]),  # 43.0 mm (3 notches)
    ]
    cuts = []
    for cx, cy, dia in holes_spec:
        cuts.append(
            Part.makeCylinder(dia / 2.0, h + 4.0, FreeCAD.Vector(cx, cy, -2.0))
        )

    # Edge identification notches next to each socket hole (1, 2, or 3 notches)
    notch_specs = [
        ( half,  28.0, 1),  # 40.5 mm -> 1 notch on +X upper edge
        (-half, -28.0, 2),  # 41.8 mm -> 2 notches on -X lower edge
        ( half, -28.0, 3),  # 43.0 mm -> 3 notches on +X lower edge
    ]
    for edge_x, center_y, count in notch_specs:
        spacing = 5.5
        start_y = center_y - (count - 1) * spacing / 2.0
        for k in range(count):
            ny = start_y + k * spacing
            cuts.append(
                Part.makeCylinder(1.8, h + 4.0, FreeCAD.Vector(edge_x, ny, -2.0))
            )

    return plate.cut(cuts).removeSplitter()
