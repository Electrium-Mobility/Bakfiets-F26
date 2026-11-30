"""How the handlebar disc hangs under the handlebar arm: two M6 bolts (drawn gold, heads
under the disc, nuts on top of the arm) through the disc, the washers and the arm.
Two views, views/bar_mount_side.png and views/bar_mount_below.png."""
import numpy as np
import pyvista as pv
import render as R
import cable as K
from current_design import SAVED_BAR

pv.OFF_SCREEN = True
p0 = K.build_all(0, 0, mark=False)
up = -K.BAR_DIR
GOLD = "#c9a227"


def scene(p, disc_opacity):
    for name in ("frame", "bars"):
        m = R.base[name].copy()
        if name == "bars":
            m.rotate_vector(K.BAR_DIR, -SAVED_BAR, point=K.BAR_POINT, inplace=True)
        p.add_mesh(m, smooth_shading=True, **R.STYLE[name])
    p.add_mesh(R.mesh(p0["bar disc"], 0.3), color="#ff9f1c", opacity=disc_opacity)
    p.add_mesh(R.mesh(p0["bar spacers"], 0.2), color="#7f7f7f")
    p.add_mesh(R.mesh(p0["bar bracket"], 0.3), color="#d62728")
    for c in K.bar_bolt_centres():
        bottom = c - up * (K.BAR_DISC_T / 2)
        top_of_arm = c + up * ((K.ARM_BOTTOM_Z + 3.4 - c[2]) / up[2])      # arm is 3.4 thick in the CAD (z -61.2 to -57.8)
        p.add_mesh(pv.Cylinder(center=(bottom + top_of_arm) / 2, direction=up, radius=3.0,
                               height=np.linalg.norm(top_of_arm - bottom) + 6), color=GOLD)
        p.add_mesh(pv.Cylinder(center=bottom - up * 2.5, direction=up, radius=5.0, height=6), color=GOLD)      # head
        p.add_mesh(pv.Cylinder(center=top_of_arm + up * 2, direction=up, radius=5.77, height=5, resolution=6), color=GOLD)   # nut


c0 = K.BAR_DISC + np.array([0, -30, 0])
for name, cam, op, text in (
        ("side", [tuple(c0 + [60, -260, 40]), tuple(c0), (0, 0, 1)], 1.0,
         "Handlebar disc under the arm: two M6 bolts, washers between disc and arm, nuts on top"),
        ("below", [tuple(c0 + [140, -120, -260]), tuple(c0), (0, 0, 1)], 1.0,
         "From below: the two bolt heads on the disc, on the arm's centreline")):
    p = pv.Plotter(off_screen=True, window_size=(1600, 1000))
    p.set_background("white")
    scene(p, op)
    p.camera_position = cam
    p.add_text(text, position="upper_left", font_size=12, color="black")
    p.screenshot(f"views/bar_mount_{name}.png")
    p.close()
    print("saved", name)
