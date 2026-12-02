# Pen sketches in the pigtail-hookup.py style: the four light strips on the breadboard,
# and the ILI9341 screen on the ESP32-S3. Usage: python breadboard_wiring.py <out_dir>
import sys, os, itertools
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc
plt.rcParams['font.family'] = 'Ink Free'
plt.rcParams['path.sketch'] = (0.5, 60, 1.2)
OUT = sys.argv[1]
INK, GRAY = '#1a1a1a', '#8a8a8a'
WIRE = {'power': '#c0392b', 'data': '#d4a017', 'ground': INK}
LW = 2.4

# ESP32-S3 DevKitC-1 left pin row, USB at the bottom (Espressif v1.1 pin layout)
ESP = ['3V3', '3V3', 'RST', '4', '5', '6', '7', '15', '16', '17', '18', '8', '3', '46',
       '9', '10', '11', '12', '13', '14', '5V', 'GND']
EX = 96          # x of the pin row
PITCH = 3.4


def py(i):       # y of ESP pin row i (0-based)
    return 80 - i * PITCH


def new(title):
    fig, ax = plt.subplots(figsize=(13, 9.6), facecolor='white')
    ax.set_xlim(0, 130); ax.set_ylim(-2, 94); ax.axis('off')
    ax.text(65, 91, title, fontsize=21, color=INK, ha='center', va='center')
    return fig, ax


def t(ax, x, y, s, fs=13, c=INK, ha='center', va='center'):
    ax.text(x, y, s, fontsize=fs, color=c, ha=ha, va=va)


def esp(ax, used):
    ax.add_patch(Rectangle((EX - 1.6, py(21) - 3), 26, py(0) - py(21) + 6, fill=False, ec=INK, lw=2.2))
    t(ax, EX + 15, py(0) + 6, 'ESP32-S3', fs=15)
    for i, name in enumerate(ESP):
        on = i in used
        ax.add_patch(Circle((EX, py(i)), 0.8, fc=INK if on else 'white', ec=INK if on else GRAY, lw=1.3))
        t(ax, EX + 2.5, py(i), name, fs=11.5, c=INK if on else GRAY, ha='left')
    ax.add_patch(Rectangle((EX + 8, py(21) - 6), 6, 3, fill=False, ec=INK, lw=1.5))
    t(ax, EX + 11, py(21) - 8.5, 'usb to the laptop', fs=12, c=GRAY)


def hop_line(ax, x, y0, y1, hops, c):
    lo, hi = sorted((y0, y1))
    y = lo
    for h in sorted(hops):
        ax.plot([x, x], [y, h - 1.1], color=c, lw=LW)
        ax.add_patch(Arc((x, h), 2.2, 2.2, theta1=-90, theta2=90, color=c, lw=LW))
        y = h + 1.1
    ax.plot([x, x], [y, hi], color=c, lw=LW)


def hline_hops(ax, y, x0, x1, hops, c):
    lo, hi = sorted((x0, x1))
    x = lo
    for h in sorted(hops):
        ax.plot([x, h - 1.1], [y, y], color=c, lw=LW)
        ax.add_patch(Arc((h, y), 2.2, 2.2, theta1=0, theta2=180, color=c, lw=LW))
        x = h + 1.1
    ax.plot([x, hi], [y, y], color=c, lw=LW)


def legend(ax, note):
    for i, (k, s) in enumerate([('power', 'red = power'), ('data', 'yellow = data'), ('ground', 'black = ground')]):
        x = 2 + i * 27
        ax.plot([x, x + 5], [0, 0], color=WIRE[k], lw=2.6)
        t(ax, x + 6.5, 0, s, ha='left')
    t(ax, EX - 4, py(21) - 6, note, fs=11, c=GRAY, ha='right')


# ============================ the four strips ============================
fig, ax = new('wiring the four light strips')
RM, RP = 5, 11            # x of the GND rail and the 5V rail
TOP, BOT = 80, py(21) - 2
for x, sign, lab in ((RM, '-', 'GND'), (RP, '+', '5V')):
    ax.add_patch(Rectangle((x - 1.4, BOT), 2.8, TOP - BOT, fill=False, ec=INK, lw=1.6))
    for yy in range(int(BOT) + 2, int(TOP), 3):
        ax.add_patch(Rectangle((x - 0.35, yy - 0.35), 0.7, 0.7, fc=GRAY, ec=GRAY, lw=0))
    t(ax, x, TOP + 2.5, sign, fs=16)
    t(ax, x, TOP + 6, lab, fs=12, c=GRAY)

