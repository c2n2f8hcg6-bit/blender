"""Facts #3, "Which helicopter is the President in?": one fact, played as a game. Three identical
helicopters on the White House lawn; the President gets into number two; in the air they swap places
(Marine One often flies with identical decoys); at the end he is in number three.

Runs inside build_scene.py. Loads shots_wi1.py first (the stick figures and their helpers).
"""
_pw = os.path.join(HERE, "shots_wi1.py")
exec(compile(open(_pw).read(), _pw, "exec"))
WI1_INIT = EP_INIT
R3 = random.Random(3333)
WH = V(-560.0, 340.0, 0.0)            # the White House, facing south over its lawn
HS = 3.0                              # helicopter scale (to the stick figures)
SLOTS = [V(-608.0, 288.0, 0.0), V(-560.0, 288.0, 0.0), V(-512.0, 288.0, 0.0)]
AIR = 72.0


# ----------------------------------------------------------------------------- the White House and its lawn
LAWN = mat(hexc("#5fb84a"), rough=0.9)
box("wh_lawn", (240, 170, 0.4), WH + V(0, -70, 0.2), LAWN, bevel=0)
box("wh_path", (8, 50, 0.45), WH + V(0, -40, 0.25), mat(hexc("#e9e2d0"), rough=0.86), bevel=0)
WHF = facade("wh_facade", "#f7f5ee", "#4b6f8f", 3.0, 4.2)
box("wh_body", (84, 26, 22), WH + V(0, 0, 11), WHF, bevel=0.3)
box("wh_roof", (86, 28, 1.2), WH + V(0, 0, 22.6), C["white"], bevel=0.2)
for k in range(34):
    box(f"wh_bal{k}", (0.6, 0.6, 1.8), WH + V(-42 + k * 2.55, -13.8, 24.0), C["white"], bevel=0.1)
box("wh_balrail", (86, 0.8, 0.5), WH + V(0, -13.8, 25.0), C["white"], bevel=0.1)
PORT = WH + V(0, -13, 0)
prim("cyl", "wh_port_floor", PORT + V(0, 0, 0.6), (11, 11, 1.2), C["white"], None, seg=40)
prim("cyl", "wh_port_balc", PORT + V(0, 0, 9.6), (11.4, 11.4, 0.8), C["white"], None, seg=40)
prim("cyl", "wh_port_roof", PORT + V(0, 0, 18.6), (11.8, 11.8, 1.4), C["white"], None, seg=40)
for k in range(7):
    a_ = math.radians(200 + k * 140 / 6)
    prim("cyl", f"wh_col{k}", PORT + V(math.cos(a_) * 10.2, math.sin(a_) * 10.2, 9.6), (0.9, 0.9, 18), C["white"], None, seg=16)
prim("cyl", "wh_flagpole", WH + V(0, 2, 30), (0.2, 0.2, 14), C["grey"], None, seg=8)
FL = empty("wh_flag", WH + V(0, 2, 34))
box("whf_red", (6, 0.1, 3.6), (3.2, 0, 0), C["red"], FL, 0.0)
for j in range(3):
    box(f"whf_w{j}", (6, 0.12, 0.5), (3.2, 0, -1.2 + j * 1.2), C["white"], FL, 0.0)
box("whf_blue", (2.6, 0.14, 1.9), (1.3, 0, 0.85), C["navy"], FL, 0.0)
prim("cyl", "wh_fountain", WH + V(0, -110, 0.8), (5, 5, 1.2), C["white"], None, seg=32)
prim("cyl", "wh_fountain_w", WH + V(0, -110, 1.3), (4.4, 4.4, 0.3), mat(hexc("#7fc3ff"), rough=0.1), None, seg=32)
for k in range(16):
    side = -1 if k < 8 else 1
    x = WH.x + side * R3.uniform(70, 110)
    y = WH.y - R3.uniform(10, 150)
    s_ = R3.uniform(1.2, 1.8)
    prim("cyl", f"wh_tr{k}", (x, y, 2.4 * s_), (0.4 * s_, 0.4 * s_, 4.8 * s_), mat(hexc("#5a4030"), rough=0.81), None, seg=8)
    prim("sphere", f"wh_lf{k}", (x, y, 6.4 * s_), (3.2 * s_, 3.2 * s_, 2.9 * s_), TREE_LEAF[k % 3], None, sub=3, smooth=True)


