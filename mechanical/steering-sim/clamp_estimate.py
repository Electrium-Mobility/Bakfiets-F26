"""Rough numbers for the fork disc clamp: the force the two M6 bolts need to close the
slit onto the steerer, the torque the clamp then holds, and the stresses in the plastic.
Thin curved beam (Castigliano) for the split ring: an estimate, not a guarantee. Test the
printed part on the measured steerer (see the bottom of the printout)."""
import numpy as np
import cable as K

E = {"PLA": 2500.0, "PETG": 1800.0}      # MPa, printed parts are below the filament figure
MU = 0.3                                  # plastic on painted steel, low end
T_NEED = 50.0                             # N m through the clamp: a kerb hit with the fork on its stop
r_i = K.STEER_D / 2 + K.FORK_BORE_CLEAR
r_o = K.DISC_R
t = r_o - r_i                             # ring depth
h = K.DISC_T + K.FORK_CAP_T              # ring height, 20 mm (grooves ignored)
R = (r_i + r_o) / 2
a = -np.mean(K.CLAMP_BOLT_X)              # bolt line from the steering axis
I = h * t ** 3 / 12
close = np.pi * 2 * K.FORK_BORE_CLEAR    # slit closure before the bore touches the steerer
print(f"ring: bore {2 * r_i:.1f} mm, outside {2 * r_o:.0f}, height {h:.0f}, slit {K.FORK_SLIT_W} mm")
print(f"slit closes {close:.2f} mm before the bore grips, {K.FORK_SLIT_W - close:.2f} mm left to spare")
for mat, e in E.items():
    flex = 2 * R / (e * I) * (np.pi * a ** 2 + np.pi * R ** 2 / 2)   # mm per N of bolt force, both bolts together
    f_close = close / flex
    f_grip = T_NEED / (MU * np.pi * K.STEER_D / 1000)
    total = f_close + f_grip
    print(f"{mat}: {f_close:.0f} N to close the gap + {f_grip:.0f} N to hold {T_NEED:.0f} N m = {total:.0f} N, "
          f"{total / 2:.0f} N per bolt")
flex_pla = 2 * R / (E["PLA"] * I) * (np.pi * a ** 2 + np.pi * R ** 2 / 2)
service = (close / flex_pla + T_NEED / (MU * np.pi * K.STEER_D / 1000)) / 2   # per bolt, stiffer material
per_bolt = 2 * service
print(f"design per bolt with factor 2: {per_bolt:.0f} N")
print(f"  M6 8.8 bolt: about 10000 N preload at 10 N m; this needs about {0.2 * per_bolt * 0.006:.1f} N m")
washer = np.pi / 4 * (12 ** 2 - 6.4 ** 2)
print(f"  under a 12 mm washer: {per_bolt / washer:.0f} MPa on the plastic (PLA yields about 50 to 60)")
# Ring section behind the bore (1 Dec): the disc is cut back to a lug round the slit, so the
# bolt pull bends the ring where it is thinnest, from the bore out to the filleted corner of
# the cut. Plain beam, bolt force taken about the section's middle; the steerer pushing back
# on the bore once it grips takes some of this, so it is on the high side.
SEC_DEG, SEC_R = 151, 34.9           # from ring_section.py: thinnest section and how far it runs out
t_sec = SEC_R - r_i
mid = (r_i + SEC_R) / 2 * np.array([np.cos(np.radians(SEC_DEG)), np.sin(np.radians(SEC_DEG))])
arm_sec = abs(np.mean(K.CLAMP_BOLT_X) - mid[0])     # bolts pull along y, so the arm runs along x
z_sec = h * t_sec ** 2 / 6
print(f"  ring section behind the bore: {t_sec:.1f} mm deep, {h:.0f} high, bolt line {arm_sec:.1f} mm from its middle")
for f, name in ((service, "in use"), (per_bolt, "with factor 2")):
    print(f"    bending {2 * f * arm_sec / z_sec:.0f} MPa {name} (PETG yields about 45 to 50 printed, PLA 50 to 60)")
