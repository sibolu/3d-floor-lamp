"""
Render shaded 3D isometric + cutaway cross-section PNG previews of every part
using FreeCAD MeshPart + matplotlib (headless Agg backend).

Output: docs/previews/*.png
"""

import os
import sys
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import FreeCAD
import Part
import MeshPart

from params import BASE_HEIGHT, LID_THICKNESS, TEST_STUB_BODY_HEIGHT


STEP_DIR = os.path.join(REPO_ROOT, "exports", "step")
PREVIEW_DIR = os.path.join(REPO_ROOT, "docs", "previews")


def _shape_to_mesh_arrays(shape: Part.Shape, lin_def: float = 0.25, ang_def: float = 0.35):
    """Tessellate a FreeCAD shape into (N, 3, 3) triangle vertices and face normals."""
    mesh = MeshPart.meshFromShape(
        Shape=shape, LinearDeflection=lin_def, AngularDeflection=ang_def, Relative=False
    )
    pts, facets = mesh.Topology
    verts = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float64)
    idx = np.array(facets, dtype=np.int32)
    tris = verts[idx]
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    normals = np.cross(v1, v2)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    normals /= norms
    return tris, normals


def _plot_shapes_merged(ax, shape_color_pairs, elev=26, azim=-50, title="", lin_def=0.16, ang_def=0.24):
    """Plot one or more shaded FreeCAD solids in a single Poly3DCollection for accurate depth sorting."""
    light1 = np.array([0.45, -0.55, 0.70])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.60, 0.40, 0.35])
    light2 /= np.linalg.norm(light2)

    all_tris = []
    all_rgba = []
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")

    for shape, base_color in shape_color_pairs:
        tris, normals = _shape_to_mesh_arrays(shape, lin_def=lin_def, ang_def=ang_def)
        shade = (
            0.30
            + 0.55 * np.clip(normals @ light1, 0.0, 1.0)
            + 0.20 * np.clip(normals @ light2, 0.0, 1.0)
        )
        shade = np.clip(shade, 0.18, 1.0)
        rgb = np.outer(shade, np.array(base_color))
        rgba = np.column_stack([rgb, np.ones(len(rgb))])
        all_tris.append(tris)
        all_rgba.append(rgba)

        flat = tris.reshape(-1, 3)
        xmin = min(xmin, float(flat[:, 0].min())); xmax = max(xmax, float(flat[:, 0].max()))
        ymin = min(ymin, float(flat[:, 1].min())); ymax = max(ymax, float(flat[:, 1].max()))
        zmin = min(zmin, float(flat[:, 2].min())); zmax = max(zmax, float(flat[:, 2].max()))

    merged_tris = np.concatenate(all_tris, axis=0)
    merged_rgba = np.concatenate(all_rgba, axis=0)

    poly = Poly3DCollection(merged_tris, facecolors=merged_rgba, edgecolors="none", antialiased=False)
    ax.add_collection3d(poly)

    cx = 0.5 * (xmin + xmax)
    cy = 0.5 * (ymin + ymax)
    cz = 0.5 * (zmin + zmax)
    span = max(xmax - xmin, ymax - ymin, zmax - zmin) * 0.56

    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span, cy + span)
    ax.set_zlim(cz - span, cz + span)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("X (mm)", fontsize=8)
    ax.set_ylabel("Y (mm)", fontsize=8)
    ax.set_zlabel("Z (mm)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(True, alpha=0.25)


def _plot_shape(ax, shape: Part.Shape, base_color=(0.82, 0.80, 0.76), elev=26, azim=-50, title=""):
    """Plot a shaded FreeCAD solid onto a matplotlib 3D axis."""
    _plot_shapes_merged(ax, [(shape, base_color)], elev=elev, azim=azim, title=title)


def _cutaway_half(shape: Part.Shape, cut_y_neg: bool = True) -> Part.Shape:
    """Slice a shape in half along Y = 0 to reveal internal threads, bores, and channels."""
    bb = shape.BoundBox
    pad = 10.0
    if cut_y_neg:
        box = Part.makeBox(
            bb.XLength + 2 * pad,
            bb.YLength + 2 * pad,
            bb.ZLength + 2 * pad,
            FreeCAD.Vector(bb.XMin - pad, -(bb.YLength + 2 * pad), bb.ZMin - pad),
        )
    else:
        box = Part.makeBox(
            bb.XLength + 2 * pad,
            bb.YLength + 2 * pad,
            bb.ZLength + 2 * pad,
            FreeCAD.Vector(bb.XMin - pad, 0.0, bb.ZMin - pad),
        )
    return shape.cut(box)


def render_base_and_lids():
    base = Part.read(os.path.join(STEP_DIR, "base.step"))
    lid = Part.read(os.path.join(STEP_DIR, "lid_half_print_2x.step"))

    # Lid is exported top-face-down on +Y half:
    # Flip 180 deg around X -> puts top face up at Z=0 on -Y half; translate +BASE_HEIGHT!
    lid_lifted = lid.copy()
    lid_lifted.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    lid_lifted.translate(FreeCAD.Vector(0, 0, BASE_HEIGHT + 36.0))

    # For the closed lid on the +Y half, rotate 180 deg around Y (flips Z AND keeps +Y!)
    lid_closed = lid.copy()
    lid_closed.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), 180.0)
    lid_closed.translate(FreeCAD.Vector(0, 0, BASE_HEIGHT))

    fig = plt.figure(figsize=(15, 5.2), dpi=160)

    ax1 = fig.add_subplot(1, 3, 1, projection="3d")
    _plot_shape(ax1, base, base_color=(0.76, 0.78, 0.80), elev=32, azim=-45,
                title="Base: 6 Screw Bins + Central Hub")

    ax2 = fig.add_subplot(1, 3, 2, projection="3d")
    _plot_shapes_merged(
        ax2,
        [
            (base, (0.76, 0.78, 0.80)),
            (lid_closed, (0.86, 0.82, 0.74)),
            (lid_lifted, (0.92, 0.86, 0.76)),
        ],
        elev=30,
        azim=-35,
        title="Base + Flush Half-Moon Lids (1 Lifted)",
    )

    ax3 = fig.add_subplot(1, 3, 3, projection="3d")
    _plot_shape(ax3, base, base_color=(0.72, 0.75, 0.78), elev=-35, azim=-60,
                title="Base Underside: Cord Channel & Foot Pads")

    plt.tight_layout()
    out_path = os.path.join(PREVIEW_DIR, "01_base_and_lids.png")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [PNG] {out_path}")


