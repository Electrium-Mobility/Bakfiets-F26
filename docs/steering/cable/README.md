# Cable steering

[Back to the steering overview](../README.md)

Two discs and two brake cables turn the front wheel. Turning the handlebars winds one cable onto the handlebar disc, and this cable pulls the fork disc round by the same angle.

<img src="images/mechanism.gif" alt="The whole cable steering on its own turning 35 degrees right and left" width="640">

1. Measure the steerer with the Zitto collar off, then print the six parts from the [print page](../../../mechanical/print-2026/cable-steering/README.md).
2. Fit the fork disc and the fork bracket on the head tube.
3. Fit the handlebar disc under the handlebar arm and the handlebar bracket on the main tube.
4. Run the cables, set their tension and do the tests under Testing before riding.

Done when the steering passes every test under Testing before riding. The details are below if you need them, and ask in [#25](https://github.com/Electrium-Mobility/Bakfiets-F26/issues/25) if you get stuck!

In the pictures orange is the discs, red is the brackets, blue is the cable housing and gold is the bolts.

<details>
<summary>Why cable steering</summary>

## Why cable steering

The handlebars sit behind the cargo box and the fork sits in front of it, so the steering has to carry the turn around the box. Four new designs were modelled on the 11 Nov CAD and checked through a full turn. The [steering overview](../README.md) has all of them.

| Design | What goes wrong |
| --- | --- |
| Bent rod (on the bike now) | The rod spins freely between its ball joints and its bend sits 220 mm off the line between them, so it flexes and you feel play. The steering also turns until something hits |
| [Stopper for the bent rod](../stopper/README.md) | Adds a stop and keeps the flex |
| [Jackshaft](../jackshaft/README.md) | Its rod ends needed up to 58° of swivel. Bent tabs on the arms bring this under 4°, and the arms need a cleaner shape before building |
| [U-joint shafts](../u-joint/README.md) | The joints would bend 89° against a 35° rating, so the design locks up as drawn |
| Cable | Fixes both problems with bought cables and six printed parts |

The cable design copies the Trek Fetch+ 4 and the Decathlon F900E, two cargo bikes sold with cable steering. The team's first sketches of it for our frame are in the [research images](../../research/README.md#steering). It wins for these reasons:

- The two cables pull in straight lines between fixed stops. The only joints are the headset and the handlebar bearings, which turn freely all the way round.
- Both discs have the same size, so the wheel turns exactly as far as the handlebars.
- The housing bends round the cargo box like a brake cable, so the route stays clear of the box and the frame.
- Apart from the six printed parts, everything comes from a bike shop or a hardware store.

</details>

<details>
<summary>How it works</summary>

## How it works

<img src="images/overview.png" alt="Where the four printed parts sit on the bike" width="640">

<img src="images/overview-side.png" alt="The cable housings run under the main tube from the handlebar end to the fork end" width="640">

- Both discs have a radius of 60 mm. The cables run 58.6 mm from the centre in grooves 2.2 mm deep. The left cable uses the upper groove on both discs and the right cable uses the lower one, so the cables stay apart.
- Turning right pulls the right cable. The handlebar disc winds it on, and it pulls the front of the fork disc round to the right. The left cable unwinds by the same length.
- The cables leave the discs in the same place whatever the steering angle. Only the length wrapped on the disc changes. The housings and their stops stay still.
- The housings run under the main tube, climb in front of the cargo box and turn in to the stops beside the head tube. Both are about 1.03 m long, with every bend 60 mm in radius or wider.
- A tab on the fork disc lands on a stop block inside each fork bracket upright with the steering turned 36° to either side. This is the steering stop. Past 60° a cable comes off its disc, so the stop matters.
- In a full turn the cable keeps 25° wrapped on its disc.

| Fork end | Handlebar end |
| --- | --- |
| <img src="images/fork-end.png" alt="The fork disc clamped on the steerer between the fork bracket uprights" width="420"> | <img src="images/handlebar-end.png" alt="The handlebar disc bolted under the handlebar arm" width="420"> |
| <img src="images/fork-end-back.png" alt="The fork end from behind with the clamp ring bolts" width="420"> | <img src="images/handlebar-end-front.png" alt="The handlebar bracket stop plate with both barrel adjusters" width="420"> |

</details>

<details>
<summary>The parts</summary>

## The parts

Six printed parts make up four pieces on the bike. Everything prints in PETG with supports off. The [print page](../../../mechanical/print-2026/cable-steering/README.md) has the files and settings.

<img src="images/print-faces.png" alt="The six print files on the bed and from below with the face on the bed in blue" width="900">

### Fork disc

| Top | Left side | Right side |
| --- | --- | --- |
| <img src="images/part-fork-disc-top.png" alt="Fork disc from above" width="300"> | <img src="images/part-fork-disc-left.png" alt="Fork disc from the left with the bolt head holes" width="300"> | <img src="images/part-fork-disc-right.png" alt="Fork disc from the right with the nuts on the lug" width="300"> |

<img src="images/drawing-fork-disc.png" alt="Fork disc drawing with sizes" width="800">

What it does: it clamps the fork steerer, carries both cable grooves and holds the stop tab.

Why it has this shape:

- The steerer stands only 25 mm above the head tube under a Zitto pinch collar (measured 27 Nov). The collar's single bolt sets headset preload, and on 28 Nov the team judged its grip too weak to trust for steering torque, so the collar comes off and the fork disc clamps the steerer itself, the way a stem does. The headset top cap presses down on the disc.
- A slit runs through the back of the disc. Behind the bore the disc narrows to a lug 28 mm wide round the slit, with 5 mm fillets in its inside corners (1 Dec). Two M6 x 40 bolts cross the slit through the lug. Their heads and nuts sit on the lug's flat side faces with a washer under both, so two spanners tighten them. A nut pushed into a hex channel slid back out ahead of the bolt tip, so the channels are gone.
- The cables wrap up to 95° round the disc from the front, so the slit and the bolts sit further round on the back.
- The anchor holes are 16 mm across so the nipples drop in easily. A 2 mm slot leads the cable from its groove into the hole.
- The grooves have one square wall and one 45° wall, so the disc prints with supports off.
- The stop tab sits flush with the top face. The disc prints top face down, 178 cm³.

The bore (29.0 mm) comes from a guessed 28.6 mm steerer. Measure the steerer before printing this part.

### Handlebar disc

| Top | Side |
| --- | --- |
| <img src="images/part-handlebar-disc-top.png" alt="Handlebar disc from above" width="420"> | <img src="images/part-handlebar-disc-side.png" alt="Handlebar disc from the side with the grooves and the anchor slot" width="420"> |

<img src="images/drawing-handlebar-disc.png" alt="Handlebar disc drawing with sizes" width="800">

What it does: it turns with the handlebars and winds the cables on and off.

Why it has this shape:

- It bolts under the flat handlebar arm with two M6 x 40 bolts through 6.5 mm holes drilled in the arm, 25 mm and 45 mm from the post centre. A 2.3 mm stack of washers fills the space between the disc and the arm.
- A 35 mm hole sits on the steering axis, under the bottom of the handlebar post.
- It is 15 mm thick, with the same grooves and anchor holes as the fork disc.
- It prints bottom face down, 142 cm³.

### Fork bracket

| Front | Back | Bottom |
| --- | --- | --- |
| <img src="images/part-fork-bracket-front.png" alt="Fork bracket from the front" width="300"> | <img src="images/part-fork-bracket-back.png" alt="Fork bracket from behind with the split and its bolts" width="300"> | <img src="images/part-fork-bracket-bottom.png" alt="Fork bracket from below with its print face" width="300"> |

<img src="images/drawing-fork-bracket.png" alt="Fork bracket drawing with sizes" width="800">

What it does: it holds the two fork-end cable stops and stops the steering when the fork disc tab hits a stop block.

Why it has this shape:

- A clamp ring grips the bare head tube below the headset cup. A base plate runs forward from the ring, and two uprights stand 90 mm apart beside the front of the fork disc. The cable holes sit in the uprights, 50 mm out on both sides of the disc centre line.
- The ring splits through the steering axis into a front half and a back cap (30 Nov). The one-piece ring printed on 30 Nov cracked beside the base plate, after its slit was spread to get it onto the head tube. Two M6 x 25 hex bolts through side lugs close a 1.5 mm gap and grip the head tube.
- The bore is 46.5 mm, 0.4 mm over the head tube, so the halves go on with no force and the bolts do all the gripping (2 Dec). The wall stays 5.8 mm.
- Every bolt head and nut sits on a flat lug face. A notch in the base plate in front of each nut runs out through the side edge and leaves 28 mm for a spanner or socket, and the heads behind have 40 mm.
- The inside corners where the lugs and the base brace meet the ring have 2 to 3 mm fillets, and so do the notch corners (3 Dec). The printed one-piece bracket cracked beside a sharp corner.
- A stop block stands inside each upright, its face lined up with the side of the fork disc tab with the steering turned 36°. The tab lands flat on it, 4 mm deep and over its full 7 mm height. Before, only the tab's corner reached the upright, 1.4 mm from its back edge, and it slipped past on the bike.
- Both pieces share one flat bottom face and print on it, 85.8 cm³ and 11.9 cm³.
- A 16 mm chamfer fills the inside corner where an upright meets the base. Printed this way the layers run across the uprights, and the cable pull bends them across the layers, so the chamfers matter.

### Handlebar bracket

| Front | Back |
| --- | --- |
| <img src="images/part-handlebar-bracket-front.png" alt="Handlebar bracket from the front" width="420"> | <img src="images/part-handlebar-bracket-back.png" alt="Handlebar bracket from behind with the clamp bolts" width="420"> |

<img src="images/drawing-handlebar-bracket.png" alt="Handlebar bracket drawing with sizes" width="800">

What it does: it holds the two handlebar-end cable stops just in front of the handlebar disc.

Why it has this shape:

- A clamp round the main tube holds a post, and the post holds a stop plate 126 mm wide with the two cable holes 117 mm apart.
- The handlebar arm sweeps the right side of the plate as the bars turn, so the plate stays below the arm there. The left stop sits higher on a boss.
- The clamp splits through the tube centre into a lower half and a cap, joined by two M6 x 20 bolts.
- Every piece is 10 mm thick, so both pieces lie flat on a side face to print, 37.4 cm³ and 5.0 cm³.

</details>

<details>
<summary>Buy list and bolts</summary>

## Buy list and bolts

| Part | How many | Where | About, CAD |
| --- | --- | --- | --- |
| Stainless brake inner cable 1.5 mm x 3500 mm (tandem length) with a barrel nipple end | 2 plus a spare | Bike shop or Jagwire online | 40 |
| 5 mm brake housing 2.5 m or more | 1 | Jagwire Universal Sport XL kit or bulk housing from a bike shop | 40 |
| 5 mm housing end ferrules | 4 plus spares | Bike shop | 5 |
| Inline barrel adjusters for 5 mm brake housing | 2 | Bike shop | 20 |
| Screw-on cable nipples 7 mm across or less | 2 | Bike shop or online | 10 |
| Cable end crimps | 4 | Bike shop | 2 |
| M3 penny washers 12 mm across, one under every ferrule | 4 | Hardware store | 3 |
| M6 x 40 hex bolts, class 8.8 | 4 | Hardware store | 4 |
| M6 x 25 hex bolts, class 8.8 | 2 | Hardware store | 2 |
| M6 x 20 hex bolts, class 8.8 | 2 | Hardware store | 2 |
| M6 nuts, nylon lock nuts if you have them | 8 | Hardware store | 3 |
| M6 washers 12 mm across | 18 | Hardware store | 3 |
| PETG filament | 0.6 kg | Any filament supplier | 15 |

About CAD 150 in total.

| Bolt | Goes in | Tighten to |
| --- | --- | --- |
| 2 x M6 x 40 | Fork disc clamp, across the lug | 3 to 3.5 N·m |
| 2 x M6 x 25 | Fork bracket split | 2 to 3 N·m |
| 2 x M6 x 40 | Handlebar disc to the handlebar arm | 2 to 3 N·m |
| 2 x M6 x 20 | Handlebar bracket clamp | 2 to 3 N·m |

Harder tightening crushes the plastic.

</details>

<details>
<summary>Assembly</summary>

## Assembly

The full steps with every washer are on the [print page](../../../mechanical/print-2026/cable-steering/README.md). Set the handlebars and the front wheel straight ahead first and keep them there until both cables are tight.

### Fork end

<img src="images/fork-assembly.png" alt="The six fork end steps" width="900">

<img src="images/fork-exploded.gif" alt="The fork end parts sliding into place one after another" width="640">

1. Lift the Zitto collar off and keep its top cap and bolt.
2. Slide the fork disc onto the steerer with the stop tab forward.
3. Put the top cap on and set the headset play.
4. Fit the two clamp bolts across the lug and tighten them.
5. Bolt the two fork bracket halves round the head tube below the cup.
6. Run the cables into the uprights.

### Handlebar end

<img src="images/handlebar-assembly.png" alt="The four handlebar end steps" width="640">

<img src="images/handlebar-exploded.gif" alt="The handlebar end parts sliding into place one after another" width="640">

1. Drill two 6.5 mm holes through the handlebar arm.
2. Bolt the handlebar disc under the arm.
3. Bolt the handlebar bracket round the main tube, lower half from below and cap from above.
4. Run the cables into the stop plate and set the tension with the barrel adjusters.

</details>

<details>
<summary>Testing before riding</summary>

## Testing before riding

Ride only after every check below passes. The targets come from the EN 17860 cargo bike standard.

- Zero free play. Hold the front wheel and rock the handlebars. The wheel resists straight away.
- Stiffness. Clamp the front wheel, hang 10 kg from the handlebars 0.5 m from the steering axis (about 50 N·m) and measure how far the handlebars turn. Under 7° passes. The fork disc stays put on the steerer and the fork bracket stays put on the head tube through this test.
- Steering stop. Turn fully to both sides. The stop tab lands on the fork bracket stop blocks near 36°, before anything else touches.
- Clearance. Turn lock to lock slowly with the bike loaded and check for rubbing.
- Check again after two weeks and then monthly for play, cable tension, loose bolts and any whitening or cracks in the printed parts.

Trek replaces all its steering cables every two years or 10,000 km. Plan to do the same.

</details>

<details>
<summary>Does anything hit</summary>

## Does anything hit

`cable_check.py` checked every new part against the frame, cargo box, wheel, fork and handlebars in 5° steps from 35° left to 35° right, last on 2 Dec after the stop blocks went in. The parts stay clear of one another everywhere. A separate solid check found both fork bracket pieces touch the frame only inside the clamp ring.

| What | Closest gap |
| --- | --- |
| Fork disc and fork bracket stop blocks, steering turned 35° | 1.1 mm |
| Handlebar disc spacers and frame | 3.8 mm |
| The two cables beside the fork disc | 5.0 mm |
| Handlebar disc and frame | 5.3 mm |
| Fork disc and frame | 8.0 mm |
| Handlebar bracket and cargo box | 8.9 mm |
| Housings and cargo box | 13.4 mm |
| Housings and frame | 27.2 mm |

The cables pass through 3 mm holes in the stop plates by design, and the steerer sits inside the head tube.

</details>

<details>
<summary>Still open</summary>

## Still open

- Steerer size. Lift the Zitto collar off and measure the steerer before printing the fork disc. The list is on the [print page](../../../mechanical/print-2026/cable-steering/README.md).
- Handlebar arm bolts. The nut nearest the post sits 3.5 mm from the post in the CAD, and the bike has a wider black part under its lower headset cup. If the nut hits it, drill both holes further out, for example 35 mm and 50 mm, and drill the disc to match.
- Cable tension. The barrel adjusters pull the two cables tight against one another, and slack cables give play. The right tension depends on the force to turn the loaded front wheel, which still needs measuring on the bike.
- Bracket stiffness. The stop brackets take the full cable pull, up to about 830 N in the stiffness test. A printed bracket bends under this, and the bending shows up as play. If the stiffness test fails, cut the same shapes from 5 mm aluminium plate.
- Fork bracket grip. Two M6 bolts on a 1.5 mm gap hold the bracket on the head tube against the stop. The stiffness test checks this grip until someone works it out by hand.
- Clamp creep. Plastic clamps creep over months. Check the bolts in the monthly checks.
- Cable stretch. With one 1.5 mm cable per side and the far side slack, the handlebars turn about 8° under the 50 N·m test, just over the limit. With both cables tight, both carry load and the turn roughly halves. If the test still fails, run two cables per side, as Trek and Yuba do.

</details>

<details>
<summary>Changes since the first version</summary>

## Changes since the first version

- 22 Nov: cable steering chosen over the jackshaft.
- 23 Nov: every made part redesigned to print.
- 27 Nov print review: every printed part lies on one flat face. The handlebar bracket is 10 mm thick throughout, and the uprights gained 16 mm chamfers.
- 27 Nov bike measurements: the head tube and main tube match the CAD. The steerer stands 25 mm above the head tube under a pinch collar, so the fork disc moved down and took the collar's place. The kickstand exists only in the CAD.
- 28 Nov: shallow grooves with a 45° wall, so the discs print with supports off. Anchor holes grew from 12 mm to 16 mm.
- 30 Nov: the fork disc clamp bolts go in from the rim, and every bolt on the steering is M6.
- 30 Nov: the fork bracket ring splits in two with two M6 x 25 bolts, so it goes on past the headset cup.
- 1 Dec: the fork disc clamp bolts sit on the flat faces of a lug, with no hex channels. The handlebar bracket bolts moved out to 36 mm from the centre so their heads and nuts sit flat.
- 2 Dec: the printed one-piece fork bracket cracked, so the split version replaces it. Its bore grew 0.4 mm, a stop block inside each upright catches the fork disc tab with the steering turned 36°, and a notch in the base plate makes room for the nuts. Every bolt is a plain hex bolt.
- 3 Dec: the nut notches run out through the side edge, which removes two loose strips of plate. The inside corners round the ring got fillets, and the fork bracket bolts moved out to 38 mm to clear them.

</details>

<details>
<summary>Files</summary>

## Files

- [`mechanical/print-2026/cable-steering`](../../../mechanical/print-2026/cable-steering/README.md): print files (STL and STEP), print settings and the full assembly steps.
- [`cable_parts.step`](../../../mechanical/steering-sim/cable_parts.step): every new part in place, steering straight ahead, in the main bike assembly's coordinates.
- [`cable.py`](../../../mechanical/steering-sim/cable.py) builds every part. `doc_views.py`, `doc_figures.py` and `doc_drawings.py` make the pictures on this page. The other scripts are listed in the [steering code README](../../../mechanical/steering-sim/README.md#cable).

Sources: [Trek Fetch+ 4 service manual](https://www.manualslib.com/manual/3307778/Trek-FetchPlus-4.html) for the cable replacement interval, and the [EN 17860-2 preview](https://cdn.standards.iteh.ai/samples/74084/fe700371095846e1b77d6e3d35b2bd4e/SIST-EN-17860-2-2024.pdf) for the play, stop and stiffness rules.

</details>
