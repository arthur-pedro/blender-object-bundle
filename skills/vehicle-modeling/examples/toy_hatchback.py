"""Toy hatchback: a boxy 4-door toy hatchback, short and tall, built like an assembly line, piece by piece. Each piece
is a separate object with its pivot where it moves, so a game can turn it into mechanics later.

Stages (build and review one before the next; STAGE = how far to build, 1 to 7):
  1. platform and chassis (rails, cross members, engine cradle, floor, tunnel, trunk floor, sills);
  2. axles: front subframe, control arms and steering rack, two knuckles (origin at the kingpin, they steer on z) and
     a rear twist beam (origin at the trailing-arm pivot);
  3. springs and dampers (origin at the top mount, local -z points to the axle: scale z to compress);
  4. wheels: rim (`_Wheel_XX`, origin at the center) with hubcap and tire as children; front wheels are children of
     the knuckles, rear ones of the twist beam;
  5. the hollow body shell: a lower "skirt" loft and a cabin loft united, solidified inward, then cut by hidden
     boolean cutters (floor, wheel-arch cores, hood, hatch, 4 doors, windshield, rear quarter windows); plus the
     opening panels (shell INTERSECT the opening's cutter shrunk by a gap, window cut out, origin at the hinge);
  6. finish: recessed glass with thick black inner frames, bumpers, few-vertex wheel-arch flares that land on a black
     side skirt, head/tail lights and indicators (each lens its own object), mirrors, handles, side strips, wipers,
     plates, and black window frames painted by face-normal rules;
  7. interior: seats, dashboard with gauges, console, gear lever, rear-view mirror, the steering wheel (own object)
     with its axis empty, the driver camera `Cam_Driver` and cargo slots `Slot_<Area>_<n>`.

Conventions: meters, front toward -Y, base on the ground (z = 0), driver side (L) = +X. Every part is prefixed TH_;
an engine finds them by suffix: `_Body`, `_Wheel_FL/FR/RL/RR`, `_Glass`, `_Headlight`, `_Taillight`, `_Indicator`,
`_BumperFront`, `_BumperRear`, `_SteeringWheel`, `_SteeringAxis`. Slot areas: Glovebox, FrontSeat, BackSeat, Trunk.
No badge, logo or lettering.

Live (Blender MCP):  p = r"<repo>/skills/vehicle-modeling/examples/toy_hatchback.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
                          {"__file__": p, "__name__": "__main__", "STAGE": 5})
Background:          blender -b --factory-startup -P skills/vehicle-modeling/examples/toy_hatchback.py
Export:              blender -b --factory-startup -P skills/vehicle-modeling/examples/toy_hatchback.py -- <out folder>
                     (builds every stage, flattens the hierarchy under the root empty and writes toy_hatchback.fbx)
Re-running rebuilds from scratch (only this car's objects are removed).
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import rings as R  # noqa: E402
import vehicle as V  # noqa: E402
import workshop as W  # noqa: E402

for _m in (R, W, V):
    importlib.reload(_m)
Workshop = W.Workshop


def _export_dir():
    """Output folder when this file was launched with -P and a folder follows '--' (not when another script, such as
    tools/render_example.py, executes it with its own arguments)."""
    if "--" not in sys.argv:
        return None
    i = sys.argv.index("--")
    me = os.path.abspath(globals().get("__file__", ""))
    launched = any(os.path.abspath(a) == me for a in sys.argv[:i])
    args = sys.argv[i + 1:]
    return args[0] if launched and args and not args[0].lower().endswith(".py") else None


EXPORT_DIR = _export_dir()
STAGE = 7 if EXPORT_DIR else globals().get("STAGE", 7)
PREFIX = "TH_"
ROOT = "Toy_Hatchback"
COLLECTION = globals().get("COLLECTION", "Toy Hatchback")

# ==== numbers (meters) ================================================================================================
# ---- overall: caricature proportions (short and tall, big wheels) --------------------------------------------------
AXLE_F, AXLE_R = -1.15, 1.15          # y of the axles (wheelbase 2.30 m; the middle of the wheelbase is the origin)
OVERHANG_F, OVERHANG_R = 0.66, 0.55   # front and rear beyond the axles (the rear fits the wheel opening)
LENGTH = AXLE_R - AXLE_F + OVERHANG_F + OVERHANG_R     # 3.51 m
WIDTH = 1.68                          # with the wheel arches
HEIGHT = 1.70                         # roof
WHEEL_D, WHEEL_W = 0.76, 0.28         # wheel diameter and width (oversized, toy)
TRACK = 1.44                          # between wheel centers
Y0, Y1 = AXLE_F - OVERHANG_F, AXLE_R + OVERHANG_R     # nose and tail

# ---- body: skirt (lower body) and cabin -------------------------------------------------------------------------------
HALF_W = 0.81                         # half width of the body at the belly
Z_BOTTOM = 0.30                       # underside of the body
ARCH_R = WHEEL_D / 2 + 0.09           # wheel opening radius
WAIST = 0.70                          # z of the crease (belly)
CHAMFER_LOW, CHAMFER_TOP = 0.07, 0.04  # straight chamfers on the skirt corners
# top of the skirt by y (hood dropping in a wedge, belt line rising a bit toward the back)
SKIRT_TOP = [(Y0, 0.84), (Y0 + 0.11, 0.90), (-1.2, 0.97), (-0.76, 1.04), (Y1, 1.07)]
# nose and tail stations: y -> (width factor, z of the bottom)
ENDS = {Y0: (0.88, 0.40), Y0 + 0.04: (0.96, 0.33), Y1 - 0.025: (1.0, 0.31), Y1: (0.97, 0.34)}
# cabin stations: (y, roof z; None = low tip just above the belt), half widths at the base and the roof
CABIN = [(-0.76, None), (-0.22, 1.70), (1.40, 1.70), (Y1 - 0.025, None)]
CABIN_BASE, CABIN_ROOF, ROOF_CHAMFER = 0.745, 0.63, 0.07

# ---- stage 1: platform and chassis --------------------------------------------------------------------------------------
CHASSIS_Z = 0.30                      # underside of the rails (ground clearance)
RAIL = (0.48, 0.10, 0.14)             # x of the center, width, height
FLOOR = (-0.66, 0.66, 0.78, 0.045)    # y0, y1, half width, thickness (between the wheel openings)
TRUNK_FLOOR = (0.66, Y1 - 0.08, 0.40, 0.045)   # between the rear springs, higher
TUNNEL = (0.24, 0.10)                 # width and height of the center tunnel
SILL = (0.765, 0.10, 0.17)            # x of the center, width, height (under the doors)
CROSS_MEMBERS = [Y0 + 0.10, -0.20, 0.40, Y1 - 0.10]
CRADLE = (-1.50, -0.80, 0.38)         # engine cradle: y0, y1, half width

# ---- stage 2: axles and knuckles ------------------------------------------------------------------------------------------
WHEEL_Z = WHEEL_D / 2                 # wheel center height
KINGPIN_X = TRACK / 2 - 0.14          # knuckle pivot (steering axis), inside the wheel
HUB = (0.10, 0.05)                    # hub radius and thickness
SUBFRAME = (AXLE_F - 0.03, 0.30, 0.46)        # front cross member: y, z, half width
STEERING_RACK = (AXLE_F + 0.17, 0.40, 0.34)   # y, z, half width
TWIST_BEAM = (AXLE_R - 0.05, 0.31, 0.56)      # y, z, half width
REAR_PIVOT = (0.50, AXLE_R - 0.43, 0.38)      # trailing-arm pivot on the chassis: x, y, z

# ---- stage 3: springs and dampers (top mount, axle seat on the +x side) ---------------------------------------------------
SUSP_F = ((KINGPIN_X - 0.06, AXLE_F, 0.92), (KINGPIN_X, AXLE_F, WHEEL_Z + 0.215))
SUSP_R = ((TWIST_BEAM[2] - 0.06, TWIST_BEAM[0] + 0.02, 0.80),
          (TWIST_BEAM[2] - 0.06, TWIST_BEAM[0] + 0.02, TWIST_BEAM[1] + 0.145))
SPRING = {"F": (0.085, 0.022, 3.0), "R": (0.08, 0.022, 3.0)}   # coil radius, wire radius, turns (few, fat)

# ---- stage 4: wheels -------------------------------------------------------------------------------------------------------
TIRE = (WHEEL_D / 2 - 0.025, 0.255, WHEEL_W)  # tread radius (without the blocks), rim radius, width
TREAD = (12, 0.12, 0.10, 0.028)       # tread blocks: per row, length, width, height

# ---- stage 5: shell, cutters and opening panels --------------------------------------------------------------------------
WALL = 0.035                          # sheet thickness
# openings: "box" = (center, size); "prism" = (side outline [(y, z)], x0, x1)
CUTTERS = {
    "hood": ("box", ((0, (Y0 + 0.05 - 0.80) / 2, 1.0), (1.40, -0.80 - Y0 - 0.05, 0.60))),
    "hatch": ("box", ((0, (1.33 + Y1 + 0.10) / 2, 1.20), (1.20, Y1 + 0.10 - 1.33, 1.16))),
    "door_f": ("prism", ([(-0.67, 0.44), (0.25, 0.44), (0.25, 1.64), (-0.14, 1.64), (-0.67, 1.05)], 0.50, 1.10)),
    "door_r": ("prism", ([(0.35, 0.44), (0.66, 0.44), (0.66, 1.05), (0.98, 1.05), (0.98, 1.64), (0.35, 1.64)],
                         0.50, 1.10)),
    "windshield": ("prism", ([(-0.85, 1.10), (-0.55, 1.10), (-0.10, 1.62), (-0.40, 1.62)], -0.63, 0.63)),
    "quarter": ("box", ((0.825, (1.06 + 1.33) / 2, 1.36), (0.55, 0.27, 0.48))),
}
BOTH_SIDES = {"door_f", "door_r", "quarter"}   # cutters mirrored in x
WINDSHIELD_TAPER = (1.10, 1.62, 0.52 / 0.63)   # the windshield is a trapezoid: from z0 to z1 the width drops to this
GAP = 0.012                           # gap between a panel and its opening
WINDOWS = {                           # window cut out of each panel: prism (outline, x0, x1) or box (center, size)
    "door_f": ("prism", ([(-0.517, 1.12), (0.16, 1.12), (0.16, 1.56), (-0.122, 1.56)], 0.50, 1.10)),
    "door_r": ("box", ((0.80, 0.675, 1.34), (0.60, 0.45, 0.44))),
    "hatch": ("box", ((0, 1.50, 1.42), (0.96, 0.60, 0.40))),
}
# (cutter, panel name, hinge on the +x side, sides)
PANELS = [("door_f", PREFIX + "Door_F", (0.80, -0.655, 0.75), (-1, 1)),
          ("door_r", PREFIX + "Door_R", (0.80, 0.362, 0.75), (-1, 1)),
          ("hood", PREFIX + "Hood", (0.0, -0.81, 1.03), (1,)),
          ("hatch", PREFIX + "Hatch", (0.0, 1.345, 1.69), (1,))]

# ---- stage 6: glass, bumpers, arches, lights, details, black trim --------------------------------------------------------
GLASS_DEPTH = 0.04                    # from the outer face of the body to the glass: the glass sits inside the opening
GLASS_T = 0.012                       # glass thickness
CABIN_CENTER = (0, 0.3, 1.0)          # the glass moves horizontally toward this point
FRAME = (0.03, 0.05)                  # the sheet thickens inward around each opening: extra thickness, band width
# (glass name, (cutter kind, cutter), parent panel, side)
GLASSES = [(PREFIX + "Windshield_Glass", ("cutter", "windshield"), PREFIX + "Shell", 1),
           (PREFIX + "QuarterL_Glass", ("side", "quarter"), PREFIX + "Shell", 1),
           (PREFIX + "QuarterR_Glass", ("side", "quarter"), PREFIX + "Shell", -1),
           (PREFIX + "DoorFL_Glass", ("window", "door_f"), PREFIX + "Door_FL", 1),
           (PREFIX + "DoorFR_Glass", ("window", "door_f"), PREFIX + "Door_FR", -1),
           (PREFIX + "DoorRL_Glass", ("window", "door_r"), PREFIX + "Door_RL", 1),
           (PREFIX + "DoorRR_Glass", ("window", "door_r"), PREFIX + "Door_RR", -1),
           (PREFIX + "Rear_Glass", ("window", "hatch"), PREFIX + "Hatch", 1)]
BUMPER = (0.86, 0.27, 0.20, 0.36)     # half width, height, depth, z of the bottom
# inner outline of the black arch (y relative to the axle, z absolute): 5 straight runs from the foot at the front,
# over the wheel, to the foot at the back; the band ARCH_BAND goes outward from it
ARCH_OUTLINE = [(-0.45, 0.30), (-0.34, 0.66), (-0.16, 0.81), (0.16, 0.81), (0.34, 0.66), (0.45, 0.30)]
ARCH_BAND = 0.13                      # width of the black band
ARCH_X = (0.785, 0.875)               # from the body to the outer face (the side skirt uses the same face)
HEADLIGHT = (0.52, 0.745, 0.34, 0.20)  # x and z of the center, width, height (big)
GRILLE = (0.36, 0.745, 0.18)          # half width, z of the center, height
TAILLIGHT = (0.695, 0.86, 0.17, 0.40)  # x and z of the center, width, height (tall, at the rear corner)
HANDLES = {"FL": (0.12, 1.00), "FR": (0.12, 1.00), "RL": (0.56, 0.98), "RR": (0.56, 0.98)}   # y, z
SIDE_STRIP = {"F": (-0.63, 0.23), "R": (0.375, 0.645)}   # y0, y1 of the strip on each door
SIDE_STRIP_Z = (0.63, 0.06)           # z of the center, height
SIDE_SKIRT = (0.875, 0.30, 0.15, 0.09)  # x of the outer face (same as the arches), z of the bottom, height, thickness
BLACK_BELT = 1.085                    # above this, doors and pillars turn black (the window frame)
B_PILLAR = (0.22, 0.38)               # y of the B pillar: stays body color
QUARTER_Y = (0.98, 1.42)              # y of the quarter glass: only here the black rises to the roof chamfer

# ---- stage 7: interior ----------------------------------------------------------------------------------------------------
CABIN_FLOOR = CHASSIS_Z + RAIL[2] + FLOOR[3]          # top of the floor
DRIVER_X = 0.36                                       # driver seat on +X (left side: the front is -Y)
SEAT = (0.46, 0.50, 0.15, 0.13, 0.60)                 # width, depth and height of the cushion, backrest thickness, height
SEAT_Y, BACK_SEAT_Y = -0.10, 0.52
STEERING = (0.19, 0.036, 30.0)                        # radius, rim thickness, tilt of the plane (degrees from vertical)
STEERING_C = (DRIVER_X, -0.44, 1.08)

# ==== materials (name, hex): flat placeholder colors; an engine usually repaints by material name ======================
PAINT = ("Paint", "#B9C9C2")
MATS_PLATFORM = [("Chassis", "#3A3B40"), ("Floor", "#55575E"), PAINT]
MATS_AXLE = [("Axle", "#646A75"), ("Metal", "#A3A7B0"), ("Rubber", "#2A2A2E")]
MATS_SPRING = [("Spring", "#F17E68"), ("Damper", "#F6BF42"), ("Metal", "#A3A7B0"), ("Rubber", "#2A2A2E")]
MATS_WHEEL = [("Tire", "#2A2A2E"), ("Rim", "#8C8F98"), ("Hubcap", "#D5D8DC"), ("Rubber", "#1E1E22")]
MATS_TRIM = [("Glass", "#5E8C96"), ("Trim", "#2E3035"), ("Rubber", "#1E1E22")]
MATS_LIGHT = [("Trim", "#2E3035"), ("Rubber", "#1E1E22"), ("Chrome", "#D5D8DC"),
              ("Headlight", "#FFF6D6"), ("Taillight", "#D9443C"), ("Indicator", "#F7A23B")]
MATS_DETAIL = [("Trim", "#2E3035"), ("Rubber", "#1E1E22"), ("Chrome", "#D5D8DC"), ("Plate", "#F2F0E8"),
               ("Stripe", "#7E8A86")]
MATS_INTERIOR = [("Seat", "#4F555C"), ("SeatStripe", "#7A8288"), ("Dashboard", "#3A3D42"), ("Gauge", "#F7F3E6"),
                 ("Needle", "#D9443C"), ("Grip", "#2E3035"), ("Chrome", "#D5D8DC")]
GLASS_HEX, TRIM_HEX = "#5E8C96", "#2E3035"


def obj(name):
    return bpy.data.objects.get(PREFIX + name)


# ==== body sections =======================================================================================================
def skirt_section(y):
    """Lower-body section at y: bottom (rises in an arc over the wheel openings), low chamfer, belly at the waist
    (the crease), shoulder and top chamfer. Points from the bottom center to the top center, +X side."""
    zt = V.interp(SKIRT_TOP, y)
    f, zb = ENDS.get(y, (1.0, Z_BOTTOM))
    for axle in (AXLE_F, AXLE_R):
        d = y - axle
        if abs(d) <= ARCH_R:
            zb = max(zb, WHEEL_D / 2 + math.sqrt(ARCH_R ** 2 - d * d))
    w = HALF_W * f
    h = zt - zb
    cb, ct = min(CHAMFER_LOW, h * 0.25), min(CHAMFER_TOP, h * 0.25)
    zm = min(max(WAIST, zb + cb + 0.01), zt - ct - 0.01)
    return [(0, zb), (w * 0.97 - cb, zb), (w * 0.97, zb + cb), (w, zm), (w * 0.975, zt - ct), (w * 0.975 - ct, zt),
            (0, zt)]


def cabin_section(y, zt):
    """Cabin section: base just under the belt line (1 cm sunk), sides closing toward the roof (tumblehome) and a
    chamfered roof corner. zt None = low station (foot of the windshield or rear glass, 10 cm above the belt)."""
    zb = V.interp(SKIRT_TOP, y) - 0.01
    wb, wt = CABIN_BASE, CABIN_ROOF
    if zt is None:
        zt, wt = zb + 0.10, wb - 0.02                    # 10 cm tip: thinner, the hollow sheet crosses itself
    c = min(ROOF_CHAMFER, (zt - zb) / 3)
    return [(0, zb), (wb, zb), (wt, zt - c), (wt - c, zt), (0, zt)]


def skirt_stations():
    ys = {Y0, Y0 + 0.04, Y0 + 0.11, -0.76, -0.3, 0.3, Y1 - 0.025, Y1}
    for axle in (AXLE_F, AXLE_R):
        for k in range(9):                                  # faceted arch: 9 stations spaced by cosine
            ys.add(axle - ARCH_R * math.cos(math.pi * k / 8))
        ys.update((axle - ARCH_R - 0.005, axle + ARCH_R + 0.005))   # straight step at the mouth of the opening
    return [(y, skirt_section(y)) for y in sorted(ys)]


def whole_shell(name, thickness=WALL):
    """The silhouette (skirt + cabin) united into one piece and hollowed (wall `thickness` inward)."""
    sk = Workshop([PAINT], 7)
    V.loft(sk.bm, skirt_stations())
    skirt, _ = sk.build(name, COLLECTION)
    cb = Workshop([PAINT], 8)
    V.loft(cb.bm, [(y, cabin_section(y, zt)) for y, zt in CABIN])
    cabin, _ = cb.build(PREFIX + "Tmp_Cabin", COLLECTION)
    V.boolean(skirt, cabin, "UNION")
    return V.hollow(skirt, thickness)


# ==== stage 1: platform and chassis ========================================================================================
def platform():
    """The chassis (rails, cross members, engine cradle) and the platform (floor, tunnel, trunk floor and sills).
    Fat pieces, chamfered corners, a bit crooked."""
    xl, wl, hl = RAIL
    zc = CHASSIS_Z + hl / 2
    c = Workshop(MATS_PLATFORM, 11)
    for s in (-1, 1):
        c.box((s * xl, (Y0 + 0.06 + Y1 - 0.06) / 2, zc), (Y1 - Y0 - 0.12, wl, hl), "Chassis", chamfer=0.02,
              segments=8, rot=(0, c.rand(-0.4, 0.4), 90))                                  # rails
    for y in CROSS_MEMBERS:
        c.box((0, y, zc + 0.005), (2 * xl + 0.14, 0.09, hl - 0.02), "Chassis", chamfer=0.02, segments=4,
              rot=(0, c.rand(-0.5, 0.5), 0))                                               # cross members
    y0, y1, wb = CRADLE                                                                    # engine cradle
    for s in (-1, 1):
        c.box((s * wb, (y0 + y1) / 2, zc + 0.06), (y1 - y0, 0.08, 0.09), "Chassis", chamfer=0.02, rot=(0, 0, 90))
    for y in (y0, y1):
        c.box((0, y, zc + 0.065), (2 * wb + 0.07, 0.08, 0.09), "Chassis", chamfer=0.02)
    for s in (-1, 1):                                                                      # cradle feet on the rails
        for y in (y0 + 0.05, y1 - 0.05):
            c.box((s * (wb + xl) / 2, y, zc + 0.03), (xl - wb + 0.06, 0.07, 0.06), "Chassis", chamfer=0.015)
    chassis, _ = c.build(PREFIX + "Chassis", COLLECTION)
    p = Workshop(MATS_PLATFORM, 12)
    za = CHASSIS_Z + hl                                                                    # the floor sits on the rails
    ya0, ya1, wa, ea = FLOOR
    p.box((0, (ya0 + ya1) / 2, za + ea / 2), (2 * wa, ya1 - ya0, ea), "Floor", chamfer=0.04)
    yp0, yp1, wp, ep = TRUNK_FLOOR
    zp = za + 0.08
    p.box((0, (yp0 + yp1) / 2, zp + ep / 2), (2 * wp, yp1 - yp0, ep), "Floor", chamfer=0.04)
    p.box((0, yp0 + 0.02, (za + zp + ep) / 2), (2 * wp - 0.02, 0.04, zp + ep - za), "Floor")   # step
    wt, ht = TUNNEL
    p.box((0, (ya0 + 0.05 + ya1 - 0.1) / 2, za + ea + ht / 2 - 0.005), (wt, ya1 - ya0 - 0.15, ht), "Floor",
          chamfer=0.04, taper=0.8)
    xs, ws, hs = SILL
    for s in (-1, 1):
        p.box((s * xs, (ya0 + ya1) / 2, CHASSIS_Z + hs / 2 + 0.005), (ya1 - ya0 + 0.04, ws, hs), "Paint",
              chamfer=0.03, segments=4, rot=(0, p.rand(-0.3, 0.3), 90))
    plat, _ = p.build(PREFIX + "Platform", COLLECTION)
    return chassis, plat


# ==== stage 2: axles and knuckles ===========================================================================================
def hub(w, s, x0, y=0.0, z=0.0):
    """Wheel hub facing out (side s): fat flange, 4 big bolts and the center cap. x0 = inner face of the hub."""
    r, e = HUB
    vs = w.cylinder((x0 + s * e / 2, y, z), r, e, "Metal", sides=8, rot=(0, 90, 0))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        vs |= w.cylinder((x0 + s * (e + 0.015), y + math.cos(a) * r * 0.6, z + math.sin(a) * r * 0.6), 0.022, 0.03,
                         "Axle", sides=6, rot=(0, 90, 0))
    vs |= w.cylinder((x0 + s * (e + 0.02), y, z), 0.04, 0.04, "Metal", sides=8, rot=(0, 90, 0))
    return vs


def axles():
    """Front subframe, control arms and steering rack with tie rods; the two knuckles (each with the kingpin at the
    origin, the steering arm and the hub); and the rear twist beam (origin at the trailing-arm pivot)."""
    pieces = []
    # --- fixed front: subframe, control arms, steering rack
    w = Workshop(MATS_AXLE, 21)
    ys, zs, ws = SUBFRAME
    w.box((0, ys, zs), (2 * ws, 0.13, 0.10), "Axle", chamfer=0.025, segments=6, rot=(0, w.rand(-0.5, 0.5), 0))
    for s in (-1, 1):
        ball = (s * (KINGPIN_X - 0.02), AXLE_F, WHEEL_Z - 0.15)                           # lower ball joint
        for dy in (-0.16, 0.14):
            w.bar((s * (ws - 0.06), ys + dy, zs), ball, (0.07, 0.05), "Axle", chamfer=0.015)          # control arm
            w.cylinder((s * (ws - 0.06), ys + dy, zs), 0.045, 0.09, "Rubber", sides=6, rot=(90, 0, 0))  # bushing
        w.lathe([(-0.035, 0.0), (0.0, 0.045), (0.035, 0.0)], "Metal", sides=6, pos=ball)
    yd, zd, wd = STEERING_RACK
    w.cylinder((0, yd, zd), 0.045, 2 * wd, "Metal", sides=8, rot=(0, 90, 0))                  # steering rack
    for s in (-1, 1):
        w.lathe([(0, 0.05), (0.03, 0.06), (0.05, 0.045), (0.08, 0.06), (0.1, 0.045), (0.13, 0.06), (0.15, 0.04)],
                "Rubber", sides=8, rot=(0, s * 90, 0), pos=(s * wd, yd, zd))                  # boot
        w.bar((s * (wd + 0.14), yd, zd), (s * (KINGPIN_X - 0.07), yd - 0.01, WHEEL_Z + 0.02), (0.035, 0.035),
              "Metal", chamfer=0.008)                                                        # tie rod
    for s in (-1, 1):                                                                        # rack mounts
        w.box((s * 0.40, yd, zd + 0.06), (0.08, 0.07, 0.08), "Axle", chamfer=0.015)
    front, _ = w.build(PREFIX + "FrontAxle", COLLECTION)
    pieces.append(front)
    # --- knuckles: origin at the kingpin (turns on z to steer); the wheel becomes its child
    for name, s in (("FL", 1), ("FR", -1)):
        k = Workshop(MATS_AXLE, 22 + s)
        k.box((0, 0, 0.0), (0.08, 0.12, 0.34), "Axle", chamfer=0.025, taper=0.85)            # knuckle body
        k.cylinder((s * 0.07, 0, 0), 0.05, 0.10, "Metal", sides=8, rot=(0, 90, 0))            # spindle
        k.bar((0, 0.04, 0.02), (-s * 0.07, STEERING_RACK[0] - AXLE_F - 0.01, 0.02), (0.05, 0.04), "Axle",
              chamfer=0.01)                                                                  # steering arm
        k.cylinder((0, 0, 0.19), 0.04, 0.05, "Metal", sides=6)                               # top (spring seat)
        hub(k, s, s * 0.11)
        ob, _ = k.build(PREFIX + "Knuckle_" + name, COLLECTION, (s * KINGPIN_X, AXLE_F, WHEEL_Z))
        pieces.append(ob)
    # --- rear: twist beam (U beam upside down, trailing arms, hubs); origin at the arm pivot
    t = Workshop(MATS_AXLE, 31)
    xp, yp, zp = REAR_PIVOT
    yt, zt, wt = TWIST_BEAM
    oy, oz = yt - yp, zt - zp                                                                # beam relative to the pivot
    t.box((0, oy, oz + 0.05), (2 * wt, 0.13, 0.03), "Axle", chamfer=0.012, segments=6)       # web of the U beam
    for dy in (-0.055, 0.055):
        t.box((0, oy + dy, oz), (2 * wt - 0.02, 0.025, 0.10), "Axle", segments=6)            # flanges
    for s in (-1, 1):
        t.bar((s * xp, 0, 0), (s * (wt - 0.02), oy, oz + 0.02), (0.08, 0.09), "Axle", chamfer=0.02)   # arm
        t.cylinder((s * xp, 0, 0), 0.06, 0.10, "Rubber", sides=8, rot=(0, 90, 0))            # pivot bushing
        t.box((s * (xp + 0.01), 0, 0.07), (0.12, 0.10, 0.10), "Axle", chamfer=0.02)         # chassis bracket
        xh = s * (TRACK / 2 - 0.12)
        t.box((s * (wt + 0.02), AXLE_R - yp, WHEEL_Z - zp), (0.07, 0.16, 0.18), "Axle", chamfer=0.02)   # plate
        t.cylinder(((s * (wt + 0.02) + xh) / 2, AXLE_R - yp, WHEEL_Z - zp), 0.045, abs(xh - s * (wt + 0.02)),
                   "Metal", sides=8, rot=(0, 90, 0))                                         # stub axle
        hub(t, s, xh, AXLE_R - yp, WHEEL_Z - zp)
        t.cylinder((s * (wt - 0.06), oy + 0.02, oz + 0.12), 0.04, 0.05, "Metal", sides=6)    # spring seat
    rear, _ = t.build(PREFIX + "RearAxle", COLLECTION, (0, yp, zp))
    pieces.append(rear)
    return pieces


# ==== stage 3: springs and dampers =========================================================================================
def helix(w, length, r, wire, turns, z0, mat):
    """Toy coil spring along -z (from z0 down): few fat coils, 8 points per turn (faceted), seated ends."""
    n = int(turns * 8)
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / 8
        t = 0.04 + 0.92 * k / n                              # keeps the ends tight against the seats
        pts.append((r * math.cos(a), r * math.sin(a), z0 - t * length))
    return w.tube(pts, wire, mat, sides=6)


def spring_set(name, top, base, kind):
    """Spring and damper of one wheel: two objects with the origin at the top and local -z pointing to the axle."""
    top, base = Vector(top), Vector(base)
    L = (base - top).length
    rot = Vector((0, 0, -1)).rotation_difference((base - top).normalized()).to_euler()
    r, wire, turns = SPRING[kind]
    low_seat = -L * 0.80 if kind == "F" else -L + 0.06
    # damper: top mount, rod, fat body, spring seat, eye at the bottom
    d = Workshop(MATS_SPRING, 41)
    d.cylinder((0, 0, -0.02), 0.11, 0.04, "Rubber", sides=8)                            # top mount (on the body)
    d.cylinder((0, 0, -0.06), r + 0.03, 0.025, "Metal", sides=8)                        # upper seat
    d.cylinder((0, 0, -0.06 - L * 0.22), 0.018, L * 0.42, "Metal", sides=6)             # rod
    d.cylinder((0, 0, -L * 0.72), 0.045, L * 0.5, "Damper", sides=8)                    # body
    d.cylinder((0, 0, low_seat), r + 0.03, 0.025, "Metal", sides=8)                     # lower seat
    d.cylinder((0, 0, -L + 0.01), 0.035, 0.06, "Metal", sides=6, rot=(0, 90, 0))        # eye on the axle
    damper, _ = d.build(PREFIX + "Damper_" + name, COLLECTION, tuple(top))
    damper.rotation_euler = rot
    # spring between the seats
    s = Workshop(MATS_SPRING, 42)
    z1 = -0.06 - 0.0125
    z2 = low_seat + 0.0125
    helix(s, z1 - z2, r, wire, turns, z1, "Spring")
    spring, _ = s.build(PREFIX + "Spring_" + name, COLLECTION, tuple(top))
    spring.rotation_euler = rot
    return spring, damper


def springs():
    """The four coral springs with the yellow dampers inside."""
    pieces = []
    for name, s, (top, base), kind in (("FL", 1, SUSP_F, "F"), ("FR", -1, SUSP_F, "F"),
                                       ("RL", 1, SUSP_R, "R"), ("RR", -1, SUSP_R, "R")):
        pieces += spring_set(name, (s * top[0], top[1], top[2]), (s * base[0], base[1], base[2]), kind)
    return pieces


# ==== stage 4: wheels =======================================================================================================
def tire(w):
    """Chubby tire along z (outside = +z): sidewall that bulges, tread with two staggered rows of big blocks."""
    rb, ra, wd = TIRE
    h = wd / 2
    vs = w.lathe([(-h, ra), (-h - 0.01, ra + 0.05), (-h + 0.005, rb - 0.03), (-h + 0.03, rb), (h - 0.03, rb),
                  (h - 0.005, rb - 0.03), (h + 0.01, ra + 0.05), (h, ra)], "Tire", sides=14)
    n, length, width, height = TREAD
    for row, ax in ((0, -wd / 4), (1, wd / 4)):
        for k in range(n):
            a = 360.0 * (k + 0.5 * row) / n
            b = w.box((rb + height / 2 - 0.004, 0, ax), (height, length, width), "Tire", chamfer=0.012)
            vs |= w.move(b, (0, 0, a))
    return vs


def rim(w):
    """Steel rim: drum inside the tire and the outer lip."""
    rb, ra, wd = TIRE
    vs = w.cylinder((0, 0, -0.01), ra + 0.008, wd - 0.04, "Rim", sides=14)
    vs |= w.lathe([(wd / 2 - 0.025, ra - 0.02), (wd / 2 - 0.025, ra + 0.012), (wd / 2 - 0.005, ra + 0.012),
                   (wd / 2 - 0.005, ra - 0.02)], "Rim", sides=14)
    return vs


def hubcap(w):
    """Plain fat hubcap (no logo): shallow dome, 6 big holes, a button in the middle."""
    rb, ra, wd = TIRE
    z0 = wd / 2 - 0.01
    vs = w.lathe([(z0, ra - 0.035), (z0 + 0.02, ra - 0.035), (z0 + 0.045, ra - 0.07), (z0 + 0.06, 0.12),
                  (z0 + 0.065, 0.0)], "Hubcap", sides=12)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        vs |= w.cylinder((math.cos(a) * 0.15, math.sin(a) * 0.15, z0 + 0.052), 0.032, 0.025, "Rubber", sides=6)
    vs |= w.cylinder((0, 0, z0 + 0.07), 0.05, 0.03, "Rim", sides=8)
    return vs


def wheels():
    """Each wheel = rim (`_Wheel_XX`, origin at the center, spins on x) with hubcap and tire as children. Front ones
    are children of the knuckle (they steer), rear ones of the twist beam."""
    pieces = []
    for name, s, y in (("FL", 1, AXLE_F), ("FR", -1, AXLE_F), ("RL", 1, AXLE_R), ("RR", -1, AXLE_R)):
        center = (s * TRACK / 2, y, WHEEL_Z)
        rot = (0, 90 * s, 0)                                    # +z (outside) turns to the outside of the car
        objs = []
        for part, make in (("Wheel", rim), ("Hubcap", hubcap), ("Tire", tire)):
            w = Workshop(MATS_WHEEL, 50 + len(pieces))
            w.move(make(w), rot)
            ob, _ = w.build(f"{PREFIX}{part}_{name}", COLLECTION, center)
            objs.append(ob)
        for child in objs[1:]:
            V.parent_keep(child, objs[0])
        parent = obj("Knuckle_" + name) if y < 0 else obj("RearAxle")
        if parent:
            V.parent_keep(objs[0], parent)
        pieces += objs
    return pieces


# ==== stage 5a: the fixed shell (hollow, cut by the cutters) =================================================================
def taper_windshield(vs, d=0.0):
    """Windshield trapezoid: the half width (x) shrinks with height, following the pillar. d = how much the cutter
    was grown (the frame): keeps the same margin all the way up."""
    z0, z1, k = WINDSHIELD_TAPER
    for v in vs:
        t = min(1.0, max(0.0, (v.co.z - z0) / (z1 - z0)))
        half = abs(v.co.x) - d
        v.co.x = (1 if v.co.x > 0 else -1) * (half * (1 + (k - 1) * t) + d)


def opening_cutter(name):
    """Cutter of an opening (hidden), mirrored on both sides for doors and quarter windows."""
    kind, data = CUTTERS[name]
    w = V.cutter_workshop()
    for s in ((-1, 1) if name in BOTH_SIDES else (1,)):
        if kind == "box":
            (cx, cy, cz), size = data
            w.box((s * cx, cy, cz), size, V.CUTTER_MAT[0])
        else:
            pts, x0, x1 = data
            a, b = sorted((s * x0, s * x1))
            vs = w.prism(pts, a, b, V.CUTTER_MAT[0])
            if name == "windshield":
                taper_windshield(vs)
    return V.finish_cutter(w, PREFIX + "Cutter_" + name, COLLECTION)


def side_cutter(name, side, shrink):
    """Cutter of an opening on one side only (each door is one piece per side), shrunk by `shrink` for the gap."""
    kind, data = CUTTERS[name]
    w = V.cutter_workshop()
    if kind == "box":
        (cx, cy, cz), (sx, sy, sz) = data
        w.box((side * cx, cy, cz), (sx - 2 * shrink, sy - 2 * shrink, sz - 2 * shrink), V.CUTTER_MAT[0])
    else:
        pts, x0, x1 = data
        a, b = sorted((side * x0, side * x1))
        w.prism(V.inset(pts, shrink), a, b, V.CUTTER_MAT[0])
    return V.finish_cutter(w, PREFIX + "Cutter_" + name + "_panel", COLLECTION)


def window_cutter(name, side):
    kind, data = WINDOWS[name]
    w = V.cutter_workshop()
    if kind == "box":
        (cx, cy, cz), size = data
        w.box((side * cx, cy, cz), size, V.CUTTER_MAT[0])
    else:
        pts, x0, x1 = data
        a, b = sorted((side * x0, side * x1))
        w.prism(pts, a, b, V.CUTTER_MAT[0])
    return V.finish_cutter(w, PREFIX + "Cutter_window_" + name, COLLECTION)


def shell():
    """The hollow silhouette loses its bottom and the core of the arches (the wheel houses remain) and the openings
    of the hood, hatch, 4 doors, windshield and quarter windows. Plus the firewall, the strut towers and the inner
    wheel-house walls (TH_Structure)."""
    body = whole_shell(PREFIX + "Shell")
    cuts = [V.box_cutter(PREFIX + "Cutter_bottom", (0, (Y0 + Y1) / 2, 0.0), (1.40, Y1 - Y0 - 0.12, 0.94), COLLECTION)]
    for i, axle in enumerate((AXLE_F, AXLE_R)):
        cuts.append(V.box_cutter(PREFIX + "Cutter_arch%d" % (i + 1), (0, axle, 0.65), (1.0, 2 * ARCH_R + 0.10, 0.50),
                                 COLLECTION))
    cuts += [opening_cutter(n) for n in CUTTERS]
    for c in cuts:
        V.boolean(body, c, "DIFFERENCE")
    V.single_material(body, bpy.data.materials[PAINT[0]])     # the cut faces inherit the cutter's material
    # structure: firewall, front strut towers and the inner side of the wheel houses (an arched wall that closes the
    # core the cut opened and hides spring and tire from inside the cabin)
    w = Workshop([PAINT, ("Chassis", "#3A3B40")], 13)
    w.box((0, -0.81, 0.75), (1.50, 0.03, 0.56), "Paint")
    for s in (-1, 1):
        x, y = s * (KINGPIN_X - 0.06), AXLE_F
        w.lathe([(0.62, 0.17), (0.86, 0.13), (0.86, 0.10), (0.94, 0.10)], "Paint", sides=8, pos=(x, y, 0))
        w.bar((x, y, 0.88), (s * 0.76, y, 0.90), (0.10, 0.06), "Paint", chamfer=0.01)    # flange to the fender
    r = ARCH_R + WALL + 0.01
    for axle in (AXLE_F, AXLE_R):
        pts = [(axle - r, 0.45)] + [(axle - r * math.cos(math.pi * k / 8), max(0.45, WHEEL_Z + r * math.sin(
            math.pi * k / 8))) for k in range(1, 8)] + [(axle + r, 0.45)]
        xi, xe = (0.455, 0.49) if axle < 0 else (0.355, 0.39)      # at the back the spring sits inside the house
        for s in (-1, 1):
            a, b = sorted((s * xi, s * xe))
            w.prism(pts, a, b, "Paint")
    structure, _ = w.build(PREFIX + "Structure", COLLECTION)
    return body, structure


# ==== stage 5b: doors, hood and hatch (opening panels) =========================================================================
def opening_panels():
    """Each panel comes from the same hollow silhouette cut by its opening's cutter (shrunk GAP), gets its window cut
    and keeps the origin at the hinge: doors turn on z, hood and hatch on x."""
    base = whole_shell(PREFIX + "Tmp_Shell")
    paint = bpy.data.materials[PAINT[0]]
    pieces = []
    for cutter, name, (hx, hy, hz), sides in PANELS:
        for s in sides:
            c = side_cutter(cutter, s, GAP)
            win = window_cutter(cutter, s) if cutter in WINDOWS else None
            suffix = ("L" if s > 0 else "R") if len(sides) > 1 else ""
            pieces.append(V.opening_panel(base, c, name + suffix, (s * hx, hy, hz), COLLECTION, window=win,
                                          mat=paint))
    V.remove(base)
    return pieces


# ==== stage 6a: glass, frames, bumpers and wheel arches ==========================================================================
def glass_cutter(kind, name, side):
    if kind == "cutter":
        return opening_cutter(name)
    return side_cutter(name, side, 0.0) if kind == "side" else window_cutter(name, side)


def glasses():
    """Each glass = a thin plate of the silhouette in the shape of the opening (the same cutter), sunk GLASS_DEPTH;
    child of its panel. Around the opening a black frame thickens the sheet inward (frames()), so the glass sits deep."""
    base = whole_shell(PREFIX + "Tmp_Shell", GLASS_T)          # thin plate on the surface, then moved inward
    glass = bpy.data.materials.get("Glass") or W.material("Glass", GLASS_HEX, 0.1)
    pieces = []
    for name, (kind, c_name), parent, s in GLASSES:
        ob = V.copy(base, COLLECTION)
        V.boolean(ob, glass_cutter(kind, c_name, s), "INTERSECT")
        V.single_material(ob, glass)
        center = sum((v.co for v in ob.data.vertices), Vector()) / max(1, len(ob.data.vertices))
        inward = Vector(CABIN_CENTER) - center
        inward.z = 0
        ob.data.transform(Matrix.Translation(inward.normalized() * GLASS_DEPTH))
        ob.name = ob.data.name = name
        p = bpy.data.objects.get(parent)
        if p:
            V.parent_keep(ob, p)
        pieces.append(ob)
    V.remove(base)
    return pieces


def grown_cutter(name, side, d):
    """The cutter of a glass opening grown d along the two surface directions (not in depth)."""
    kind, data = WINDOWS[name] if name in WINDOWS else CUTTERS[name]
    w = V.cutter_workshop()
    if kind == "box":
        (cx, cy, cz), (sx, sy, sz) = data
        if name == "hatch":                                   # rear glass: surface in x and z
            size = (sx + 2 * d, sy, sz + 2 * d)
        else:                                                 # side windows: surface in y and z
            size = (sx, sy + 2 * d, sz + 2 * d)
        w.box((side * cx, cy, cz), size, V.CUTTER_MAT[0])
    else:
        pts, x0, x1 = data
        if name == "windshield":                              # windshield: also grows in x (the sides)
            a, b = x0 - d, x1 + d
        else:
            a, b = sorted((side * x0, side * x1))
        vs = w.prism(V.inset(pts, -d) if d else pts, a, b, V.CUTTER_MAT[0])
        if name == "windshield":
            taper_windshield(vs, d)
    return V.finish_cutter(w, PREFIX + "Cutter_opening_%s_%d" % (name, round(d * 1000)), COLLECTION)


def frames():
    """Around each glass opening the sheet thickens FRAME[0] inward, on a FRAME[1] band: the layer between the thin
    sheet and a thick one, cut to the ring of the opening. Black, child of the same panel as the glass."""
    extra, band = FRAME
    thick = whole_shell(PREFIX + "Tmp_Thick", WALL + extra)
    thin = whole_shell(PREFIX + "Tmp_Thin", WALL)
    V.boolean(thick, thin, "DIFFERENCE")                      # only the inner layer is left
    black = bpy.data.materials.get("Trim") or W.material("Trim", TRIM_HEX, 0.7)
    pieces = []
    for glass_name, (kind, c_name), parent, s in GLASSES:
        ring = grown_cutter(c_name, s, band)
        V.boolean(ring, grown_cutter(c_name, s, 0.0), "DIFFERENCE")
        ob = V.copy(thick, COLLECTION)
        V.boolean(ob, ring, "INTERSECT")
        V.single_material(ob, black)
        ob.name = ob.data.name = glass_name.replace("_Glass", "_Frame")
        p = bpy.data.objects.get(parent)
        if p:
            V.parent_keep(ob, p)
        pieces.append(ob)
    V.remove(thick)
    return pieces


def bumper(name, front):
    """Black, fat, loose bumper: a bar that hugs the corners, a rubber strip in the middle and end caps that wrap back
    along the sides. Origin at the center (it falls off whole in a crash)."""
    wd, h, f, z0 = BUMPER
    s = -1 if front else 1
    y = (Y0 - 0.04) if front else (Y1 + 0.04)
    w = Workshop(MATS_TRIM, 61 if front else 62)
    w.box((0, 0, h / 2), (2 * wd - 0.12, f, h), "Trim", chamfer=0.06, segments=6)                   # bar
    for sx in (-1, 1):                                                                              # end caps
        w.box((sx * (wd - 0.07), -s * 0.13, h / 2 - 0.005), (0.14, f + 0.22, h - 0.01), "Trim", chamfer=0.05)
    w.box((0, s * (f / 2 + 0.01), h * 0.55), (2 * wd - 0.30, 0.04, 0.07), "Rubber", chamfer=0.015,
          segments=4)                                                                               # rubber strip
    w.box((0, s * (f / 2 - 0.02), 0.035), (2 * wd - 0.40, 0.06, 0.07), "Rubber", chamfer=0.02)       # lip
    ob, _ = w.build(name, COLLECTION, (0, y, z0))
    return ob


def arch_piece(w, axle, s):
    """One closed black arch: the band between the inner and outer outline, from the body to the outer face."""
    inner = [(axle + y, z) for y, z in ARCH_OUTLINE]
    outer = V.offset_open(inner, ARCH_BAND, ARCH_OUTLINE[0][1])
    x0, x1 = s * ARCH_X[0], s * ARCH_X[1]
    m = w.mark()
    vert = w.bm.verts.new
    Ii = [vert((x0, y, z)) for y, z in inner]
    Io = [vert((x1, y, z)) for y, z in inner]
    Oi = [vert((x0, y, z)) for y, z in outer]
    Oo = [vert((x1, y, z)) for y, z in outer]
    face = w.bm.faces.new
    for i in range(len(inner) - 1):
        face((Io[i], Io[i + 1], Oo[i + 1], Oo[i]))      # outer face
        face((Oi[i], Oi[i + 1], Ii[i + 1], Ii[i]))      # face against the body
        face((Oo[i], Oo[i + 1], Oi[i + 1], Oi[i]))      # outer edge
        face((Ii[i], Ii[i + 1], Io[i + 1], Io[i]))      # inner edge (mouth of the opening)
    for i in (0, len(inner) - 1):
        face((Ii[i], Io[i], Oo[i], Oi[i]))              # feet
    vs, fs = w.since(m)
    w.paint(fs, "Trim")
    return vs


def wheel_arches():
    """Black plastic wheel-arch flares: one few-vertex piece per wheel (5 straight runs), wide and proud, from the foot
    of the body over the wheel; the feet land on the black side skirt under the doors."""
    w = Workshop(MATS_TRIM, 63)
    for axle in (AXLE_F, AXLE_R):
        for s in (-1, 1):
            arch_piece(w, axle, s)
    ob, _ = w.build(PREFIX + "WheelArches", COLLECTION)
    return ob


def finish_a():
    pieces = glasses()
    pieces += frames()
    pieces += [bumper(PREFIX + "BumperFront", True), bumper(PREFIX + "BumperRear", False)]
    pieces.append(wheel_arches())
    return pieces


# ==== stage 6b: headlights, grille, taillights and indicators =====================================================================
def lens(name, center, size, mat, bulge=0.75):
    """Light lens (its own object: the game lights it by the name suffix): a block that bulges outward."""
    w = Workshop(MATS_LIGHT, 71)
    cx, cy, cz = center
    sx, sy, sz = size
    s = 1 if cy > 0 else -1                                  # where the face looks (-y at the front, +y at the back)
    w.tower([(0.0, sx, 0.015, sz), (sy, sx * bulge + sx * (1 - bulge) * 0.6, 0.02, sz * bulge + sz * (1 - bulge) * 0.6)],
            mat, rot=(-90 * s, 0, 0), pos=(cx, cy, cz))
    ob, _ = w.build(name, COLLECTION)
    return ob


def lights():
    """Fat bezels and the grille (TH_FrontFascia and TH_RearFascia, fixed) and the lenses, each one an object."""
    pieces = []
    yf, yr = Y0, Y1                                          # front and rear faces of the shell
    w = Workshop(MATS_LIGHT, 72)
    xf, zf, wf, hf = HEADLIGHT
    wg, zg, hg = GRILLE
    for s in (-1, 1):
        w.box((s * xf, yf - 0.02, zf), (wf + 0.06, 0.06, hf + 0.06), "Trim", chamfer=0.03)      # bezel
        w.cylinder((s * (xf - wf * 0.22), yf - 0.075, zf), 0.055, 0.03, "Chrome", sides=8, rot=(90, 0, 0))
    w.box((0, yf - 0.02, zg), (2 * wg, 0.06, hg), "Rubber", chamfer=0.03)                         # grille back
    for k in range(3):
        z = zg - hg / 2 + hg * (k + 0.5) / 3
        w.box((0, yf - 0.06, z), (2 * wg - 0.04, 0.05, 0.035), "Trim", chamfer=0.012, segments=3)  # fat bar
    for s in (-1, 1):
        w.box((s * (wg - 0.01), yf - 0.055, zg), (0.04, 0.05, hg), "Trim", chamfer=0.01)          # grille sides
    front, _ = w.build(PREFIX + "FrontFascia", COLLECTION)
    pieces.append(front)
    for side, s in (("L", 1), ("R", -1)):
        pieces.append(lens(f"{PREFIX}Front{side}_Headlight", (s * xf, yf - 0.05, zf), (wf - 0.04, 0.035, hf - 0.04),
                           "Headlight"))
        bw, bh, bf, bz = BUMPER                              # front indicator on the bumper corner (falls with it)
        ind = lens(f"{PREFIX}Front{side}_Indicator", (s * (bw - 0.17), Y0 - 0.04 - bf / 2 - 0.005, bz + bh * 0.62),
                   (0.16, 0.03, 0.07), "Indicator")
        bumper_f = obj("BumperFront")
        if bumper_f:
            V.parent_keep(ind, bumper_f)
    # rear: tall taillight bezels (red light below, amber indicator above)
    t = Workshop(MATS_LIGHT, 73)
    xl, zl, wl, hl = TAILLIGHT
    for s in (-1, 1):
        t.box((s * xl, yr + 0.02, zl), (wl + 0.05, 0.06, hl + 0.05), "Trim", chamfer=0.025)
        t.box((s * xl, yr + 0.055, zl + hl * 0.2), (wl - 0.02, 0.03, 0.025), "Trim", chamfer=0.008)   # divider
    rear, _ = t.build(PREFIX + "RearFascia", COLLECTION)
    pieces.append(rear)
    for side, s in (("L", 1), ("R", -1)):
        pieces.append(lens(f"{PREFIX}Rear{side}_Taillight", (s * xl, yr + 0.05, zl - hl * 0.12),
                           (wl - 0.03, 0.035, hl * 0.6), "Taillight"))
        pieces.append(lens(f"{PREFIX}Rear{side}_Indicator", (s * xl, yr + 0.05, zl + hl * 0.34),
                           (wl - 0.03, 0.035, hl * 0.25), "Indicator"))
    body = obj("Shell")
    for p in pieces:
        if body:
            V.parent_keep(p, body)
    return pieces


# ==== stage 6c: mirrors, handles, side strips, wipers and plates ==================================================================
def piece(name, make, parent, seed):
    w = Workshop(MATS_DETAIL, seed)
    make(w)
    ob, _ = w.build(name, COLLECTION)
    p = obj(parent) if parent else None
    if p:
        V.parent_keep(ob, p)
    return ob


def details():
    """Each detail is a child of the piece it lives on (mirror and handle on the door, rear wiper on the hatch, plates
    on the bumpers): it opens and falls with it."""
    pieces = []
    for side, s in (("L", 1), ("R", -1)):
        def mirror(w, s=s):
            w.bar((s * 0.785, -0.52, 1.13), (s * 0.875, -0.50, 1.16), (0.07, 0.05), "Trim", chamfer=0.015)   # arm
            w.box((s * 0.93, -0.50, 1.18), (0.15, 0.09, 0.14), "Trim", chamfer=0.035, taper=0.9)            # housing
            w.box((s * 0.93, -0.45, 1.18), (0.11, 0.015, 0.10), "Chrome", chamfer=0.025)                   # glass
        pieces.append(piece(PREFIX + "Mirror" + side, mirror, "Door_F" + side, 81))
    for door, (y, z) in HANDLES.items():
        s = 1 if door.endswith("L") else -1

        def handle(w, s=s, y=y, z=z):
            w.box((s * 0.80, y, z), (0.015, 0.20, 0.07), "Rubber", chamfer=0.02)                         # recess
            w.box((s * 0.82, y, z), (0.03, 0.15, 0.04), "Trim", chamfer=0.012)                           # grip
        pieces.append(piece(PREFIX + "Handle_" + door, handle, "Door_" + door, 82))

    for door in ("FL", "FR", "RL", "RR"):
        run = SIDE_STRIP[door[0]]
        s = 1 if door.endswith("L") else -1

        def strip(w, run=run, s=s):
            zs, hs = SIDE_STRIP_Z
            y0, y1 = run
            w.box((s * (HALF_W + 0.006), (y0 + y1) / 2, zs), (0.016, y1 - y0, hs), "Stripe", chamfer=0.005)
        pieces.append(piece(PREFIX + "SideStrip_" + door, strip, "Door_" + door, 83))

    def wipers(w):                                       # arm and blade lying at the foot of the windshield
        for x0 in (-0.02, 0.44):
            w.cylinder((x0, -0.735, 1.16), 0.03, 0.03, "Trim", sides=6, rot=(-43, 0, 0))                # pivot
            w.bar((x0, -0.73, 1.175), (x0 - 0.42, -0.72, 1.19), (0.035, 0.025), "Trim", chamfer=0.008)   # arm
            w.bar((x0 - 0.05, -0.715, 1.20), (x0 - 0.46, -0.705, 1.21), (0.05, 0.03), "Rubber", chamfer=0.008)  # blade
    pieces.append(piece(PREFIX + "Wipers", wipers, "Shell", 84))

    def rear_wiper(w):
        w.cylinder((0, 1.665, 1.25), 0.03, 0.04, "Trim", sides=6, rot=(70, 0, 0))
        w.bar((0, 1.66, 1.26), (-0.30, 1.585, 1.48), (0.035, 0.025), "Trim", chamfer=0.008)
        w.bar((-0.04, 1.65, 1.29), (-0.33, 1.585, 1.50), (0.045, 0.03), "Rubber", chamfer=0.008)
    pieces.append(piece(PREFIX + "RearWiper", rear_wiper, "Hatch", 85))

    bw, bh, bf, bz = BUMPER
    for name, parent, y, s in ((PREFIX + "PlateFront", "BumperFront", Y0 - 0.04 - bf / 2, -1),
                               (PREFIX + "PlateRear", "BumperRear", Y1 + 0.04 + bf / 2, 1)):
        def plate(w, y=y, s=s):
            zc = bz + bh * 0.36
            w.box((0, y + s * 0.012, zc), (0.46, 0.025, 0.16), "Trim", chamfer=0.02)                      # frame
            w.box((0, y + s * 0.026, zc), (0.40, 0.012, 0.12), "Plate", chamfer=0.012)                    # blank plate
            for sx in (-1, 1):
                w.cylinder((sx * 0.16, y + s * 0.034, zc + 0.035), 0.012, 0.01, "Chrome", sides=6, rot=(90, 0, 0))
        pieces.append(piece(name, plate, parent, 87))
    return pieces


# ==== stage 6d: the black of the sides (skirt under the doors, window frames, C pillar) ============================================
def black_sides():
    """Black side skirt from arch to arch (fixed to the shell) and the window frames in black: the upper part of the
    doors and the C pillar of the shell (the A and B pillars and the roof stay body color)."""
    bpy.context.view_layer.update()
    black = bpy.data.materials.get("Trim") or W.material("Trim", TRIM_HEX, 0.7)
    for door in ("FL", "FR", "RL", "RR"):
        ob = obj("Door_" + door)
        if ob:
            V.paint_faces(ob, black, lambda c, n: c.z > BLACK_BELT)
    body = obj("Shell")
    if body:
        V.paint_faces(body, black, lambda c, n: BLACK_BELT < c.z < (1.67 if QUARTER_Y[0] < c.y < QUARTER_Y[1] else 1.60)
                      and abs(n.x) > 0.7 and abs(c.x) > 0.58 and -0.18 < c.y < 1.42
                      and not B_PILLAR[0] < c.y < B_PILLAR[1])     # the B pillar stays body color
    xf, z0, h, e = SIDE_SKIRT
    w = Workshop(MATS_TRIM, 64)
    y0, y1 = AXLE_F + ARCH_OUTLINE[-1][0] - 0.01, AXLE_R + ARCH_OUTLINE[0][0] + 0.01   # from arch foot to arch foot
    for s in (-1, 1):
        w.box((s * (xf - e / 2), (y0 + y1) / 2, z0 + h / 2), (y1 - y0, e, h), "Trim", chamfer=0.025, segments=4,
              rot=(0, 0, 90))
        w.box((s * (xf - e / 2 + 0.006), (y0 + y1) / 2, z0 + h * 0.62), (y1 - y0 - 0.06, e, 0.022), "Rubber",
              chamfer=0.006, segments=4, rot=(0, 0, 90))                                   # thin strip
    skirt, _ = w.build(PREFIX + "SideSkirt", COLLECTION)
    if body:
        V.parent_keep(skirt, body)
    glass = bpy.data.materials.get("Glass")              # only the Blender preview turns transparent; a game engine
    if glass:                                            # swaps every object ending in _Glass for its own glass
        glass.diffuse_color = (*glass.diffuse_color[:3], 0.35)
        if hasattr(glass, "surface_render_method"):
            glass.surface_render_method = "BLENDED"
    return skirt


# ==== stage 7: interior, steering wheel, driver camera and slots =================================================================
def seat(w, x, y, width, backrest=True):
    """Chubby seat: cushion and backrest with a light stripe pad, backrest laid back 12 degrees, headrest."""
    _, f, h, e, he = SEAT
    wd = width
    z0 = CABIN_FLOOR + 0.06
    w.box((x, y, z0 + h / 2), (wd, f, h), "Seat", chamfer=0.06)                                      # cushion
    w.box((x, y - 0.02, z0 + h + 0.012), (wd - 0.12, f - 0.14, 0.03), "SeatStripe", chamfer=0.04)
    for sx in (-1, 1):
        w.box((x + sx * (wd / 2 - 0.08), y + f / 2 - 0.1, CABIN_FLOOR + 0.03), (0.06, 0.06, 0.06), "Dashboard")  # foot
    if backrest:
        yb = y + f / 2 - e / 2
        back = w.box((0, 0, he / 2), (wd, e, he), "Seat", chamfer=0.06, taper=0.92)
        back |= w.box((0, -e / 2 - 0.012, he * 0.48), (wd - 0.14, 0.03, he * 0.62), "SeatStripe", chamfer=0.04)
        if wd < 0.6:
            back |= w.box((0, 0.02, he + 0.10), (wd * 0.55, e * 0.8, 0.16), "Seat", chamfer=0.04)     # headrest
        w.move(back, (-12, 0, 0), (x, yb, z0 + h - 0.02))


def wheel_rim_ring(w, r, t, mat, sides=14):
    """Steering wheel rim (square section) in the xy plane around the origin."""
    m = w.mark()
    rings = [R.polygon(w.bm, -t / 2, r + t / 2, sides), R.polygon(w.bm, t / 2, r + t / 2, sides),
             R.polygon(w.bm, t / 2, r - t / 2, sides), R.polygon(w.bm, -t / 2, r - t / 2, sides)]
    for X, Y in zip(rings, rings[1:] + rings[:1]):
        R.bridge(w.bm, X, Y)
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return vs


def interior():
    """Seats, dashboard with the gauge binnacle, console, gear lever and rear-view mirror (TH_Interior); the steering
    wheel as its own object (TH_SteeringWheel, origin at the center, turns about the TH_SteeringAxis empty); the
    driver camera and the cargo slots as empties (the game reads their positions)."""
    body = obj("Shell")
    w = Workshop(MATS_INTERIOR, 91)
    for x in (DRIVER_X, -DRIVER_X):
        seat(w, x, SEAT_Y, SEAT[0])
    seat(w, 0, BACK_SEAT_Y, 0.68)                                                          # back bench
    # dashboard: body under the windshield, binnacle in front of the driver, glovebox on the other side
    w.box((0, -0.62, 0.96), (1.46, 0.22, 0.26), "Dashboard", chamfer=0.05, segments=4)
    w.box((0, -0.66, 1.12), (1.40, 0.18, 0.08), "Dashboard", chamfer=0.035, segments=4, rot=(8, 0, 0))
    xm = DRIVER_X
    w.box((xm, -0.56, 1.13), (0.40, 0.14, 0.12), "Dashboard", chamfer=0.04)                 # binnacle
    for dx in (-0.09, 0.09):
        w.cylinder((xm + dx, -0.488, 1.12), 0.065, 0.02, "Gauge", sides=10, rot=(90, 0, 0))
        w.bar((xm + dx, -0.476, 1.12), (xm + dx + 0.03, -0.476, 1.165), (0.012, 0.006), "Needle", chamfer=0.0)
    w.box((-xm, -0.51, 1.00), (0.30, 0.03, 0.12), "Dashboard", chamfer=0.025)               # glovebox
    w.box((0, -0.50, 0.98), (0.26, 0.04, 0.10), "Gauge", chamfer=0.02)                      # radio
    # console, gear lever and rear-view mirror
    w.box((0, -0.40, CABIN_FLOOR + 0.18), (0.24, 0.30, 0.30), "Dashboard", chamfer=0.05)
    w.bar((0, -0.18, CABIN_FLOOR + 0.14), (0, -0.24, CABIN_FLOOR + 0.42), (0.03, 0.03), "Chrome", chamfer=0.006)
    w.lathe([(0.0, 0.0), (0.03, 0.045), (0.08, 0.04), (0.1, 0.0)], "Grip", sides=8,
            pos=(0, -0.245, CABIN_FLOOR + 0.40))                                           # gear knob
    w.box((0, -0.27, 1.61), (0.26, 0.05, 0.08), "Grip", chamfer=0.02)
    w.box((0, -0.244, 1.61), (0.22, 0.01, 0.06), "Chrome", chamfer=0.015)
    inside, _ = w.build(PREFIX + "Interior", COLLECTION)
    if body:
        V.parent_keep(inside, body)
    # steering wheel: fat rim, 3 spokes, hub and a bit of the column; tilted to face the driver
    r, t, tilt = STEERING
    sw = Workshop(MATS_INTERIOR, 92)
    vs = wheel_rim_ring(sw, r, t, "Grip")
    for ang in (90, 210, 330):
        a = math.radians(ang)
        vs |= sw.bar((0, 0, 0), (math.cos(a) * r, math.sin(a) * r, 0), (0.035, 0.02), "Grip", chamfer=0.006)
    vs |= sw.cylinder((0, 0, 0.01), 0.06, 0.05, "Dashboard", sides=8)                       # hub
    vs |= sw.cylinder((0, 0, -0.14), 0.035, 0.24, "Dashboard", sides=6)                     # column
    rot = (-(90 - tilt), 0, 0)                                    # the plane almost upright, the face looks to +Y
    sw.move(vs, rot)
    wheel, _ = sw.build(PREFIX + "SteeringWheel", COLLECTION, STEERING_C)
    if body:
        V.parent_keep(wheel, body)
    normal = Vector((0, 0, 1))
    normal.rotate(Euler(tuple(math.radians(g) for g in rot)))
    V.empty(PREFIX + "SteeringAxis", Vector(STEERING_C) + normal * 0.1, body, COLLECTION)
    # driver camera and cargo slots
    V.empty("Cam_Driver", (DRIVER_X, SEAT_Y + 0.12, CABIN_FLOOR + 0.86), body, COLLECTION)
    V.empty("Slot_Glovebox_1", (-DRIVER_X, -0.56, 1.02), body, COLLECTION)
    V.empty("Slot_FrontSeat_1", (-DRIVER_X, SEAT_Y, CABIN_FLOOR + 0.24), body, COLLECTION)
    for i, x in enumerate((-0.17, 0.17)):
        V.empty(f"Slot_BackSeat_{i + 1}", (x, BACK_SEAT_Y, CABIN_FLOOR + 0.24), body, COLLECTION)
    zt = CHASSIS_Z + RAIL[2] + 0.08 + TRUNK_FLOOR[3]
    for i, (x, y) in enumerate(((-0.2, 1.15), (0.2, 1.15), (-0.2, 1.45), (0.2, 1.45))):
        V.empty(f"Slot_Trunk_{i + 1}", (x, y, zt + 0.02), body, COLLECTION)
    return inside, wheel


# ==== assembly ==================================================================================================================
def build():
    V.collection(COLLECTION)
    V.clean(COLLECTION, (PREFIX, ROOT), ("Cam_Driver", "Slot_"))
    if STAGE >= 1:
        platform()
    if STAGE >= 2:
        axles()
    if STAGE >= 3:
        springs()
    if STAGE >= 4:
        wheels()
    if STAGE >= 5:
        shell()
        opening_panels()
    if STAGE >= 6:
        finish_a()
        lights()
        details()
        black_sides()
    if STAGE >= 7:
        interior()
    # booleans leave a few vertices in the middle of straight edges: dissolve them, then check every mesh
    meshes = [o for o in bpy.data.collections[COLLECTION].objects if o.type == "MESH"]
    dissolved = sum(V.dissolve_extra(o) for o in meshes)
    total = {"open": 0, "non_manifold": 0, "extra": 0}
    for o in meshes:
        r = V.check_object(o)
        for k in total:
            total[k] += r[k]
    print("[toy_hatchback] stage", STAGE, "length", round(LENGTH, 2), "m;", len(meshes), "meshes,",
          V.tris(meshes), "tris; dissolved", dissolved, "boolean leftovers; check", total)


def export(folder):
    """Everything becomes a child of the root empty; the shell becomes TH_Body (the body that dents and sizes the
    collider). Opening panels and suspension stay separate objects with their pivots in place."""
    col = bpy.data.collections[COLLECTION]
    root = bpy.data.objects.new(ROOT, None)
    root.empty_display_type = "ARROWS"
    col.objects.link(root)
    obj("Shell").name = PREFIX + "Body"
    for side in ("FL", "FR", "RL", "RR"):                     # the wheel spins whole: hubcap and tire join its mesh
        V.join(obj("Wheel_" + side), [obj("Hubcap_" + side), obj("Tire_" + side)])
    objs = V.flatten_for_export(root, [o for o in col.all_objects if o is not root])
    print(f"[toy_hatchback] {len(objs)} objects, {V.tris(objs)} tris", flush=True)
    os.makedirs(folder, exist_ok=True)
    V.export_fbx(os.path.join(os.path.abspath(folder), "toy_hatchback.fbx"), objs)


if __name__ == "__main__":
    build()
    if EXPORT_DIR:
        export(EXPORT_DIR)
