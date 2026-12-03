"""Thinnest ring section of the fork disc behind the bore (1 Dec): from the bore outward on
the mid plane, at every degree from 100 to 170 round from the front (the slit is at 180).
Usage: ring_section.py [module], e.g. cable_before_lug_fillet for the previous cut."""
import sys, importlib
import numpy as np
K = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "cable")
d = K.build_all(0, 0, mark=False)["fork disc"]
pl = K.fork_plane()
zm = K.FORK_S - K.DISC_T / 2 + K.CLAMP_BOLT_UP
r_bore = K.STEER_D / 2 + K.FORK_BORE_CLEAR
best = None
for deg in np.arange(100, 171, 1.0):
    u = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
    r = r_bore + 0.1
    while r < K.DISC_R + 1 and d.is_inside(pl.from_local_coords((u[0] * r, u[1] * r, zm))):
        r += 0.1
    if best is None or r < best[1]:
        best = (deg, r)
print(f"thinnest section {best[0]:.0f} deg from the front: material out to r {best[1]:.1f}, depth {best[1] - r_bore:.1f} mm")
