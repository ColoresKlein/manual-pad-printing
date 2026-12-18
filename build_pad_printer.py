"""
Watch-dial pad printer - parametric CAD (CadQuery).

Run:   py -3.12 build_pad_printer.py
Makes: step/pad_printer_assembly.step   (open in Fusion 360: File > Open)
       step/<part>.step                 (individual parts)
       stl/<part>.stl                   (already rotated to print orientation)

Axes:  X = shuttle travel (left/right), Y = depth (front is -Y), Z = up.
       The pad axis is at X=0, Y=0.
All dimensions in mm.
"""
import os
from math import acos, cos, degrees, radians, sin

import cadquery as cq

# ----------------------------------------------------------------------------
# PARAMETERS YOU MAY WANT TO CHANGE
# ----------------------------------------------------------------------------
CLICHE_X = 50.0        # cliche plate size along the scraping direction
CLICHE_Y = 50.0        # cliche plate size front-to-back (blade lane = this minus 6 mm)
CLICHE_T = 1.5         # cliche plate thickness (1.0 - 3.0 works)
PAD_H = 49.0           # pad height INCLUDING the 9 mm printed pad plate
BLADE_W = 39.0         # doctor blade width (single-edge razor blade); keep 4 mm under the lane
SPINE_W = 7.0          # groove width for the folded blade spine (was 6.0: too tight)
NEST_DIAL_D = 28.5     # dial diameter for the recessed "nest" puck
ROD_D = 8.0            # smooth rod diameter
SLIDE_BORE = 8.2       # sliding bores (ream with an 8 mm drill bit)
FIX_BORE = 8.1         # bores where rods are clamped

# ----------------------------------------------------------------------------
# FIXED GEOMETRY
# ----------------------------------------------------------------------------
M4_CLEAR = 4.5
M4_TAP = 3.4           # bolt cuts its own thread in PLA
M4_NUT_AF = 7.3        # across-flats of the pocket (nut is 7.0)
M4_NUT_T = 3.4
M6_CLEAR = 6.6
M6_AF = 10.3

BASE_T = 8.0
BASE_X = 95.0                      # half width
BASE_Y0, BASE_Y1 = -52.0, 131.0
WALL_T = 10.0
WALL_Y = 50.0
WALL_TOP = 32.0
ROD_Y = 35.0
ROD_Z = 22.0
STOP_Y, STOP_Z = 27.0, 15.5

STROKE = 80.0                      # distance between cliche and dial stations
ST = STROKE / 2.0                  # station offset from shuttle centre
RAIL_X = 41.0                      # rail half length
RAIL_Y0, RAIL_Y1 = 25.0, 45.0
RAIL_Z0 = 11.0
PLATE_Z0, PLATE_Z1 = 36.0, 44.0
PLATE_X0, PLATE_X1 = -90.0, 92.0
PLATE_Y0, PLATE_Y1 = -63.0, 50.0
TOP = PLATE_Z1

TRAY_T = 14.0
TRAY_X0, TRAY_X1 = -88.0, -4.0
TRAY_Y = CLICHE_Y / 2 + 13.0
POCKET_D = 0.8
CLAW_T = 5.0
CLAW_CB = 2.0                      # counterbore for the claw screw head

STAGE_X, STAGE_Y, STAGE_T = 35.0, 46.0, 12.0   # half sizes, thickness
STAGE_FLOOR = 3.0
PUCK_D, PUCK_H = 44.0, 12.0
PUCK_BORE = 44.4
CLAMP_X, CLAMP_Y = 12.0, 38.0                  # stage clamp bolts (stage coords)
LOCK_Z = 7.5
FENCE_H = 14.0
FENCE_T = 10.0
FENCE_GAP = 6.0
ADJ_Z = 6.0

FRAME_X = 22.0                     # half thickness of the C-frame
FOOT_T = 12.0
HEAD_H = 55.0
RAM_X = 13.0                       # ram rod spacing (half)
HOLDER_T = 18.0
PLATE_T = 9.0                      # pad plate
YOKE_T = 20.0
RAM_ROD_L = 150.0                  # stock length
SLIDE_ROD_L = 200.0                # stock length, sticks out 5 mm each side
STOP_BOSS = 36.0                   # depth-stop post under the yoke
PAD_CLEAR = 13.0                   # gap pad tip -> dial with ram up

