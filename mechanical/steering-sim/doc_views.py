"""Labelled pictures for the cable steering design record, several angles of everything,
and a GIF of the whole mechanism on its own. Labels place themselves (doc_label.py): at most
four a picture, no commas, colons or semicolons, arrows never cross.
Run: python doc_views.py [names...]   writes views/doc/."""
import sys
import numpy as np
import pyvista as pv
import cable as K
from doc_label import shot
from doc_figures import (OUT, MESH, P0, FPL, E, UP_F, UP_B, Y_F, ZB, GOLD, L, ALL,
                         plotter, add_bike, add_parts, colour, fork_bolts, bar_bolts, fork_bracket_bolts)


def all_fork_bolts():
    """Fork disc clamp bolts plus the two bolts across the fork bracket split."""
    heads, nuts = fork_bracket_bolts()
    return fork_bolts() + heads + nuts

X_F = np.array(tuple(FPL.x_dir))
SIDE_B = K.in_plane(K.Y, UP_B)
FWD_B = K.in_plane(K.X, UP_B)
X1 = min(E["left"]["bar_stop"][0], E["right"]["bar_stop"][0])      # front face of the handlebar bracket
XM = X1 - K.BAR_BRACKET_T / 2


def rim(r, deg, z):
    """Point on the fork disc at radius r, deg round from local x, z up the axis."""
    t = np.radians(deg)
    return L(r * np.cos(t), r * np.sin(t), z)


def cam(c, eye_dir, dist, up):
    c = np.asarray(c, float)
    d = np.asarray(eye_dir, float)
    return [tuple(c + d / np.linalg.norm(d) * dist), tuple(c), tuple(up)]


def part_view(name, path, camera, labels, extra=()):
    p = plotter((1400, 1000))
    p.add_mesh(MESH[name], color=colour(name), smooth_shading=True)
    for m, col in extra:
        p.add_mesh(m, color=col, smooth_shading=True)
    p.camera_position = camera
    shot(p, f"{OUT}/{path}.png", labels)
    p.close()


def bike_view(path, camera, labels, skip=(), bolts=None):
    p = plotter()
    add_bike(p, skip=skip)
    add_parts(p, ALL)
    for b in bolts or []:
        p.add_mesh(b, color=GOLD)
    p.camera_position = camera
    shot(p, f"{OUT}/{path}.png", labels)
    p.close()


# ---------- the whole steering on the bike ----------
def overview():
    import render_cable as RC
    bike_view("overview", RC.CAMS["whole_front_right"], [
        ([L(30, 0, K.FORK_TOP)], None, "fork disc"),
        ([L(57, -47, 95)], None, "fork bracket"),
        ([K.BAR_DISC + np.array([30, -20, -6])], None, "handlebar disc"),
        ([np.array([X1, -40, -70])], None, "handlebar bracket"),
    ])
    bike_view("overview-side", RC.CAMS["whole_side"], [
        ([np.array(tuple(K.housing_path("right").position_at(0.5)))], None, "cable housings\nunder the main tube"),
        ([L(0, -60, K.FORK_S)], None, "fork end"),
        ([K.BAR_DISC - SIDE_B * 60], None, "handlebar end"),
    ])


def fork_end():
    c = L(40, 0, 80)
    bike_view("fork-end", [tuple(c + np.array([200, -330, 170])), tuple(c), (0, 0, 1)], [
        ([L(-25, -45, K.FORK_TOP)], None, "fork disc\nclamps the steerer"),
        ([L(0, 0, K.FORK_TOP + 4)], None, "top cap\nheadset preload"),
        ([L(63, 0, K.FORK_TOP - 1)], None, "stop tab"),
        ([L(60, -50, 92)], None, "upright\nholds a cable stop"),
    ], bolts=all_fork_bolts())
    c = L(0, 0, 70)
    bike_view("fork-end-back", cam(c, -X_F * 1.0 + Y_F * 1.2 + UP_F * 0.7, 420, (0, 0, 1)), [
        ([L(-5, K.HEAD_TUBE_R + K.CLAMP_T, 50)], None, "clamp ring in two halves\non the head tube"),
        ([rim(60, 180 - np.degrees(np.arccos(34 / 60)), ZB), rim(60, 180 - np.degrees(np.arccos(48 / 60)), ZB)], None, "clamp bolts\nfrom the rim"),
        ([E["left"]["fork_stop"] + E["left"]["fork_dir"] * 6], None, "cable stop"),
    ], bolts=all_fork_bolts())


