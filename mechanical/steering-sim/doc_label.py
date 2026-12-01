"""Labels for rendered pictures, in the team's photo-label look: white rounded boxes with a
dark outline, black Ink Free text and slim black arrows with solid heads.

shot(plotter, path, labels) renders the plotter, projects each label's 3D target points
onto the picture and places the boxes by itself:
- a box goes outward from its own targets, away from the middle of all the targets, so
  arrows stay short and point inward
- boxes keep off the rendered part where they can (the part's pixels are found from the
  white background), stay inside the picture and never overlap
- every order of placing the labels is tried and the one with no crossing arrows and the
  least cost wins, so arrows never cross

Rules from him (30 Nov): at most four labels a picture, and no commas, colons or semicolons
in label text. Both are checked here.

A label is (targets, None, text) for automatic placement or (targets, (fx, fy), text) to
pin the box centre at fractions of the picture (used for the numbered assembly steps)."""
import itertools
import math
import numpy as np
import vtk
from PIL import Image, ImageDraw, ImageFont

FONT = r"C:\Windows\Fonts\Inkfree.ttf"
SS = 2
MAX_LABELS = 4


def screen_xy(plotter, point):
    """Pixel position (x from the left, y from the top) of a 3D point in the last render."""
    c = vtk.vtkCoordinate()
    c.SetCoordinateSystemToWorld()
    c.SetValue(*[float(v) for v in point])
    x, y = c.GetComputedDoubleDisplayValue(plotter.renderer)
    return x, plotter.window_size[1] - y


def _arrow(d, a, b):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L, W = 26 * SS, 10 * SS
    neck = (b[0] - L * math.cos(ang), b[1] - L * math.sin(ang))
    head = [b, (neck[0] - W * math.sin(ang), neck[1] + W * math.cos(ang)),
            (neck[0] + W * math.sin(ang), neck[1] - W * math.cos(ang))]
    d.line([a, neck], fill="white", width=8 * SS)
    d.polygon(head, fill="white", outline="white", width=5 * SS)
    d.line([a, neck], fill="#111", width=3 * SS)
    d.polygon(head, fill="#111")


def _box_edge(b, c, t):
    dx, dy = t[0] - c[0], t[1] - c[1]
    k = min((b[2] - c[0]) / dx if dx > 0 else (b[0] - c[0]) / dx if dx < 0 else 1e9,
            (b[3] - c[1]) / dy if dy > 0 else (b[1] - c[1]) / dy if dy < 0 else 1e9)
    return (c[0] + dx * k, c[1] + dy * k)


def _cross(p1, p2, q1, q2):
    """True when segments p1p2 and q1q2 cross (touching ends do not count)."""
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(q1, q2, p1), orient(q1, q2, p2)
    d3, d4 = orient(p1, p2, q1), orient(p1, p2, q2)
    return d1 * d2 < 0 and d3 * d4 < 0


def _seg_hits_box(a, b, box, pad=4):
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    for t in np.linspace(0.05, 0.95, 24):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if x0 < x < x1 and y0 < y < y1:
            return True
    return False


def _boxes_overlap(a, b, gap=10):
    return not (a[2] + gap < b[0] or b[2] + gap < a[0] or a[3] + gap < b[1] or b[3] + gap < a[1])


def check_text(text):
    bad = [ch for ch in ",;:" if ch in text]
    if bad:
        raise ValueError(f"label {text!r} has {''.join(bad)} (no commas, colons or semicolons)")


def _part_mask(img):
    """Integral image of the pixels that are not white background."""
    a = np.asarray(img.convert("RGB")).astype(int)
    m = (np.abs(a - 255).sum(axis=2) > 24).astype(np.int64)
    return np.pad(m, ((1, 0), (1, 0))).cumsum(0).cumsum(1)