PUCK_TOP = TOP + STAGE_FLOOR + PUCK_H
HOLDER_Z0 = PUCK_TOP + PAD_CLEAR + PAD_H
HEAD_Z0 = HOLDER_Z0 + HOLDER_T
HEAD_Z1 = HEAD_Z0 + HEAD_H
ROD_EMBED = 12.0
RAM_ROD_Z0 = HEAD_Z0 - ROD_EMBED
YOKE_Z0 = RAM_ROD_Z0 + RAM_ROD_L - ROD_EMBED
RAM_TRAVEL = YOKE_Z0 - HEAD_Z1

SHUTTLE_POS = -ST                  # shown with the dial under the pad

OUT = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def orient(wp, p, d):
    """Rotate local +Z onto direction d, then move the origin to p."""
    d = cq.Vector(*d).normalized()
    z = cq.Vector(0, 0, 1)
    ax = z.cross(d)
    if ax.Length < 1e-9:
        if z.dot(d) < 0:
            wp = wp.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        wp = wp.rotate((0, 0, 0), ax.toTuple(), degrees(acos(z.dot(d))))
    return wp.translate(tuple(p))


def cyl(p, d, length, dia):
    return orient(cq.Workplane("XY").circle(dia / 2.0).extrude(length), p, d)


def hexp(p, d, af, h):
    return orient(cq.Workplane("XY").polygon(6, af / cos(radians(30))).extrude(h), p, d)


def bolt(p, d, length, dia=4.0, head_d=7.0, head_h=4.0):
    """Reference bolt. p = point under the head, d = direction tip -> head."""
    b = cq.Workplane("XY").circle(head_d / 2.0).extrude(head_h)
    b = b.union(cq.Workplane("XY").circle(dia / 2.0).extrude(-length))
    return orient(b, p, d)


def knob_local(r=9.0):
    """Thumb knob. DIN 912 cap head (dia 7, 4 tall) is glued into the round pocket on the +Z face."""
    k = cq.Workplane("XY").circle(r).extrude(8.0).translate((0, 0, -4.6))
    for i in range(8):
        a = radians(i * 45)
        k = k.cut(cyl(((r + 1.3) * cos(a), (r + 1.3) * sin(a), -5), (0, 0, 1), 10, 4.0))
    k = k.cut(cyl((0, 0, -5), (0, 0, 1), 10, 4.3))
    k = k.cut(cyl((0, 0, -0.6), (0, 0, 1), 5, 7.1))
    return k


def knob(p, d, r=9.0):
    return orient(knob_local(r), p, d)


# ----------------------------------------------------------------------------
# fixed parts
# ----------------------------------------------------------------------------
FOOT_BOLTS = [(sx * 13.0, y) for sx in (-1, 1) for y in (63.0, 124.5)]


def make_base():
    b = box(-BASE_X, BASE_X, BASE_Y0, BASE_Y1, 0, BASE_T).edges("|Z").fillet(6.0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (BASE_X - WALL_T), s * BASE_X))
        b = b.union(box(x0, x1, -WALL_Y, WALL_Y, BASE_T - 0.01, WALL_TOP))
    # slide rods
    for sy in (-1, 1):
        b = b.cut(cyl((-BASE_X - 1, sy * ROD_Y, ROD_Z), (1, 0, 0), 2 * BASE_X + 2, FIX_BORE))
        for sx in (-1, 1):   # rod set screws, self-tapping, from the front/back wall faces
            b = b.cut(cyl((sx * (BASE_X - WALL_T / 2), sy * (WALL_Y + 1), ROD_Z), (0, -sy, 0),
                          WALL_Y + 1 - ROD_Y, M4_TAP))
    # shuttle stop bolts: nut pocket on the inner wall face
    for s in (-1, 1):
        b = b.cut(cyl((s * (BASE_X + 1), STOP_Y, STOP_Z), (-s, 0, 0), WALL_T + 2, 4.4))
        b = b.cut(hexp((s * (BASE_X - WALL_T - 0.01), STOP_Y, STOP_Z), (s, 0, 0), M4_NUT_AF, M4_NUT_T))
    # frame bolts: nuts glued in from underneath
    for x, y in FOOT_BOLTS:
        b = b.cut(cyl((x, y, -1), (0, 0, 1), BASE_T + 2, M4_CLEAR))
        b = b.cut(hexp((x, y, -0.01), (0, 0, 1), M4_NUT_AF, 5.0))
    return b