# ----------------------------------------------------------------------------- Marine One (three of them)
def smooth(o, lvl=2):
    m = o.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = lvl
    return o


HGREEN = mat(hexc("#24402b"), rough=0.42)
HWHITE = mat(hexc("#f3f3ef"), rough=0.35)
HGLASS = emat("heli_glass", hexc("#9bbfd6"), 0.0, 0.4, rough=0.04)
SEAL = mat(hexc("#c9a227"), rough=0.4)


def heli_prop(name):
    p = prop(name)
    smooth(box(f"{name}_body", (7.2, 2.6, 2.4), (0, 0, 0), HGREEN, p, 0.6))
    smooth(box(f"{name}_top", (6.4, 2.5, 1.0), (-0.2, 0, 1.35), HWHITE, p, 0.35))
    smooth(box(f"{name}_nose", (2.0, 2.3, 1.9), (3.9, 0, -0.15), HGREEN, p, 0.6))
    smooth(box(f"{name}_cockpit", (1.2, 2.2, 1.0), (4.0, 0, 0.75), HGLASS, p, 0.35))
    smooth(box(f"{name}_tail", (6.8, 0.9, 0.9), (-6.6, 0, 0.7), HGREEN, p, 0.3))
    smooth(box(f"{name}_fin", (1.4, 0.35, 2.6), (-9.8, 0, 1.8), HGREEN, p, 0.15))
    box(f"{name}_stripe", (6.4, 2.66, 0.12), (-0.2, 0, 0.85), mat(hexc("#7a1f1f"), rough=0.4), p, 0.03)
    for y in (-1.45, 1.45):
        smooth(box(f"{name}_spon{y}", (2.4, 0.8, 0.9), (0.6, y, -0.9), HGREEN, p, 0.3))
    for x in (-2.4, -1.2, 0.0, 1.2):
        box(f"{name}_win{x}", (0.7, 2.66, 0.55), (x, 0, 0.4), HGLASS, p, 0.12)
    prim("cyl", f"{name}_seal", (-1.8, -1.33, -0.35), (0.42, 0.42, 0.05), SEAL, p, rot=(math.radians(90), 0, 0), seg=24)
    text(f"{name}_usa", "UNITED STATES OF AMERICA", (-0.6, -1.34, 1.38), 0.26, C["black"], p, extrude=0.01)
    for k, (x, y) in enumerate(((1.6, -1.2), (1.6, 1.2), (-2.6, 0))):
        prim("cyl", f"{name}_wheel{k}", (x, y, -1.4), (0.3, 0.3, 0.25), C["black"], p, rot=(math.radians(90), 0, 0), seg=12)
    hub = empty(f"{name}_rotor", (0, 0, 2.15), p)
    prim("cyl", f"{name}_mast", (0, 0, -0.2), (0.25, 0.25, 0.6), C["black"], hub, seg=10)
    for k in range(5):
        box(f"{name}_blade{k}", (7.0, 0.42, 0.06), (3.5, 0, 0), C["black"], hub, 0.02, rot=(0, 0, k * math.tau / 5))
    disc = prim("cyl", f"{name}_blur", (0, 0, 0.05), (7.0, 7.0, 0.02), emat(f"{name}_blur_m", hexc("#3a3f44"), 0.0, 0.16), hub, seg=40)
    trot = empty(f"{name}_trotor", (-9.8, -0.25, 2.2), p)
    for k in range(4):
        box(f"{name}_tb{k}", (0.12, 0.05, 1.4), (0, 0, 0), C["black"], trot, 0.01, rot=(0, k * math.pi / 4, 0))
    door = empty(f"{name}_door", (1.2, -1.32, -0.6), p)
    box(f"{name}_doorp", (1.0, 0.08, 1.6), (0, 0, 0.8), HGREEN, door, 0.05)
    stairs = empty(f"{name}_stairs", (1.2, -1.4, -1.25), p)
    for k in range(4):
        box(f"{name}_st{k}", (0.9, 0.4, 0.1), (0, -0.25 - k * 0.38, -k * 0.2), C["white"], stairs, 0.02)
    return p, hub, trot, door, stairs


