"""Cable steering for the Bakfiets, laid out like the Trek Fetch+ 4 and Decathlon F900E:
a two-groove disc on the handlebar post, another on top of the fork's steerer, and two
steel cables in bike brake housing. Turning the bars winds one cable onto the bar disc,
which pulls the fork disc round by the same angle (equal discs, so steering is 1:1).

Coordinates are from the CAD: x forward, y to the left, z up, mm. Positions here are for
riding straight; bar_deg and fork_deg turn the discs (positive = right turn).
"""
import numpy as np
from build123d import Cylinder, Plane, Location, Box, Spline, Circle, sweep, Compound, Vector, Align, Axis, Polygon, RegularPolygon, extrude, Cone
from linkage import rotate, unit

# Sizes (mm)
DISC_R = 60              # outer radius of the discs
# Grooves shaped to print with no supports (28 Nov): 2.2 mm deep, a 2.4 mm floor, one square
# wall and one wall at 45 deg on the side that would overhang when printing.
GROOVE_DEPTH, GROOVE_W = 2.2, 2.4
GROOVE_OFFSET = 3.3      # groove centres this far either side of the disc's middle
CORE_R = DISC_R - GROOVE_DEPTH    # groove floor, under the cable (57.8)
GROOVE_R = CORE_R + 1.6 / 2      # cable centre runs at this radius (58.6)
PLATE_T, CORE_T = 3, 4   # plates and the core plates that make the two grooves
FORK_PLATES = (PLATE_T, CORE_T, PLATE_T, CORE_T, PLATE_T)   # 17 mm
# The bar disc has 2 mm outer plates (15 mm in all) to fit between the handlebar arm
# (underside z -61.2) and a kickstand cross member under it (top z -80.3).
BAR_PLATES = (2, CORE_T, PLATE_T, CORE_T, 2)
DISC_T = sum(FORK_PLATES)
BAR_DISC_T = sum(BAR_PLATES)
CABLE_D, HOUSING_D = 1.6, 5.0
BAR_SPAN = 75            # free cable from the bar disc to its housing stop (clears the disc)
FORK_SPAN = 50           # free cable from the fork disc to its housing stop
PLATE = 5                # thickness of the stop plates on both brackets
FERRULE_L = 25           # barrel adjuster and ferrule at a housing stop
STEERER_D = 43.8         # fork steerer as drawn in the CAD; measure the real one
BEND_R = 60             # bend radius of the housings

# Pivot axes, straight ahead
BAR_POINT, BAR_DIR = np.array([-4.0, 0.0, 332.0]), unit(np.array([0.012, 0.0, -1.0]))
FORK_POINT, FORK_DIR = np.array([693.5, 0.0, 444.5]), unit(np.array([0.468, 0.0, -0.884]))

# Disc centres: under the handlebar arm, and on the steerer above the head tube
BAR_DISC = BAR_POINT + BAR_DIR * ((BAR_POINT[2] - (-70.75)) / -BAR_DIR[2])
# Real headset above the head tube (measured 27 Nov: 25 mm in all; the split between cup
# and collar is guessed from photos). Up the fork axis from FORK_POINT.
HEAD_TOP = 68.3          # head tube top edge
CUP_H, CUP_OD = 8, 50    # guess: top headset cup, fixed to the frame
# The Zitto pinch collar comes off (28 Nov: its single bolt was made for headset preload, not steering torque): the fork disc clamps
# the steerer itself and sits on the headset's top cover, and the top cap bolt presses on it.
STEER_D = 28.6           # guess: 1 1/8 in steerer inside the 34 mm collar; measure with the collar off
STUB_H = 14              # guess: steerer above the top cup
FORK_S = HEAD_TOP + CUP_H + DISC_T / 2   # fork disc's middle, 84.8 up the axis
FORK_DISC = FORK_POINT + FORK_DIR * -FORK_S
Y = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])


def in_plane(v, n):
    v = np.asarray(v, float)
    return unit(v - n * np.dot(v, n))


def groove_offset(n, which):
    """Groove centre along the disc axis: lower groove for the right cable, upper for the left."""
    return n * (GROOVE_OFFSET * (1 if which == "left" else -1))


def ends():
    """Tangent points (where a cable leaves its disc), stop points and the cable's
    direction there, for both cables at both discs. These stay fixed as the discs turn:
    a cable winds on or off the disc but always leaves it at the same place."""
    up_b = -BAR_DIR                      # bar disc axis, pointing up
    up_f = -FORK_DIR                     # fork disc axis, pointing up
    fwd_b = in_plane(X, up_b)
    side_b = in_plane(Y, up_b)
    side_f = in_plane(Y, up_f)
    back_f = in_plane(-X, up_f)
    out = {}
    for which, s in (("left", 1), ("right", -1)):
        # bar disc: cable leaves the left or right edge heading forward
        tb = BAR_DISC + side_b * GROOVE_R * s + groove_offset(up_b, which)
        # fork disc: cable leaves the front edge heading out sideways
        tf = FORK_DISC - back_f * GROOVE_R + groove_offset(up_f, which)
        out[which] = {"bar_tangent": tb, "bar_dir": fwd_b, "bar_stop": tb + fwd_b * BAR_SPAN,
                      "fork_tangent": tf, "fork_dir": side_f * s, "fork_stop": tf + side_f * s * FORK_SPAN}
    return out


