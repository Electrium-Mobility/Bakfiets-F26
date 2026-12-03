"""The fork disc's two M6 clamp bolts in place: socket heads and nuts on washers,
both on the open faces of the lug behind the bore (1 Dec). Disc
see-through. views/fork_clamp_bolts.png"""
import numpy as np
import pyvista as pv
import render as R
import cable as K

pv.OFF_SCREEN = True
p0 = K.build_all(0, 0, mark=False)
pl = K.fork_plane()
y_dir = np.array(tuple(pl.y_dir))
zb = K.FORK_S - K.DISC_T / 2 + K.CLAMP_BOLT_UP


def L(x, y, z):
    v = pl.from_local_coords((x, y, z))
    return np.array([v.X, v.Y, v.Z])


p = pv.Plotter(off_screen=True, window_size=(1600, 1000))
p.set_background("white")
p.add_mesh(R.mesh(p0["fork disc"], 0.3), color="#ff9f1c", opacity=0.3)
p.add_mesh(R.mesh(p0["steerer top"], 0.2), color="#2b2b2b")
gold, grey = "#c9a227", "#9e9e9e"
for f in K.CLAMP_BOLT_X:
    f0 = K.CLAMP_FACE_Y
    p.add_mesh(pv.Cylinder(center=L(f, f0 + 1.6 - 20, zb), direction=y_dir, radius=3, height=40), color=gold)      # M6 x 40 shank
    p.add_mesh(pv.Cylinder(center=L(f, f0 + 0.8, zb), direction=y_dir, radius=6, height=1.6), color=grey)            # washer
    p.add_mesh(pv.Cylinder(center=L(f, f0 + 1.6 + 3, zb), direction=y_dir, radius=5, height=6), color=gold)          # socket head
    p.add_mesh(pv.Cylinder(center=L(f, -f0 - 0.8, zb), direction=y_dir, radius=6, height=1.6), color=grey)           # washer
    p.add_mesh(pv.Cylinder(center=L(f, -f0 - 1.6 - 2.5, zb), direction=y_dir, radius=5.77, height=5, resolution=6), color=gold)   # nut
c = L(-41, 0, zb)
p.camera_position = [tuple(c + np.array([-230, 120, 130])), tuple(c), (0, 0, 1)]
p.add_text("Fork disc clamp bolts on the open lug faces",
           position="upper_left", font_size=11, color="black")
p.screenshot("views/fork_clamp_bolts.png")
print("saved")