def render_shaft_and_connector():
    shaft = Part.read(os.path.join(STEP_DIR, "shaft_segment_print_7x.step"))
    conn = Part.read(os.path.join(STEP_DIR, "top_connector.step"))

    shaft_cut = _cutaway_half(shaft, cut_y_neg=True)
    conn_cut = _cutaway_half(conn, cut_y_neg=True)

    fig = plt.figure(figsize=(15, 5.2), dpi=160)

    ax1 = fig.add_subplot(1, 3, 1, projection="3d")
    _plot_shape(ax1, shaft, base_color=(0.82, 0.80, 0.76), elev=18, azim=-45,
                title="Modular Shaft (215 mm net / 241 mm total)")

    ax2 = fig.add_subplot(1, 3, 2, projection="3d")
    _plot_shape(ax2, shaft_cut, base_color=(0.76, 0.82, 0.86), elev=14, azim=-82,
                title="Shaft Cross-Section (45-deg Threads + 36 mm Bore)")

    ax3 = fig.add_subplot(1, 3, 3, projection="3d")
    _plot_shape(ax3, conn_cut, base_color=(0.85, 0.78, 0.72), elev=20, azim=-72,
                title="Top HAVSRIS Connector (Cross-Section)")

    plt.tight_layout()
    out_path = os.path.join(PREVIEW_DIR, "02_shaft_and_top_connector.png")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [PNG] {out_path}")


def render_fit_test_and_thread_mate():
    male = Part.read(os.path.join(STEP_DIR, "test_thread_male.step"))
    female = Part.read(os.path.join(STEP_DIR, "test_thread_female.step"))
    gauge = Part.read(os.path.join(STEP_DIR, "test_havsris_gauge.step"))

    male_cut = _cutaway_half(male, cut_y_neg=True)
    fem_mated = female.copy()
    fem_mated.translate(FreeCAD.Vector(0, 0, TEST_STUB_BODY_HEIGHT))
    fem_cut = _cutaway_half(fem_mated, cut_y_neg=True)

    fig = plt.figure(figsize=(14, 5.0), dpi=160)

    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    _plot_shapes_merged(
        ax1,
        [
            (male_cut, (0.42, 0.66, 0.88)),
            (fem_cut, (0.92, 0.60, 0.38)),
        ],
        elev=10,
        azim=-86,
        title="Mated M44x5 Thread Cutaway (0.30 mm Gap)",
        lin_def=0.12,
        ang_def=0.20,
    )

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    _plot_shape(ax2, gauge, base_color=(0.78, 0.82, 0.76), elev=42, azim=-40,
                title="HAVSRIS Bore (36 mm) & Socket Gauge (40.5/41.8/43.0)")

    plt.tight_layout()
    out_path = os.path.join(PREVIEW_DIR, "03_fit_test_kit.png")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [PNG] {out_path}")


def main():
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    print("=== Rendering Verification Previews ===")
    render_base_and_lids()
    render_shaft_and_connector()
    render_fit_test_and_thread_mate()
    print("=== Previews Complete ===")


if __name__ in ("__main__", "render_previews"):
    main()