# Housing route: straight runs joined by bends of radius BEND_R, the way a taut housing
# lies. Corners from route_opt.py (shortest route keeping 12 mm from the frame, box,
# kickstand and brackets and 15 mm from the wheel, fork and bars through +/-35 deg):
# a bottom corner beside the main tube bend, a top corner beside the head tube, and a
# corner straight out from the fork stop. y is given for the right side; the left mirrors it.
ROUTE = {
    "right": {"bottom": (454.5, 48.4, -24.1), "top": (691.9, 129.8, 462.7), "fork_out": 75.0},
    "left": {"bottom": (454.5, 48.4, -24.1), "top": (691.9, 129.8, 462.7), "fork_out": 75.0},
}
BAR_OUT = 60             # straight run out of the bar stop before the first bend


def housing_points(which):
    """Corners of one housing, from the end of the bar stop's ferrule to the end of the
    fork stop's ferrule. The first and last runs line up with their stops."""
    e = ends()[which]
    s = 1 if which == "left" else -1
    r = ROUTE[which]
    start = e["bar_stop"] + e["bar_dir"] * FERRULE_L
    end = e["fork_stop"] + e["fork_dir"] * FERRULE_L
    bx, by, bz = r["bottom"]
    tx, ty, tz = np.array(r["top"]) + FORK_DIR * (100.0 - FORK_S)   # corners found for the disc at 100 up the axis; moved down with it
    return [start, start + e["bar_dir"] * BAR_OUT, np.array([bx, s * by, bz]), np.array([tx, s * ty, tz]),
            end + e["fork_dir"] * r["fork_out"], end]


def fillet_pieces(pts, r=BEND_R):
    """Straight runs and arcs of radius r for a polyline with rounded corners:
    ("line", p, q) and ("arc", p, middle, q). Raises if a run is too short for its bends."""
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts)
    tl = [0.0] * n                       # how far each bend reaches back along its runs
    for i in range(1, n - 1):
        a, b = unit(pts[i - 1] - pts[i]), unit(pts[i + 1] - pts[i])
        inside = np.arccos(np.clip(np.dot(a, b), -1, 1))
        tl[i] = r / np.tan(inside / 2) if np.pi - inside > 1e-4 else 0.0
    for i in range(n - 1):
        if tl[i] + tl[i + 1] > np.linalg.norm(pts[i + 1] - pts[i]) + 1e-6:
            raise ValueError(f"run {i} too short for its bends")
    pieces, here = [], pts[0]
    for i in range(1, n):
        d = unit(pts[i] - pts[i - 1])
        stop = pts[i] - d * tl[i] if i < n - 1 else pts[i]
        pieces.append(("line", here, stop))
        here = stop
        if i < n - 1 and tl[i] > 0:
            d2 = unit(pts[i + 1] - pts[i])
            out = pts[i] + d2 * tl[i]
            turn = np.arccos(np.clip(np.dot(d, d2), -1, 1))        # how far the housing turns
            centre = pts[i] + unit(d2 - d) * (r / np.cos(turn / 2))
            mid = centre + unit(pts[i] - centre) * r
            pieces.append(("arc", here, mid, out))
            here = out
    return pieces


def housing_path(which):
    from build123d import Line, ThreePointArc, Wire
    edges = []
    for p in fillet_pieces(housing_points(which)):
        if p[0] == "line":
            if np.linalg.norm(p[2] - p[1]) > 1e-6:
                edges.append(Line(tuple(p[1]), tuple(p[2])))
        else:
            edges.append(ThreePointArc(tuple(p[1]), tuple(p[2]), tuple(p[3])))
    return Wire(edges)


def min_bend_radius(which, samples=400):
    """Smallest bend radius along a housing, from its curvature."""
    path = housing_path(which)
    pts = np.array([[p.X, p.Y, p.Z] for p in (path.position_at(i / samples) for i in range(samples + 1))])
    r_min, where = 1e9, None
    for i in range(1, samples):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9:
            r = ab * bc * ca / (2 * area2)
            if r < r_min:
                r_min, where = r, b
    return r_min, where, path.length


