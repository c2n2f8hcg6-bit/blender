"""What If / Facts #2, "How the President is protected": the stickman series in its own city (from
shots_wi1.py). The Beast with blood bags in a fridge, eight-inch doors, bulletproof glass, its own oxygen,
twelve identical cars; Marine One with decoy helicopters; Air Force One with an operating room and flares.

Runs inside build_scene.py. Loads shots_wi1.py first (the city, the stick figures and their helpers).
"""
_pw = os.path.join(HERE, "shots_wi1.py")
exec(compile(open(_pw).read(), _pw, "exec"))
WI1_INIT = EP_INIT
R2 = random.Random(2222)
INT = V(0.0, 600.0, 0.0)            # inside the Beast (back seat)
MED = V(80.0, 600.0, 0.0)           # Air Force One's medical suite


# ----------------------------------------------------------------------------- cast
def suit_details(a, tie=True):
    if tie:
        box(f"{a.name}_collar", (0.62, 0.05, 0.28), (0, -0.37, 3.74), C["white"], a.root, 0.03)
        box(f"{a.name}_tie", (0.2, 0.05, 1.0), (0, -0.39, 3.2), C["red"], a.root, 0.04)


PRES = stickman("Pres", "navy")
suit_details(PRES)
prim("sphere", "pres_hair", (0, 0.1, 1.6), (1.02, 0.92, 0.5), mat(hexc("#c9c9c9"), rough=0.81), PRES.neck, sub=2, smooth=True)
AGENTS = []
for k in range(4):
    a = stickman(f"Agent{k}", "black")
    suit_details(a)
    box(f"Agent{k}_shades", (1.0, 0.06, 0.26), (0, -0.97, 1.2), C["black"], a.neck, 0.05)
    prim("cyl", f"Agent{k}_wire", (1.02, -0.1, 0.7), (0.03, 0.03, 0.7), C["black"], a.neck, seg=6)
    AGENTS.append(a)
DOC = stickman("Doc", "white")
box("doc_cross_v", (0.18, 0.05, 0.6), (0.3, -0.38, 3.3), C["red"], DOC.root, 0.02)
box("doc_cross_h", (0.6, 0.05, 0.18), (0.3, -0.38, 3.3), C["red"], DOC.root, 0.02)
prim("cyl", "doc_steth", (0, -0.4, 3.6), (0.5, 0.5, 0.06), C["black"], DOC.root, seg=16, rot=(math.radians(80), 0, 0))
PCUP = empty("pres_cup", (0, -0.15, -1.95), PRES.arms["R"])
prim("cyl", "pcup_b", (0, 0, 0), (0.22, 0.22, 0.45), C["white"], PCUP, seg=12)
MASK = box("pres_mask", (0.7, 0.4, 0.5), (0, -0.98, 0.78), mat(hexc("#ffd84d"), rough=0.5), PRES.neck, 0.15)


# ----------------------------------------------------------------------------- the Beast
GLOSS = mat(hexc("#101114"), rough=0.22)
TINT = emat("beast_tint", hexc("#3b5266"), 0.0, 0.3, rough=0.05)
CHROME = mat(hexc("#cfd3d8"), rough=0.12)


def flag(name, loc, parent):
    g = empty(name, loc, parent)
    prim("cyl", f"{name}_pole", (0, 0, 0.5), (0.03, 0.03, 1.0), CHROME, g, seg=6)
    box(f"{name}_red", (0.8, 0.04, 0.5), (-0.4, 0, 0.8), C["red"], g, 0.0)
    for j in range(2):
        box(f"{name}_w{j}", (0.8, 0.05, 0.08), (-0.4, 0, 0.66 + j * 0.16), C["white"], g, 0.0)
    box(f"{name}_blue", (0.32, 0.06, 0.26), (-0.16, 0, 0.92), C["navy"], g, 0.0)
    return g


def beast_prop(name, with_door=False):
    p = prop(name)
    box(f"{name}_body", (7.6, 2.7, 1.5), (0, 0, 1.25), GLOSS, p, 0.3)
    box(f"{name}_hood", (2.2, 2.6, 0.5), (2.6, 0, 2.15), GLOSS, p, 0.2)
    box(f"{name}_cab", (4.2, 2.5, 1.3), (-0.6, 0, 2.6), TINT, p, 0.25)
    box(f"{name}_roof", (4.25, 2.55, 0.16), (-0.6, 0, 3.3), GLOSS, p, 0.08)
    for x in (-2.5, -0.6, 1.3):
        box(f"{name}_pil{x}", (0.18, 2.56, 1.3), (x, 0, 2.6), GLOSS, p, 0.05)
    box(f"{name}_grille", (0.12, 1.6, 0.6), (3.82, 0, 1.4), CHROME, p, 0.05)
    for y in (-0.95, 0.95):
        box(f"{name}_light{y}", (0.1, 0.5, 0.3), (3.82, y, 1.6), emat(f"{name}_hl{y}", hexc("#fff7d6"), 4.0), p, 0.05)
        flag(f"{name}_flag{y}", (3.3, y * 1.15, 1.95), p)
    for x in (-2.6, 2.4):
        for y in (-1.25, 1.25):
            prim("cyl", f"{name}_w{x}{y}", (x, y, 0.75), (0.75, 0.75, 0.5), C["black"], p, rot=(math.radians(90), 0, 0), seg=16)
            prim("cyl", f"{name}_hub{x}{y}", (x, y * 1.02, 0.75), (0.35, 0.35, 0.52), CHROME, p, rot=(math.radians(90), 0, 0), seg=12)
    door = None
    if with_door:
        door = empty(f"{name}_hinge", (-0.15, -1.37, 1.0), p)
        box(f"{name}_door", (2.1, 0.62, 1.3), (-1.05, -0.05, 0.45), GLOSS, door, 0.12)
        box(f"{name}_doorwin", (1.9, 0.3, 1.15), (-1.05, 0.1, 1.65), TINT, door, 0.06)
        box(f"{name}_doorhandle", (0.4, 0.1, 0.08), (-1.7, -0.38, 1.1), CHROME, door, 0.02)
    return p, door


