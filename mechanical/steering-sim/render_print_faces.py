"""One picture of all print files: top row as they sit on the plate, bottom row seen
from underneath with the face on the plate in blue. views/print_faces.png"""
import numpy as np
import pyvista as pv
pv.OFF_SCREEN = True
files = ["handlebar disc", "fork disc", "handlebar bracket, lower", "handlebar bracket, clamp cap", "fork bracket, front", "fork bracket, back cap"]
p = pv.Plotter(off_screen=True, window_size=(2880, 1100), shape=(2, len(files)), border=False)
for i, n in enumerate(files):
    m = pv.read(f"step/print/{n}.stl").compute_normals(cell_normals=True, point_normals=False)
    cz = m.cell_centers().points[:, 2]
    on_bed = (cz < 1e-3) & (m["Normals"][:, 2] < -0.999)
    face, rest = m.extract_cells(np.where(on_bed)[0]), m.extract_cells(np.where(~on_bed)[0])
    colour = "#ff9f1c" if "disc" in n else "#d62728"
    for row in (0, 1):
        p.subplot(row, i)
        p.set_background("white")
        p.add_mesh(rest, color=colour)
        p.add_mesh(face, color="#1e88e5")
        if row == 0:
            b = m.bounds
            p.add_mesh(pv.Box(bounds=(b[0] - 15, b[1] + 15, b[2] - 15, b[3] + 15, -2.5, -0.5)), color="#bdbdbd", opacity=0.6)
            p.add_text(n, position="upper_edge", font_size=11, color="black")
            p.view_isometric()
            p.camera.azimuth = 20
        else:
            p.add_text("from below, print face blue", position="upper_edge", font_size=10, color="black")
            p.view_isometric()
            p.camera.elevation = -70
            p.camera.azimuth = 20
        p.reset_camera()
p.screenshot("views/print_faces.png")
print("saved")