# Cable anchors. One end of each cable keeps its factory barrel nipple; the other end
# gets a screw-on (solderless) nipple after the cable is cut to length. Both sit in a
# hole drilled through the whole disc, reached from the groove by a slot in the core plate.
ANCHOR_DEG = 60          # groove from where the cable leaves the disc back to the anchor, straight ahead
ANCHOR_R = 46            # anchor hole centre, from the disc axis (hole edge 2.2 mm inside the groove bottom)
ANCHOR_LEAD = 15         # hole this many degrees further round than where the cable leaves the groove
ANCHOR_HOLE_D = 16       # 16 mm leaves room to fit the nipple by hand; a 7 x 8 mm nipple lying flat needs about 10.6
ANCHOR_SLOT_W = 2.0      # slot for the 1.6 mm cable from the groove to the hole, as tall as the groove floor
NIPPLE_D, NIPPLE_L = 7.0, 8.0


def anchors(end):
    """Where each cable is fixed to the bar or fork disc, straight ahead: the point P where
    it leaves the groove and the anchor hole centre H, both at the groove's height. The
    anchor sits ANCHOR_DEG round the groove from the exit point, on the side the cable
    wraps from, so the cable never fully unwinds: at full lock it still has 25 deg wrapped."""
    centre, k = (BAR_DISC, BAR_DIR) if end == "bar" else (FORK_DISC, FORK_DIR)
    out = {}
    for which, w in ends().items():
        t, d = w[f"{end}_tangent"], w[f"{end}_dir"]
        # A small positive turn about k moves T along k x r; the wrapped cable lies behind T.
        s = np.sign(np.dot(np.cross(k, t - centre), d))
        p = rotate(t, centre, k, -s * ANCHOR_DEG)
        h_dir = rotate(t, centre, k, -s * (ANCHOR_DEG + ANCHOR_LEAD)) - centre
        off = np.dot(t - centre, k) * k                     # groove height along the axis
        h_dir = unit(h_dir - off)
        out[which] = {"P": p, "H": centre + off + h_dir * ANCHOR_R, "wrap_sign": -s}
    return out


def disc(centre, axis, deg, turn_axis_point, turn_axis, hole_r, plates=FORK_PLATES, mark=True, anchor_pts=(), flank=1):
    """Two-groove disc of radius DISC_R and thickness sum(plates). flank is +1 when the 45 deg
    groove walls face the axis direction (the disc prints with its -axis face on the bed),
    -1 for the other way round."""
    up = unit(axis)
    thick = sum(plates)
    pl = Plane(origin=tuple(centre - up * thick / 2), z_dir=tuple(up))
    body = pl * Cylinder(DISC_R, thick, align=None)
    for g in (GROOVE_OFFSET, -GROOVE_OFFSET):
        z0 = thick / 2 + g - GROOVE_W / 2
        z1 = z0 + GROOVE_W
        ring = pl * Cylinder(DISC_R + 1, GROOVE_W, align=None).moved(Location((0, 0, z0)))
        ring = ring.cut(pl * Cylinder(CORE_R, GROOVE_W + 1, align=None).moved(Location((0, 0, z0 - 0.5))))
        zf = z1 if flank > 0 else z0 - GROOVE_DEPTH
        wall = pl * Cylinder(DISC_R + 1, GROOVE_DEPTH, align=None).moved(Location((0, 0, zf)))
        r_lo, r_hi = (CORE_R, DISC_R) if flank > 0 else (DISC_R, CORE_R)
        wall = wall.cut(pl * Cone(r_lo, r_hi, GROOVE_DEPTH, align=None).moved(Location((0, 0, zf))))
        body = body.cut(ring.fuse(wall))
    body = body.cut(pl * Cylinder(hole_r, thick + 2, align=None).moved(Location((0, 0, -1))))
    for a in anchor_pts:
        hole_base = a["H"] - up * np.dot(a["H"] - centre, up) - up * (thick / 2 + 1)
        body = body.cut(Plane(origin=tuple(hole_base), z_dir=tuple(up)) * Cylinder(ANCHOR_HOLE_D / 2, thick + 2, align=None))
        v = a["H"] - a["P"]
        slot_pl = Plane(origin=tuple(a["P"] - unit(v) * 3), x_dir=tuple(unit(v)), z_dir=tuple(up))
        body = body.cut(slot_pl * Box(np.linalg.norm(v) + 3, ANCHOR_SLOT_W, GROOVE_W, align=(Align.MIN, Align.CENTER, Align.CENTER)))
    # a mark so the turning shows: a bolt head near the edge
    if not mark:
        return body.rotate(__import__("build123d").Axis(tuple(turn_axis_point), tuple(turn_axis)), deg)
    mark = rotate(centre + in_plane(X, up) * 40 + up * (thick / 2), turn_axis_point, turn_axis, deg)
    body = body.rotate(__import__("build123d").Axis(tuple(turn_axis_point), tuple(turn_axis)), deg)
    bolt = Plane(origin=tuple(mark), z_dir=tuple(rotate(up, np.zeros(3), turn_axis, deg))) * Cylinder(5, 4, align=None)
    return body.fuse(bolt)


def cyl_between(p, q, d):
    v = np.asarray(q, float) - np.asarray(p, float)
    return Plane(origin=tuple(p), z_dir=tuple(v / np.linalg.norm(v))) * Cylinder(d / 2, np.linalg.norm(v), align=None)