HELIS = [heli_prop(f"m1_{k}") for k in range(3)]
PRES_HELI = 1                          # he boards the middle one


def heli_set(k, f, pos, yaw=0.0, interp="CONSTANT", pitch=0.0):
    p = HELIS[k][0]
    key_loc(p, f, pos, interp)
    key_rot(p, f, (0, math.radians(pitch), math.radians(yaw)), interp)
    key_scale(p, f, HS)


def spin(k, f0, f1, rate=1.1):
    _, hub, trot, _, _ = HELIS[k]
    key_rot(hub, f0, (0, 0, f0 * rate), "LINEAR")
    key_rot(hub, f1, (0, 0, f1 * rate), "LINEAR")
    key_rot(trot, f0, (0, f0 * rate * 1.6, 0), "LINEAR")
    key_rot(trot, f1, (0, f1 * rate * 1.6, 0), "LINEAR")


def doors(f, k_open=None):
    for k, (_, _, _, door, stairs) in enumerate(HELIS):
        op = k == k_open
        key_rot(door, f, (0, 0, math.radians(-100 if op else 0)))
        hide(group_objs(stairs), f, not op)


GROUND_Z = 0.4 + 1.7 * HS              # body centre above the lawn when the wheels touch


def on_lawn(f, used, k_open=None):
    for k in range(3):
        used.add(HELIS[k][0])
        heli_set(k, f, SLOTS[k] + V(0, 0, GROUND_Z))
    doors(f, k_open)


# slot numbers over the helicopters
NUM_M = emat("slotnum", hexc("#ffffff"), 3.0)
NUM_HI = emat("slotnum_hi", hexc("#ffd84d"), 4.0)
NUMS = []
for k in range(3):
    o = text(f"slotnum{k}", str(k + 1), (0, 0, 0), 9.0, NUM_M, None, extrude=0.6)
    c_ = o.constraints.new("TRACK_TO")
    c_.target, c_.track_axis, c_.up_axis = CAM, "TRACK_Z", "UP_Y"
    NUMS.append(o)
NUM2_HI = text("slotnum_hi", "2", (0, 0, 0), 9.0, NUM_HI, None, extrude=0.6)
_c = NUM2_HI.constraints.new("TRACK_TO")
_c.target, _c.track_axis, _c.up_axis = CAM, "TRACK_Z", "UP_Y"


def num_pos(k, z):
    return SLOTS[k] + V(0, 0, z) if z is not None else air(k) + V(-33, 0, -1)


def numbers(f, z, used, which=(0, 1, 2), hi2=False, popin=True):
    for k, o in enumerate(NUMS):
        on = k in which and not (hi2 and k == 1)
        hide([o], f, not on)
        if on:
            key_loc(o, f, num_pos(k, z))
            if popin:
                key_scale(o, f, 0.2, "BEZIER")
                key_scale(o, f + 6, 1.0, "CONSTANT")
    hide([NUM2_HI], f, not hi2)
    if hi2:
        key_loc(NUM2_HI, f, num_pos(1, z))
        for g in range(f, f + 60, 10):
            key_scale(NUM2_HI, g, 1.0, "BEZIER")
            key_scale(NUM2_HI, g + 5, 1.25, "BEZIER")