def make_frame():
    y_toe, y_col0, y_col1, y_heel, y_front = 56.0, 82.0, 118.0, 131.0, -24.0
    zf = BASE_T + FOOT_T
    pts = [(y_toe, BASE_T), (y_heel, BASE_T), (y_heel, zf), (y_col1, zf), (y_col1, HEAD_Z1),
           (y_front, HEAD_Z1), (y_front, HEAD_Z0), (y_col0 - 20, HEAD_Z0), (y_col0, HEAD_Z0 - 20),
           (y_col0, zf + 12), (y_col0 - 12, zf), (y_toe, zf)]
    f = cq.Workplane("YZ").polyline(pts).close().extrude(2 * FRAME_X).translate((-FRAME_X, 0, 0))
    for s in (-1, 1):
        f = f.cut(cyl((s * RAM_X, 0, HEAD_Z0 - 1), (0, 0, 1), HEAD_H + 2, SLIDE_BORE))
        # rubber band pegs (M4 self-tapping)
        f = f.cut(cyl((s * (FRAME_X + 1), -15.0, HEAD_Z1 - 10), (-s, 0, 0), 13, M4_TAP))
    for x, y in FOOT_BOLTS:
        f = f.cut(cyl((x, y, BASE_T - 1), (0, 0, 1), FOOT_T + 2, M4_CLEAR))
    return f


# ----------------------------------------------------------------------------
# shuttle group (built at shuttle position 0)
# ----------------------------------------------------------------------------
TRAY_SCREWS = [(-ST - 18.0, 0.0), (-ST + 18.0, 0.0)]
CLAW_BOLT_Y = CLICHE_Y / 2 + 6.0
STAGE_CLAMPS = [(ST + CLAMP_X, CLAMP_Y), (ST + CLAMP_X, -CLAMP_Y)]
FENCE_IN_X = ST + STAGE_X + FENCE_GAP          # inner face of right leg
FENCE_IN_Y = -(STAGE_Y + FENCE_GAP)            # inner face of front leg
FENCE_BOLTS = [(6.0, FENCE_IN_Y - 5), (ST, FENCE_IN_Y - 5),
               (FENCE_IN_X + 5, -32.0), (FENCE_IN_X + 5, 10.0)]
FENCE_PEG = (FENCE_IN_X + 5, FENCE_IN_Y - 5)
STAGE_PEG = (ST + 27.0, -38.0)
ADJ_Y_X = (ST - 22.0, ST + 22.0)


def make_shuttle():
    s = box(PLATE_X0, PLATE_X1, PLATE_Y0, PLATE_Y1, PLATE_Z0, PLATE_Z1).edges("|Z").fillet(4.0)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * RAIL_Y0, sy * RAIL_Y1))
        s = s.union(box(-RAIL_X, RAIL_X, y0, y1, RAIL_Z0, PLATE_Z0 + 0.01))
    # back rail: round reference bore. front rail: slotted bore (tolerates rod spacing error)
    s = s.cut(cyl((-RAIL_X - 1, ROD_Y, ROD_Z), (1, 0, 0), 2 * RAIL_X + 2, SLIDE_BORE))
    for dy in (-0.5, 0.5):
        s = s.cut(cyl((-RAIL_X - 1, -ROD_Y + dy, ROD_Z), (1, 0, 0), 2 * RAIL_X + 2, SLIDE_BORE))
    s = s.cut(box(-RAIL_X - 1, RAIL_X + 1, -ROD_Y - 0.5, -ROD_Y + 0.5, ROD_Z - SLIDE_BORE / 2, ROD_Z + SLIDE_BORE / 2))
    for sy in (-1, 1):   # relief in the middle so only the ends bear
        s = s.cut(cyl((-RAIL_X + 18, sy * ROD_Y, ROD_Z), (1, 0, 0), 2 * RAIL_X - 36, SLIDE_BORE + 1.6))
    # nut pockets on the underside of the plate
    for x, y in TRAY_SCREWS + STAGE_CLAMPS + FENCE_BOLTS:
        s = s.cut(cyl((x, y, PLATE_Z0 - 1), (0, 0, 1), 10, M4_CLEAR))
        s = s.cut(hexp((x, y, PLATE_Z0 - 0.01), (0, 0, 1), M4_NUT_AF, M4_NUT_T))
    return s