def build(bar_deg, fork_deg, mark=True):
    ab, af = anchors("bar"), anchors("fork")
    bar_disc = disc(BAR_DISC, -BAR_DIR, bar_deg, BAR_POINT, BAR_DIR, 17.5, BAR_PLATES, mark, ab.values(), flank=1)   # prints bottom face down
    for c in bar_bolt_centres():                       # M6 bolts up through the handlebar arm
        c = rotate(c, BAR_POINT, BAR_DIR, bar_deg)
        bar_disc = bar_disc.cut(cyl_between(c + BAR_DIR * 20, c - BAR_DIR * 20, CLAMP_BOLT_D))   # M6 (30 Nov: every bolt on the steering is M6)
    fork_disc = disc(FORK_DISC, -FORK_DIR, fork_deg, FORK_POINT, FORK_DIR, STEER_D / 2 + FORK_BORE_CLEAR, FORK_PLATES, mark, af.values(), flank=-1)   # prints top face down
    fork_ax = Axis(tuple(FORK_POINT), tuple(FORK_DIR))
    fork_disc = fork_disc.fuse(fork_disc_extras().rotate(fork_ax, fork_deg)).cut(fork_disc_cuts().rotate(fork_ax, fork_deg))
    out = {"bar disc": bar_disc, "fork disc": fork_disc}
    e = ends()
    for which in ("left", "right"):
        w = e[which]
        for end, a, deg, k in (("bar", ab[which], bar_deg, BAR_DIR), ("fork", af[which], fork_deg, FORK_DIR)):
            pt = BAR_POINT if end == "bar" else FORK_POINT
            p, h = rotate(a["P"], pt, k, deg), rotate(a["H"], pt, k, deg)
            u = unit(h - p)
            # The cable pulls the nipple against the hole wall on the slot side; its end-face
            # rim touches the wall where a^2 + (d/2)^2 = (hole/2)^2.
            a_back = np.sqrt((ANCHOR_HOLE_D / 2) ** 2 - (NIPPLE_D / 2) ** 2)
            n0 = h - u * a_back
            out[f"{which} anchor cable, {end}"] = cyl_between(p, n0, CABLE_D)
            out[f"{which} nipple, {end}"] = cyl_between(n0 + u * 0.2, n0 + u * NIPPLE_L, NIPPLE_D)
        out[f"{which} cable, bar"] = cyl_between(w["bar_tangent"], w["bar_stop"], CABLE_D)
        out[f"{which} cable, fork"] = cyl_between(w["fork_tangent"], w["fork_stop"], CABLE_D)
        out[f"{which} stop, bar"] = cyl_between(w["bar_stop"], w["bar_stop"] + w["bar_dir"] * FERRULE_L, 8)
        out[f"{which} stop, fork"] = cyl_between(w["fork_stop"], w["fork_stop"] + w["fork_dir"] * FERRULE_L, 8)
        path = housing_path(which)
        start = path.position_at(0)
        out[f"{which} housing"] = sweep(Plane(origin=start, z_dir=path.tangent_at(0)) * Circle(HOUSING_D / 2), path)
    return out


# Brackets. Both clamp to the frame, so they stay put while the discs turn.
MAIN_TUBE_R = 22.2       # main tube, 44.4 mm across, centred on y = 0, z = 0
HEAD_TUBE_R = 23.05      # head tube, 46.1 mm across, bare from 30 to 65 mm up the fork axis
CLAMP_T = 5.8            # wall of the clamp rings
ARM_BOTTOM_Z = -61.2     # underside of the handlebar arm
BAR_BRACKET_T = 10       # handlebar bracket thickness along x: plate, post, clamp ring and lugs alike
FORK_BASE_BOTTOM, FORK_BASE_TOP = 42, 56   # fork bracket base plate, up the axis: bottom flush with the clamp ring's
FINGER_CHAMFER = 16      # legs of the chamfer inside each upright (top 72 up the axis, under the 75.5 hub face)
BAR_BOLT_Y = 36          # handlebar bracket clamp bolts, either side (1 Dec: at 31 the head and nut sat on the ring's curve, not flat on the lug)
BAR_LUG_END = 44         # lugs run from the ring (y 26) out to here


def prism(origin, u_dir, v_dir, pts, length):
    """Triangle (or polygon) with corners pts in (u, v) about origin, run length along u x v."""
    u, v = unit(np.array(tuple(u_dir), float)), unit(np.array(tuple(v_dir), float))
    w = np.cross(u, v)
    pl = Plane(origin=tuple(origin), x_dir=tuple(u), z_dir=tuple(w))
    return extrude(pl * Polygon(*pts, align=None), amount=length, dir=tuple(w))   # dir given: the face normal flips with winding


def box_between(lo, hi, plane=Plane.XY):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return plane * Box(*(hi - lo), align=None).moved(Location(tuple(lo)))