BEAST, BEAST_DOOR = beast_prop("beast", with_door=True)
BEASTS = [BEAST] + [beast_prop(f"beast{k}")[0] for k in range(1, 12)]
INCH = text("inch_txt", "8 INCHES", (0, 0, 0), 0.6, emat("inch_m", hexc("#ffd84d"), 3.0), None, extrude=0.05)
_ic = INCH.constraints.new("TRACK_TO")
_ic.target, _ic.track_axis, _ic.up_axis = CAM, "TRACK_Z", "UP_Y"
QMARKS = []
for k in range(3):
    q = text(f"qmark{k}", "?", (0, 0, 0), 2.2, emat(f"q_m{k}", hexc("#ffd84d"), 3.5), None, extrude=0.15)
    c_ = q.constraints.new("TRACK_TO")
    c_.target, c_.track_axis, c_.up_axis = CAM, "TRACK_Z", "UP_Y"
    QMARKS.append(q)


BS = 2.2                              # the Beast at stick-figure scale (a real one is ~5.5 m long)


def beast_at(p, f, loc, heading_deg, used, interp="CONSTANT"):
    used.add(p)
    key_loc(p, f, loc, interp)
    key_rot(p, f, (0, 0, math.radians(heading_deg)), interp)
    key_scale(p, f, BS)


def door(f, ang, interp="BEZIER"):
    key_rot(BEAST_DOOR, f, (0, 0, math.radians(ang)), interp)


# the bullet, the crack, the gas
BULLET = prop("bullet")
prim("cyl", "bullet_b", (0, 0, 0), (0.08, 0.08, 0.3), C["gold"], BULLET, rot=(math.radians(90), 0, 0), seg=10)
CRACK = empty("crack", (0, 0, 0))
CRACK_M = mat(hexc("#ffffff"), rough=0.3, emit=0.6)
for k in range(9):
    a_ = k / 9 * math.tau + R2.uniform(-0.2, 0.2)
    L = R2.uniform(0.3, 0.65)
    box(f"crack{k}", (L, 0.02, 0.035), (math.cos(a_) * L / 2, 0, math.sin(a_) * L / 2), CRACK_M, CRACK, 0.0, rot=(0, -a_, 0))
SPARK = prop("spark")
for k in range(10):
    prim("sphere", f"spark{k}", (0, 0, 0), (0.06,) * 3, emat(f"sp_m{k}", hexc("#ffd84d"), 8.0), SPARK, sub=1)
GAS = prop("gas")
GAS_M = emat("gas_m", hexc("#8fe36b"), 0.4, 0.35, rough=1.0)
for k in range(26):
    prim("sphere", f"gas{k}", (R2.uniform(-7, 7), R2.uniform(-4, 4), R2.uniform(0.5, 4.5)), (R2.uniform(1.4, 2.6),) * 3, GAS_M, GAS, sub=2, smooth=True)

# ----------------------------------------------------------------------------- inside the Beast
LEATHER = mat(hexc("#2b2a2e"), rough=0.6)
CREAM = mat(hexc("#d9ccb4"), rough=0.7)
box("in_floor", (10, 8, 0.2), INT + V(0, 0, 0.1), mat(hexc("#3a3a40"), rough=0.86), bevel=0)
box("in_back", (10, 0.4, 6.5), INT + V(0, 3.2, 3.25), CREAM, bevel=0)
box("in_left", (0.4, 8, 6.5), INT + V(-5, 0, 3.25), CREAM, bevel=0)
box("in_right", (0.4, 8, 6.5), INT + V(5, 0, 3.25), CREAM, bevel=0)
box("in_ceil", (10.4, 8.4, 0.3), INT + V(0, 0, 6.6), CREAM, bevel=0)
box("in_seat", (6.0, 2.0, 1.4), INT + V(-0.8, 1.9, 0.9), LEATHER, bevel=0.2)
box("in_seatback", (6.0, 0.7, 2.6), INT + V(-0.8, 2.7, 2.6), LEATHER, bevel=0.25)
box("in_window", (3.2, 0.1, 1.6), INT + V(-0.8, 3.0, 4.6), emat("in_win", hexc("#9fc3dc"), 1.0), bevel=0.2)
FRIDGE = empty("fridge", INT + V(3.4, 1.8, 0.2))
for nm_, sz_, lc_ in (("back", (1.8, 0.2, 2.4), (0, 0.7, 1.2)), ("l", (0.16, 1.6, 2.4), (-0.82, 0, 1.2)), ("r", (0.16, 1.6, 2.4), (0.82, 0, 1.2)),
                      ("top", (1.8, 1.6, 0.2), (0, 0, 2.3)), ("bot", (1.8, 1.6, 0.3), (0, 0, 0.15))):
    box(f"fr_{nm_}", sz_, lc_, C["white"], FRIDGE, 0.05)