def make_tray():
    px0, px1 = -ST - CLICHE_X / 2 - 0.2, -ST + CLICHE_X / 2 + 0.2
    py = CLICHE_Y / 2 + 0.2
    zt = TOP + TRAY_T
    t = box(TRAY_X0, TRAY_X1, -TRAY_Y, TRAY_Y, TOP, zt).edges("|Z").fillet(3.0)
    t = t.cut(box(px0, px1, -py, py, zt - POCKET_D, zt + 1))
    for cx in (px0, px1):          # corner reliefs so a square plate seats
        for cy in (-py, py):
            t = t.cut(cyl((cx, cy, zt - POCKET_D), (0, 0, 1), 2, 2.4))
    wy = min(30.0, CLICHE_Y / 2 - 3.0)
    t = t.cut(box(TRAY_X0 + 3, px0 - 1.6, -wy, wy, zt - 1.5, zt + 1))      # ink well
    for x, y in TRAY_SCREWS:       # pan-head screws hidden under the cliche
        t = t.cut(cyl((x, y, TOP - 1), (0, 0, 1), TRAY_T + 2, M4_CLEAR))
        t = t.cut(cyl((x, y, TOP + 8.0), (0, 0, 1), TRAY_T, 9.0))
    for sy in (-1, 1):             # claw bolts, nut trapped between tray and shuttle
        t = t.cut(cyl((-ST, sy * CLAW_BOLT_Y, TOP - 1), (0, 0, 1), TRAY_T + 2, M4_CLEAR))
        t = t.cut(hexp((-ST, sy * CLAW_BOLT_Y, TOP - 0.01), (0, 0, 1), M4_NUT_AF, 6.0))
    return t


def make_claw(sy=1):
    proud = CLICHE_T - POCKET_D
    z0 = TOP + TRAY_T
    y_in, y_out = CLICHE_Y / 2 - 3.0, CLICHE_Y / 2 + 13.0
    c = box(-ST - 10, -ST + 10, y_in, y_out, z0 + proud, z0 + proud + CLAW_T)
    c = c.union(box(-ST - 10, -ST + 10, y_out - 4, y_out, z0, z0 + proud + 0.01))   # heel
    c = c.cut(cyl((-ST, CLAW_BOLT_Y, z0 - 1), (0, 0, 1), 12, M4_CLEAR))
    c = c.cut(cyl((-ST, CLAW_BOLT_Y, z0 + proud + CLAW_T - CLAW_CB), (0, 0, 1), 4, 8.0))
    return c if sy > 0 else c.mirror("XZ")


def make_cliche():
    z0 = TOP + TRAY_T - POCKET_D
    return box(-ST - CLICHE_X / 2, -ST + CLICHE_X / 2, -CLICHE_Y / 2, CLICHE_Y / 2, z0, z0 + CLICHE_T)


LOCK_U = (cos(radians(45)), sin(radians(45)), 0.0)


def make_stage():
    s = box(-STAGE_X, STAGE_X, -STAGE_Y, STAGE_Y, 0, STAGE_T).edges("|Z").fillet(2.0)
    s = s.cut(cyl((0, 0, STAGE_FLOOR), (0, 0, 1), STAGE_T, PUCK_BORE))
    s = s.cut(cyl((0, 0, -1), (0, 0, 1), STAGE_T, 10.0))
    for sy in (-1, 1):
        s = s.cut(cyl((CLAMP_X, sy * CLAMP_Y, -1), (0, 0, 1), STAGE_T + 2, 10.0))
    s = s.cut(cyl((STAGE_PEG[0] - ST, STAGE_PEG[1], STAGE_T - 10), (0, 0, 1), 11, M4_TAP))
    # puck lock screw through the back-right corner, 45 deg
    s = s.cut(box(41, 90, -40, 40, -1, STAGE_T + 1).rotate((0, 0, 0), (0, 0, 1), 45))
    s = s.cut(cyl((20 * LOCK_U[0], 20 * LOCK_U[1], LOCK_Z), LOCK_U, 40, 4.4))
    s = s.cut(box(31, 34.5, -3.65, 3.65, LOCK_Z - 4.3, STAGE_T + 1).rotate((0, 0, 0), (0, 0, 1), 45))
    return s.translate((ST, 0, TOP))