def bar_bracket():
    """Stop plate across the bike just ahead of the bar disc, hung from a two-piece clamp
    on the main tube by a post up the middle. Right of centre the plate stays below the
    handlebar arm, which sweeps that side; the left stop gets a taller boss. Every piece
    spans the same BAR_BRACKET_T along x, so both halves print flat on a side face."""
    e = ends()
    x1 = min(e["left"]["bar_stop"][0], e["right"]["bar_stop"][0])
    x0 = x1 - BAR_BRACKET_T
    zl, zr = e["left"]["bar_stop"][2], e["right"]["bar_stop"][2]
    body = box_between((x0, -63, zr - 8), (x1, 63, ARM_BOTTOM_Z - 2.8))        # cross plate
    body = body.fuse(box_between((x0, 45, zl - 4), (x1, 63, zl + 8)))           # left boss
    body = body.fuse(box_between((x0, -12, ARM_BOTTOM_Z - 3), (x1, 12, -MAIN_TUBE_R - 3)))  # post
    ring_pl = Plane(origin=(x0, 0, 0), z_dir=(1, 0, 0))
    body = body.fuse(ring_pl * Cylinder(MAIN_TUBE_R + CLAMP_T, BAR_BRACKET_T, align=None))
    top = ARM_BOTTOM_Z - 2.8                                                     # top of the cross plate
    for s in (1, -1):
        # post into cross plate, 8 mm legs (the right one stays below the arm's sweep, which is further out)
        body = body.fuse(prism((x0, 0, 0), Y, (0, 0, 1), [(s * 11.5, top - 0.5), (s * 20, top - 0.5), (s * 11.5, top + 8)], BAR_BRACKET_T))
        # post into clamp ring: ends on the ring's outside, clear of the tube bore
        body = body.fuse(prism((x0, 0, 0), Y, (0, 0, 1), [(s * 11.5, -34), (s * 11.5, -24), (s * 20, -19.5)], BAR_BRACKET_T))
    for s in (1, -1):                                                            # clamp bolt lugs
        body = body.fuse(box_between((x0, min(s * 26, s * BAR_LUG_END), -4), (x1, max(s * 26, s * BAR_LUG_END), 4)))
    body = body.cut(ring_pl * Cylinder(MAIN_TUBE_R, BAR_BRACKET_T + 2, align=None).moved(Location((0, 0, -1))))
    xm = (x0 + x1) / 2
    for s in (1, -1):                                                            # M6 clamp bolts, vertical
        body = body.cut(cyl_between(np.array([xm, s * BAR_BOLT_Y, -10]), np.array([xm, s * BAR_BOLT_Y, 10]), CLAMP_BOLT_D))
    for which in ("left", "right"):                                              # cable holes
        p = e[which]["bar_stop"]
        body = body.cut(cyl_between(p - X * (BAR_BRACKET_T + 1), p + X, 3))
    return body


FORK_SPLIT_GAP = 1.5        # gap between the two halves of the fork bracket ring; the bolts close it to grip the head tube
FORK_LUG_Y = (26, 46)       # side lugs of the fork bracket ring, local y either side (3 Dec: 44 -> 46, room for the corner fillet)
FORK_LUG_X = 7              # lugs reach 7 mm either side of the split, local x
FORK_BOLT_Y = 38            # the two M6 x 25 bolts across the split, local y either side (3 Dec: 36 -> 38, so the washer clears the corner fillet)
FORK_FILLETS = (2, 3, 2)    # 3 Dec: inside corner fillets, lug into ring, base brace into ring, nut notch corner
FORK_BORE_GROW = 0.2        # 2 Dec: ring bore 0.4 mm bigger across (46.5), wall kept 5.8, so the ring goes on without force
FORK_LUG_FRONT_X = 7        # front lugs reach 7 mm forward of the split (2 Dec: a captive nut pocket was tried and dropped, the bolt tip pushes the nut out)
FORK_NUT_NOTCH = (19, 36, 28, 52)   # notch in the base plate in front of each nut, local x 19 to 36, |y| 28 out through the side edge (3 Dec: was 44, which left a loose 6 mm strip), so a spanner or socket goes straight on
STOP_DEG = 36               # 2 Dec: the fork disc's stop tab lands flat on a block here (it slipped past the upright's corner)
STOP_BLOCK_R = (61.2, 72)   # block runs from 1.2 mm outside the disc rim out to here, along the tab's side
STOP_BLOCK_BOTTOM = 89.8    # just under the tab (90.3), 0.9 mm above the upper cable (88.1 + 0.8)