box("fr_inside", (1.48, 0.05, 1.9), (0, 0.58, 1.25), emat("fr_glow", hexc("#e8f6ff"), 1.6), FRIDGE, 0.02)
box("fr_shelf", (1.48, 1.3, 0.06), (0, 0, 1.15), C["white"], FRIDGE, 0.01)
BLOOD = emat("blood", hexc("#c4121a"), 0.9, rough=0.3)
for k in range(6):
    bx, bz = -0.42 + (k % 3) * 0.42, 0.75 + (k // 3) * 0.8
    box(f"bag{k}", (0.36, 0.24, 0.62), (bx, -0.2, bz), BLOOD, FRIDGE, 0.08)
    box(f"bag_l{k}", (0.26, 0.05, 0.16), (bx, -0.34, bz + 0.1), C["white"], FRIDGE, 0.01)
box("fr_cross_v", (0.16, 0.05, 0.5), (0, -0.82, 2.15), C["red"], FRIDGE, 0.02)
box("fr_cross_h", (0.5, 0.05, 0.16), (0, -0.82, 2.15), C["red"], FRIDGE, 0.02)
FR_DOOR = empty("fr_hinge", (0.9, -0.8, 0), FRIDGE)
box("fr_door", (1.8, 0.12, 2.4), (-0.9, 0, 1.2), emat("fr_glass", hexc("#dff1ff"), 0.2, 0.35, rough=0.05), FR_DOOR, 0.05)
O2 = empty("o2_tank", INT + V(-4.2, 1.6, 0.2))
prim("cyl", "o2_b", (0, 0, 1.4), (0.45, 0.45, 2.8), mat(hexc("#2fb34f"), rough=0.4), O2, seg=16)
prim("sphere", "o2_top", (0, 0, 2.8), (0.45, 0.45, 0.3), mat(hexc("#2fb34f"), rough=0.4), O2, sub=2, smooth=True)
text("o2_t", "O2", (0, -0.47, 1.6), 0.5, C["white"], O2, extrude=0.03)
HOOK = empty("iv_hook", INT + V(1.6, 1.0, 0.2))
prim("cyl", "iv_pole", (0, 0, 2.5), (0.06, 0.06, 5.0), CHROME, HOOK, seg=8)
box("iv_bag", (0.5, 0.2, 0.8), (0, -0.1, 4.4), BLOOD, HOOK, 0.1)
text("iv_bag_t", "BLOOD", (0, -0.22, 4.45), 0.14, C["white"], HOOK, extrude=0.01)
TUBE = prim("cyl", "iv_tube", (-0.6, -0.1, 3.4), (0.03, 0.03, 2.4), BLOOD, HOOK, seg=6, rot=(0, math.radians(-35), 0))
IN_LIGHT, _ = (lambda d: (d, None))(None)
_d = bpy.data.lights.new("in_light", "POINT")
_d.energy, _d.color, _d.shadow_soft_size = 1600, (1.0, 0.95, 0.88), 2.0
_lo = link(bpy.data.objects.new("in_light", _d))
_lo.location = INT + V(0, -1.5, 6.0)

# ----------------------------------------------------------------------------- the medical suite
box("md_floor", (12, 8, 0.2), MED + V(0, 0, 0.1), mat(hexc("#cfd6dd"), rough=0.7), bevel=0)
box("md_back", (12, 0.4, 6.5), MED + V(0, 3.2, 3.25), C["white"], bevel=0)
box("md_left", (0.4, 8, 6.5), MED + V(-6, 0, 3.25), C["white"], bevel=0)
box("md_right", (0.4, 8, 6.5), MED + V(6, 0, 3.25), C["white"], bevel=0)
box("md_ceil", (12.4, 8.4, 0.3), MED + V(0, 0, 6.6), C["white"], bevel=0)
for k, x in enumerate((-4.0, -1.3, 1.4, 4.1)):
    prim("cyl", f"md_porthole{k}", MED + V(x, 2.98, 4.2), (0.55, 0.55, 0.1), emat(f"md_sky{k}", hexc("#8fd0ff"), 1.4), None,
         rot=(math.radians(90), 0, 0), seg=24)
box("md_bed", (4.4, 2.0, 0.4), MED + V(-1.0, 1.0, 1.8), C["white"], bevel=0.15)
for x in (-2.8, 0.8):
    box(f"md_bedleg{x}", (0.2, 1.6, 1.6), MED + V(x, 1.0, 0.8), CHROME, bevel=0.03)
box("md_monitor", (1.6, 0.3, 1.2), MED + V(3.2, 2.6, 3.6), C["black"], bevel=0.08)
box("md_screen", (1.4, 0.05, 1.0), MED + V(3.2, 2.43, 3.6), emat("md_scr", hexc("#103c22"), 1.0), bevel=0.02)
for k in range(7):
    box(f"md_ecg{k}", (0.22, 0.03, 0.05), MED + V(2.62 + k * 0.2, 2.4, 3.6 + (0.3 if k == 3 else 0)), emat(f"md_ecg_m{k}", hexc("#39ff7a"), 4.0), bevel=0)
box("md_cab", (3.0, 1.0, 2.6), MED + V(-4.2, 2.6, 1.3), mat(hexc("#e6eef5"), rough=0.5), bevel=0.08)
text("md_sign", "AIR FORCE ONE", MED + V(-1.0, 2.96, 5.8), 0.42, C["navy"], extrude=0.02)
_d2 = bpy.data.lights.new("md_light", "POINT")
_d2.energy, _d2.color, _d2.shadow_soft_size = 1800, (1.0, 1.0, 1.0), 2.0
link(bpy.data.objects.new("md_light", _d2)).location = MED + V(0, -1.0, 6.0)


# ----------------------------------------------------------------------------- aircraft
def heli_prop(name):
    p = prop(name)
    green = mat(hexc("#2e4a2e"), rough=0.5)
    box(f"{name}_body", (7.0, 2.6, 2.6), (0, 0, 0), green, p, 0.9)
    box(f"{name}_top", (6.0, 2.62, 0.9), (0, 0, 1.0), C["white"], p, 0.4)
    box(f"{name}_nose", (1.6, 2.2, 1.8), (3.8, 0, -0.2), green, p, 0.7)
    box(f"{name}_glass", (0.5, 2.0, 0.9), (4.4, 0, 0.3), mat(hexc("#2a3a4a"), rough=0.08), p, 0.2)
    box(f"{name}_tail", (6.5, 0.8, 0.8), (-6.2, 0, 0.6), green, p, 0.3)
    box(f"{name}_fin", (1.2, 0.3, 2.2), (-9.2, 0, 1.6), green, p, 0.15)
    for x in range(-2, 3):
        box(f"{name}_win{x}", (0.7, 2.64, 0.5), (x * 1.2, 0, 0.35), mat(hexc("#2a3a4a"), rough=0.08), p, 0.08)
    rot = empty(f"{name}_rotor", (0, 0, 2.0), p)
    for a_ in (0, 90):
        box(f"{name}_blade{a_}", (14.0, 0.5, 0.1), (0, 0, 0), C["black"], rot, 0.02, rot=(0, 0, math.radians(a_)))
    return p, rot


HELIS = [heli_prop(f"heli{k}") for k in range(3)]


def heli(k, f0, f1, p0, p1, used, yaw=0.0, interp="LINEAR"):
    p, rot = HELIS[k]
    used.add(p)
    key_loc(p, f0, p0, interp)
    key_loc(p, f1, p1, "CONSTANT")
    key_rot(p, f0, (0, math.radians(-6), math.radians(yaw)))
    key_rot(rot, f0, (0, 0, 0), "LINEAR")
    key_rot(rot, f1, (0, 0, (f1 - f0) * 0.9), "CONSTANT")


def af1_prop():
    p = prop("af1")
    white = mat(hexc("#f4f6f8"), rough=0.3)
    sky = mat(hexc("#7fb5e0"), rough=0.35)
    blue = mat(hexc("#1d3f7a"), rough=0.35)
    prim("cyl", "af_body", (0, 0, 0), (2.4, 2.4, 34), white, p, rot=(0, math.radians(90), 0), seg=24)
    prim("cyl", "af_belly", (0, 0, -0.9), (2.42, 2.42, 33), sky, p, rot=(0, math.radians(90), 0), seg=24)
    box("af_stripe", (33, 4.9, 0.35), (0, 0, 0.0), blue, p, 0.1)
    prim("cone", "af_nose", (18.0, 0, 0), (2.4, 2.4, 3.0), white, p, rot=(0, math.radians(90), 0), seg=24)
    box("af_hump", (9, 3.6, 1.6), (9, 0, 2.2), white, p, 1.2)
    box("af_wing", (7, 34, 0.5), (1.5, 0, -1.2), white, p, 0.2)
    box("af_tail", (4.5, 0.4, 7.0), (-15.5, 0, 4.0), blue, p, 0.2)
    box("af_stab", (3.4, 12, 0.3), (-15.5, 0, 0.8), white, p, 0.1)
    for y in (-11, -6, 6, 11):
        prim("cyl", f"af_eng{y}", (3.0, y, -2.6), (1.0, 1.0, 3.6), C["grey"], p, rot=(0, math.radians(90), 0), seg=14)
    text("af_text", "UNITED STATES OF AMERICA", (6, -2.45, 1.0), 1.1, blue, p, rot=(math.radians(90), 0, 0), extrude=0.05)
    return p


AF1 = af1_prop()
FLARES = prop("flares")
FLARE_M = emat("flare", hexc("#ffb31f"), 14.0)
FLARE_LIST = [prim("sphere", f"flare{k}", (0, 0, 0), (0.6,) * 3, FLARE_M, FLARES, sub=2, smooth=True) for k in range(12)]
MISSILE = prop("missile")
prim("cyl", "mis_b", (0, 0, 0), (0.35, 0.35, 5.0), C["white"], MISSILE, rot=(0, math.radians(90), 0), seg=12)
prim("cone", "mis_tip", (3.0, 0, 0), (0.35, 0.35, 1.0), C["red"], MISSILE, rot=(0, math.radians(90), 0), seg=12)
for k in range(6):
    prim("sphere", f"mis_smoke{k}", (-3 - k * 1.6, 0, 0), (0.6 + k * 0.25,) * 3, mat(hexc("#e9e9e9"), rough=0.9), MISSILE, sub=2, smooth=True)
BOOM = prop("boom")
for k in range(10):
    prim("sphere", f"boom{k}", (R2.uniform(-1, 1), R2.uniform(-1, 1), R2.uniform(-1, 1)), (R2.uniform(1.0, 2.0),) * 3,
         emat(f"boom_m{k}", hexc(("#ff5a14", "#ffb31f", "#fff0a0")[k % 3]), 9.0), BOOM, sub=2, smooth=True)

SKY_HIGH = 190.0


# ----------------------------------------------------------------------------- per-shot state
def scp(kind="day"):
    def deco(fn):
        def wrapped(f0, f1, used):
            exposure(f0, 0.0)
            hide(DIST_MARKS + [DIST_TXT, GSPEED, EQ_RING, BANG, INCH] + SWEAT + QMARKS + group_objs(CRACK), f0, True)
            hide(group_objs(PCUP) + [MASK], f0, True)
            winter(f0, False)
            cup(f0, False)
            for a in STICKS:
                key_rot(a.root, f0, (0, 0, 0))
            key_rot(FR_DOOR, f0, (0, 0, 0))
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        SHOTS[fn.__name__] = wrapped
        return wrapped
    return deco


def seat_pres(f, used, face="smile"):
    place(PRES, f, INT + V(-0.6, 1.6, 1.6 - 1.75), 0, face, used)
    for h in PRES.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


def agents_around(f, used, spots, face="neutral"):
    for a, (x, y, fc) in zip(AGENTS, spots):
        place(a, f, V(x, y, 0.07 if abs(y) < 5 else 0.27), fc, face, used)


def pop(o, f, s1=1.0):
    hide([o], f, False)
    key_scale(o, f, 0.1, "BEZIER")
    key_scale(o, f + 5, s1 * 1.2, "BEZIER")
    key_scale(o, f + 9, s1, "CONSTANT")


# ----------------------------------------------------------------------------- shots
@scp()
def p_hook_car(f0, f1, used):
    seat_pres(f0, used, "shock")
    PRES.arms_pose(f0, (0, 0, 0), (-70, 0, 40), "CONSTANT")
    key_rot(FR_DOOR, f0, (0, 0, math.radians(-100)))
    shake(f0, f0 + 8, INT + V(1.4, -3.4, 3.6), 0.08, INT + V(2.6, 1.2, 2.4), 0.04)
    cam(f0 + 9, f1, INT + V(1.4, -3.4, 3.6), INT + V(2.6, 1.2, 2.4), INT + V(1.8, -2.4, 3.2), INT + V(2.9, 1.2, 2.2), lens=24)


@scp()
def p_blood_fridge(f0, f1, used):
    seat_pres(f0, used, "grin")
    key_rot(FR_DOOR, f0, (0, 0, math.radians(-100)))
    c = FRIDGE.location + V(0, -0.6, 1.2)
    cam(f0, f1, c + V(-0.6, -3.6, 0.4), c, c + V(-0.3, -2.4, 0.2), c, lens=30)


@scp()
def p_transfusion(f0, f1, used):
    seat_pres(f0, used, "neutral")
    PRES.arms_pose(f0, (0, 0, 0), (-60, 0, 60), "CONSTANT")
    place(DOC, f0, INT + V(2.6, -0.4, 0.2), -40, "smile", used)
    DOC.arms_pose(f0, (0, 0, 0), (-150, 0, 20), "BEZIER")
    DOC.arms_pose(f0 + 16, (0, 0, 0), (-120, 0, 20), "CONSTANT")
    cam(f0, f1, INT + V(0.8, -3.6, 4.4), INT + V(0.6, 1.2, 3.0), INT + V(0.6, -3.0, 4.2), INT + V(0.6, 1.2, 3.2), lens=24)


@scp()
def p_blood_bag(f0, f1, used):
    seat_pres(f0, used, "neutral")
    c = HOOK.location + V(0, -0.1, 4.4)
    cam(f0, f1, c + V(0.4, -2.6, -0.2), c, c + V(0.2, -1.8, -0.1), c, lens=30)


@scp()
def p_beast_reveal(f0, f1, used):
    beast_at(BEAST, f0, V(SX - 40, 2.0, 0.07), 0, used, "LINEAR")
    beast_at(BEAST, f1, V(SX - 4, 2.0, 0.07), 0, used)
    door(f0, 0, "CONSTANT")
    for k, a in enumerate(AGENTS[:2]):
        used.add(a)
        a.walk(f0, f1, V(SX - 22 + k * 4, -6.2, 0.27), V(SX - 2 + k * 4, -6.2, 0.27), 25, 14)
    cam(f0, f1, V(SX + 20, -6.4, 1.4), V(SX - 20, 2.0, 3.6), V(SX + 18, -6.8, 1.6), V(SX - 4, 2.0, 4.0), lens=22)


BEAST_PARK = V(SX, 2.0, 0.07)


def L(x, y, z):
    """A point on the parked Beast, in its own (unscaled) coordinates."""
    return BEAST_PARK + V(x, y, z) * BS


@scp()
def p_door_open(f0, f1, used):
    beast_at(BEAST, f0, BEAST_PARK, 0, used)
    door(f0, 0)
    door(f0 + 18, -75, "CONSTANT")
    place(AGENTS[0], f0, L(-1.6, -2.2, 0) + V(0, 0, 0.2), 30, "neutral", used)
    AGENTS[0].arms_pose(f0, (0, 0, 0), (-80, 0, 30), "CONSTANT")
    used.add(INCH)
    key_loc(INCH, f0, V(SX - 3.0, -4.6, 6.4))
    pop(INCH, f0 + 20, 1.6)
    cam(f0, f1, V(SX + 4.0, -8.6, 4.8), V(SX - 2.4, -1.8, 3.0), V(SX + 3.0, -8.2, 4.6), V(SX - 2.6, -1.8, 3.0), lens=24)


@scp()
def p_door_push(f0, f1, used):
    beast_at(BEAST, f0, BEAST_PARK, 0, used)
    door(f0, -75, "LINEAR")
    door(f1, -20, "CONSTANT")
    a = AGENTS[0]
    place(a, f0, L(-2.4, -2.6, 0) + V(0, 0, 0.2), 120, "open", used)
    key_rot(a.root, f0, (math.radians(25), 0, math.radians(120)))
    a.arms_pose(f0, (-95, 0, -10), (-95, 0, 10), "CONSTANT")
    sweat_on = [o for o in SWEAT]
    hide(sweat_on, f0, True)
    cam(f0, f1, V(SX - 6.0, -8.4, 4.4), V(SX - 3.6, -2.8, 2.6), V(SX - 5.4, -8.0, 4.3), V(SX - 3.6, -2.8, 2.6), lens=22)


def pres_in_car(f, used, face="smile"):
    """The President sitting in the back of the parked Beast, seen through the tinted glass."""
    place(PRES, f, L(-1.0, 0.3, 0) + V(0, 0, 3.0 - 1.75), 0, face, used)
    for h in PRES.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


@scp()
def p_window(f0, f1, used):
    beast_at(BEAST, f0, BEAST_PARK, 0, used)
    door(f0, 0, "CONSTANT")
    pres_in_car(f0, used)
    hide(group_objs(PCUP), f0, False)
    PRES.arms_pose(f0, (0, 0, 0), (-120, 0, 20), "CONSTANT")
    cam(f0, f1, V(SX - 2.2, -8.6, 5.6), V(SX - 2.2, 0.5, 5.3), V(SX - 2.2, -7.8, 5.6), V(SX - 2.2, 0.5, 5.3), lens=30)


@scp()
def p_window_bullet(f0, f1, used):
    beast_at(BEAST, f0, BEAST_PARK, 0, used)
    door(f0, 0, "CONSTANT")
    pres_in_car(f0, used, "smile")
    hide(group_objs(PCUP), f0, False)
    PRES.arms_pose(f0, (0, 0, 0), (-150, 0, 20), "CONSTANT")
    hit = f0 + 10
    target = L(-0.4, -1.27, 2.7)
    used.add(BULLET)
    key_loc(BULLET, f0, target + V(0, -9, 0.4), "LINEAR")
    key_loc(BULLET, hit, target, "CONSTANT")
    key_loc(BULLET, hit + 1, PARK)
    key_loc(CRACK, f0, target + V(0, -0.02, 0))
    hide(group_objs(CRACK), hit, False)
    key_scale(CRACK, hit, 0.2, "BEZIER")
    key_scale(CRACK, hit + 3, 1.0, "CONSTANT")
    used.add(SPARK)
    key_loc(SPARK, hit - 1, PARK)
    key_loc(SPARK, hit, target + V(0, -0.1, 0))
    for k, o in enumerate(SPARK.children):
        a_ = k / 10 * math.tau
        key_loc(o, hit, (0, 0, 0), "LINEAR")
        key_loc(o, hit + 8, (math.cos(a_) * 1.2, -0.6, math.sin(a_) * 1.2), "CONSTANT")
    key_loc(SPARK, hit + 9, PARK)
    PRES.face(hit + 4, "grin")
    eye = V(target.x - 1.4, -8.6, target.z + 0.3)
    shake(hit, hit + 6, eye, 0.1, target, 0.05)
    cam(f0, hit - 1, eye + V(0, -1.5, 0), target, eye, target, lens=30)
    cam(hit + 7, f1, eye, target, eye + V(0.3, 1.2, 0), target, lens=30)


@scp()
def p_gas_cloud(f0, f1, used):
    beast_at(BEAST, f0, BEAST_PARK, 0, used)
    door(f0, 0, "CONSTANT")
    pres_in_car(f0, used, "neutral")
    used.add(GAS)
    key_loc(GAS, f0, BEAST_PARK + V(-26, 0, 0), "LINEAR")
    key_loc(GAS, f1, BEAST_PARK, "CONSTANT")
    key_scale(GAS, f0, 1.4, "LINEAR")
    key_scale(GAS, f1, 2.2, "CONSTANT")
    cam(f0, f1, BEAST_PARK + V(14, -8.4, 6.0), BEAST_PARK + V(0, 0, 3.0), BEAST_PARK + V(10, -8.0, 5.6), BEAST_PARK + V(0, 0, 3.0), lens=22)


@scp()
def p_oxygen(f0, f1, used):
    seat_pres(f0, used, "grin")
    hide([MASK], f0, False)
    PRES.arms_pose(f0, (0, 0, 0), (-150, 0, -10), "CONSTANT")       # thumbs up
    cam(f0, f1, INT + V(-1.8, -3.4, 4.2), INT + V(-2.0, 1.4, 3.4), INT + V(-1.6, -2.6, 4.0), INT + V(-2.0, 1.4, 3.4), lens=24)


LOT = V(SX + 70, 0, 0)               # the twelve Beasts lined up on the avenue


def park_twelve(f, used):
    for k, b in enumerate(BEASTS):
        row, col = divmod(k, 6)
        beast_at(b, f, LOT + V(col * 20.0, -3.1 + row * 6.2, 0.07), 0, used)


@scp()
def p_twelve(f0, f1, used):
    park_twelve(f0, used)
    cam(f0, f1, LOT + V(40, -24, 72), LOT + V(50, 0, 0), LOT + V(44, -20, 78), LOT + V(50, 0, 0), lens=24)


@scp()
def p_twelve_top(f0, f1, used):
    park_twelve(f0, used)
    cam(f0, f1, LOT + V(-18, -8.4, 4.2), LOT + V(60, -3.1, 2.4), LOT + V(-16, -8.4, 4.4), LOT + V(60, -3.1, 2.6), lens=22)


def motorcade(f0, f1, used, x0, x1):
    for k, b in enumerate(BEASTS[:3]):
        off = k * 21.0
        beast_at(b, f0, V(x0 - off, -1.0, 0.07), 0, used, "LINEAR")
        beast_at(b, f1, V(x1 - off, -1.0, 0.07), 0, used)


@scp()
def p_which_car(f0, f1, used):
    motorcade(f0, f1, used, SX + 6, SX + 14)
    for k, q in enumerate(QMARKS):
        used.add(q)
        key_loc(q, f0, V(SX + 6 - k * 21.0, -1.0, 10.5), "LINEAR")
        key_loc(q, f1, V(SX + 14 - k * 21.0, -1.0, 10.5), "CONSTANT")
        pop(q, f0 + 6 + k * 5, 1.4)
    cam(f0, f1, V(SX + 34, -9.5, 16), V(SX - 12, -1.0, 3.0), V(SX + 38, -9.5, 16), V(SX - 6, -1.0, 3.0), lens=22)


@scp()
def p_motorcade(f0, f1, used):
    motorcade(f0, f1, used, SX + 14, SX + 44)
    agents_around(f0, used, [(SX + 6, -7.0, 90), (SX - 6, -7.0, 90), (SX + 2, 7.0, -90)])
    cam(f0, f1, V(SX + 40, -9.6, 1.6), V(SX + 14, -1.0, 3.0), V(SX + 60, -9.6, 1.8), V(SX + 44, -1.0, 3.0), lens=22, interp="LINEAR")


@scp()
def p_sky(f0, f1, used):
    agents_around(f0, used, [(SX - 1.5, 6.4, 0), (SX + 1.5, 6.4, 0)])
    for a in AGENTS[:2]:
        key_rot(a.neck, f0 + 10, (math.radians(-35), 0, 0), "BEZIER")
    heli(0, f0, f1, V(SX - 60, 30, 120), V(SX + 20, 30, 120), used)
    cam(f0, f1, V(SX, -2, 3.0), V(SX, 6.4, 4.0), V(SX, -2, 2.6), V(SX - 10, 30, 110), lens=22)


@scp()
def p_marine_one(f0, f1, used):
    x0 = SX - 40
    heli(0, f0, f1, V(x0, 0, SKY_HIGH), V(x0 + 60, 0, SKY_HIGH), used)
    cam(f0, f1, V(x0 + 6, -24, SKY_HIGH + 2), V(x0, 0, SKY_HIGH), V(x0 + 66, -24, SKY_HIGH + 2), V(x0 + 60, 0, SKY_HIGH), lens=26, interp="LINEAR")


@scp()
def p_decoys(f0, f1, used):
    x0 = SX - 40
    for k in range(3):
        heli(k, f0, f1, V(x0 + k * 2, (k - 1) * 18, SKY_HIGH + (k % 2) * 3), V(x0 + 60 + k * 2, (k - 1) * 18, SKY_HIGH + (k % 2) * 3), used)
    cam(f0, f1, V(x0 + 46, -50, SKY_HIGH + 12), V(x0 + 2, 0, SKY_HIGH), V(x0 + 96, -50, SKY_HIGH + 12), V(x0 + 62, 0, SKY_HIGH), lens=24, interp="LINEAR")


@scp()
def p_shell_game(f0, f1, used):
    c = V(SX, 0, SKY_HIGH)
    m = (f0 + f1) // 2
    pos = [V(-18, 0, 0), V(0, 0, 0), V(18, 0, 0)]
    perm = [2, 0, 1]
    for k in range(3):
        p, rot = HELIS[k]
        used.add(p)
        key_loc(p, f0, c + pos[k], "BEZIER")
        key_loc(p, m, c + (pos[k] + pos[perm[k]]) / 2 + V(0, (k - 1) * 10, 0), "BEZIER")
        key_loc(p, f1, c + pos[perm[k]], "CONSTANT")
        key_rot(p, f0, (0, 0, math.radians(90)))
        key_rot(rot, f0, (0, 0, 0), "LINEAR")
        key_rot(rot, f1, (0, 0, (f1 - f0) * 0.9), "CONSTANT")
    for k, q in enumerate(QMARKS):
        used.add(q)
        key_loc(q, f0, c + pos[perm[k]] + V(0, 0, 7))
        pop(q, f1 - 14 + k * 3)
    cam(f0, f1, c + V(0, -10, 60), c, c + V(0, -8, 54), c, lens=26)


@scp()
def p_af1(f0, f1, used):
    used.add(AF1)
    x0 = SX - 60
    ease_move(AF1, "location", f0, f1, V(x0, 0, SKY_HIGH + 20), V(x0 + 120, 0, SKY_HIGH + 22), "LINEAR")
    key_rot(AF1, f0, (math.radians(-4), 0, 0))
    cam(f0, f1, V(x0 + 30, -70, SKY_HIGH + 14), V(x0 + 2, 0, SKY_HIGH + 20), V(x0 + 140, -70, SKY_HIGH + 16), V(x0 + 122, 0, SKY_HIGH + 22), lens=26, interp="LINEAR")


@scp()
def p_med_suite(f0, f1, used):
    place(DOC, f0, MED + V(3.0, 0.8, 0.2), -30, "smile", used)
    cam(f0, f1, MED + V(-4.6, -3.4, 5.0), MED + V(0.6, 1.4, 2.6), MED + V(-3.6, -3.4, 5.0), MED + V(1.0, 1.4, 2.6), lens=22)


@scp()
def p_doctor(f0, f1, used):
    place(DOC, f0, MED + V(1.6, -0.4, 0.2), -20, "grin", used)
    DOC.wave(f0 + 6, f1 - 4, 12)
    fw = V(math.sin(math.radians(-20)), -math.cos(math.radians(-20)), 0)
    head = MED + V(1.6, -0.4, 0.2) + V(0, 0, 5.0)
    cam(f0, f1, head + fw * 4.4 + V(0, 0, -0.6), head + V(0, 0, -0.6), head + fw * 3.6 + V(0, 0, -0.6), head + V(0, 0, -0.6), lens=28)


@scp()
def p_flares(f0, f1, used):
    used.add(AF1)
    x0 = SX - 30
    ease_move(AF1, "location", f0, f1, V(x0, 0, SKY_HIGH + 20), V(x0 + 40, 0, SKY_HIGH + 21), "LINEAR")
    key_rot(AF1, f0, (0, 0, 0))
    used.add(FLARES)
    key_loc(FLARES, f0, V(x0 + 2, 0, SKY_HIGH + 16), "LINEAR")
    key_loc(FLARES, f1, V(x0 + 34, 0, SKY_HIGH + 17), "CONSTANT")
    for k, o in enumerate(FLARE_LIST):
        t0 = f0 + 2 + (k % 6) * 3
        side = 1 if k % 2 else -1
        key_loc(o, f0, (0, 0, 0))
        hide([o], f0, True)
        hide([o], t0, False)
        key_loc(o, t0, (0, 0, 0), "LINEAR")
        key_loc(o, f1, (-14 - k, side * (4 + k * 0.8), -10 - k * 1.2), "CONSTANT")
    cam(f0, f1, V(x0 - 26, -40, SKY_HIGH + 8), V(x0 + 4, 0, SKY_HIGH + 14), V(x0 + 10, -40, SKY_HIGH + 8), V(x0 + 34, 0, SKY_HIGH + 14), lens=26, interp="LINEAR")


@scp()
def p_missile(f0, f1, used):
    used.add(FLARES)
    c = V(SX, 0, SKY_HIGH)
    key_loc(FLARES, f0, c)
    for k, o in enumerate(FLARE_LIST):
        hide([o], f0, False)
        key_loc(o, f0, (-6 - k * 1.5, (k % 2 * 2 - 1) * (3 + k), -6 - k), "LINEAR")
        key_loc(o, f1, (-7 - k * 1.5, (k % 2 * 2 - 1) * (3 + k), -9 - k), "CONSTANT")
    used.add(MISSILE)
    tgt = c + V(-10, 4, -10)
    hit = f0 + 22
    key_scale(MISSILE, f0, 2.2)
    key_loc(MISSILE, f0, c + V(40, -10, -30), "LINEAR")
    key_loc(MISSILE, hit, tgt, "CONSTANT")
    key_rot(MISSILE, f0, tuple((tgt - (c + V(40, -10, -30))).normalized().to_track_quat("X", "Z").to_euler()))
    key_loc(MISSILE, hit + 1, PARK)
    used.add(BOOM)
    key_loc(BOOM, hit - 1, PARK)
    key_loc(BOOM, hit, tgt)
    key_scale(BOOM, hit, 0.2, "BEZIER")
    key_scale(BOOM, hit + 8, 1.6, "LINEAR")
    key_scale(BOOM, f1, 2.0, "CONSTANT")
    exposure(hit, 1.4, "LINEAR")
    exposure(hit + 6, 0.0, "CONSTANT")
    cam(f0, f1, c + V(18, -36, -6), c + V(20, -4, -20), c + V(10, -32, -6), tgt, lens=26)


@scp()
def p_question(f0, f1, used):
    place(PRES, f0, V(SX, 6.4, 0.27), 0, "smile", used)
    PRES.arms_pose(f0 + 6, (0, 0, 0), (-92, 0, 0), "BEZIER")
    PRES.arms_pose(f0, (0, 0, 0), (0, 0, 0), "BEZIER")
    PRES.face(f0 + 8, "grin")
    agents_around(f0, used, [(SX - 2.6, 7.6, 0), (SX + 2.6, 7.6, 0)])
    cam(f0, f1, V(SX - 0.6, 0.4, 5.0), V(SX - 0.4, 6.4, 4.6), V(SX - 0.4, 1.4, 5.0), V(SX - 0.4, 6.4, 4.7), lens=26)


@scp()
def p_end(f0, f1, used):
    place(PRES, f0, V(SX, 6.4, 0.27), 0, "grin", used)
    PRES.wave(f0 + 4, f1 - 4, 12)
    agents_around(f0, used, [(SX - 2.6, 7.6, 0), (SX + 2.6, 7.6, 0)])
    beast_at(BEAST, f0, V(SX + 17, 2.0, 0.07), 0, used)
    door(f0, 0, "CONSTANT")
    cam(f0, f1, V(SX - 0.4, -2.0, 5.0), V(SX - 0.4, 6.4, 4.4), V(SX - 0.4, -4.0, 5.6), V(SX - 0.4, 6.4, 4.2), lens=26)


def EP_INIT():
    WI1_INIT()
    hide([INCH, MASK] + group_objs(CRACK) + QMARKS + group_objs(PCUP), 1, True)
    key_rot(FR_DOOR, 1, (0, 0, 0))
