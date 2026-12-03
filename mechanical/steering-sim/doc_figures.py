"""Figures for the cable steering design record (docs/steering/cable/README.md):
labelled overviews, labelled parts, assembly steps and exploded GIFs.
Writes views/doc/*.png and *.gif. Run: python doc_figures.py [names...]"""
import os
import sys
import numpy as np
import pyvista as pv
from PIL import Image
import render as R
import render_cable as RC
import cable as K
from current_design import SAVED_BAR, SAVED_FORK
from doc_label import shot

pv.OFF_SCREEN = True
OUT = "views/doc"
os.makedirs(OUT, exist_ok=True)
P0 = K.build_all(0, 0, mark=False)
MESH = {}
for name, shape in P0.items():
    if "housing" in name:
        path = K.housing_path(name.split()[0])
        pts = np.array([[q.X, q.Y, q.Z] for q in (path.position_at(i / 400) for i in range(401))])
        MESH[name] = pv.lines_from_points(pts).tube(radius=K.HOUSING_D / 2, n_sides=24)
    else:
        MESH[name] = R.mesh(shape, 0.3)
FPL = K.fork_plane()
E = K.ends()
UP_F = -K.FORK_DIR
UP_B = -K.BAR_DIR
Y_F = np.array(tuple(FPL.y_dir))
ZB = K.FORK_S - K.DISC_T / 2 + K.CLAMP_BOLT_UP          # fork disc clamp bolt height
GOLD, GREY = "#c9a227", "#9e9e9e"


def L(x, y, z):
    v = FPL.from_local_coords((x, y, z))
    return np.array([v.X, v.Y, v.Z])


def bike_meshes(skip=()):
    out = {}
    for name, m in RC.bike.items():
        if name in skip:
            continue
        m = m.copy()
        if name == "bars":
            m.rotate_vector(K.BAR_DIR, -SAVED_BAR, point=K.BAR_POINT, inplace=True)
        if name in ("wheel", "fork"):
            m.rotate_vector(K.FORK_DIR, -SAVED_FORK, point=K.FORK_POINT, inplace=True)
        if name == "fork":
            m = m.clip(normal=tuple(UP_F), origin=tuple(K.FORK_POINT + UP_F * K.HEAD_TOP))
        out[name] = m
    return out


BIKE = bike_meshes()


def fork_bolts():
    """Clamp bolts, washers and nuts of the fork disc, as meshes."""
    out = []
    for f in K.CLAMP_BOLT_X:
        f0 = K.CLAMP_FACE_Y
        out.append(pv.Cylinder(center=L(f, f0 + 1.6 - 20, ZB), direction=Y_F, radius=3, height=40))
        out.append(pv.Cylinder(center=L(f, f0 + 0.8, ZB), direction=Y_F, radius=6, height=1.6))
        out.append(pv.Cylinder(center=L(f, f0 + 1.6 + 3, ZB), direction=Y_F, radius=5, height=6))
        out.append(pv.Cylinder(center=L(f, -f0 - 0.8, ZB), direction=Y_F, radius=6, height=1.6))
        out.append(pv.Cylinder(center=L(f, -f0 - 1.6 - 2.5, ZB), direction=Y_F, radius=5.77, height=5, resolution=6))
    return out


def fork_bracket_bolts():
    """The two M6 x 25 bolts across the fork bracket split: (heads and washers on the back cap
    side, nuts and washers on the front half side), as two lists of meshes. Stack: 14 mm of
    lugs, 1.5 mm gap, two 1.6 mm washers, 5 mm nut, so 25 mm leaves about 3 mm past the nut."""
    X_F = np.array(tuple(FPL.x_dir))
    z = K.FORK_BASE_BOTTOM + 9
    heads, nuts = [], []
    for s in (1, -1):
        y = s * K.FORK_BOLT_Y
        heads.append(pv.Cylinder(center=L(-K.FORK_LUG_X - 1.6 + 25 / 2, y, z), direction=X_F, radius=3, height=25))
        heads.append(pv.Cylinder(center=L(-K.FORK_LUG_X - 0.8, y, z), direction=X_F, radius=6, height=1.6))
        heads.append(pv.Cylinder(center=L(-K.FORK_LUG_X - 1.6 - 3, y, z), direction=X_F, radius=5, height=6))
        nuts.append(pv.Cylinder(center=L(K.FORK_LUG_X + 0.8, y, z), direction=X_F, radius=6, height=1.6))
        nuts.append(pv.Cylinder(center=L(K.FORK_LUG_X + 1.6 + 2.5, y, z), direction=X_F, radius=5.77, height=5, resolution=6))
    return heads, nuts


