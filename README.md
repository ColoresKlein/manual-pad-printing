# Watch-dial pad printer (3D printed)

![assembly](images/view_iso.png)

A manual "shuttle" pad printer. The pad only moves straight up and down. A sliding shuttle carries the
cliché and the dial and moves between two hard stops, so the pad always lands on the same spot of both.
The dial sits on a small stage with fine X, Y and rotation adjustment.

| | |
|---|---|
| Footprint | 190 × 183 mm base, about 300 mm tall |
| Dial size | any dial up to about 44 mm |
| Cliché plate | 50 × 50 mm, 1–3 mm thick (change in the script) |
| Stroke between stations | 80 mm |
| Pad travel | depth stop adjustable from about 13.5 to 24 mm |
| Largest print | base, 190 × 183 × 32 mm; frame, 186 × 155 × 44 mm |

## Files

| File | Use |
|---|---|
| `step/pad_printer_assembly.step` | Open in Fusion 360 (File > Open > Open from my computer). Three sub-assemblies: `frame_group`, `shuttle_group`, `ram_group`. Bolts, rods, pad, cliché and blade are included as reference bodies. |
| `step/<part>.step` | Each printed part alone, if you want to edit one in Fusion. |
| `stl/<part>.stl` | Each printed part, already turned to its print orientation. |
| `build_pad_printer.py` | The parametric source. Edit the values at the top and run `py -3.12 build_pad_printer.py` to regenerate everything. Needs Python 3.12 and CadQuery (`pip install -r requirements.txt`). |
| `make_proof_ring.py` | Makes the optional `proof_ring`. |
| `assembly_guide/index.html` | Illustrated assembly guide with a bolt finder and troubleshooting. Download the repository and open it in a browser. |

The assembly is shown with the dial under the pad and the ram up. The shuttle slides 80 mm to the
right (+X) to bring the cliché under the pad.

## Print list

PLA, 0.2 mm layers, 4 walls, 20 % infill unless noted. No part needs supports in the supplied orientation.

| Part | Qty | Notes |
|---|---|---|
| `base` | 1 | Nut pockets are on the bed side (short bridges). Keep any brim to 5 mm so it stays on the bed. |
| `frame` | 1 | Printed lying on its side, which puts the layers the strong way. 5 walls. Largest part, about 250 g. |
| `shuttle` | 1 | Printed upside down, top face on the bed, so the cliché/stage surface is flat. |
| `cliche_tray` | 1 | |
| `cliche_claw` | 2 | Printed upside down. The screw head sits in the counterbore. |
| `xy_stage` | 1 | |
| `fence` | 1 | |
| `puck_feet` | 1 | Dial nest with a ring groove that clears dial feet in any position. |
| `puck_flat` | optional | Flat nest for footless dials or blanks. |
| `puck_nest_28p5` | optional | Nest with a 0.3 mm recess that centres a 28.5 mm dial. Set `NEST_DIAL_D` for other sizes. |
| `clamp_washer` | 2 | |
| `pad_holder` | 1 | |
| `pad_plate` | 1 | Printed upside down. Glue the pad to the face with the nut pocket. |
| `yoke` | 1 | The push handle, with the depth-stop post. Printed upside down (post pointing up). |
| `knob_M4` | 4 | Glue the cap-screw head into the round pocket (epoxy). |
| `knob_M4_small` | 1 | For the puck lock screw. |
| `blade_holder_body`, `blade_holder_cover` | 1 each | Doctor blade handle, 40 mm wide, for a 39 mm single-edge razor blade. The folded spine of the blade sits in the groove, which leaves about 6 mm of blade showing. |
| `proof_ring` | optional | Holds a clear film over the dial for test prints. Made by `make_proof_ring.py`; changes no other part. |

Total is roughly 700–800 g of filament.

## Hardware

