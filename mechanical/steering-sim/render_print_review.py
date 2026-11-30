"""Close-ups of the parts changed after the 27 Nov print review, on the bike:
fork end straight and at 35 deg right, and the handlebar end. views/review_*.png"""
import pyvista as pv
import render_cable as RC
pv.OFF_SCREEN = True
SHOTS = {
    "fork_front_right": (0, [(900, -260, 640), (680, 0, 520), (0, 0, 1)]),
    "fork_front_right_35": (35, [(900, -260, 640), (680, 0, 520), (0, 0, 1)]),
    "fork_left_low": (0, [(760, 260, 470), (680, 0, 520), (0, 0, 1)]),
    "bar_front_left": (0, [(260, 220, -10), (50, 0, -50), (0, 0, 1)]),
}
for n, (a, cam) in SHOTS.items():
    p = pv.Plotter(off_screen=True, window_size=(1600, 1000))
    p.set_background("white")
    RC.scene(p, float(a))
    p.camera_position = cam
    p.screenshot(f"views/review_{n}.png")
    p.close()
    print("saved", n, flush=True)