def bar_bolts():
    out = []
    for c in K.bar_bolt_centres():
        bottom = c - UP_B * (K.BAR_DISC_T / 2)
        top = c + UP_B * ((K.ARM_BOTTOM_Z + 3.4 - c[2]) / UP_B[2])
        out.append(pv.Cylinder(center=(bottom + top) / 2, direction=UP_B, radius=3, height=np.linalg.norm(top - bottom) + 6))
        out.append(pv.Cylinder(center=bottom - UP_B * 3, direction=UP_B, radius=5, height=6))
        out.append(pv.Cylinder(center=top + UP_B * 2.5, direction=UP_B, radius=5.77, height=5, resolution=6))
    return out


def colour(name):
    return RC.colour(name)


def plotter(size=(1600, 1000)):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    return p


def add_bike(p, skip=(), opacity=1.0):
    for name, m in BIKE.items():
        if name in skip:
            continue
        kw = dict(R.STYLE[name])
        if opacity < 1:
            kw["opacity"] = min(kw.get("opacity", 1.0), opacity)
        p.add_mesh(m, smooth_shading=True, **kw)


def add_parts(p, names, offsets=None, opacity=1.0):
    offsets = offsets or {}
    for name in names:
        m = MESH[name].copy()
        if name in offsets:
            m.translate(offsets[name], inplace=True)
        p.add_mesh(m, smooth_shading=True, color=colour(name), opacity=opacity)


ALL = list(P0)
FORK_PARTS = [n for n in ALL if "fork" in n or n in ("top cup", "steerer top")]
BAR_PARTS = [n for n in ALL if "bar" in n]


# Labelled overviews, end views and parts moved to doc_views.py (auto label placement, several angles).


