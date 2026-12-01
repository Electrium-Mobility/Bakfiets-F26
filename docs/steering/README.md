# Steering for the Bakfiets

The bent rod on the bike flexes as it turns, and you feel this as play in the handlebars. The team modelled four replacements and chose cable steering, which is being printed now.

<img src="images/cable.gif" alt="The cable steering on the bike turning 35 degrees right and left" width="640">

1. Read the [cable steering design record](cable/README.md) for how the chosen design works and why it won.
2. Print and build it from the [print page](../../mechanical/print-2026/cable-steering/README.md).
3. Measure the steerer with the Zitto collar off before printing the fork disc.
4. Open the sections below for the problem with the bent rod and the three designs set aside.

This is the work for [#25](https://github.com/Electrium-Mobility/Bakfiets-F26/issues/25). The details are below if you need them, and ask there if you get stuck!

<details>
<summary>The problem with the bent rod</summary>

## The problem with the bent rod

<img src="images/bent-rod-problem.png" alt="The bent rod on the bike between its two ball joints" width="760">

The handlebars sit behind the cargo box and the fork sits in front of it. A straight rod between them would pass through the box, so the rod on the bike bends to go under the box and then up.

Both ends of the rod sit in ball joints, so the rod spins freely around the yellow line between the two balls. Its bend sits 220 mm off this line. Every turn of the handlebars swings the middle of the rod around and flexes it, and you feel this as play.

The bike also turns until something hits. The CAD shows a welded strip with two rubber bumpers on the head tube as a steering stop, and this strip exists only in the CAD.

<img src="images/bent-rod.gif" alt="The bent rod turning in the CAD with the CAD only welded strip in blue" width="640">

</details>

<details>
<summary>The four designs</summary>

## The four designs

All four were modelled on the 11 Nov CAD and checked against the frame, cargo box, wheel and fork through a full turn.

| Design | Verdict |
| --- | --- |
| [Cable](cable/README.md) | Chosen. Two discs joined by two brake cables, as on the Trek Fetch+ 4. It fixes the play and adds a stop. Being printed |
| [Stopper for the bent rod](stopper/README.md) | Adds a milled aluminium stop on the head tube and keeps the flex in the rod. Drawings ready |
| [Jackshaft](jackshaft/README.md) | Two straight rods and a short turning shaft beside the front frame tube. It fixes both problems, and its arms need a cleaner shape before building |
| [U-joint shafts](u-joint/README.md) | Shafts and U-joints from the handlebar post to the fork. The joints would bend 89° against a 35° rating, so it locks up as drawn |

| Cable (chosen) | Stopper for the bent rod |
| --- | --- |
| <img src="images/cable.gif" alt="The cable steering" width="420"> | <img src="images/stopper.gif" alt="The bent rod with the milled stopper" width="420"> |
| **Jackshaft** | **U-joint shafts** |
| <img src="images/jackshaft.gif" alt="The jackshaft steering" width="420"> | <img src="images/u-joint.gif" alt="The U-joint steering with the fixes it needs" width="420"> |

</details>

<details>
<summary>Before you build any of them</summary>

## Before you build any of them

- The CAD differs from the bike near the head tube. The welded strip exists only in the CAD. To keep the bent rod, lengthen the one on the bike by welding on a piece of rod, or make a new one.
- The head tube (46 mm) and the main tube (44 mm) were measured on 27 Nov and match the CAD. The steerer sits under a pinch collar, so its size still needs measuring with the collar off. The kickstand exists only in the CAD.

</details>

<details>
<summary>Code and CAD files</summary>

## Code and CAD files

The code behind every design, with instructions for running it again, is in [`mechanical/steering-sim`](../../mechanical/steering-sim/README.md). The STEP files there open in SolidWorks and use the same coordinates as the main bike assembly. `doc_overview.py` there makes the labelled bent rod picture on this page.

</details>