def bar_end():
    bike_view("handlebar-end", [(300, -330, -120), (40, -10, -55), (0, 0, 1)], [
        ([K.BAR_DISC + np.array([10, -55, -2])], None, "handlebar disc"),
        ([np.array([0.8, -80, -59.5])], None, "handlebar arm\nturns with the bars"),
        ([c + UP_B * ((K.ARM_BOTTOM_Z + 6 - c[2]) / UP_B[2]) for c in K.bar_bolt_centres()], None, "two M6 bolts\nthrough the arm"),
    ], skip=("box",), bolts=bar_bolts())
    bike_view("handlebar-end-front", [(330, 260, -150), (45, 0, -55), (0, 0, 1)], [
        ([np.array([X1, 30, -75])], None, "stop plate"),
        ([E["left"]["bar_stop"] + E["left"]["bar_dir"] * 12], None, "barrel adjuster\nand ferrule"),
        ([np.array([X1, 22, -18])], None, "clamp on\nthe main tube"),
    ], skip=("box",), bolts=bar_bolts())


# ---------- parts on their own, two or three angles each ----------
def part_fork_disc():
    a = K.anchors("fork")
    c = L(0, 0, K.FORK_S)
    part_view("fork disc", "part-fork-disc-top", cam(c, UP_F * 170 - X_F * 140 - Y_F * 150, 280, UP_F), [
        ([L(14.6, 0, K.FORK_TOP)], None, "bore\nclamps the steerer"),
        ([L(62, 0, K.FORK_TOP - 1)], None, "stop tab"),
        ([L(-52, 0, K.FORK_TOP)], None, "slit"),
        ([a["right"]["H"] + UP_F * 9], None, "cable anchor hole"),
    ])
    hx = [np.degrees(np.arccos(x / 60)) for x in K.CLAMP_BOLT_X]          # where the bolts meet the rim
    part_view("fork disc", "part-fork-disc-left", cam(c, Y_F * 1.0 + UP_F * 0.35 - X_F * 0.25, 300, UP_F), [
        ([L(x, K.CLAMP_FACE_Y, ZB) for x in K.CLAMP_BOLT_X], None, "bolt heads\nsit on this face"),
        ([rim(58.4, 55, K.FORK_S + 3.3)], None, "upper groove\nleft cable"),
        ([rim(58.4, 75, K.FORK_S - 3.3)], None, "lower groove\nright cable"),
        ([L(64, 0, K.FORK_TOP - 2)], None, "stop tab"),
    ])
    part_view("fork disc", "part-fork-disc-right", cam(c, -Y_F * 1.0 + UP_F * 0.35 - X_F * 0.6, 300, UP_F), [
        ([L(x, -K.CLAMP_FACE_Y, ZB) for x in K.CLAMP_BOLT_X], None, "nuts sit\non this face"),
        ([L(-60, 0, K.FORK_S)], None, "slit"),
        ([rim(35, -130, K.FORK_TOP)], None, "print face\ngoes down on the bed"),     # top face, clear of the anchor holes (at -75 and 75 deg)
    ])


def part_bar_disc():
    a = K.anchors("bar")
    c = K.BAR_DISC
    bc = K.bar_bolt_centres()
    part_view("bar disc", "part-handlebar-disc-top", cam(c, UP_B * 200 + FWD_B * 120 - SIDE_B * 160, 290, UP_B), [
        ([c + UP_B * 7.5 + FWD_B * 17], None, "centre hole"),
        ([bc[0] + UP_B * 7.5, bc[1] + UP_B * 7.5], None, "M6 bolt holes\nto the arm"),
        ([a["right"]["H"] + UP_B * 7.5], None, "cable anchor hole"),
    ])
    p = a["left"]["P"]
    d = K.in_plane(p - c, UP_B)
    side = np.cross(UP_B, d)
    part_view("bar disc", "part-handlebar-disc-side", cam(c, d * 1.0 + UP_B * 0.45, 280, UP_B), [
        ([p], None, "slot\nto the anchor hole"),
        ([c + K.unit(d + side * 0.6) * 58.6 + UP_B * 3.3, c + K.unit(d - side * 0.6) * 58.6 - UP_B * 3.3], None, "two cable grooves"),
        ([a["left"]["H"] + UP_B * 7.5], None, "anchor hole"),
    ])