def make_puck(kind):
    p = cq.Workplane("XY").circle(PUCK_D / 2).extrude(PUCK_H)
    p = p.faces(">Z").edges().chamfer(0.6)
    p = p.cut(cyl((0, 0, -1), (0, 0, 1), PUCK_H + 2, 3.0))
    for i in range(4):   # alignment ticks at 12/3/6/9
        a = radians(90 * i)
        p = p.cut(box(-0.4, 0.4, PUCK_D / 2 - 3, PUCK_D / 2 + 1, PUCK_H - 0.6, PUCK_H + 1)
                  .rotate((0, 0, 0), (0, 0, 1), 90 * i))
    if kind == "feet":       # annular groove clears dial feet at any clock position
        g = cq.Workplane("XY").circle(15.5).circle(9.5).extrude(4.5).translate((0, 0, PUCK_H - 4.5))
        p = p.cut(g)
    if kind == "nest":       # shallow recess that centres one dial diameter
        p = p.cut(cyl((0, 0, PUCK_H - 0.3), (0, 0, 1), 1, NEST_DIAL_D + 0.15))
        g = cq.Workplane("XY").circle(15.5).circle(9.5).extrude(4.5).translate((0, 0, PUCK_H - 4.8))
        p = p.cut(g)
    return p.translate((ST, 0, TOP + STAGE_FLOOR))


def make_fence():
    z1 = TOP + FENCE_H
    f = box(0, FENCE_IN_X + FENCE_T, FENCE_IN_Y - FENCE_T, FENCE_IN_Y, TOP, z1)
    f = f.union(box(FENCE_IN_X, FENCE_IN_X + FENCE_T, FENCE_IN_Y - FENCE_T, 16, TOP, z1))
    f = f.edges("|Z").fillet(1.5)
    za = TOP + ADJ_Z
    ym = FENCE_IN_Y - FENCE_T / 2
    for x in ADJ_Y_X:        # two Y adjusters (turn both = move Y, turn one = rotate)
        f = f.cut(cyl((x, FENCE_IN_Y + 1, za), (0, -1, 0), FENCE_T + 2, 4.4))
        f = f.cut(box(x - 3.65, x + 3.65, ym - 1.75, ym + 1.75, za - 4.3, z1 + 1))
    xm = FENCE_IN_X + FENCE_T / 2
    f = f.cut(cyl((FENCE_IN_X - 1, 0, za), (1, 0, 0), FENCE_T + 2, 4.4))
    f = f.cut(box(xm - 1.75, xm + 1.75, -3.65, 3.65, za - 4.3, z1 + 1))
    for x, y in FENCE_BOLTS:
        f = f.cut(cyl((x, y, TOP - 1), (0, 0, 1), FENCE_H + 2, M4_CLEAR))
        f = f.cut(cyl((x, y, TOP + 11.0), (0, 0, 1), FENCE_H, 10.0))
    f = f.cut(cyl((FENCE_PEG[0], FENCE_PEG[1], z1 - 10), (0, 0, 1), 11, M4_TAP))
    return f


def make_clamp_washer(x, y):
    w = cq.Workplane("XY").circle(8.0).circle(M4_CLEAR / 2).extrude(5.0)
    return w.translate((x, y, TOP + STAGE_T))


# ----------------------------------------------------------------------------
# ram group (built in the UP position)
# ----------------------------------------------------------------------------
def _rod_clamp_cuts(part, z_axis, slot_z0, slot_z1, hx):
    for s in (-1, 1):
        part = part.cut(cyl((s * (hx + 1), 0, z_axis), (-s, 0, 0), hx + 1 - RAM_X, 4.4))
        x0, x1 = sorted((s * 22.75, s * 26.25))
        part = part.cut(box(x0, x1, -3.65, 3.65, slot_z0, slot_z1))
    return part


def make_pad_holder():
    z0, z1 = HOLDER_Z0, HEAD_Z0
    h = box(-32, 32, -16, 16, z0, z1).edges("|Z").fillet(3.0)
    for s in (-1, 1):
        h = h.cut(cyl((s * RAM_X, 0, z1 - ROD_EMBED), (0, 0, 1), ROD_EMBED + 1, FIX_BORE))
    h = _rod_clamp_cuts(h, z1 - 6.0, z1 - 10.3, z1 + 1, 32)
    # pad stud: M4 cap screw from the top, locked by a nut trapped in the underside
    h = h.cut(cyl((0, 0, z0 - 1), (0, 0, 1), HOLDER_T + 2, M4_CLEAR))
    h = h.cut(cyl((0, 0, z1 - 4.5), (0, 0, 1), 6, 7.6))
    h = h.cut(hexp((0, 0, z0 - 0.01), (0, 0, 1), M4_NUT_AF, M4_NUT_T))
    return h


