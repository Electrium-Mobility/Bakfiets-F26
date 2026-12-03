"""Dimensioned drawings of the printed parts, drawn to scale from the parts as they lie on
the print bed: a plan view (looking down on the bed) and a side view, with the sizes that
matter. Writes views/doc/drawing-<part>.png."""
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import Plane, Box, Location, Vector
import render as R
import cable as K

OUT = "views/doc"
p0 = K.build_all(0, 0, mark=False)
FONT = dict(family="serif", style="italic", fontsize=10)


def placed(shape, pl):
    """The part in its print frame, as export_prints.py lays it, and a function taking
    bike coordinates to that frame."""
    local = pl.to_local_coords(shape)
    bb = local.bounding_box()
    off = np.array([-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z])

    def to(pt):
        v = pl.to_local_coords(Vector(*[float(c) for c in pt]))
        return np.array([v.X, v.Y, v.Z]) + off
    return local.moved(Location(tuple(off))), to


def edges(shape):
    m = R.mesh(shape, 0.15)
    return m.extract_feature_edges(feature_angle=35, boundary_edges=True, non_manifold_edges=False, manifold_edges=False)


def draw(ax, e, axes):
    pts = e.points
    lines = e.lines.reshape(-1, 3)[:, 1:]
    for a, b in lines:
        ax.plot(pts[[a, b], axes[0]], pts[[a, b], axes[1]], color="black", lw=0.6)
    ax.set_aspect("equal")
    ax.axis("off")


def dim(ax, p, q, text, off=(0, 0), side=1):
    """Dimension line from p to q (2D), set off by off, text beside the middle."""
    p, q, off = np.array(p, float), np.array(q, float), np.array(off, float)
    a, b = p + off, q + off
    ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1f4e8c"))
    if np.linalg.norm(off) > 0:
        for s, t in ((p, a), (q, b)):
            ax.plot([s[0], t[0]], [s[1], t[1]], color="#1f4e8c", lw=0.5)
    mid = (a + b) / 2
    ax.text(mid[0], mid[1], text, color="#1f4e8c", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"), **FONT)


def leader(ax, tip, at, text):
    ax.annotate(text, xy=tip, xytext=at, color="#1f4e8c", ha="center", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.8, color="#1f4e8c"),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"), **FONT)


def sheet(name, title, shape, plan_axes=(0, 1), side_axes=(0, 2), annotate=None, figsize=(12, 6.5)):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=figsize, gridspec_kw=dict(width_ratios=(1.25, 1)))
    e = edges(shape)
    draw(a1, e, plan_axes)
    draw(a2, e, side_axes)
    a1.set_title("plan as it lies on the bed", **FONT)
    a2.set_title("side with the print bed at the bottom", **FONT)
    if annotate:
        annotate(a1, a2)
    fig.suptitle(f"{title}   (mm)", family="serif", style="italic", fontsize=13)
    fig.tight_layout()
    fig.savefig(f"{OUT}/drawing-{name}.png", dpi=140, facecolor="white")
    plt.close(fig)
    print("saved", name)


# fork disc: lies top face down
fpl = K.fork_plane()
fork_pl = Plane(origin=tuple(K.FORK_DISC), x_dir=tuple(K.in_plane(K.X, K.FORK_DIR)), z_dir=tuple(K.FORK_DIR))
fd, to_fd = placed(p0["fork disc"], fork_pl)
fc = to_fd(K.FORK_DISC)[:2]
fa = to_fd(K.anchors("fork")["left"]["H"])[:2]


def ann_fork_disc(a1, a2):
    r = K.DISC_R
    dim(a1, fc + [-r, 0], fc + [r, 0], "Ø120", off=(0, -r - 12))
    leader(a1, fc + [K.STEER_D / 2 + 0.2, 0], fc + [20, 30], "bore Ø29.0\nsteerer 28.6 is a guess")
    leader(a1, fa + [8 * 0.7, 8 * 0.7], fa + [28, 22], "anchor hole Ø16\n46 from the centre")
    tip = to_fd(fpl.from_local_coords((K.STOP_TAB_R - 1, 0, K.FORK_TOP - 1)))[:2]
    leader(a1, tip, tip + [10, 30], "stop tab\nreaches 65")
    slit = to_fd(fpl.from_local_coords((-45, 0, K.FORK_TOP)))[:2]
    leader(a1, slit, slit + [-5, -38], "slit 3 wide")
    dim(a2, (fc[0] - r, 0), (fc[0] - r, 20), "20", off=(-10, 0))
    dim(a2, (fc[0] + r, 0), (fc[0] + r, 3), "cap 3", off=(14, 0))


sheet("fork-disc", "Fork disc", fd, annotate=ann_fork_disc)

# handlebar disc: lies bottom face down
bar_pl = Plane(origin=tuple(K.BAR_DISC), z_dir=tuple(-K.BAR_DIR))
bd, to_bd = placed(p0["bar disc"], bar_pl)
bc = to_bd(K.BAR_DISC)[:2]
bolts = [to_bd(c)[:2] for c in K.bar_bolt_centres()]
ba = to_bd(K.anchors("bar")["left"]["H"])[:2]