def part_fork_bracket():
    c = L(30, 0, 70)
    part_view("fork bracket", "part-fork-bracket-front", cam(c, X_F * 230 - Y_F * 180 + UP_F * 150, 330, UP_F), [
        ([L(57, -47.5, 96)], None, "upright"),
        ([E["right"]["fork_stop"] - E["right"]["fork_dir"] * 2.5], None, "cable hole\nhousing stops here"),
        ([L(57, 38, 64)], None, "16 mm chamfer"),
        ([L(47, -46, 100)], None, "stop block"),
    ])
    c = L(0, 0, 55)
    part_view("fork bracket", "part-fork-bracket-back", cam(c, -X_F * 1.0 + Y_F * 0.8 + UP_F * 0.8, 330, UP_F), [
        ([L(-20, K.HEAD_TUBE_R + K.CLAMP_T - 1, 55)], None, "back cap\nprints apart"),
        ([L(-K.FORK_LUG_X, K.FORK_BOLT_Y, K.FORK_BASE_BOTTOM + 9)], None, "M6 bolt\nacross the split"),
        ([L(0, K.FORK_LUG_Y[1] - 3, K.FORK_BASE_BOTTOM + 18)], None, "split\n1.5 mm gap"),
    ])
    c = L(25, 0, 50)
    part_view("fork bracket", "part-fork-bracket-bottom", cam(c, -UP_F * 1.0 + X_F * 0.5 - Y_F * 0.5, 330, X_F), [
        ([L(50, 0, K.FORK_BASE_BOTTOM)], None, "print face\nflat on the bed"),
    ])


def part_bar_bracket():
    c = np.array([X1, 0, -45])
    part_view("bar bracket", "part-handlebar-bracket-front", cam(c, [260, -150, 60], 310, (0, 0, 1)), [
        ([np.array([X1, 0, -40])], None, "post"),
        ([np.array([X1, -40, -72])], None, "stop plate"),
        ([E["right"]["bar_stop"]], None, "cable hole"),
        ([np.array([X1, -32, 0])], None, "split line\ncap prints apart"),
    ])
    part_view("bar bracket", "part-handlebar-bracket-back", cam(c, [-240, 170, 110], 320, (0, 0, 1)), [
        ([np.array([X1 - K.BAR_BRACKET_T, 15, K.MAIN_TUBE_R + 2])], None, "clamp around\nthe main tube"),
        ([np.array([XM, 31, 4]), np.array([XM, -31, 4])], None, "M6 clamp bolts"),
        ([np.array([X1 - K.BAR_BRACKET_T, 54, E["left"]["bar_stop"][2] + 7.5])], None, "left boss\nfor the left cable"),   # top of the boss (zl + 8)
    ])


# ---------- the whole mechanism on its own ----------
def stripe(centre, up, thick):
    """Dark stripe on a disc top (pictures only) so the turning shows. Copied from gif_cable.py,
    which renders its GIFs when imported."""
    fwd = K.in_plane(K.X, up)
    c = centre + up * (thick / 2 + 0.3) + fwd * 38
    return pv.Cube(center=c, x_length=40, y_length=6, z_length=0.6).rotate_vector(
        np.cross([1, 0, 0], fwd) if np.linalg.norm(np.cross([1, 0, 0], fwd)) > 1e-6 else [0, 0, 1],
        np.degrees(np.arccos(np.clip(np.dot([1, 0, 0], fwd), -1, 1))), point=c)



def wrap_arc(end, which, a):
    """The cable lying in its groove from where it leaves the disc round to its anchor."""
    pt, k = (K.BAR_POINT, K.BAR_DIR) if end == "bar" else (K.FORK_POINT, K.FORK_DIR)
    t = E[which][f"{end}_tangent"]
    p = K.rotate(K.anchors(end)[which]["P"], pt, k, a)
    best = None
    for s in (1, -1):
        for deg in np.arange(0, 180, 0.5):
            err = np.linalg.norm(K.rotate(t, pt, k, s * deg) - p)
            if best is None or err < best[0]:
                best = (err, s * deg)
    pts = np.array([K.rotate(t, pt, k, best[1] * f) for f in np.linspace(0, 1, 40)])
    return pv.lines_from_points(pts).tube(radius=K.CABLE_D / 2, n_sides=12)