def make_pad_plate():
    z1 = HOLDER_Z0
    p = cq.Workplane("XY").circle(20).extrude(PLATE_T).translate((0, 0, z1 - PLATE_T))
    p = p.cut(cyl((0, 0, z1 - PLATE_T - 1), (0, 0, 1), PLATE_T + 2, M4_CLEAR))
    p = p.cut(hexp((0, 0, z1 - PLATE_T - 0.01), (0, 0, 1), M4_NUT_AF, 5.0))
    return p


def make_pad():
    z1 = HOLDER_Z0 - PLATE_T
    h = PAD_H - PLATE_T
    prof = [(0, 0), (5, 0), (12, 4), (17, h - 12), (19, h - 8), (19, h), (0, h)]
    p = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return p.translate((0, 0, z1 - h))


def make_yoke():
    z0, z1 = YOKE_Z0, YOKE_Z0 + YOKE_T
    y = box(-32, 32, -16, 36, z0, z1).edges("|Z").fillet(6.0)
    y = y.faces(">Z").edges().chamfer(3.0)
    for s in (-1, 1):
        y = y.cut(cyl((s * RAM_X, 0, z0 - 1), (0, 0, 1), ROD_EMBED + 1, FIX_BORE))
    y = _rod_clamp_cuts(y, z0 + 6.0, z0 - 1, z0 + 10.3, 32)
    # depth-stop post: bolt screws up into it from below, nut slides in from the back
    zb = z0 - STOP_BOSS
    y = y.union(box(-8, 8, 19, 36, zb, z0 + 0.01).edges("|Z").fillet(3.0))
    y = y.cut(cyl((0, 27, zb - 1), (0, 0, 1), 29, 4.4))
    y = y.cut(box(-3.65, 3.65, 27 - 4.3, 37, zb + 4, zb + 7.5))   # 4.3 past the axis: room for the nut corner
    return y


# ----------------------------------------------------------------------------
# doctor blade holder (parked on the base, rear left)
# ----------------------------------------------------------------------------
def make_blade_body():
    hw = BLADE_W / 2 + 0.5                            # must stay inside the lane between the claws
    b = box(-hw, hw, 0, 38, 0, 6).edges("|Z").fillet(3.0)
    b = b.cut(box(-hw - 1, hw + 1, 13.5 - SPINE_W, 13.5, 5.0, 7))   # groove for the folded spine, back edge = stop
    for x in (-(hw - 8), hw - 8):
        b = b.cut(cyl((x, 25, -1), (0, 0, 1), 8, M4_CLEAR))
        b = b.cut(hexp((x, 25, -0.01), (0, 0, 1), M4_NUT_AF, M4_NUT_T))
    return b


def make_blade_cover():
    hw = BLADE_W / 2 + 0.5
    c = box(-hw, hw, 0, 38, 6, 12).edges("|Z").fillet(3.0)
    c = c.cut(box(-hw - 1, hw + 1, 13.5 - SPINE_W, 13.5, 5, 6.8))   # room for the folded spine
    for x in (-(hw - 8), hw - 8):
        c = c.cut(cyl((x, 25, 5), (0, 0, 1), 8, M4_CLEAR))
    return c


def make_blade():
    w = BLADE_W / 2
    bl = box(-w, w, -5.5, 13.5, 5.999, 6.0)                 # single-edge razor blade, 6 mm exposed
    return bl.union(box(-w, w, 8, 13.5, 5.3, 6.7))      # spine


# ----------------------------------------------------------------------------
# build everything
# ----------------------------------------------------------------------------
def compound(items):
    return cq.Compound.makeCompound([i.val() for i in items])