def fork_bracket():
    """Two-piece clamp ring on the bare top of the head tube, a base plate forward from it,
    and two uprights beside the fork disc that hold the stops 50 mm out to each side.
    The ring splits through the steering axis (local x = 0, 30 Nov: a closed ring cannot go
    on past the headset cup), so the front half and the back cap go on from either side of
    the head tube and two M6 bolts through side lugs close the 1.5 mm gap. Everything starts
    from the same bottom face (42 mm up the axis), so both pieces print flat on that face.
    A chamfer fills the inside corner where an upright meets the base."""
    pl = fork_plane()
    lo, hi = FORK_BASE_BOTTOM, FORK_BASE_TOP
    body = pl * Cylinder(HEAD_TUBE_R + FORK_BORE_GROW + CLAMP_T, 18, align=None).moved(Location((0, 0, lo)))
    body = body.fuse(box_between((20, -50, lo), (68, 50, hi), pl))               # base plate
    for s in (1, -1):                                                            # side lugs for the split bolts
        body = body.fuse(box_between((-FORK_LUG_X, min(s * FORK_LUG_Y[0], s * FORK_LUG_Y[1]), lo),
                                     (FORK_LUG_FRONT_X, max(s * FORK_LUG_Y[0], s * FORK_LUG_Y[1]), lo + 18), pl))
    for s in (1, -1):                                                            # base plate into ring (stops below y 29, clear of the nut)
        body = body.fuse(prism(pl.from_local_coords((0, 0, lo)), pl.x_dir, pl.y_dir,
                               [(20.5, s * 18), (20.5, s * 29), (8, s * 24)], hi - lo))
    yz = Plane(origin=tuple(pl.from_local_coords((68, 0, 0))), x_dir=tuple(pl.y_dir), z_dir=tuple(pl.x_dir))
    for s in (1, -1):
        body = body.fuse(box_between((46, min(s * 45, s * 50), lo), (68, max(s * 45, s * 50), FINGER_TOP), pl))
        # chamfer in the inside corner: a triangle in the (y, up) plane, run from x 68 back to 46
        tri = Polygon((s * 45.5, hi - 0.5), (s * (45 - FINGER_CHAMFER - 0.5), hi - 0.5), (s * 45.5, hi + FINGER_CHAMFER + 0.5), align=None)
        body = body.fuse(extrude(yz * tri, amount=22, dir=tuple(-pl.x_dir)))   # dir given: the face normal flips with s
    for s in (1, -1):
        # steering stop block: its face lies along the side of the disc's stop tab at STOP_DEG, so the
        # tab lands flat on it (r 61.2 to 65.4), not on the upright's corner. Full height, so it prints
        # on the bed with no support, and it stays inside x 54 so the cable (x 58.6) passes clear.
        t = np.radians(STOP_DEG)
        u, n = np.array([np.cos(t), s * np.sin(t)]), np.array([-np.sin(t), s * np.cos(t)])
        w = STOP_TAB_W / 2
        pts = [STOP_BLOCK_R[0] * u + w * n, STOP_BLOCK_R[1] * u + w * n, STOP_BLOCK_R[1] * u + 2 * w * n, STOP_BLOCK_R[0] * u + 2 * w * n]
        if s < 0:
            pts = pts[::-1]
        body = body.fuse(extrude(pl.offset(lo) * Polygon(*[tuple(p) for p in pts], align=None), amount=FINGER_TOP - lo, dir=tuple(pl.z_dir)))
    body = body.cut(pl * Cylinder(HEAD_TUBE_R + FORK_BORE_GROW, 40, align=None).moved(Location((0, 0, 30))))
    g = FORK_SPLIT_GAP / 2
    body = body.cut(box_between((-g, -60, lo - 2), (g, 60, lo + 20), pl))      # the split, through ring and lugs
    for s in (1, -1):                                                            # M6 bolts across the split
        a, b = pl.from_local_coords((-FORK_LUG_X - 1, s * FORK_BOLT_Y, lo + 9)), pl.from_local_coords((FORK_LUG_FRONT_X + 1, s * FORK_BOLT_Y, lo + 9))
        body = body.cut(cyl_between(np.array([a.X, a.Y, a.Z]), np.array([b.X, b.Y, b.Z]), CLAMP_BOLT_D))
        # room for the nut: notch in the base plate straight in front of it
        nx0, nx1, ny0, ny1 = FORK_NUT_NOTCH
        body = body.cut(box_between((nx0, min(s * ny0, s * ny1), lo - 1), (nx1, max(s * ny0, s * ny1), hi + 1), pl))
    e = ends()
    for which in ("left", "right"):
        p, d = e[which]["fork_stop"], e[which]["fork_dir"]
        body = body.cut(cyl_between(p - d * (PLATE + 1), p + d, 3))
    # 3 Dec: round the sharp inside corners. The printed one-piece bracket cracked beside one.
    # Corners in plan (x, |y|): lug side face into the ring, the base brace into the ring, the nut notch.
    r_out = HEAD_TUBE_R + FORK_BORE_GROW + CLAMP_T
    r_lug, r_brace, r_notch = FORK_FILLETS
    targets = [(FORK_LUG_FRONT_X, np.sqrt(r_out ** 2 - FORK_LUG_FRONT_X ** 2), r_lug),
               (-FORK_LUG_X, np.sqrt(r_out ** 2 - FORK_LUG_X ** 2), r_lug),
               (13.0, 26.0, r_brace),        # brace edge (8, 24)-(20.5, 29) meets the ring outside
               (FORK_NUT_NOTCH[1], FORK_NUT_NOTCH[2], r_notch)]
    R = np.array([tuple(pl.x_dir), tuple(pl.y_dir), tuple(pl.z_dir)]); o = np.array(tuple(pl.origin))
    out = []
    for sol in body.solids():
        by_r = {}
        for e in sol.edges():
            a = (np.array(tuple(e.start_point())) - o) @ R.T
            b = (np.array(tuple(e.end_point())) - o) @ R.T
            if np.linalg.norm((b - a)[:2]) > 0.01 or abs((b - a)[2]) < 1:
                continue                                   # vertical edges only
            for tx, ty, r in targets:
                if abs(a[0] - tx) < 0.4 and abs(abs(a[1]) - ty) < 0.4:
                    by_r.setdefault(r, []).append(e)
        for r, es in by_r.items():
            sol = sol.fillet(r, es)
        out.append(sol)
    return Compound(out)