| Item | Qty | Where |
|---|---|---|
| Smooth stainless rod Ø8 mm × 200 mm | 2 | Shuttle slide (stock length, sticks out 5 mm each side) |
| Smooth stainless rod Ø8 mm × 150 mm | 2 | Ram (stock length) |
| M4 × 12 socket cap screw (DIN 912) | 8 | 4 slide-rod set screws, 2 rubber-band pegs (stage, fence), 2 blade holder |
| M4 × 16 socket cap screw (DIN 912) | 8 | 2 tray to shuttle, 2 claws, 2 band pegs on the frame head, 2 yoke rod clamps |
| M4 × 20 socket cap screw (DIN 912) | 13 | 4 frame to base, 2 shuttle stops, 4 fence, 2 pad-holder rod clamps, 1 pad stud |
| M4 × 25 socket cap screw (DIN 912) | 7 | 2 stage clamps, 3 X/Y adjusters, 1 puck lock, 1 depth stop |
| M4 nut (DIN 934) | 35 | 29 in pockets and slots, 3 jam nuts (2 stops, depth stop), 3 spare |
| M4 washer (DIN 125) | 12 | Under screw heads on frame and fence (8 used). No washers on the claws. |
| 3 mm hex key | 1 | Fits every screw |
| Rubber bands, about 30 mm diameter (40–50 mm flat length) | 3–4 | 2 for ram return, 1 doubled over for the stage |
| Single-edge razor blades (39 mm wide, as used in glass scrapers) | a few | Doctor blade. Blade and holder (40 mm) must be narrower than the 44 mm lane between the claws. For another blade width set `BLADE_W`. |
| Silicone pad A21 (Ø40 mm, 40 mm tall) | 1 | For another pad set `PAD_H` = pad height + 9 mm |
| Cliché blanks 50 × 50 × 1.5 mm | as needed | Steel or hard anodised aluminium |
| 2-part epoxy | | Knobs, and the 13 nuts that are not trapped (4 base, 8 shuttle, 1 pad plate). Keep it off the threads. Never glue the jam nuts. |

Holes marked "self-tapping" below are 3.4 mm: an M4 bolt cuts its own thread in the PLA. Drive it in
once, straight, and do not over-tighten.

## Assembly

### 1. Prepare the bores
1. Run an 8 mm drill bit by hand through the two bores in the frame head and the two rail bores in the
   shuttle. The rods must slide freely with no visible wobble. This fit decides print registration, so
   take off as little as possible.
2. The front shuttle rail has an oval bore on purpose. It tolerates small errors in rod spacing.
3. Check that an M4 nut drops into each hex pocket. Clean pockets with a knife if needed.

### 2. Base and slide
1. Glue 4 nuts into the hex pockets under the base (rear area). They take the frame bolts.
2. Press a nut into the hex pocket on the inner face of each end wall. Thread an M4 × 20 from the
   outside through the wall and nut, with a jam nut on the outside. These are the shuttle stops.
3. Glue nuts into the 8 hex pockets under the shuttle plate.
4. Hold the shuttle between the walls and push the two 200 mm rods through one wall, the shuttle rails
   and the other wall, leaving 5 mm sticking out at each end. A drop of light oil on the rods helps.
5. Lock each rod with M4 × 12 set screws driven into the self-tapping holes on the front and back
   faces of the walls.
6. Slide the shuttle. If it binds, loosen the set screws, slide it end to end, and retighten.

### 3. Frame
1. Bolt the frame to the base with 4 M4 × 20 bolts and washers.
2. Drive an M4 × 16 into the self-tapping hole on each side of the head, leaving 4 mm exposed. These
   are the upper rubber-band pegs.

### 4. Ram
1. Drop nuts into the two slots on top of `pad_holder`. Press a nut into the hex pocket underneath,
   then drive an M4 × 20 down through the centre hole and tighten it into that nut. It becomes a fixed
   stud pointing down.
2. Push the two 150 mm rods into the holder and clamp them with M4 × 20 bolts through the ends. The
   bolt heads stay proud and double as the lower rubber-band pegs.
3. Push the rods up through the frame head from below.
4. Put nuts in the two yoke slots (bottom face) and slide one into the slot at the back of the
   depth-stop post. Fit the yoke on top of the rods, post at the rear, and clamp with M4 × 16 bolts.
   Yokes printed before 2026-12-14 have a post slot about 2 mm too shallow, so the nut cannot line up:
   file it 2.5 mm deeper, or leave it empty and glue the nut under the post (maximum pad travel is
   then about 20.5 mm).
5. Fit a `knob_M4` on an M4 × 25, add a jam nut, and screw it up into the bottom of the post. It
   lands on the frame head and sets how far the pad goes down (about 13.5 to 24 mm). Screw it out
   for less travel.
6. Loop a rubber band on each side from the head peg to the holder bolt. The ram should return briskly.
   Double the bands if it is lazy.
7. Push an M4 nut all the way to the bottom of the pocket in `pad_plate` and glue it there (the stud
   only reaches that deep). Glue the pad over that face, then spin the plate onto the stud under the
   holder until it is snug. To change pads, unscrew the plate. If the pad has its own hard base,
   glue the base to the plate with super glue or epoxy. If it is bare silicone, use a silicone
   adhesive (RTV or a silicone-to-plastic glue); ordinary super glue does not hold on silicone.