def ann_bar_disc(a1, a2):
    r = K.DISC_R
    dim(a1, bc + [-r, 0], bc + [r, 0], "Ø120", off=(0, -r - 12))
    leader(a1, bc + [17.5 * 0.7, 17.5 * 0.7], bc + [30, 40], "centre hole Ø35")
    for k, (b, d) in enumerate(zip(bolts, (25, 45))):
        leader(a1, b + [3.2, 0], b + [34, 0], f"Ø6.4 for M6\n{d} from the centre")
    leader(a1, ba, ba + [30, -10], "anchor hole Ø16")
    dim(a2, (bc[0] - r, 0), (bc[0] - r, K.BAR_DISC_T), "15", off=(-10, 0))


sheet("handlebar-disc", "Handlebar disc", bd, annotate=ann_bar_disc)

# fork bracket: lies on its bottom face, steering axis up
up_pl = Plane(origin=tuple(K.FORK_POINT), x_dir=fpl.x_dir, z_dir=fpl.z_dir)
fb, to_fb = placed(p0["fork bracket"], up_pl)


def ann_fork_bracket(a1, a2):
    o = to_fb(K.FORK_POINT)                     # steering axis, in the print frame
    z0 = to_fb(fpl.from_local_coords((0, 0, 42)))[2]
    ox = o[0]
    leader(a1, (ox + K.HEAD_TUBE_R * 0.7, o[1] + K.HEAD_TUBE_R * 0.7), (ox, o[1]), f"bore Ø{2 * (K.HEAD_TUBE_R + K.FORK_BORE_GROW):.1f}\nhead tube")
    leader(a1, (ox + 47, o[1] + 47), (ox + 100, o[1] + 62), "stop block\nthe disc tab lands here")
    leader(a1, (ox + 28, o[1] - 36), (ox + 30, o[1] - 75), "notch\nroom for the nut")
    dim(a1, (ox + 68, o[1] - 45), (ox + 68, o[1] + 45), "90 between\nthe uprights", off=(14, 0))
    dim(a1, (ox + 46, o[1] - 50), (ox + 68, o[1] - 50), "22", off=(0, -8))
    # 30 Nov: the ring splits through the steering axis, closed by two M6 x 25 across side lugs
    a1.plot([ox, ox], [o[1] - 45, o[1] + 45], color="#1f4e8c", lw=0.9, ls="--")
    leader(a1, (ox - K.FORK_LUG_X, o[1] + K.FORK_BOLT_Y), (ox - 40, o[1] + 52), "two M6 x 25\nacross the split")
    leader(a1, (ox, o[1] - 42), (ox - 40, o[1] - 55), "split 1.5 wide\nback cap prints apart")
    # side view axes are (y, z): o[1] is the steering axis, the uprights stand at y +/-45 to 50
    y0 = o[1]
    dim(a2, (y0 + 50, 0), (y0 + 50, K.FINGER_TOP - 42), f"{K.FINGER_TOP - 42:.0f}", off=(10, 0))
    dim(a2, (y0 - 50, 0), (y0 - 50, K.FORK_BASE_TOP - 42), "base 14", off=(-14, 0))
    leader(a2, (y0 + 20, 18), (y0, 36), "ring 18 tall")


sheet("fork-bracket", "Fork bracket front half and back cap", fb, plan_axes=(0, 1), side_axes=(1, 2), annotate=ann_fork_bracket)

# handlebar bracket: the whole part, laid on its side face (both halves print this way)
side_pl = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))
hb, to_hb = placed(p0["bar bracket"], side_pl)


def ann_bar_bracket(a1, a2):
    x1 = min(K.ends()["left"]["bar_stop"][0], K.ends()["right"]["bar_stop"][0])
    c = to_hb((x1, 0, 0))
    lc = to_hb(K.ends()["left"]["bar_stop"]); rc = to_hb(K.ends()["right"]["bar_stop"])
    dim(a1, (c[0] - 63, rc[1] - 8), (c[0] + 63, rc[1] - 8), "126", off=(0, -12))
    dim(a1, (rc[0], rc[1]), (lc[0], lc[1]), f"cable holes {abs(lc[0] - rc[0]):.0f} apart", off=(0, -4))
    leader(a1, (c[0] + K.MAIN_TUBE_R * 0.7, c[1] + K.MAIN_TUBE_R * 0.7), (c[0] + 45, c[1] + 25), "bore Ø44.4\nmain tube")
    dim(a1, (c[0] - 31, c[1] + 6), (c[0] + 31, c[1] + 6), "M6 bolts 62 apart", off=(0, 20))
    # export_prints.py splits the bracket at bike z = 0, through the clamp ring and both lugs
    s0, s1 = to_hb((x1 - 5, 40, 0)), to_hb((x1 - 5, -40, 0))
    a1.plot([s0[0], s1[0]], [s0[1], s1[1]], color="#1f4e8c", lw=0.9, ls="--")
    tip = to_hb((x1 - 5, 38, 0))
    leader(a1, tip[:2], tip[:2] + [-14 if tip[0] < c[0] else 14, -22], "split here\ncap prints apart")
    dim(a2, (c[0] - 63, 0), (c[0] - 63, 10), "10", off=(-10, 0))


sheet("handlebar-bracket", "Handlebar bracket lower half and cap", hb, plan_axes=(0, 1), side_axes=(0, 2), annotate=ann_bar_bracket)