def _cover(integ, box):
    h, w = integ.shape[0] - 1, integ.shape[1] - 1
    x0, y0 = int(max(0, box[0])), int(max(0, box[1]))
    x1, y1 = int(min(w, box[2])), int(min(h, box[3]))
    if x1 <= x0 or y1 <= y0:
        return 0.0
    s = integ[y1, x1] - integ[y0, x1] - integ[y1, x0] + integ[y0, x0]
    return s / ((box[2] - box[0]) * (box[3] - box[1]))


def _line_over_part(integ, a, b, skip=40):
    """Length in pixels of the arrow from a to b that runs over the part, leaving out the
    last skip pixels (the arrow has to end on the part)."""
    length = math.dist(a, b)
    if length <= skip:
        return 0.0
    n = max(2, int(length / 4))
    h, w = integ.shape[0] - 1, integ.shape[1] - 1
    t = np.linspace(0, 1 - skip / length, n)
    xi = np.clip((a[0] + (b[0] - a[0]) * t).astype(int), 0, w - 1)
    yi = np.clip((a[1] + (b[1] - a[1]) * t).astype(int), 0, h - 1)
    on = integ[yi + 1, xi + 1] - integ[yi, xi + 1] - integ[yi + 1, xi] + integ[yi, xi]
    return float(np.count_nonzero(on)) * (length - skip) / n


def _candidates(anchor, out_dir, bw, bh, w, h, margin):
    """Box centres around the anchor, best first by direction."""
    base = math.atan2(out_dir[1], out_dir[0])
    out = []
    for dev in range(-180, 180, 10):
        ang = base + math.radians(dev)
        for dist in range(75, 900, 25):          # at least 75 px of arrow, so it shows
            cx = anchor[0] + math.cos(ang) * (dist + bw / 2 * abs(math.cos(ang)))
            cy = anchor[1] + math.sin(ang) * (dist + bh / 2 * abs(math.sin(ang)))
            if bw / 2 + margin <= cx <= w - bw / 2 - margin and bh / 2 + margin <= cy <= h - bh / 2 - margin:
                out.append((cx, cy, abs(dev), dist))
    return out


def auto_place(img, labels, fs=40):
    """labels: list of (targets in pixels, None or (fx, fy), text). Returns the same list with
    every position filled in, as fractions of the picture."""
    w, h = img.size
    integ = _part_mask(img)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f = ImageFont.truetype(FONT, fs)
    pad, margin = 12, 10
    sizes = []
    for _, _, text in labels:
        b = probe.multiline_textbbox((0, 0), text, font=f, anchor="mm", align="center", spacing=6)
        sizes.append((b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad))
    anchors = [np.mean(np.array(t, float), axis=0) if len(t) else np.array([w / 2, h / 2]) for t, _, _ in labels]
    centroid = np.mean(anchors, axis=0) if len(anchors) > 1 else np.array([w / 2, h / 2])
    centre = np.array([w / 2, h / 2])
    fixed = {i for i, (_, pos, _) in enumerate(labels) if pos is not None}

    def box_at(i, cx, cy):
        bw, bh = sizes[i]
        return [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2]

    def arrows_of(i, box):
        c = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        return [(_box_edge(box, c, t), t) for t in labels[i][0]]

    def place(order):
        boxes, segs, total = {}, {}, 0.0
        for i in fixed:
            fx, fy = labels[i][1]
            boxes[i] = box_at(i, fx * w, fy * h)
            segs[i] = arrows_of(i, boxes[i])
        for i in order:
            if i in fixed:
                continue
            d = anchors[i] - centroid
            if np.linalg.norm(d) < 20:
                d = anchors[i] - centre
            if np.linalg.norm(d) < 1:
                d = np.array([0.0, -1.0])
            best = None
            for cx, cy, dev, dist in _candidates(anchors[i], d / np.linalg.norm(d), *sizes[i], w, h, margin):
                box = box_at(i, cx, cy)
                if any(_boxes_overlap(box, o) for o in boxes.values()):
                    continue
                if any(t[0] > box[0] - 6 and t[0] < box[2] + 6 and t[1] > box[1] - 6 and t[1] < box[3] + 6
                       for j in range(len(labels)) for t in labels[j][0]):
                    continue        # never cover a target, its own or another's
                my = arrows_of(i, box)
                if min(math.dist(a, b) for a, b in my) < 110:
                    continue        # every arrow at least 110 px from box edge to tip, so its line shows past the head
                cost =3000 * _cover(integ, box) + 1.0 * dist + 4.0 * dev
                for a, b in my:
                    cost += 4.0 * _line_over_part(integ, a, b)
                    for oth in segs.values():
                        for c, e in oth:
                            if _cross(a, b, c, e):
                                cost += 1e6
                    for j, ob in boxes.items():
                        if _seg_hits_box(a, b, ob):
                            cost += 1e5
                for j, oth in segs.items():      # earlier arrows through this box
                    for c, e in oth:
                        if _seg_hits_box(c, e, box):
                            cost += 1e5
                if len(my) > 1:                  # arrows of one label should fan out, not overlap
                    for (a, b), (c, e) in itertools.combinations(my, 2):
                        if _cross(a, b, c, e):
                            cost += 1e6
                if best is None or cost < best[0]:
                    best = (cost, box, my)
            if best is None:
                return None
            total += best[0]
            boxes[i], segs[i] = best[1], best[2]
        return total, boxes

    free = [i for i in range(len(labels)) if i not in fixed]
    best = None
    for order in itertools.permutations(free):
        r = place(order)
        if r and (best is None or r[0] < best[0]):
            best = r
    if best is None:
        raise RuntimeError("no room for the labels")
    if best[0] >= 1e5:
        print(f"  warning: labels could not avoid a crossing or a box (cost {best[0]:.0f})")
    out = []
    for i, (t, _, text) in enumerate(labels):
        b = best[1][i]
        out.append((t, (((b[0] + b[2]) / 2) / w, ((b[1] + b[3]) / 2) / h), text))
    return out