strips = [('strip 1', 'front bar'), ('strip 2', 'back bar'), ('strip 3', 'left side'), ('strip 4', 'right side')]
SX0, SX1 = 24, 44
for k, (a, b) in enumerate(strips):
    c = 72 - k * 15
    ax.add_patch(Rectangle((SX0, c - 5), SX1 - SX0, 10, fill=False, ec=INK, lw=1.8))
    t(ax, (SX0 + SX1) / 2, c, f'{a}\n{b}', fs=13)
    # 5V to the + rail, ground to the - rail with a hop over the + rail
    ax.plot([SX0, RP], [c + 2.5, c + 2.5], color=WIRE['power'], lw=LW)
    ax.add_patch(Circle((RP, c + 2.5), 0.7, fc=INK, ec=INK))
    hline_hops(ax, c - 2.5, RM, SX0, [RP], WIRE['ground'])
    ax.add_patch(Circle((RM, c - 2.5), 0.7, fc=INK, ec=INK))
    # data to its own pin
    pin = py(4 + k)
    jx = 52 + k * 7
    ax.plot([SX1, jx], [c, c], color=WIRE['data'], lw=LW)
    ax.plot([jx, jx], [c, pin], color=WIRE['data'], lw=LW)
    ax.plot([jx, EX - 0.8], [pin, pin], color=WIRE['data'], lw=LW)
    t(ax, SX1 + 1, c + 1.6, 'data', fs=10.5, c=GRAY, ha='left')

ax.plot([EX - 0.8, RP], [py(20), py(20)], color=WIRE['power'], lw=LW)
ax.add_patch(Circle((RP, py(20)), 0.7, fc=INK, ec=INK))
hline_hops(ax, py(21), RM, EX - 0.8, [RP], WIRE['ground'])
ax.add_patch(Circle((RM, py(21)), 0.7, fc=INK, ec=INK))
esp(ax, {4, 5, 6, 7, 20, 21})
legend(ax, 'go by the names printed on the ESP32')
fig.savefig(os.path.join(OUT, '42-breadboard-strips.png'), dpi=110, bbox_inches='tight', facecolor='white')
plt.close(fig)

# ============================ the screen ============================
fig, ax = new('wiring the screen')
SCR = ['VCC', 'GND', 'CS', 'RESET', 'DC', 'SDI (MOSI)', 'SCK', 'LED', 'SDO (MISO)',
       'T_CLK', 'T_CS', 'T_DIN', 'T_DO', 'T_IRQ']
TO = {'VCC': (0, 'power'), 'GND': (21, 'ground'), 'CS': (15, 'data'), 'RESET': (11, 'data'),
      'DC': (14, 'data'), 'SDI (MOSI)': (16, 'data'), 'SCK': (17, 'data'), 'LED': (1, 'power'),
      'SDO (MISO)': (18, 'data')}
HX = 42                    # x of the screen's pin row


def sy(j):
    return 74 - j * PITCH


ax.add_patch(Rectangle((4, sy(13) - 4), HX + 1.6 - 4, sy(0) - sy(13) + 8, fill=False, ec=INK, lw=2.2))
ax.add_patch(Rectangle((8, sy(9)), 16, 24, fill=False, ec=GRAY, lw=1.4))
t(ax, 16, sy(9) + 12, 'screen', fs=15)
t(ax, 16, sy(9) - 4, 'ILI9341', fs=12, c=GRAY)
wires = []
for j, name in enumerate(SCR):
    on = name in TO
    ax.add_patch(Circle((HX, sy(j)), 0.8, fc=INK if on else 'white', ec=INK if on else GRAY, lw=1.3))
    t(ax, HX - 2.5, sy(j), name, fs=11.5, c=INK if on else GRAY, ha='right')
    if on:
        wires.append((sy(j), py(TO[name][0]), WIRE[TO[name][1]]))

cols = [50 + 4.5 * i for i in range(len(wires))]


def crossings(order):
    segs = []
    for (s, d, _), jx in zip(wires, order):
        segs.append(((HX, jx, s), (jx, s, d), (jx, EX, d)))
    n = 0
    for a in range(len(segs)):
        for b in range(len(segs)):
            if a == b:
                continue
            vx, v0, v1 = segs[a][1]
            lo, hi = sorted((v0, v1))
            for (h0, h1, hy) in (segs[b][0], segs[b][2]):
                if min(h0, h1) < vx < max(h0, h1) and lo < hy < hi:
                    n += 1
    return n


best = min(itertools.permutations(cols), key=crossings)
for (s, d, c), jx in zip(wires, best):
    hops = []
    for (s2, d2, _), jx2 in zip(wires, best):
        for (h0, h1, hy) in ((HX, jx2, s2), (jx2, EX, d2)):
            if min(h0, h1) < jx < max(h0, h1) and min(s, d) < hy < max(s, d):
                hops.append(hy)
    ax.plot([HX + 0.8, jx], [s, s], color=c, lw=LW)
    hop_line(ax, jx, s, d, hops, c)
    ax.plot([jx, EX - 0.8], [d, d], color=c, lw=LW)
t(ax, 20, sy(13) - 7, 'leave the T_ touch pins empty', fs=12, c=GRAY)
esp(ax, {0, 1, 11, 14, 15, 16, 17, 18, 21})
legend(ax, 'go by the names printed on the screen and the ESP32')
fig.savefig(os.path.join(OUT, '43-breadboard-screen.png'), dpi=110, bbox_inches='tight', facecolor='white')
print('crossings', crossings(best))