# ---------- assembly ----------
def stills_grid(frames, path, cols=3):
    ims = [Image.open(f) for f in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    g = Image.new("RGB", (w * cols, h * rows), "white")
    for i, im in enumerate(ims):
        g.paste(im, ((i % cols) * w, (i // cols) * h))
    g.save(path)


FORK_CAM_C = L(30, 0, 80)
FORK_CAM = [tuple(FORK_CAM_C + np.array([220, -300, 210])), tuple(FORK_CAM_C), (0, 0, 1)]
BAR_CAM = [(320, -300, -130), (40, -10, -55), (0, 0, 1)]
# The exploded GIFs need room for the parts sliding in, so their cameras stand further back.
FORK_EXPLODE_CAM = [tuple(FORK_CAM_C + UP_F * 40 + np.array([220, -300, 210]) * 1.9), tuple(FORK_CAM_C + UP_F * 40), (0, 0, 1)]
BAR_EXPLODE_CAM = [tuple(np.array([40, -10, -50]) + np.array([280, -290, -40]) * 1.9), (40, -10, -50), (0, 0, 1)]


def fork_steps():
    """Assembly of the fork end, one picture per step."""
    stub = MESH["steerer top"]
    steps = [
        ("1  collar off\nsteerer stub showing", ["top cup"], False, False, False),
        ("2  fork disc on\nstop tab forward", ["top cup", "fork disc"], False, False, False),
        ("3  top cap on\nset headset play", ["top cup", "fork disc", "steerer top"], False, False, False),
        ("4  clamp bolts\nfrom the rim", ["top cup", "fork disc", "steerer top"], True, False, False),
        ("5  fork bracket halves\nbolted round the head tube", ["top cup", "fork disc", "steerer top", "fork bracket"], True, False, False),
        ("6  cables\nhousings and stops", FORK_PARTS, True, True, False),
    ]
    files = []
    for i, (text, names, bolts, cables, _) in enumerate(steps):
        p = plotter((900, 650))
        add_bike(p, skip=("box", "kickstand"))
        names = list(names)
        if i == 0:
            m = stub.copy().clip(normal=tuple(UP_F), origin=tuple(K.FORK_POINT + UP_F * (K.FORK_TOP - 1)))
            p.add_mesh(m, color="#2b2b2b")
        shown = [n for n in names if n != "steerer top" or i > 0]
        if i == 3:      # see-through disc, so the clamp bolts show
            add_parts(p, [n for n in shown if n != "fork disc"])
            add_parts(p, ["fork disc"], opacity=0.4)
        else:
            add_parts(p, shown)
        if bolts:
            for b in fork_bolts():
                p.add_mesh(b, color=GOLD)
        if i >= 4:      # the two bolts across the fork bracket split
            heads, nuts = fork_bracket_bolts()
            for b in heads + nuts:
                p.add_mesh(b, color=GOLD)
        if cables:
            add_parts(p, [n for n in ALL if ("fork" in n and ("cable" in n or "stop" in n or "nipple" in n)) or "housing" in n])
        p.camera_position = FORK_CAM
        f = f"{OUT}/fork-step-{i + 1}.png"
        tg = ([L(-34, -48.5, ZB), L(-48, -35.5, ZB)] if i == 3 else
              [L(K.FORK_LUG_X + 4, -K.FORK_BOLT_Y, K.FORK_BASE_BOTTOM + 9)] if i == 4 else [])
        shot(p, f, [(tg, (0.24, 0.10), text)], fs=30)
        p.close()
        files.append(f)
    stills_grid(files, f"{OUT}/fork-assembly.png")


def bar_steps():
    holes = [c + UP_B * (K.ARM_BOTTOM_Z - 0.3 - c[2]) / UP_B[2] for c in K.bar_bolt_centres()]   # underside of the arm
    marks = [pv.Sphere(radius=4.5, center=h) for h in holes]
    steps = [
        ("1  drill the arm\ntwo 6.5 mm holes", [], False, True),
        ("2  handlebar disc\nbolted under the arm", ["bar disc", "bar spacers"], True, False),
        ("3  handlebar bracket\nclamp on the main tube", ["bar disc", "bar spacers", "bar bracket"], True, False),
        ("4  cables\ninto the stop plate", [n for n in ALL if "bar" in n] + ["left housing", "right housing"], True, False),
    ]
    files = []
    for i, (text, names, bolts, mark) in enumerate(steps):
        p = plotter((900, 650))
        add_bike(p, skip=("box",))
        add_parts(p, names)
        if bolts:
            for b in bar_bolts():
                p.add_mesh(b, color=GOLD)
        if mark:
            for s in marks:
                p.add_mesh(s, color="#e6007e")
        p.camera_position = BAR_CAM
        f = f"{OUT}/bar-step-{i + 1}.png"
        shot(p, f, [(holes if i == 0 else [], (0.24, 0.10), text)], fs=30)
        p.close()
        files.append(f)
    stills_grid(files, f"{OUT}/handlebar-assembly.png", cols=2)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def exploded_gif(path, cam, skip, groups, hold=10, frames_per=14, size=(1000, 700)):
    """groups: list of (list of (mesh, colour), offset vector); groups slide in one after another."""
    p = pv.Plotter(off_screen=True, window_size=size)
    p.open_gif(path, fps=14)
    total = len(groups) * frames_per + hold
    for k in range(total):
        p.clear_actors()        # clear() also drops the lights, which leaves every part flat
        p.set_background("white")
        add_bike(p, skip=skip)
        for g, (items, off) in enumerate(groups):
            t = ease((k - g * frames_per) / frames_per)
            for m, col in items:
                mm = m.copy()
                mm.translate(np.asarray(off) * (1 - t), inplace=True)
                p.add_mesh(mm, color=col, smooth_shading=True)
        p.camera_position = cam
        p.write_frame()
    p.close()


def fork_exploded():
    fb = fork_bolts()
    X_F = np.array(tuple(FPL.x_dir))
    # the two pieces of the fork bracket mesh: split at local x = 0, the steering axis
    br = MESH["fork bracket"]
    front = br.clip(normal=tuple(X_F), origin=tuple(K.FORK_POINT), invert=False)
    back = br.clip(normal=tuple(X_F), origin=tuple(K.FORK_POINT), invert=True)
    heads, nuts = fork_bracket_bolts()
    groups = [
        ([(MESH["top cup"], colour("top cup"))], np.zeros(3)),
        ([(MESH["fork disc"], colour("fork disc"))], UP_F * 120),
        ([(MESH["steerer top"], colour("steerer top"))], UP_F * 170),
        ([(b, GOLD) for b in fb[0::4] + fb[1::4] + fb[2::4]], Y_F * 90),
        ([(b, GOLD) for b in fb[3::4]], -Y_F * 90),
        # 30 Nov: the fork bracket is two pieces split through the steering axis, so the front
        # half comes in from the front and the back cap from behind, then two bolts close it.
        ([(front, colour("fork bracket"))], X_F * 150),
        ([(back, colour("fork bracket"))], -X_F * 120),
        ([(b, GOLD) for b in heads], -X_F * 80),
        ([(b, GOLD) for b in nuts], X_F * 60),
    ]
    exploded_gif(f"{OUT}/fork-exploded.gif", FORK_EXPLODE_CAM, ("box", "kickstand"), groups)


def bar_exploded():
    bb = bar_bolts()
    # The handlebar bracket prints as two pieces split at z = 0 (export_prints.py): the lower
    # half comes up from below the main tube and the cap comes down onto it, joined by two
    # vertical M6 x 20 bolts through the lugs. A closed ring could not go on sideways.
    br = MESH["bar bracket"]
    lower = br.clip(normal=(0, 0, 1), origin=(0, 0, 0), invert=True)
    cap = br.clip(normal=(0, 0, 1), origin=(0, 0, 0), invert=False)
    x1 = min(E["left"]["bar_stop"][0], E["right"]["bar_stop"][0])
    xm = x1 - K.BAR_BRACKET_T / 2
    heads, nuts = [], []
    for s in (1, -1):
        heads.append(pv.Cylinder(center=(xm, s * K.BAR_BOLT_Y, -1), direction=(0, 0, 1), radius=3, height=20))
        heads.append(pv.Cylinder(center=(xm, s * K.BAR_BOLT_Y, 7), direction=(0, 0, 1), radius=5, height=6))
        nuts.append(pv.Cylinder(center=(xm, s * K.BAR_BOLT_Y, -6.5), direction=(0, 0, 1), radius=5.77, height=5, resolution=6))
    groups = [
        ([(MESH["bar disc"], colour("bar disc")), (MESH["bar spacers"], colour("bar spacers"))], -UP_B * 110),
        ([(b, GOLD) for b in bb[0::3] + bb[1::3]], -UP_B * 140),
        ([(b, GOLD) for b in bb[2::3]], UP_B * 60),
        ([(lower, colour("bar bracket"))], np.array([0, 0, -80])),
        ([(cap, colour("bar bracket"))], np.array([0, 0, 60])),
        ([(h, GOLD) for h in heads], np.array([0, 0, 90])),
        ([(n, GOLD) for n in nuts], np.array([0, 0, -60])),
    ]
    exploded_gif(f"{OUT}/handlebar-exploded.gif", BAR_EXPLODE_CAM, ("box",), groups)


JOBS = {"fork_steps": fork_steps, "bar_steps": bar_steps,
        "fork_exploded": fork_exploded, "bar_exploded": bar_exploded}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(JOBS):
        JOBS[n]()
        print("saved", n, flush=True)
