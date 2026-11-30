"""Faces of each print file that point down more than 45 deg off vertical and sit above
the plate: these need supports or bridging. Reports their area and height range."""
import glob, os
import numpy as np
import pyvista as pv
for d in ("step/print",):
    print(d)
    for f in sorted(glob.glob(d + "/*.stl")):
        if "stop" in os.path.basename(f):
            continue
        m = pv.read(f).compute_normals(cell_normals=True, point_normals=False)
        m = m.compute_cell_sizes()
        nz = m["Normals"][:, 2]
        cz = m.cell_centers().points[:, 2]
        bad = (nz < -0.7072) & (cz > 0.05)
        hz = cz[bad]
        print(f"  {os.path.basename(f)[:-4]}: overhang {m['Area'][bad].sum():.0f} mm2"
              + (f", heights {hz.min():.1f} to {hz.max():.1f}" if bad.any() else ""))
