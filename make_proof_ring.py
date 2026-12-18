"""
Proof ring: an optional add-on for checking registration without printing on the dial.

A clear film (overhead transparency, clear PET, 0.1-0.25 mm) is taped across the top of this ring.
The ring slips over the puck and rests on the stage top, so the film lies on the dial.
Print on the film, look through it at the dial, adjust with the knobs, wipe the film clean.

It does not change any existing part. Run:  py -3.12 make_proof_ring.py
Makes: stl/proof_ring.stl, step/proof_ring.step
"""
import os

import cadquery as cq

import build_pad_printer as b

DIAL_T = 0.4          # dial thickness: the film should sit at the dial top
RING_ID = b.PUCK_BORE + 0.4      # clears the puck and a dial up to 44 mm
RING_OD = 56.0                   # stays clear of the clamp washers and pegs
RING_H = (b.STAGE_FLOOR + b.PUCK_H - b.STAGE_T) + DIAL_T   # stage top -> dial top


def make_proof_ring():
    r = cq.Workplane("XY").circle(RING_OD / 2).circle(RING_ID / 2).extrude(RING_H)
    tab = b.box(-34.0, -RING_OD / 2 + 1, -6, 6, 0, RING_H).edges("|Z").fillet(2.0)   # lift tab
    r = r.union(tab)
    return r


def placed():
    """Ring placed in the assembly frame (shuttle at 0)."""
    return make_proof_ring().translate((b.ST, 0, b.TOP + b.STAGE_T))


if __name__ == "__main__":
    ring = make_proof_ring()
    cq.exporters.export(ring, os.path.join(b.OUT, "stl", "proof_ring.stl"), tolerance=0.02, angularTolerance=0.15)
    cq.exporters.export(ring, os.path.join(b.OUT, "step", "proof_ring.step"))
    bb = ring.val().BoundingBox()
    print("proof_ring %.1f x %.1f x %.2f mm, ID %.1f" % (bb.xlen, bb.ylen, bb.zlen, RING_ID))