# ----------------------------------------------------------------------------- people
PRES = stickman("Pres3", "navy")
box("pres3_collar", (0.62, 0.05, 0.28), (0, -0.37, 3.74), C["white"], PRES.root, 0.03)
box("pres3_tie", (0.2, 0.05, 1.0), (0, -0.39, 3.2), C["red"], PRES.root, 0.04)
prim("sphere", "pres3_hair", (0, 0.1, 1.6), (1.02, 0.92, 0.5), mat(hexc("#c9c9c9"), rough=0.81), PRES.neck, sub=2, smooth=True)
MARINE = stickman("Marine", "navy")
box("marine_belt", (1.26, 0.76, 0.22), (0, 0, 2.5), C["white"], MARINE.root, 0.05)
prim("cyl", "marine_cap", (0, 0, 1.75), (0.95, 0.95, 0.35), C["white"], MARINE.neck, seg=24)
box("marine_brim", (1.2, 0.7, 0.08), (0, -0.7, 1.6), C["black"], MARINE.neck, 0.03)
TOURIST = stickman("Tourist", "red", cap="yellow")
BINO = empty("binoculars", (0, -0.9, 1.0), TOURIST.neck)
for x in (-0.3, 0.3):
    prim("cyl", f"bino{x}", (x, 0, 0), (0.22, 0.22, 0.6), C["black"], BINO, rot=(math.radians(90), 0, 0), seg=12)


def stairs_foot(k):
    """World point at the bottom of the stairs of helicopter k on the lawn."""
    return SLOTS[k] + V(1.2 * HS, (-1.4 - 1.4) * HS, 0.4)


# ----------------------------------------------------------------------------- per-shot state
def sch(fn):
    def wrapped(f0, f1, used):
        exposure(f0, 0.0)
        hide(DIST_MARKS + [DIST_TXT, GSPEED, EQ_RING, BANG] + SWEAT + NUMS + [NUM2_HI], f0, True)
        winter(f0, False)
        cup(f0, False)
        for a in STICKS:
            key_rot(a.root, f0, (0, 0, 0))
        for k in range(3):
            spin(k, f0, f1)
        fn(f0, f1, used)
    wrapped.__name__ = fn.__name__
    SHOTS[fn.__name__] = wrapped
    return wrapped


MID = SLOTS[1]


@sch
def h_hook(f0, f1, used):
    for k in range(3):
        used.add(HELIS[k][0])
        heli_set(k, f0, air(k) + V(0, 0, -1), 0, "LINEAR")
        heli_set(k, f1, air(k) + V(0, 0, 1), 0)
    doors(f0)
    numbers(f0 + 2, None, used)
    cam(f0, f1, MID + V(-6, -118, AIR + 2), MID + V(-6, 0, AIR), MID + V(-6, -104, AIR + 2), MID + V(-6, 0, AIR), lens=30)


@sch
def h_board(f0, f1, used):
    on_lawn(f0, used, PRES_HELI)
    foot = stairs_foot(PRES_HELI)
    used.add(PRES)
    PRES.walk(f0, f1 - 4, foot + V(-14, -16, 0), foot + V(-0.6, -1.2, 0), 28, 14)
    PRES.face(f0, "smile")
    place(MARINE, f0, foot + V(3.0, -1.2, 0), 0, "neutral", used)
    MARINE.arms_pose(f0, (0, 0, 0), (-150, 0, -70), "CONSTANT")       # salute
    numbers(f0 + 4, 18, used, which=(1,))
    cam(f0, f1, MID + V(-14, -66, 12), MID + V(0, -6, 5), MID + V(-8, -58, 11), MID + V(1, -6, 5), lens=26)


