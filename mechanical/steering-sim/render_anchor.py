"""Close-ups of the cable anchors: each disc drawn see-through, with its cables and nipples."""
import numpy as np
import pyvista as pv
import cable as K
from render import mesh

pv.OFF_SCREEN = True
p0 = K.build_all(0, 0, mark=False)
for end, centre, up in (("bar", K.BAR_DISC, -K.BAR_DIR), ("fork", K.FORK_DISC, -K.FORK_DIR)):
    for view, eye in (("top", centre + up * 260 + np.array([0, 0, 0.01]) + K.in_plane(K.X, up) * 1),
                      ("angled", centre + up * 160 + K.in_plane(K.X, up) * 120 - K.in_plane(K.Y, up) * 140)):
        p = pv.Plotter(off_screen=True, window_size=(1100, 900))
        p.set_background("white")
        p.add_mesh(mesh(p0[f"{end} disc"], 0.2), color="#ff9f1c", opacity=0.35, smooth_shading=True)
        for which in ("left", "right"):
            p.add_mesh(mesh(p0[f"{which} nipple, {end}"], 0.1), color="#c0c0c0", smooth_shading=True)
            for part in (f"{which} anchor cable, {end}", f"{which} cable, {end}"):
                p.add_mesh(mesh(p0[part], 0.1), color="#111111")
            # the wrapped cable in the groove, from the exit point round to the anchor slot
            a = K.anchors(end)[which]
            c, k = (K.BAR_DISC, K.BAR_DIR) if end == "bar" else (K.FORK_DISC, K.FORK_DIR)
            t = K.ends()[which][f"{end}_tangent"]
            pts = np.array([K.rotate(t, c, k, a["wrap_sign"] * ang) for ang in np.linspace(0, K.ANCHOR_DEG, 60)])
            p.add_mesh(pv.lines_from_points(pts).tube(radius=K.CABLE_D / 2), color="#111111")
        p.add_text(f"{end} disc, straight ahead: {view}", position="upper_left", font_size=13, color="black")
        p.camera_position = [tuple(eye), tuple(centre), tuple(K.in_plane(K.X, up))]
        p.screenshot(f"views/anchor_{end}_{view}.png")
        p.close()
        print("saved", end, view)