### 5. Cliché station
1. Put nuts into the two hex pockets under the tray (they end up trapped between tray and shuttle).
2. Screw the tray to the left side of the shuttle with 2 M4 × 16 screws in the pocket floor.
3. Lay the cliché in the pocket and hold it with the two claws (M4 × 16, no washer, head in the
   counterbore). The nut lies loose under the tray; press the claw down and the screw picks it up.
   The claws sit on the front and back edges, which leaves a 44 mm lane for the blade.

### 6. Dial station
1. Drop nuts into the three slots on top of the fence. Bolt the fence to the shuttle with 4 M4 × 20
   bolts and washers (heads sit in the counterbores).
2. Fit a knob on three M4 × 25 bolts and thread them through the fence: two from the front (Y) and one
   from the right (X).
3. Drop a nut into the slot in the cut corner of the stage. Thread an M4 × 25 with the small knob
   through it. This locks the puck.
4. Place the stage on the shuttle and fit the 2 M4 × 25 clamp bolts with the printed washers. Leave
   them just loose.
5. Drive M4 × 12 pegs into the self-tapping holes on the stage (front right) and on the fence corner.
   Wrap a rubber band between them, doubled over so it is under tension. It pulls the stage against the three adjuster screws.
6. Drop a puck into the stage.

### 7. Set the stops
1. Slide the shuttle right until the cliché is centred under the pad. Turn the stop bolt in the
   **right wall** until its tip touches the shuttle rail, and lock the jam nut.
2. Slide left until the puck is centred under the pad. Set the stop in the **left wall** the same way.

## Making clichés on the xTool F1 Ultra

- Use the fibre source. Aim for an etch depth of about 20–25 µm. Deeper holds too much ink and prints
  blobs, shallower prints thin.
- The artwork is **not mirrored**: the cliché reads the same way as the finished dial.
- Start with a test plate of small squares at different power, speed and pass counts, print each, and
  keep the setting with the cleanest edges.
- Fine text prints better if large filled areas are broken up with a hatch or dot screen so the blade
  does not dip into them.
- Deburr the plate with fine abrasive after engraving. Raised edges around the etch catch the blade.

## Printing a dial

1. Fix the dial on the puck with a small ball of Rodico or a piece of low-tack double-sided tape.
2. Shuttle right. Put a little ink on the right side of the etching and pull the blade to the left in
   one firm stroke, tilted about 60°. Excess ink collects in the well at the left of the tray.
3. Within a few seconds, press the pad onto the cliché and lift.
4. Shuttle left against the stop, hold it there, and press the pad onto the dial with a steady
   rolling motion. Lift straight up.
5. Clean the pad by dabbing it on packing tape. Never use solvent on the pad.

**Registration.** Print once onto clear tape stretched over the dial, look at the offset, then adjust:
the right knob moves X, both front knobs together move Y, and one front knob alone rotates. One full
turn is 0.7 mm. Tighten the two clamp bolts once it is right. For a second layer or colour, change
only the cliché and repeat on tape first.

**Proof ring (optional, instead of tape).** Tape a clear film across the top of `proof_ring`:
overhead-projector transparency or clear PET packaging, 0.1–0.25 mm, cut to a 56 mm circle with
scissors (a blue diode laser does not cut clear film). Slip the ring over the puck with the dial in
place; it rests on the stage and the film lies on the dial. Print on the film, look straight down
through it at the dial, adjust, wipe the film with a little ink thinner, and repeat. Remove the ring
before printing on the dial. If your dial is much thicker than 0.4 mm, set `DIAL_T` in
`make_proof_ring.py` and reprint it.

**Depth stop.** Set it so the pad flattens just enough to cover the print area. Too much pressure
distorts the image.

## Things to know

- Pad-printing inks and thinners can soften PLA. Line the ink well and the tray top with aluminium
  tape or give them a coat of epoxy, and wipe spills quickly.
- PLA creeps under constant load. Take the rubber bands off the ram if the machine sits unused for weeks.
- If the pad wobbles sideways, the head bores are too loose. Reprint the frame with `SLIDE_BORE` set
  0.1 mm smaller, or shim the bores with a wrap of thin tape on the rods.
- All sizes live at the top of `build_pad_printer.py`: cliché size and thickness, pad height, nest
  diameter and bore sizes.