def build():
    P = {}   # printed parts: name -> (shape, group, print rotation (axis, deg), qty)
    P["base"] = (make_base(), "fixed", None, 1)
    P["frame"] = (make_frame(), "fixed", ((0, 1, 0), 90), 1)
    P["shuttle"] = (make_shuttle(), "shuttle", ((1, 0, 0), 180), 1)
    P["cliche_tray"] = (make_tray(), "shuttle", None, 1)
    P["cliche_claw_back"] = (make_claw(1), "shuttle", ((1, 0, 0), 180), 1)
    P["cliche_claw_front"] = (make_claw(-1), "shuttle", ((1, 0, 0), 180), 1)
    P["xy_stage"] = (make_stage(), "shuttle", None, 1)
    P["fence"] = (make_fence(), "shuttle", None, 1)
    P["puck_feet"] = (make_puck("feet"), "shuttle", None, 1)
    P["clamp_washer_1"] = (make_clamp_washer(*STAGE_CLAMPS[0]), "shuttle", None, 1)
    P["clamp_washer_2"] = (make_clamp_washer(*STAGE_CLAMPS[1]), "shuttle", None, 1)
    P["pad_holder"] = (make_pad_holder(), "ram", None, 1)
    P["pad_plate"] = (make_pad_plate(), "ram", ((1, 0, 0), 180), 1)
    P["yoke"] = (make_yoke(), "ram", ((1, 0, 0), 180), 1)
    park = (-60.0, 80.0, BASE_T)
    P["blade_holder_body"] = (make_blade_body().translate(park), "fixed", None, 1)
    P["blade_holder_cover"] = (make_blade_cover().translate(park), "fixed", None, 1)

    # extra printable parts that are not shown in the assembly
    X = {
        "puck_flat": (make_puck("flat"), None),
        "puck_nest_%s" % str(NEST_DIAL_D).replace(".", "p"): (make_puck("nest"), None),
        "knob_M4": (knob_local(), None),
        "knob_M4_small": (knob_local(7.0), None),
    }

    # reference (non printed) bodies
    R = {"fixed": [], "shuttle": [], "ram": []}
    for sy in (-1, 1):
        R["fixed"].append(("slide_rod_%s" % ("back" if sy > 0 else "front"),
                           cyl((-SLIDE_ROD_L / 2, sy * ROD_Y, ROD_Z), (1, 0, 0), SLIDE_ROD_L, ROD_D)))
    for s in (-1, 1):
        R["ram"].append(("ram_rod_%s" % ("right" if s > 0 else "left"),
                         cyl((s * RAM_X, 0, RAM_ROD_Z0), (0, 0, 1), RAM_ROD_L, ROD_D)))
    R["ram"].append(("silicone_pad", make_pad()))
    R["shuttle"].append(("cliche_plate", make_cliche()))
    R["fixed"].append(("razor_blade", make_blade().translate(park)))

    # hardware (reference only)
    H = {"fixed": [], "shuttle": [], "ram": []}
    K = {"fixed": [], "shuttle": [], "ram": []}
    for x, y in FOOT_BOLTS:
        H["fixed"].append(bolt((x, y, BASE_T + FOOT_T + 1), (0, 0, 1), 20))
    for s in (-1, 1):
        H["fixed"].append(bolt((s * (BASE_X + 6), STOP_Y, STOP_Z), (s, 0, 0), 20))
        H["fixed"].append(bolt((s * (FRAME_X + 4), -15, HEAD_Z1 - 10), (s, 0, 0), 16))
        for sy in (-1, 1):
            H["fixed"].append(bolt((s * (BASE_X - WALL_T / 2), sy * (WALL_Y + 1), ROD_Z), (0, sy, 0), 12))
    za = TOP + ADJ_Z
    for x in ADJ_Y_X:
        p = (x, -STAGE_Y - 25, za)
        H["shuttle"].append(bolt(p, (0, -1, 0), 25))
        K["shuttle"].append(knob(p, (0, -1, 0)))
    p = (ST + STAGE_X + 25, 0, za)
    H["shuttle"].append(bolt(p, (1, 0, 0), 25))
    K["shuttle"].append(knob(p, (1, 0, 0)))
    r = PUCK_BORE / 2 + 25      # small knob: it has to clear the shuttle plate
    p = (ST + r * LOCK_U[0], r * LOCK_U[1], TOP + LOCK_Z)
    H["shuttle"].append(bolt(p, LOCK_U, 25))
    K["shuttle"].append(knob(p, LOCK_U, 7.0))
    for x, y in STAGE_CLAMPS:
        H["shuttle"].append(bolt((x, y, TOP + STAGE_T + 5), (0, 0, 1), 25))
    for x, y in FENCE_BOLTS:
        H["shuttle"].append(bolt((x, y, TOP + 12), (0, 0, 1), 20))
    for x, y in TRAY_SCREWS:
        H["shuttle"].append(bolt((x, y, TOP + 8), (0, 0, 1), 16))
    zc = TOP + TRAY_T + CLICHE_T - POCKET_D + CLAW_T - CLAW_CB
    for sy in (-1, 1):
        H["shuttle"].append(bolt((-ST, sy * CLAW_BOLT_Y, zc), (0, 0, 1), 16))
    H["shuttle"].append(bolt((STAGE_PEG[0], STAGE_PEG[1], TOP + STAGE_T + 4), (0, 0, 1), 12))
    H["shuttle"].append(bolt((FENCE_PEG[0], FENCE_PEG[1], TOP + FENCE_H + 4), (0, 0, 1), 12))
    for s in (-1, 1):
        H["ram"].append(bolt((s * 37, 0, HEAD_Z0 - 6), (s, 0, 0), 20))
        H["ram"].append(bolt((s * 33, 0, YOKE_Z0 + 6), (s, 0, 0), 16))
    stop_gap = PAD_CLEAR + 6.0
    p = (0, 27, HEAD_Z1 + stop_gap + 4)
    H["ram"].append(bolt(p, (0, 0, -1), 25))
    K["ram"].append(knob(p, (0, 0, -1)))
    H["ram"].append(bolt((0, 0, HEAD_Z0 - 4.5), (0, 0, 1), 20))
    return P, X, R, H, K