def bar_spacers(bar_deg):
    """Two spacers between the bar disc and the handlebar arm, on the arm's centreline
    25 and 45 mm from the post. At straight ahead the arm points right (-y)."""
    up = -BAR_DIR
    side = in_plane(Y, up)
    out = []
    for r in (25, 45):
        base = BAR_DISC + up * (BAR_DISC_T / 2) - side * r
        top = base + up * ((ARM_BOTTOM_Z - base[2]) / up[2])
        out.append(cyl_between(rotate(base, BAR_POINT, BAR_DIR, bar_deg), rotate(top, BAR_POINT, BAR_DIR, bar_deg), 10))
    return out[0].fuse(out[1])


# Printed-part features. The fork disc clamps the steerer like a stem (two M6 across a slit)
# and carries the steering stop: a tab flush with its top face that meets the fork
# bracket's uprights a little past 35 deg either way.
CLAMP_BOLT_D = 6.4              # M6 clearance
STOP_TAB_W = 14                 # stop tab width; it runs from the top plate's underside to the cap's top, 6 mm
FORK_CAP_T = 4                  # layer on top of the fork disc, flush with the stop tab (1 Dec: 3 -> 4, disc 1 mm taller for a snugger fit)
FORK_SLIT_W = 3                 # clamp slit through the whole fork disc; the bore needs only 1.3 mm of it to close
FORK_BORE_CLEAR = 0.2           # radial clearance on the steerer (29.0 mm bore on a 28.6 mm steerer)
CLAMP_BOLT_X = (-41, -54)       # two M6 clamp bolts across the slit, local x (1 Dec: moved back from -34, -48 so more ring is left behind the bore; 13 mm apart for a socket)
CLAMP_BOLT_UP = 10              # clamp bolts through the middle of the 20 mm disc
CLAMP_FACE_Y = 14               # head and nut bear on the lug's open faces, 14 mm either side of the slit (28 mm of plastic clamped, M6 x 40 with nut)
LUG_START_X = -30               # behind this (local x) the disc is cut away to the 28 mm lug round the slit (1 Dec: a nut in a deep channel could not be started)
LUG_FILLET = 5                  # radius in the two inside corners where the lug meets the disc; the flat lug face starts 35 mm behind the axis
EDGE_CHAMFER = 1                # chamfer on the bottom face's outer edge (1 mm: the lower groove's 45 deg wall ends 1.8 mm from that face)
STOP_TAB_R = 65                 # how far the tab reaches from the steering axis: meets the bracket at 37.5 deg
FORK_TOP = FORK_S + DISC_T / 2 + FORK_CAP_T   # fork disc top face, 97.3 up the axis
FINGER_TOP = 101.0             # fork bracket uprights end here (1 Dec: fixed, so the taller fork disc does not change the bracket; the tab tops out at 97.3)


def fork_plane():
    up = -FORK_DIR
    return Plane(origin=tuple(FORK_POINT), x_dir=tuple(in_plane(X, up)), z_dir=tuple(up))   # (forward, y, up the axis)


def fork_disc_extras():
    """Cap and stop tab for the fork disc, straight ahead. The cap makes the top face flat
    with the tab flush, so the disc prints top face down."""
    pl = fork_plane()
    top = FORK_S + DISC_T / 2
    cap = pl * Cylinder(DISC_R, FORK_CAP_T + 0.5, align=None).moved(Location((0, 0, top - 0.5)))
    tab = box_between((40, -STOP_TAB_W / 2, top - PLATE_T), (STOP_TAB_R, STOP_TAB_W / 2, top + FORK_CAP_T), pl)
    out = cap.fuse(tab)
    out = out.cut(pl * Cylinder(STEER_D / 2 + FORK_BORE_CLEAR, 200, align=None))
    for a in anchors("fork").values():                  # anchor holes run through the cap too
        h = pl.to_local_coords(Vector(*a["H"]))
        out = out.cut(pl * Cylinder(ANCHOR_HOLE_D / 2, 20, align=None).moved(Location((h.X, h.Y, top - 5))))
    return out


