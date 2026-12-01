"""STL files for the printed cable steering parts, straight ahead, placed on the build
plate in the orientation each one prints in without supports (27 Nov print review):
- discs lie flat; the fork disc lies top face down, with its stop tab flush with that face;
- both halves of the handlebar bracket lie on a side face (every piece spans the same 10 mm);
- both pieces of the fork bracket lie on the bottom face the clamp ring, base plate and uprights share;
- the fork disc's clamp slit runs through the hub, disc and cap.
Each file is checked closed and manifold, and the face on the plate is reported."""
import os
import sys
import numpy as np
import pyvista as pv
from build123d import Plane, Box, Location, export_stl
import cable as K

out_dir = sys.argv[1] if len(sys.argv) > 1 else "step/print"
os.makedirs(out_dir, exist_ok=True)
p = K.build_all(0, 0, mark=False)


def on_plate(shape):
    """Moves a shape so it sits on z = 0, centred on x and y."""
    bb = shape.bounding_box()
    return shape.moved(Location((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)))


parts = {}
# Discs: their own axis becomes z. The handlebar disc has no extras, so either face works.
bar_pl = Plane(origin=tuple(K.BAR_DISC), z_dir=tuple(-K.BAR_DIR))
parts["handlebar disc"] = on_plate(bar_pl.to_local_coords(p["bar disc"]))
# Fork disc upside down: the steering axis pointing down becomes z, so the top face is on the plate.
fork_pl = Plane(origin=tuple(K.FORK_DISC), x_dir=tuple(K.in_plane(K.X, K.FORK_DIR)), z_dir=tuple(K.FORK_DIR))
parts["fork disc"] = on_plate(fork_pl.to_local_coords(p["fork disc"]))
# Handlebar bracket: split through the main tube clamp at z = 0, then laid on its front face
bb = p["bar bracket"]
big = 400
lower = bb.cut(Box(big, big, big, align=None).moved(Location((-big / 2, -big / 2, 0))))
upper = bb.cut(Box(big, big, big, align=None).moved(Location((-big / 2, -big / 2, -big))))
side_pl = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))
parts["handlebar bracket, lower"] = on_plate(side_pl.to_local_coords(lower))
parts["handlebar bracket, clamp cap"] = on_plate(side_pl.to_local_coords(upper))
# Fork bracket: two pieces split through the steering axis (30 Nov). Both lie on the bottom
# face they share with the ring, base plate and uprights. The front half is the big one.
fpl = K.fork_plane()
up_pl = Plane(origin=tuple(K.FORK_POINT), x_dir=fpl.x_dir, z_dir=fpl.z_dir)
front, back = sorted(p["fork bracket"].solids(), key=lambda s: -s.volume)
parts["fork bracket, front"] = on_plate(up_pl.to_local_coords(front))
parts["fork bracket, back cap"] = on_plate(up_pl.to_local_coords(back))

if __name__ == "__main__":
    for name, shape in parts.items():
        path = os.path.join(out_dir, name + ".stl")
        export_stl(shape, path, tolerance=0.02, angular_tolerance=0.1)
        m = pv.read(path).clean(tolerance=1e-4)            # merge seam vertices so the mesh is closed
        m.save(path, binary=True)
        assert m.n_open_edges == 0 and m.is_manifold, name
        bb = shape.bounding_box()
        # area of faces lying on the plate (z = 0, normal straight down)
        cells = m.compute_normals(cell_normals=True, point_normals=False)
        cz = cells.cell_centers().points[:, 2]
        nz = cells["Normals"][:, 2]
        area = cells.compute_cell_sizes()["Area"]
        on_bed = area[(cz < 1e-3) & (nz < -0.999)].sum()
        print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {shape.volume / 1000:.1f} cm3, "
              f"valid {shape.is_valid}, closed and manifold, {on_bed:.0f} mm2 on the plate")