COL = {
    "base": (0.25, 0.27, 0.30), "frame": (0.25, 0.27, 0.30),
    "shuttle": (0.90, 0.55, 0.10), "cliche_tray": (0.80, 0.80, 0.82), "xy_stage": (0.15, 0.45, 0.75),
    "fence": (0.80, 0.80, 0.82), "puck_feet": (0.95, 0.85, 0.25), "pad_holder": (0.15, 0.45, 0.75),
    "pad_plate": (0.80, 0.80, 0.82), "yoke": (0.90, 0.55, 0.10),
}
GROUP_LOC = {"fixed": (0, 0, 0), "shuttle": (SHUTTLE_POS, 0, 0), "ram": (0, 0, 0)}


def make_assembly(P, R, H, K):
    top = cq.Assembly(name="pad_printer")
    subs = {g: cq.Assembly(name=n) for g, n in
            (("fixed", "frame_group"), ("shuttle", "shuttle_group"), ("ram", "ram_group"))}
    for name, (shape, group, _rot, _q) in P.items():
        c = COL.get(name, (0.80, 0.80, 0.82))
        subs[group].add(shape, name=name, color=cq.Color(*c))
    for g in subs:
        for name, shape in R[g]:
            c = (0.75, 0.25, 0.2) if "pad" in name else (0.72, 0.74, 0.78)
            subs[g].add(shape, name=name, color=cq.Color(*c))
        if H[g]:
            subs[g].add(compound(H[g]), name="hardware_%s" % g, color=cq.Color(0.55, 0.57, 0.6))
        for i, k in enumerate(K[g]):
            subs[g].add(k, name="knob_%s_%d" % (g, i + 1), color=cq.Color(0.85, 0.2, 0.2))
        top.add(subs[g], name=subs[g].name, loc=cq.Location(cq.Vector(*GROUP_LOC[g])))
    return top


def print_oriented(shape, rot):
    s = shape
    if rot:
        s = s.rotate((0, 0, 0), rot[0], rot[1])
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def main():
    P, X, R, H, K = build()
    os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)

    print("ram travel %.1f  head underside Z %.1f  frame top Z %.1f" % (RAM_TRAVEL, HEAD_Z0, HEAD_Z1))
    print("%-22s %8s %8s %8s %9s" % ("part (print orient.)", "X", "Y", "Z", "cm3"))
    allparts = {n: (v[0], v[2]) for n, v in P.items()}
    allparts.update({n: (v[0], v[1]) for n, v in X.items()})
    for name, (shape, rot) in allparts.items():
        po = print_oriented(shape, rot)
        bb = po.val().BoundingBox()
        print("%-22s %8.1f %8.1f %8.1f %9.1f" % (name, bb.xlen, bb.ylen, bb.zlen, po.val().Volume() / 1000))
        fname = name
        for common in ("clamp_washer", "cliche_claw"):   # identical parts: one file, print twice
            if name.startswith(common):
                fname = common
        cq.exporters.export(po, os.path.join(OUT, "stl", fname + ".stl"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(po, os.path.join(OUT, "step", fname + ".step"))

    assy = make_assembly(P, R, H, K)
    assy.export(os.path.join(OUT, "step", "pad_printer_assembly.step"))
    print("assembly written")
    return P, X, R, H, K, assy


if __name__ == "__main__":
    main()
