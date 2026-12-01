"""Pictures of the print files lying on the build plate as they print: one picture per
part (views/print_<name>.png, two views each) and one of all of them (views/print_parts.png)."""
import pyvista as pv
pv.OFF_SCREEN = True
files = ["handlebar disc", "fork disc", "handlebar bracket, lower", "handlebar bracket, clamp cap", "fork bracket, front", "fork bracket, back cap"]


def add(p, n):
    m = pv.read(f"step/print/{n}.stl")
    b = m.bounds
    pad = 15
    plate = pv.Box(bounds=(b[0] - pad, b[1] + pad, b[2] - pad, b[3] + pad, -2, 0))
    p.add_mesh(plate, color="#bdbdbd")
    p.add_mesh(m, color="#ff9f1c" if "disc" in n else "#d62728", smooth_shading=False, show_edges=False)
    p.set_background("white")


for n in files:
    p = pv.Plotter(off_screen=True, window_size=(1400, 650), shape=(1, 2), border=False)
    for i, (az, el) in enumerate(((30, 25), (210, 25))):
        p.subplot(0, i)
        add(p, n)
        p.view_isometric()
        p.camera.azimuth = az
        p.camera.elevation = el
        p.reset_camera()
        p.add_text(f"{n}, {'front' if i == 0 else 'back'} view", position="upper_edge", font_size=11, color="black")
    p.screenshot(f"views/print_{n.replace(', ', '_').replace(' ', '_')}.png")
    p.close()

p = pv.Plotter(off_screen=True, window_size=(2520, 700), shape=(1, len(files)), border=False)
for i, n in enumerate(files):
    p.subplot(0, i)
    add(p, n)
    p.add_text(n, position="upper_edge", font_size=10, color="black")
    p.view_isometric()
    p.camera.azimuth = 20
    p.reset_camera()
p.screenshot("views/print_parts.png")
print("saved")