def draw_labels(img, labels, fs=40):
    """labels: list of (targets, (fx, fy) or None, text); targets is a list of pixel points,
    (fx, fy) the box centre as fractions of the picture, None for automatic placement."""
    if len(labels) > MAX_LABELS:
        raise ValueError(f"{len(labels)} labels, at most {MAX_LABELS} a picture")
    for _, _, text in labels:
        check_text(text)
    labels = auto_place(img, labels, fs)
    w, h = img.size
    im = img.convert("RGB").resize((w * SS, h * SS), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, fs * SS)
    p, m = 12 * SS, 8 * SS
    kw = dict(font=f, anchor="mm", align="center", spacing=6 * SS, stroke_width=1)
    placed = []
    for targets, (fx, fy), text in labels:
        lx, ly = fx * w * SS, fy * h * SS
        b = d.multiline_textbbox((lx, ly), text, **kw)
        lx += max(0, m + p - b[0]) - max(0, b[2] + p + m - w * SS)
        ly += max(0, m + p - b[1]) - max(0, b[3] + p + m - h * SS)
        b = d.multiline_textbbox((lx, ly), text, **kw)
        placed.append((targets, (lx, ly), text, [b[0] - p, b[1] - p, b[2] + p, b[3] + p]))
    for targets, c, text, box in placed:
        for t in targets:
            t = (t[0] * SS, t[1] * SS)
            _arrow(d, _box_edge(box, c, t), t)
    for targets, c, text, box in placed:
        d.rounded_rectangle(box, radius=12 * SS, fill="white", outline="#222", width=3 * SS)
        d.multiline_text(c, text, fill="#000", stroke_fill="#000", **kw)
    return im.resize((w, h), Image.LANCZOS)


def shot(plotter, path, labels=(), fs=40):
    """Render, then label. labels: (list of 3D points, None or (fx, fy), text)."""
    plotter.render()
    img = Image.fromarray(plotter.screenshot(return_img=True))
    px = [([screen_xy(plotter, q) for q in pts], pos, text) for pts, pos, text in labels]
    out = draw_labels(img, px, fs)
    out.save(path)
    return out