@sch
def h_door(f0, f1, used):
    on_lawn(f0, used, PRES_HELI)
    foot = stairs_foot(PRES_HELI)
    used.add(PRES)
    top = SLOTS[1] + V(1.2 * HS, -1.6 * HS, GROUND_Z - 0.6 * HS)
    PRES.walk(f0, f0 + 20, foot + V(-0.6, -1.2, 0), top, 25, 10)
    PRES.place(f0 + 22, top, 0, "grin")
    PRES.wave(f0 + 24, f1 - 6, 12)
    key_loc(PRES.root, f1 - 5, top + V(0, 3.0, 0))
    place(MARINE, f0, foot + V(4.6, 1.2, 0), -30, "neutral", used)
    MARINE.arms_pose(f0, (0, 0, 0), (-150, 0, -70), "CONSTANT")
    numbers(f0, 18, used, which=(1,), popin=False)
    cam(f0, f1, top + V(4, -20, 4), top + V(0, 0, 3), top + V(2, -16, 4), top + V(0, 0, 3), lens=30)


@sch
def h_same(f0, f1, used):
    on_lawn(f0, used)
    cam(f0, f1, SLOTS[0] + V(-20, -34, 8), SLOTS[0] + V(0, 0, 5), SLOTS[2] + V(10, -34, 8), SLOTS[2] + V(0, 0, 5), lens=26, interp="LINEAR")


@sch
def h_point(f0, f1, used):
    on_lawn(f0, used)
    cam(f0, f1, MID + V(0, -56, 3), MID + V(0, 0, 6), MID + V(0, -70, 20), MID + V(0, 0, 8), lens=24)


@sch
def h_takeoff(f0, f1, used):
    for k in range(3):
        used.add(HELIS[k][0])
        heli_set(k, f0, SLOTS[k] + V(0, 0, GROUND_Z), 0, "BEZIER")
        heli_set(k, f0 + 14, SLOTS[k] + V(0, 0, GROUND_Z + 0.5), 0, "BEZIER", pitch=-3)
        heli_set(k, f1, air(k), 0, "CONSTANT", pitch=-5)
    doors(f0)
    cam(f0, f1, MID + V(0, -96, 8), MID + V(0, 0, 10), MID + V(-6, -112, AIR), MID + V(-6, 0, AIR), lens=28)


def air(k):
    """In the air the three slots stack up (1 on top, 3 at the bottom), to fit the tall frame."""
    return MID + V(0, 0, AIR + (1 - k) * 26)


def swap(f0, f1, a, b, ka, kb, used, lift=14.0):
    """Helicopter ka flies from slot a to slot b over the top, kb from b to a underneath."""
    m = (f0 + f1) // 2
    for k, (s0, s1, dx, dy) in ((ka, (a, b, lift, -10)), (kb, (b, a, -lift, 10))):
        used.add(HELIS[k][0])
        p0, p1 = air(s0), air(s1)
        heli_set(k, f0, p0, 0, "BEZIER")
        heli_set(k, m, (p0 + p1) / 2 + V(dx, dy, 0), 0, "BEZIER", pitch=-8)
        heli_set(k, f1, p1, 0, "CONSTANT")


def hold(f, k, slot, used):
    used.add(HELIS[k][0])
    heli_set(k, f, air(slot), 0)


@sch
def h_swap1(f0, f1, used):
    # the President's helicopter (in slot 2) changes places with slot 1, then 1 and 3 trade
    m = (f0 + f1) // 2
    swap(f0, m, 1, 0, PRES_HELI, 0, used)
    hold(f0, 2, 2, used)
    swap(m + 1, f1, 2, 1, 2, 0, used)
    key_loc(HELIS[PRES_HELI][0], f1, air(0))
    cam(f0, f1, MID + V(0, -120, AIR + 4), MID + V(0, 0, AIR), MID + V(-8, -112, AIR + 6), MID + V(0, 0, AIR), lens=28)


@sch
def h_swap2(f0, f1, used):
    # state now: slot1 = President, slot2 = heli 2, slot3 = heli 0. He crosses to slot 3.
    m = (f0 + f1) // 2
    swap(f0, m, 0, 2, PRES_HELI, 0, used, lift=18)
    hold(f0, 2, 1, used)
    swap(m + 1, f1, 1, 0, 2, 0, used, lift=10)
    key_loc(HELIS[PRES_HELI][0], f1, air(2))
    cam(f0, f1, MID + V(14, -116, AIR - 10), MID + V(0, 0, AIR), MID + V(-14, -112, AIR - 6), MID + V(0, 0, AIR), lens=28)


