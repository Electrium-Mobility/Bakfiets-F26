# Steering simulation

This code worked out the steering designs in [docs/steering](../../docs/steering/README.md). Run it again whenever the frame or the parts change.

## Setting up

You need Python 3.11 or newer. In this folder, run:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
mkdir step views videos
```

The code reads the bike from `step\f26bakfiets_main_asm.step`. Make this file by opening `mechanical/cad-2026/f26bakfiets_main_asm.SLDASM` in SolidWorks and choosing *File > Save As > STEP*. It stays out of the repo because it's big and comes straight from the CAD.

`current_design.py` turns the current bent rod through every angle and shows where it jams. `gif_current.py` makes GIFs of it.

## Jackshaft

```
.venv\Scripts\python simple_jackshaft.py
.venv\Scripts\python final_check.py
.venv\Scripts\python render_offshelf.py
.venv\Scripts\python export_offshelf.py
```

`simple_jackshaft.py` takes about 10 minutes and `final_check.py` about 12 more. To change the stop angle, edit `STOP_DEG` in `jackshaft.py`. The sizes of the bought parts, the plate heights, the stop and the rod end bolt directions sit near the top of `offshelf.py`.

| File | What it does |
| --- | --- |
| `linkage.py` | The maths for one arm, rod and arm turning together |
| `jackshaft.py` | The jackshaft layout and the rules it has to follow, such as staying under the box |
| `simple_jackshaft.py` | Tries shaft positions and arm lengths and keeps the one with the closest steering |
| `jackshaft_check.py` | Loads the bike and turns its parts to any steering angle |
| `offshelf.py` | Builds the bought parts and the bent arm tabs, with the rod end bolts set square to their rods |
| `final_check.py` | Measures every gap between the new parts and the bike from full left to full right |
| `shank_check.py` | Checks the rod end shanks and threaded rods against the tabs they bolt to |
| `quick_check.py` | A faster check of the stop and the parts near the fork |
| `render.py` | Turns CAD parts into meshes for the pictures, and holds the colours |
| `render_offshelf.py` | Makes the pictures in `views`, the videos in `videos` and the GIFs for the docs |
| `export_offshelf.py` | Saves the new parts as `step\offshelf_parts.step` |
| `simple.npy`, `fork_spacer.npy` | The chosen sizes, which the other files read |
| `jackshaft_parts.step` | The new parts in place on the bike, to open in SolidWorks |

## Cable

The print files and the build steps are in [`mechanical/print-2026/cable-steering`](../print-2026/cable-steering/README.md). The scripts below make them.

```
.venv\Scripts\python export_prints.py
.venv\Scripts\python export_steps.py
.venv\Scripts\python overhang_check.py
.venv\Scripts\python stop_check.py
.venv\Scripts\python cable_check.py
```

`cable_check.py` takes about 15 minutes and prints DONE when it finishes. The disc sizes, the guessed steerer sizes, the bracket sizes and the housing route sit near the top of `cable.py`.

| File | What it does |
| --- | --- |
| `cable.py` | Builds the discs, brackets, spacers, cables, housings and the headset parts around the fork disc |
| `export_prints.py` | Writes the six STL files to `step\print`, laid on the face they print on |
| `export_steps.py` | Writes the same six parts as plain STEP files to `step\print_step`, which open in SolidWorks as parts |
| `export_cable_step.py` | Writes `cable_parts.step`: every new part in place on the bike |
| `overhang_check.py` | Lists every face of the print files steeper than 45° |
| `stop_check.py` | Finds where the stop tab on the fork disc meets the fork bracket |
| `cable_check.py` | Measures every gap between the new parts and the bike from full left to full right |
| `clamp_estimate.py` | Bolt force and plastic stress for the fork disc clamp, by hand calculation |
| `ring_section.py` | Finds the thinnest part of the fork disc ring behind its bore |
| `bolt_access_check.py` | Checks a washer, nut and spanner or socket fit on both ends of every bolt |
| `route_opt.py` | Searches for the shortest housing route clear of the bike. Its result is typed into `cable.py` |
| `render_cable.py`, `gif_cable.py` | Pictures and GIFs of the cable steering. `gif_cable.py video` makes MP4s |
| `render_prints.py`, `render_print_faces.py` | Pictures of the print files, the second with the face on the bed in blue |
| `render_groove_section.py` | A section through both disc rims as printed |
| `render_fork_clamp_bolts.py`, `render_bar_mount.py`, `render_anchor.py`, `render_print_review.py` | Close-ups of the fork disc bolts, the handlebar disc mount, the cable anchors and the fork end |
| `doc_views.py` | Labelled pictures for the [design page](../../docs/steering/cable/README.md) from several angles, and `mechanism.gif`, the whole mechanism turning on its own. Run `python doc_views.py [names]` |
| `doc_figures.py` | The numbered assembly steps and the exploded GIFs on the design page |
| `doc_drawings.py` | Drawings of the four printed parts with sizes |
| `doc_label.py` | Draws the labels: white boxes, Ink Free text and arrows. It places the boxes itself so the arrows stay apart. It allows up to four labels a picture and refuses commas, colons and semicolons |
| `cable_parts.step` | The new parts in place on the bike, to open in SolidWorks |

## Stopper for the bent rod

```
.venv\Scripts\python stopper_milled.py
.venv\Scripts\python stopper_milled_check.py
.venv\Scripts\python stopper_strength.py
.venv\Scripts\python stopper_drawings.py
.venv\Scripts\python render_stopper.py
```

`stopper_milled_check.py` takes about a minute.

| File | What it does |
| --- | --- |
| `stopper.py` | An earlier printed version. Its helpers and the bumper positions are still used |
| `stopper_milled.py` | Builds the clamp block and the two stop bars, and saves them as STEP files in `step` |
| `stopper_milled_check.py` | Measures every gap from full left to full right, with the rod spun about its ball joints |
| `stopper_strength.py` | Bolt, bar and clamp loads for a 100 N·m pull into a stop |
| `stopper_drawings.py` | The shop drawings, `views\stopper_drawings.pdf` |
| `render_stopper.py` | Pictures and GIFs of the stopper |
| `stopper_block.step`, `stop_bar_front.step`, `stop_bar_rear.step` | The three parts, in the same coordinates as the bike |

## U-joint shafts

```
.venv\Scripts\python ujoint_space.py
.venv\Scripts\python ujoint_box_inside.py
.venv\Scripts\python ujoint_opt.py fixed3
.venv\Scripts\python ujoint_check.py fixed3
.venv\Scripts\python ujoint_render.py fixed3
```

Use `sketch` in place of `fixed3` for the layout as sketched. `ujoint_space.py` writes a 1 GB file, which stays out of the repo. `ujoint_opt.py` takes about 15 minutes. Its results are already saved as `ujoint_fixed3.npy` and `ujoint_sketch.npy`, so you skip the first three lines unless the bike changes.

| File | What it does |
| --- | --- |
| `ujoint_layout.py` | Joint sizes, ratings and the layout cases |
| `ujoint_space.py`, `ujoint_box_inside.py` | Point clouds of the bike and the inside of the box, for the fast search |
| `ujoint_opt.py` | Searches for the joint positions with the smallest bends |
| `ujoint_parts.py` | Joint and shaft shapes, and how the yokes turn |
| `ujoint_check.py` | Bends, the handlebar to fork table and every gap, from the full CAD |
| `ujoint_render.py`, `ujoint_explain.py` | Pictures and GIFs, and the GIF showing how the gearbox turns |

## Other files

`ExportStep.cs` is optional. It saves SolidWorks files as STEP without opening the SolidWorks window. Instructions are in the first lines of the file.
