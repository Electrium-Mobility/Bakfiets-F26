"""STEP files of the print parts in print orientation, one plain part per file (no product
tree: SolidWorks opens build123d's export_step files as assemblies). Writes
step/print_step/<name>.step for ImportParts.exe."""
import os
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
import export_prints as E

os.makedirs("step/print_step", exist_ok=True)
Interface_Static.SetCVal_s("write.step.schema", "AP214")
Interface_Static.SetCVal_s("write.step.unit", "MM")
for name, shape in E.parts.items():
    path = "step/print_step/" + name.replace(", ", " - ") + ".step"
    w = STEPControl_Writer()
    w.Transfer(shape.solids()[0].wrapped, STEPControl_AsIs)
    w.Write(path)
    print(path, f"{shape.volume / 1000:.1f} cm3")