FINAL = {PRES_HELI: 2, 2: 0, 0: 1}     # helicopter -> slot after the swaps


def final_air(f, used, dz=0.0):
    for k, s in FINAL.items():
        used.add(HELIS[k][0])
        heli_set(k, f, air(s) + V(0, 0, dz))


@sch
def h_ground(f0, f1, used):
    final_air(f0, used)
    for k, s in FINAL.items():
        heli_set(k, f1, air(s) + V(0, 6, 3), 0)
    me = MID + V(4, -70, 0.4)
    place(TOURIST, f0, me, 180, "open", used)
    key_rot(TOURIST.neck, f0, (math.radians(-40), 0, 0))
    TOURIST.arms_pose(f0, (-150, 0, -25), (-150, 0, 25), "CONSTANT")
    for g in range(f0 + 20, f1, 24):
        key_rot(TOURIST.root, g, (0, 0, math.radians(180 - 14)), "BEZIER")
        key_rot(TOURIST.root, g + 12, (0, 0, math.radians(180 + 14)), "BEZIER")
    TOURIST.face(f0 + 40, "shock")
    cam(f0, f1, me + V(3, -6, 2.0), MID + V(0, 0, AIR), me + V(2, -5, 1.6), MID + V(0, 0, AIR + 4), lens=22)


@sch
def h_still(f0, f1, used):
    final_air(f0, used)
    numbers(f0 + 2, None, used, hi2=True)
    cam(f0, f1, MID + V(-6, -118, AIR + 2), MID + V(-6, 0, AIR), MID + V(-6, -106, AIR + 2), MID + V(-6, 0, AIR), lens=30)


DOOR_OUT = lambda: air(2) + V(1.2 * HS, -1.42 * HS, -0.6 * HS)     # the open door of slot 3, in the air


def door_open_air(f):
    _, _, _, door, _ = HELIS[PRES_HELI]
    key_rot(door, f, (0, 0, 0), "BEZIER")
    key_rot(door, f + 8, (0, 0, math.radians(-100)), "CONSTANT")


@sch
def h_reveal(f0, f1, used):
    final_air(f0, used)
    doors(f0)
    door_open_air(f0 + 6)
    win = DOOR_OUT() + V(0, 0, 4.0)
    place(PRES, f0, DOOR_OUT() + V(0, 2.5, 0), 0, "grin", used)
    key_loc(PRES.root, f0 + 10, DOOR_OUT() + V(0, 2.5, 0), "BEZIER")
    key_loc(PRES.root, f0 + 16, DOOR_OUT() + V(0, -0.4, 0), "CONSTANT")
    PRES.wave(f0 + 16, f1, 10)
    numbers(f0, None, used, which=(2,), popin=True)
    cam(f0, f0 + 10, MID + V(-6, -118, AIR + 2), MID + V(-6, 0, AIR), win + V(-4, -18, 1), win, lens=30)
    cam(f0 + 11, f1, win + V(-4, -18, 1), win, win + V(-3, -14, 1), win, lens=30)


@sch
def h_end(f0, f1, used):
    final_air(f0, used)
    doors(f0)
    _, _, _, door_, _ = HELIS[PRES_HELI]
    key_rot(door_, f0, (0, 0, math.radians(-100)))
    win = DOOR_OUT() + V(0, 0, 4.0)
    place(PRES, f0, DOOR_OUT() + V(0, -0.4, 0), 0, "grin", used)
    PRES.wave(f0, f1, 10)
    cam(f0, f1, win + V(0, -14, 1), win, win + V(4, -40, 6), win + V(0, 0, 2), lens=28)


def EP_INIT():
    WI1_INIT()
    hide(NUMS + [NUM2_HI], 1, True)
    doors(1)
