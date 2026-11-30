# Cable steering

[Back to the steering overview](../README.md)

**To print and build it, go to [`mechanical/print-2026/cable-steering`](../../../mechanical/print-2026/cable-steering/README.md).** The print page has the files and the build steps, and this page explains the design.

This copies the layout of the Trek Fetch+ 4 and the Decathlon F900E. A disc with two grooves sits under the handlebar post, and a second disc sits on top of the fork steerer. Two steel brake cables in brake housing join the discs. Turning the handlebars right winds the right cable onto the handlebar disc, and the cable pulls the fork disc round by the same angle. Both discs have the same size, so the wheel turns as far as the handlebars.

![The cable steering turning, seen from behind](images/steering.gif)

| Handlebar end | Fork end |
| --- | --- |
| ![The handlebar disc and its stop plate under the main tube](images/handlebar-end.gif) | ![The fork disc and its bracket on the head tube](images/fork-end.gif) |

In the pictures, orange is the discs, red is the brackets and blue is the cable housing.

## How it works

- Both discs have a radius of 60 mm. The cables run 58.6 mm from the centre, in grooves 2.2 mm deep. The left cable uses the upper groove on both discs, and the right cable uses the lower one, so the cables stay apart.
- The handlebar disc bolts under the flat handlebar arm with two M6 bolts. Its cables leave its left and right edges heading forward, into a stop plate on a clamp round the main tube.
- The fork disc takes the place of the black Zitto collar on top of the head tube. It clamps the steerer with two M6 bolts across a slit, the way a stem does, and the headset top cap presses down on it. Its cables leave its front edge sideways, into two uprights on a clamp ring round the head tube.
- The housings run under the main tube, climb in front of the cargo box and turn in to the stops beside the head tube. Both are about 1.03 m long, with every bend 60 mm in radius or wider.
- A tab on the fork disc meets the fork bracket uprights with the steering turned about 38° to either side. This is the steering stop. Past 60° a cable comes off its disc, so the stop matters.

| Handlebar disc | Fork disc |
| --- | --- |
| ![The handlebar disc with its two anchor holes](images/handlebar-anchors.png) | ![The fork disc with its two anchor holes](images/fork-anchors.png) |

One end of a cable keeps its factory nipple, and the other end gets a screw-on nipple after cutting to length. The nipples sit in 16 mm holes through the discs, reached from the groove by a 2 mm slot. In a full turn the cable keeps 25° wrapped on its disc.

## How the fork disc clamps

![The two clamp bolts in the fork disc, seen through the disc](images/fork-clamp-bolts.png)

The fork disc has a slit through its back. Two M6 bolts cross the slit through the middle of the disc. A round hole from the rim holds the bolt head on a washer, and a hex channel from the other side of the rim holds the nut, so a single hex key tightens both. The cables wrap up to 95° round the disc, measured from the front, and the slit and bolts sit further round, on the back.

A hand calculation in `clamp_estimate.py` sizes the clamp for a 50 N·m kerb hit pushing the fork round through the disc. In PETG this needs about 1250 N per bolt, about 3.3 N·m of tightening on an M6.

## Printing

The five parts print with supports off. The disc grooves have one square wall and one 45° wall, so every overhang leans 45° or less.

![Section through both disc rims as printed](images/groove-section.png)

The files, print settings and bolts are on the [print page](../../../mechanical/print-2026/cable-steering/README.md).

## Buy list

| Part | How many | Where | About, CAD |
| --- | --- | --- | --- |
| Stainless brake inner cable, 1.5 mm x 3500 mm (tandem length), barrel nipple end | 2, plus a spare | Bike shop, or Jagwire online | 40 |
| 5 mm brake housing, 2.5 m or more | 1 | Jagwire Universal Sport XL kit, or bulk housing from a bike shop | 40 |
| 5 mm housing end ferrules | 4, plus spares | Bike shop | 5 |
| Inline barrel adjusters for 5 mm brake housing | 2 | Bike shop | 20 |
| Screw-on cable nipples, 7 mm across or less | 2 | Bike shop or online | 10 |
| Cable end crimps | 4 | Bike shop | 2 |
| M3 penny washers, 12 mm across, one under every ferrule | 4 | Hardware store | 3 |
| M6 x 40 socket head bolts, class 8.8 | 5 | Hardware store | 5 |
| M6 x 20 socket head bolts, class 8.8 | 2 | Hardware store | 2 |
| M6 nylon lock nuts | 7 | Hardware store | 3 |
| M6 washers, 12 mm across | 12 | Hardware store | 3 |
| PETG filament | 0.6 kg | Any filament supplier | 15 |

