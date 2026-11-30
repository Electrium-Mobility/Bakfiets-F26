"""Every new part of the cable steering in place on the bike, steering straight ahead, in
the main assembly's coordinates: cable_parts.step, to open in SolidWorks next to the bike."""
from build123d import Compound, export_step
import cable as K

parts = K.build_all(0, 0, mark=False)
shapes = []
for name, shape in parts.items():
    shape.label = name
    shapes.append(shape)
export_step(Compound(children=shapes), "cable_parts.step")
print("saved cable_parts.step,", len(shapes), "parts")
