"""Labelled picture of the bent rod on the bike now, for docs/steering/README.md, in the
same label style as the cable design record (doc_label.py). Writes views/doc/bent-rod-problem.png."""
import os
import numpy as np
import pyvista as pv
import render as R
from doc_label import shot

pv.OFF_SCREEN = True
os.makedirs("views/doc", exist_ok=True)

p = pv.Plotter(off_screen=True, window_size=(1600, 1000))
p.set_background("white")
for name, m in R.base.items():
    if name == "kickstand":      # exists only in the CAD, the bike has none
        continue
    p.add_mesh(m, smooth_shading=True, **R.STYLE[name])
rod = R.P["f26bakfiets_steering_rod_Default<As_Machined>"]
p.add_mesh(R.mesh(rod, 0.5), color="#d62728", smooth_shading=True)
b1, b2 = np.array([61.8, -90.1, -37.3]), np.array([814.2, -55.0, 374.7])   # the two ball joint centres
p.add_mesh(pv.Line(b1, b2), color="#e6b800", line_width=6)
p.add_mesh(pv.Sphere(radius=9, center=b1), color="#ffd23f")
p.add_mesh(pv.Sphere(radius=9, center=b2), color="#ffd23f")
bend = np.array([575.0, -60.0, -5.0])
p.camera_position = [(500, -2600, 200), (430, -60, 170), (0, 0, 1)]
p.camera.zoom(1.15)
shot(p, "views/doc/bent-rod-problem.png", [
    ([bend], None, "bent rod\nflexes as it turns"),
    ([b1 + (b2 - b1) * 0.45], None, "rod spins\naround this line"),
    ([b1], None, "ball joint\nhandlebar end"),
    ([b2], None, "ball joint\nfork end"),
])
p.close()
print("saved bent-rod-problem")
