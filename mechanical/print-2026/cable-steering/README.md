# Cable steering, printed parts

Six printed parts hold the [cable steering](../../../docs/steering/cable/README.md) on the bike: two discs with cable grooves, and two brackets printed as two pieces apiece. Everything prints in PETG with supports off, and eight M6 bolts hold it all on.

![The six parts on the bed in the top row and from below in the bottom row with the face on the bed in blue](../../../docs/steering/cable/images/print-faces.png)

*Top row: the parts as they sit on the print bed. Bottom row: the same parts from below, with the face on the bed in blue.*

## Measure before printing the fork disc

The fork disc clamps the fork steerer, and its bore still comes from a guess. Lift the black Zitto collar off the top of the head tube and measure these with calipers:

| What to measure | Guess in the model | Name in `cable.py` |
| --- | --- | --- |
| Steerer outside diameter | 28.6 mm (1 1/8 in) | `STEER_D` |
| Steerer height above the top headset cup | 14 mm | `STUB_H` |
| Top headset cup height above the head tube | 8 mm | `CUP_H` |
| Top headset cup outside diameter | 50 mm | `CUP_OD` |

If a number differs from the guess, change it in `cable.py` and export the files again (see [Change a size](#change-a-size)). The fork disc grips about 1 mm of size difference, so a wrong steerer size means a reprint.

The other five parts are ready to print as they are. The one-piece fork bracket printed on 30 Nov cracked in its ring, so print `fork-bracket-front.stl` and `fork-bracket-back-cap.stl` in its place. Measured on 27 Nov and already in the model: head tube 46 mm, main tube 44 mm. The kickstand exists only in the CAD, so the handlebar disc has room below it.

## Files

| Where | What it holds |
| --- | --- |
| [`print/`](print) | The six STL files, already turned onto the face they print on |
| [`step/`](step) | The same six parts as STEP files, to open in SolidWorks or Fusion |
| [`mechanical/steering-sim`](../../steering-sim/README.md) | The code behind every part, and the checks |
| [`cable_parts.step`](../../steering-sim/cable_parts.step) | Every new part in place on the bike, steering straight ahead, in the main assembly's coordinates |

## Print

| File | Size (mm) | Plastic | Face on the bed |
| --- | --- | --- | --- |
| `fork-disc.stl` | 125 x 120 x 21 | 178 cm³, about 226 g | Top face. The stop tab sits flush with it |
| `handlebar-disc.stl` | 120 x 120 x 15 | 142 cm³, about 181 g | Bottom face |
| `fork-bracket-front.stl` | 67 x 107 x 59 | 88 cm³, about 112 g | The flat bottom face, shared by the clamp ring and the uprights |
| `fork-bracket-back-cap.stl` | 28 x 88 x 18 | 12 cm³, about 15 g | The flat bottom face |
| `handlebar-bracket-lower.stl` | 126 x 81 x 10 | 38 cm³, about 48 g | A side face |
| `handlebar-bracket-clamp-cap.stl` | 88 x 28 x 10 | 6 cm³, about 7 g | A side face |

The masses assume full infill in PETG (1.27 g/cm³), so a normal print weighs less.

- Use PETG, 0.2 mm layers, 4 walls and 40 % infill, with supports off.
- Print every file the way it comes. All six already lie on their print face.
- Every overhang leans 45° or less. The cable grooves have one square wall and one 45° wall. The only flat tops are short bridges over the bolt and cable holes.
- Printed holes come out about 0.2 mm small. If the fork disc goes onto the steerer tight, sand or ream the bore.

![Section through both disc rims as printed. The grooves have a flat step below and a 45° wall above](../../../docs/steering/cable/images/groove-section.png)

## Hardware

| Part | Qty | Goes in |
| --- | --- | --- |
| M6 x 40 hex bolt, class 8.8 | 4 | Fork disc clamp (2), handlebar disc to the handlebar arm (2) |
| M6 x 25 hex bolt, class 8.8 | 2 | Fork bracket split |
| M6 x 20 hex bolt, class 8.8 | 2 | Handlebar bracket clamp |
| M6 hex nut | 8 | One on every bolt. Nylon lock nuts hold better if you have them |
| M6 washer, 12 mm across | 18 | Under every bolt head and nut, and stacked 2.3 mm thick between the handlebar disc and the arm |

Every bolt head and nut sits on a flat face with room for a 10 mm spanner or socket, so plain hex bolts work everywhere.

Tighten the two fork disc clamp bolts to 3 to 3.5 N·m. Snug the rest to 2 to 3 N·m. Harder tightening crushes the plastic.

The cables, housings and barrel adjusters are in the buy list on the [design page](../../../docs/steering/cable/README.md).

## Assemble

Set the handlebars and the front wheel straight ahead before fitting anything, and keep them there until both cables are tight.

**Fork end**

1. Undo the bolt in the black Zitto collar on top of the head tube and lift the collar off. Keep its top cap and the bolt through its middle.
2. Slide the fork disc onto the steerer with the stop tab pointing forward, until it sits on the headset's top cover. Put the top cap on the disc and tighten its bolt until the fork turns freely with zero play in the headset.
3. A lug 28 mm wide on the back of the disc holds the slit. Push an M6 x 40 bolt with a washer through the lug from the left side, across the slit, and put a washer and a nut on the right side. Fit the second bolt the same way, then tighten both to 3 to 3.5 N·m with two 10 mm spanners.

![The fork disc from the left with the holes for the bolt heads](../../../docs/steering/cable/images/part-fork-disc-left.png)

4. Put the fork bracket front half round the front of the head tube below the cup, with the uprights on both sides of the disc's front edge. Put the back cap round the back. The ring is 46.5 mm across, 0.4 mm over the head tube, so both halves go on by hand with no force. Push an M6 x 25 bolt with a washer through both lugs from the back cap side, and put a washer and a nut on the front. The notch in the base plate in front of the nut gives a spanner or socket room. Fit the second bolt the same way. Tighten both evenly to 2 to 3 N·m so the 1.5 mm gap closes the same amount on both sides.

![Fork bracket step with both halves bolted round the head tube](../../../docs/steering/cable/images/fork-step-5.png)

**Handlebar end**

5. Drill two 6.5 mm holes through the handlebar arm on its centreline, 25 mm and 45 mm from the post centre.
6. Bolt the handlebar disc under the arm with two M6 x 40 bolts, nuts on top of the arm and a 2.3 mm stack of washers between the disc and the arm.
7. Close the handlebar bracket round the main tube just in front of the disc, cap on top, with the two M6 x 20 bolts.

![The handlebar disc bolted under the handlebar arm](../../../docs/steering/cable/images/handlebar-end.png)

**Cables**

8. Push the cable's free end into a handlebar disc anchor hole, out through the 2 mm slot and into the groove. Pull until the barrel nipple drops into the 16 mm hole and seats against the slot end. Lay the cable in its groove round to the side of the disc, then forward through the stop plate.
9. On both stops, put a penny washer against the plastic, then the ferrule, then the housing with its inline adjuster. Route the housing under the main tube, up in front of the cargo box and into the fork stop.
10. On the fork end, run the cable through the stop and round 60° of groove to the anchor slot. Push the end through the slot into the anchor hole, pull it hand tight, fit the screw-on nipple 5 mm past the slot, trim the tail and pull the cable back until the nipple seats. The left cable uses the upper groove on both discs, and the right cable the lower one.
11. Turn both inline adjusters out until the handlebars move the wheel with zero free play. Tighten both by the same amount. If the handlebars sit off centre, turn one adjuster in and the other out by the same amount.

Then run the tests under Testing before riding on the [design page](../../../docs/steering/cable/README.md) before riding.

## Change a size

Every size sits near the top of [`cable.py`](../../steering-sim/cable.py). After changing one, run these in `mechanical/steering-sim`:

```
.venv\Scripts\python export_prints.py
.venv\Scripts\python export_steps.py
.venv\Scripts\python overhang_check.py
.venv\Scripts\python stop_check.py
```

`export_prints.py` writes the STL files to `step\print` and `export_steps.py` writes the STEP files to `step\print_step`. Copy both sets into this folder with the names used here. `overhang_check.py` lists every face steeper than 45°, and `stop_check.py` finds the angle where the stop tab meets the fork bracket. The full clearance check, `cable_check.py`, takes about 15 minutes.

## Still open

- The steerer and top cup sizes above, before the fork disc goes on the printer.
- The handlebar arm. The nut on the bolt nearest the post sits 3.5 mm from the post in the CAD, and the bike has a wider black part under its lower headset cup. If the nut hits it, drill both holes further out along the arm, for example 35 mm and 50 mm, and drill the disc to match.
- Strength. The fork disc clamp numbers come from a hand calculation: about 1250 N per bolt to hold a 50 N·m kerb hit through the fork disc. The fork bracket split still needs a calculation. The hang test on the design page checks both on the bike.