def mechanism_gif(path=f"{OUT}/mechanism.gif", frames=120, fps=10):
    """Steering to 35 deg right and left twice while the camera goes once round."""
    names =[n for n in ALL if n not in ("top cup", "steerer top")]
    extra = {"bar stripe": stripe(K.BAR_DISC, -K.BAR_DIR, K.BAR_DISC_T),
             "fork stripe": stripe(K.FORK_DISC, -K.FORK_DIR, K.DISC_T + 2 * K.FORK_CAP_T)}
    allpts = np.vstack([MESH[n].points for n in names])
    lo, hi = allpts.min(axis=0), allpts.max(axis=0)
    centre = (lo + hi) / 2
    reach = np.linalg.norm(hi - lo) / 2                                  # bounding sphere radius
    W, H = 1000, 700

    # Parallel projection, framed per frame: the outline of the mechanism seen from that side
    # sets the zoom and the aim, smoothed over neighbouring frames so nothing clips or jumps.
    def view_dir(f):
        t = np.radians(360 * f / frames - 60)
        d = np.array([np.cos(t), np.sin(t), 0.55])
        return d / np.linalg.norm(d)
    fits = []
    for f in range(frames):
        fwd = -view_dir(f)
        r = np.cross(fwd, [0, 0, 1]); r /= np.linalg.norm(r)
        u = np.cross(r, fwd)
        x, y = (allpts - centre) @ r, (allpts - centre) @ u
        aim = centre + r * (x.max() + x.min()) / 2 + u * (y.max() + y.min()) / 2
        scale = max((y.max() - y.min()) / 2, (x.max() - x.min()) / 2 * H / W) * 1.15
        fits.append((aim, scale))
    win = 8
    framing = []
    for f in range(frames):
        near = [fits[(f + k) % frames] for k in range(-win, win + 1)]
        framing.append((np.mean([a for a, _ in near], axis=0), max(s for _, s in near)))

    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.enable_parallel_projection()
    p.open_gif(path, fps=fps)
    for f in range(frames):
        a = 35 * np.sin(2 * np.pi * 2 * f / frames)
        az = 360 * f / frames
        p.clear_actors()        # clear() also drops the lights
        p.set_background("white")
        meshes = [(n, MESH[n]) for n in names] + list(extra.items())
        for n, m0 in meshes:
            m = m0.copy()
            if n in ("bar disc", "bar spacers", "bar stripe") or (", bar" in n and ("nipple" in n or "anchor" in n)):
                m.rotate_vector(K.BAR_DIR, a, point=K.BAR_POINT, inplace=True)
            if n in ("fork disc", "fork stripe") or (", fork" in n and ("nipple" in n or "anchor" in n)):
                m.rotate_vector(K.FORK_DIR, a, point=K.FORK_POINT, inplace=True)
            p.add_mesh(m, color="#222222" if "stripe" in n else colour(n), smooth_shading=True)
        for end in ("bar", "fork"):
            for which in ("left", "right"):
                p.add_mesh(wrap_arc(end, which, a), color=colour("cable"), smooth_shading=True)
        aim, scale = framing[f]
        p.camera_position = [tuple(aim + view_dir(f) * reach * 4), tuple(aim), (0, 0, 1)]
        p.enable_parallel_projection()
        p.camera.parallel_scale = scale
        side = "right" if a > 0.5 else "left" if a < -0.5 else "straight"
        p.add_text(f"steering {abs(a):.0f} deg {side}" if side != "straight" else "straight ahead",
                   position="upper_left", font_size=13, color="black")
        p.write_frame()
        if f in (0, frames // 8, frames // 4, 3 * frames // 8, frames // 2, 3 * frames // 4):
            p.screenshot(f"{OUT}/mechanism-frame-{f}.png")
    p.close()


JOBS = {"overview": overview, "fork_end": fork_end, "bar_end": bar_end,
        "part_fork_disc": part_fork_disc, "part_bar_disc": part_bar_disc,
        "part_fork_bracket": part_fork_bracket, "part_bar_bracket": part_bar_bracket,
        "mechanism": mechanism_gif}
if __name__ == "__main__":
    pv.OFF_SCREEN = True
    for n in sys.argv[1:] or list(JOBS):
        JOBS[n]()
        print("saved", n, flush=True)
