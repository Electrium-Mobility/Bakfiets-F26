"""Bolt access check (1 Dec). For every bolt on the printed parts, a tool cylinder
(radius TOOL_R, about a 10 mm socket or a spanner on the nut, or a hex key round a socket
head) runs from each bearing face out along the bolt. Any overlap with a printed part
or a bike part means the washer, head or nut cannot sit flat or the tool cannot reach.
Steering straight ahead (the bolts go in at assembly). Prints DONE at the end."""
import numpy as np
import jackshaft_check as C
import sys, importlib
K = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else 'cable')   # pass cable_before_lug_fix to check the old parts
from build123d import Vector

BAR_BOLT_Y = getattr(K, 'BAR_BOLT_Y', 31)   # 31 before 1 Dec
CLAMP_FACE_Y = K.CLAMP_FACE_Y
TOOL_R = 7.5     # 10 mm socket outside, and an M6 washer (12 mm) with room round it
REACH = 40       # how far out the tool needs to get

p = K.build_all(0, 0, mark=False)
ours = {n: p[n] for n in ("bar bracket", "fork bracket", "fork disc", "bar disc")}
bike = {c.label.replace("f26bakfiets_", "").split("_Default")[0]: c for c in C.asm.children
        if not any(o in c.label for o in ("steering_rod", "ball_joint", "Part1", "9546K431"))}


def tool(face_pt, out_dir, r=TOOL_R, reach=REACH):
    a = np.asarray(face_pt, float) + 0.2 * out_dir
    return K.cyl_between(a, a + reach * out_dir, r * 2)


ends = []   # (bolt name, end, face point, outward direction)
e = K.ends()
x1 = min(e["left"]["bar_stop"][0], e["right"]["bar_stop"][0])
xm = x1 - K.BAR_BRACKET_T / 2
for s in (1, -1):
    ends.append((f"bar bracket bolt y {s * BAR_BOLT_Y}", "head", (xm, s * BAR_BOLT_Y, 4), np.array([0, 0, 1.0])))
    ends.append((f"bar bracket bolt y {s * BAR_BOLT_Y}", "nut", (xm, s * BAR_BOLT_Y, -4), np.array([0, 0, -1.0])))
fpl = K.fork_plane()
fx, fy = np.array(tuple(fpl.x_dir)), np.array(tuple(fpl.y_dir))


def loc(pl, x, y, z):
    v = pl.from_local_coords((x, y, z))
    return (v.X, v.Y, v.Z)


for s in (1, -1):
    z = K.FORK_BASE_BOTTOM + 9
    ends.append((f"fork bracket bolt y {s * K.FORK_BOLT_Y}", "head (back)", loc(fpl, -K.FORK_LUG_X, s * K.FORK_BOLT_Y, z), -fx))
    if hasattr(K, "FORK_NUT_NOTCH"):   # 2 Dec: nut room is the base plate notch, a socket reaches 28 mm out
        ends.append((f"fork bracket bolt y {s * K.FORK_BOLT_Y}", "nut (front)", loc(fpl, K.FORK_LUG_FRONT_X, s * K.FORK_BOLT_Y, z), fx, TOOL_R, K.FORK_NUT_NOTCH[1] - K.FORK_LUG_FRONT_X - 1))
    else:
        ends.append((f"fork bracket bolt y {s * K.FORK_BOLT_Y}", "nut (front)", loc(fpl, K.FORK_LUG_X, s * K.FORK_BOLT_Y, z), fx))
zb = K.FORK_S - K.DISC_T / 2 + K.CLAMP_BOLT_UP
for f in K.CLAMP_BOLT_X:
    ends.append((f"fork disc bolt x {f}", "head", loc(fpl, f, CLAMP_FACE_Y, zb), fy))
    ends.append((f"fork disc bolt x {f}", "nut", loc(fpl, f, -CLAMP_FACE_Y, zb), -fy))

bad = 0
for name, end, pt, d, *size in ends:
    t = tool(pt, d, *size)
    hits = []
    for pn, part in list(ours.items()) + list(bike.items()):
        v = t.intersect(part)
        vol = sum(x.volume for x in v.solids()) if v is not None else 0
        if vol > 0.5:
            hits.append(f"{pn} {vol:.0f} mm3")
    print(f"{name:32s} {end:12s} {'BLOCKED by ' + ', '.join(hits) if hits else 'clear'}", flush=True)
    bad += bool(hits)
print(f"{bad} blocked of {len(ends)}")
print("DONE")