def fork_disc_cuts():
    """Everything cut from the fork disc at the back, straight ahead: the clamp slit through
    the whole disc, the two M6 clamp bolts with a counterbore and a nut channel out of the rim, and
    chamfers on the bottom edge and both ends of the bore. The cables never wrap past
    95 deg from the front, so none of this meets them."""
    pl = fork_plane()
    bot = FORK_S - DISC_T / 2
    r_bore = STEER_D / 2 + FORK_BORE_CLEAR
    cuts = box_between((-DISC_R - 2, -FORK_SLIT_W / 2, bot - 1), (-r_bore + 1, FORK_SLIT_W / 2, FORK_TOP + 1), pl)
    zb = bot + CLAMP_BOLT_UP
    y_dir = np.array(tuple(pl.y_dir))
    # Behind the bore the disc is cut back to a lug 28 mm wide round the slit, so the bolt
    # heads and nuts sit on open flat faces and a spanner holds the nut while the bolt turns.
    # The cut's corner along the axis is rounded (LUG_FILLET), which leaves a fillet in the
    # inside corner of the disc and takes the sharp notch out of the ring's thinnest section.
    rf, y0 = LUG_FILLET, CLAMP_FACE_Y
    for s in (1, -1):
        def yb(a, b):
            return min(s * a, s * b), max(s * a, s * b)
        lo_y, hi_y = yb(y0, DISC_R + 2)
        cuts = cuts.fuse(box_between((-DISC_R - 2, lo_y, bot - 1), (LUG_START_X - rf, hi_y, FORK_TOP + 1), pl))
        lo_y, hi_y = yb(y0 + rf, DISC_R + 2)
        cuts = cuts.fuse(box_between((-DISC_R - 2, lo_y, bot - 1), (LUG_START_X, hi_y, FORK_TOP + 1), pl))
        cuts = cuts.fuse(pl * Cylinder(rf, FORK_TOP - bot + 2, align=None).moved(Location((LUG_START_X - rf, s * (y0 + rf), bot - 1))))
    for f in CLAMP_BOLT_X:
        def at(y):
            v = pl.from_local_coords((f, y, zb))
            return np.array([v.X, v.Y, v.Z])
        cuts = cuts.fuse(cyl_between(at(-CLAMP_FACE_Y - 1), at(CLAMP_FACE_Y + 1), CLAMP_BOLT_D))   # M6 clearance across the slit
    edge = pl * Cylinder(DISC_R + 1, EDGE_CHAMFER + 1, align=None).moved(Location((0, 0, bot - 1)))
    edge = edge.cut(pl * Cone(DISC_R - EDGE_CHAMFER - 1, DISC_R + 1, EDGE_CHAMFER + 2, align=None).moved(Location((0, 0, bot - 1))))
    cuts = cuts.fuse(edge)
    for z0, r0, r1 in ((bot - 0.01, r_bore + 1, r_bore - 0.01), (FORK_TOP - 1, r_bore - 0.01, r_bore + 1)):
        cuts = cuts.fuse(pl * Cone(r0, r1, 1.01, align=None).moved(Location((0, 0, z0))))
    return cuts


def headset(fork_deg):
    """The bike's top headset cup (fixed to the frame), and what turns with the fork above
    it: the steerer stub and the top cap on the fork disc. Sizes guessed until measured."""
    pl = fork_plane()
    cup = pl * Cylinder(CUP_OD / 2, CUP_H, align=None).moved(Location((0, 0, HEAD_TOP)))
    cup = cup.cut(pl * Cylinder(STEER_D / 2 + 0.5, 40, align=None).moved(Location((0, 0, HEAD_TOP - 1))))
    stub = pl * Cylinder(STEER_D / 2, CUP_H + STUB_H + 10, align=None).moved(Location((0, 0, HEAD_TOP - 10)))
    stub = stub.fuse(pl * Cylinder(17, 4, align=None).moved(Location((0, 0, FORK_TOP))))       # top cap
    return cup, stub.rotate(Axis(tuple(FORK_POINT), tuple(FORK_DIR)), fork_deg)


def bar_bolt_centres():
    """Two M6 bolts join the handlebar disc to the handlebar arm, on the arm's centreline
    25 and 45 mm from the post (straight ahead)."""
    up = -BAR_DIR
    side = in_plane(Y, up)
    return [BAR_DISC - side * r for r in (25, 45)]


def build_all(bar_deg, fork_deg, mark=True):
    out = build(bar_deg, fork_deg, mark)
    out["bar bracket"] = bar_bracket()
    out["fork bracket"] = fork_bracket()
    out["top cup"], out["steerer top"] = headset(fork_deg)
    out["bar spacers"] = bar_spacers(bar_deg)
    return out