About CAD 150 in total.

## Testing before riding

Ride only after every check below passes. The targets come from the EN 17860 cargo bike standard.

- Zero free play: hold the front wheel and rock the handlebars. The wheel resists straight away.
- Stiffness: clamp the front wheel, hang 10 kg from the handlebars 0.5 m from the steering axis (about 50 N·m) and measure how far the handlebars turn. Under 7° passes. The fork disc stays put on the steerer through this test.
- Steering stop: turn fully to both sides. The stop tab on the fork disc meets the fork bracket uprights near 38°, before anything else touches.
- Clearance: turn lock to lock slowly with the bike loaded and check for rubbing.
- Check again after two weeks and then monthly: play, cable tension, bolts, and any whitening or cracks in the printed parts.

Trek replaces all its steering cables every two years or 10,000 km. Plan to do the same.

## Does anything hit?

A program checked every new part against the frame, cargo box, wheel, fork and handlebars, in 5° steps from 35° left to 35° right. The parts stay clear of one another everywhere.

| What | Closest gap |
| --- | --- |
| Fork disc and fork bracket uprights, steering turned 35° | 2.0 mm |
| Handlebar disc spacers and frame | 3.8 mm |
| The two cables beside the fork disc | 5.0 mm |
| Handlebar disc and frame | 5.3 mm |
| Fork disc and frame | 8.0 mm |
| Handlebar bracket and cargo box | 8.9 mm |
| Housings and cargo box | 13.4 mm |
| Housings and frame | 27.2 mm |

The cables pass through 3 mm holes in the stop plates by design, and the steerer sits inside the head tube.

## Changes since the first version

- 27 Nov print review: every printed part now lies on one flat face. The handlebar bracket is 10 mm thick throughout, and the fork bracket is one part flush on its bottom face. The uprights gained 16 mm chamfers inside the corner where they meet the base.
- 27 Nov bike measurements: the head tube and main tube match the CAD. The steerer stands 25 mm above the head tube under a pinch collar, so the fork disc moved down 14 mm and now takes the collar's place. The kickstand exists only in the CAD.
- 28 Nov: shallow grooves with a 45° wall, so the discs print with supports off. Anchor holes grew from 12 mm to 16 mm.
- 30 Nov: the fork disc clamp bolts go in from the rim, and every bolt on the steering is M6.

## Still open

- Steerer size. Lift the Zitto collar off and measure the steerer before printing the fork disc. The list is on the [print page](../../../mechanical/print-2026/cable-steering/README.md#measure-before-printing-the-fork-disc).
- Cable tension. The barrel adjusters pull the two cables tight against one another, and slack cables give play. The right tension depends on the force needed to turn the loaded front wheel, and this force needs measuring on the bike.
- Bracket stiffness. The stop brackets take the full cable pull, up to about 830 N in the stiffness test. A printed bracket bends under this, and the bending shows up as play. If the stiffness test fails, cut the same shapes from 5 mm aluminium plate.
- Clamp creep. Plastic clamps creep over months. Check the bolts in the monthly checks.
- Cable stretch. With one 1.5 mm cable per side and the far side slack, the handlebars turn about 8° under the 50 N·m test, just over the limit. With both cables tight, both carry load and the turn roughly halves. If the test still fails, run two cables per side, as Trek and Yuba do.

## Files

- [`mechanical/print-2026/cable-steering`](../../../mechanical/print-2026/cable-steering/README.md): print files (STL and STEP), bolts and assembly.
- [`cable_parts.step`](../../../mechanical/steering-sim/cable_parts.step): every new part in place, steering straight ahead, in the main bike assembly's coordinates.
- [`cable.py`](../../../mechanical/steering-sim/cable.py) builds every part. The other scripts are listed in the [steering code README](../../../mechanical/steering-sim/README.md#cable).

Sources: [Trek Fetch+ 4 service manual](https://www.manualslib.com/manual/3307778/Trek-FetchPlus-4.html) for the cable replacement interval, and the [EN 17860-2 preview](https://cdn.standards.iteh.ai/samples/74084/fe700371095846e1b77d6e3d35b2bd4e/SIST-EN-17860-2-2024.pdf) for the play, stop and stiffness rules.
