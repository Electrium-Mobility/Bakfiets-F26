"""Cross-section of both disc rims as they lie on the print bed, to show the groove shape:
square wall below, 45 deg wall above, so nothing hangs. views/groove_section.png"""
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, name in zip(axes, ("handlebar disc", "fork disc")):
    m = pv.read(f"step/print/{name}.stl")
    b = m.bounds
    cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
    # cut along a radius at 90 deg round from the stop tab and anchors' side, through the rim
    sl = m.slice(normal=(1, 0, 0), origin=(cx, cy, 0))
    pts = sl.points
    for c in range(sl.n_cells):
        ids = sl.get_cell(c).point_ids
        seg = pts[ids]
        y = seg[:, 1] - cy
        if np.all(y > 45):
            ax.plot(y, seg[:, 2], "k-", lw=1.2)
    ax.axhline(0, color="#888888", lw=3)
    ax.set_xlim(50, 62)
    ax.set_ylim(-1, 21)
    ax.set_aspect("equal")
    ax.set_xlabel("distance from the disc centre (mm)")
    ax.set_title(f"{name}, rim section as printed", family="serif", style="italic")
    ax.text(50.5, -0.8, "print bed", fontsize=9, color="#555555")
axes[0].set_ylabel("height above the bed (mm)")
fig.tight_layout()
fig.savefig("views/groove_section.png", dpi=130, facecolor="white")
print("saved")
