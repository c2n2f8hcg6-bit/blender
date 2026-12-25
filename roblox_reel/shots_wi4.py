"""Facts #4, "Why are plane windows round?": one engineer, one mystery. In 1954 the Comet, the first jet
airliner, broke apart in the air twice; engineers put a whole Comet into a water tank, pumped it up and down
like thousands of flights, and found the crack at the corner of a square window. That is why plane windows
are round today.

Runs inside build_scene.py. Loads shots_wi1.py first (the stick figures and their helpers).
"""
_pw = os.path.join(HERE, "shots_wi1.py")
exec(compile(open(_pw).read(), _pw, "exec"))
WI1_INIT = EP_INIT
R4 = random.Random(4444)
AF = V(520.0, 440.0, 0.0)             # the airfield
TANK = AF + V(0, 175, 0)              # the water tank
SKY = V(260.0, -260.0, 330.0)         # where the planes fly
LAB = V(120.0, -620.0, 0.0)           # the blueprint board
CAB = V(-60.0, -620.0, 300.0)         # a modern cabin, in the air
PS = 4.0                              # plane scale (fuselage radius 4)
GROUND_Z = 2.13 * PS


# ----------------------------------------------------------------------------- the airfield
TARMAC = mat(hexc("#8d8f93"), rough=0.92)
box("af_tarmac", (300, 320, 0.3), AF + V(0, 60, 0.15), TARMAC, bevel=0)
for k in range(14):
    box(f"af_line{k}", (12, 0.8, 0.32), AF + V(-150 + k * 24, -60, 0.17), LINEY, bevel=0)
HANG = mat(hexc("#b9b4a8"), rough=0.8)
for k, x in enumerate((-110, 110)):
    h = AF + V(x, 120, 0)
    box(f"af_hangar{k}", (60, 40, 22), h + V(0, 0, 11), HANG, bevel=0.3)
    prim("cyl", f"af_hroof{k}", h + V(0, 0, 22), (20, 20, 60), mat(hexc("#9a958a"), rough=0.7), None, rot=(0, math.radians(90), 0), seg=32)
    box(f"af_hdoor{k}", (44, 0.6, 18), h + V(0, -20.2, 9), mat(hexc("#4c5058"), rough=0.6), bevel=0)
TW = AF + V(150, -10, 0)
prim("cyl", "af_tower", TW + V(0, 0, 14), (3.5, 3.5, 28), C["white"], None, seg=24)
prim("cyl", "af_towercab", TW + V(0, 0, 30), (5.5, 5.5, 4.5), mat(hexc("#3d5f86"), rough=0.1), None, seg=24)
prim("cyl", "af_towerroof", TW + V(0, 0, 32.8), (6.2, 6.2, 1.0), C["white"], None, seg=24)


# ----------------------------------------------------------------------------- the Comet
CWHITE = mat(hexc("#f5f6f7"), rough=0.32)
SILVER = mat(hexc("#c4c9cf"), rough=0.26)
CSTRIPE = mat(hexc("#1f3f8a"), rough=0.4)
CGLASS = mat(hexc("#1b2633"), rough=0.12)
DARK = mat(hexc("#24272c"), rough=0.6)
HI_M = emat("win_hi", hexc("#ffd84d"), 5.0)
CRACK_M = emat("crack", hexc("#ff2020"), 6.0)
WIN_X = [-6.5 + k * 0.9 for k in range(15)]
WX = WIN_X[10]                        # the window the story is about (front half, left side)


def frame_ring(name, parent, cx, cz, y, half, m, round_=False, n=16, t=0.05):
    g = empty(name, (cx, y, cz), parent)
    if round_:
        for k in range(n):
            a_ = k * math.tau / n
            box(f"{name}_{k}", (half * 0.42, t, t), (math.cos(a_) * half, 0, math.sin(a_) * half), m, g, 0.0, rot=(0, -a_ + math.pi / 2, 0))
    else:
        for k, (x, z, w, h) in enumerate(((0, half, 2 * half + t, t), (0, -half, 2 * half + t, t), (half, 0, t, 2 * half), (-half, 0, t, 2 * half))):
            box(f"{name}_{k}", (w, t, h), (x, 0, z), m, g, 0.0)
    return g


def crack_group(name, parent, loc, size=1.0, mat_=None, thick=0.022):
    g = empty(name, loc, parent)
    for k, (ang, ln) in enumerate(((12, 0.62), (38, 0.45), (58, 0.7), (80, 0.4), (25, 0.3))):
        a_ = math.radians(ang)
        box(f"{name}_{k}", (ln * size, thick * size, thick * 1.2 * size), (ln * size / 2 * math.cos(a_), 0, ln * size / 2 * math.sin(a_)),
            mat_ or CRACK_M, g, 0.0, rot=(0, -a_, 0))
    for k, (x, z, ang, ln) in enumerate(((0.35, 0.08, -15, 0.25), (0.22, 0.45, 110, 0.22))):
        a_ = math.radians(ang)
        box(f"{name}_b{k}", (ln * size, thick * size, thick * 1.2 * size), ((x + ln / 2 * math.cos(a_)) * size, 0, (z + ln / 2 * math.sin(a_)) * size),
            mat_ or CRACK_M, g, 0.0, rot=(0, -a_, 0))
    g.scale = (0.01, 0.01, 0.01)
    return g


class Comet:
    def __init__(self, name):
        p = self.root = prop(name)
        p.scale = (PS, PS, PS)
        fr = self.front = empty(f"{name}_front", (0, 0, 0), p)
        rr = self.rear = empty(f"{name}_rear", (0, 0, 0), p)
        prim("cyl", f"{name}_fus_f", (4, 0, 0), (1, 1, 8), CWHITE, fr, rot=(0, math.radians(90), 0), seg=40)
        prim("cyl", f"{name}_fus_r", (-4, 0, 0), (1, 1, 8), CWHITE, rr, rot=(0, math.radians(90), 0), seg=40)
        prim("sphere", f"{name}_nose", (8, 0, 0), (2.3, 1, 1), CWHITE, fr, sub=3, smooth=True)
        for y in (-0.32, 0.32):
            box(f"{name}_ck{y}", (0.55, 0.42, 0.2), (9.05, y, 0.56), CGLASS, fr, 0.05, rot=(0, math.radians(-28), math.radians(-14 if y < 0 else 14)))
        prim("cone", f"{name}_tailcone", (-10.5, 0, 0.12), (1, 1, 5), CWHITE, rr, rot=(0, math.radians(-90), 0), seg=40, r2=0.32)
        box(f"{name}_fin", (2.9, 0.16, 3.0), (-11.9, 0, 1.75), CWHITE, rr, 0.06, rot=(0, math.radians(-30), 0))
        box(f"{name}_fintop", (2.0, 0.17, 0.5), (-12.6, 0, 2.9), CSTRIPE, rr, 0.05, rot=(0, math.radians(-30), 0))
        for s in (-1, 1):
            box(f"{name}_stab{s}", (1.6, 3.2, 0.12), (-12.3, s * 1.7, 0.4), SILVER, rr, 0.04, rot=(0, 0, math.radians(18 * s)))
            box(f"{name}_wing{s}", (3.4, 11, 0.24), (-0.4, s * 6.4, -0.45), SILVER, fr, 0.08, rot=(0, 0, math.radians(18 * s)))
            prim("cyl", f"{name}_intake{s}", (1.85, s * 1.45, -0.42), (0.22, 0.5, 0.1), DARK, fr, rot=(0, math.radians(90), 0), seg=20)
            prim("cyl", f"{name}_exh{s}", (-1.9, s * 1.6, -0.42), (0.2, 0.45, 0.1), DARK, fr, rot=(0, math.radians(90), 0), seg=20)
        box(f"{name}_stripe_f", (8, 2.05, 0.16), (4, 0, 0.1), CSTRIPE, fr, 0.0)
        box(f"{name}_stripe_r", (8, 2.05, 0.16), (-4, 0, 0.1), CSTRIPE, rr, 0.0)
        for s, rz in ((-1, 0), (1, math.pi)):
            text(f"{name}_name{s}", "COMET", (5.6, s * 0.9, 0.52), 0.42, CSTRIPE, fr, rot=(math.radians(90 - 8 * s), 0, rz), extrude=0.02)
        for x in WIN_X:
            for s in (-1, 1):
                box(f"{name}_win{x:.1f}{s}", (0.34, 0.12, 0.34), (x, s * 0.93, 0.33), CGLASS, fr if x > 0 else rr, 0.0)
        self.gear = empty(f"{name}_gear", (0, 0, 0), fr)
        for k, (x, y) in enumerate(((8.0, 0.0), (0.4, -2.3), (0.4, 2.3))):
            prim("cyl", f"{name}_leg{k}", (x, y, -1.35), (0.08, 0.08, 1.0), SILVER, self.gear, seg=8)
            prim("cyl", f"{name}_wheel{k}", (x, y, -1.88), (0.27, 0.27, 0.22), C["black"], self.gear, rot=(math.radians(90), 0, 0), seg=16)
        self.hi = frame_ring(f"{name}_hi", fr, WX, 0.33, -0.995, 0.25, HI_M, t=0.05)
        self.crack = crack_group(f"{name}_crack", fr, (WX + 0.17, -0.995, 0.5), thick=0.034)

    def at(self, f, pos, yaw=0.0, pitch=0.0, roll=0.0, interp="CONSTANT", used=None):
        if used is not None:
            used.add(self.root)
        key_loc(self.root, f, pos, interp)
        key_rot(self.root, f, (math.radians(roll), math.radians(pitch), math.radians(yaw)), interp)

    def win(self, pos, yaw=0.0):
        """World point of the story window when the plane's root is at pos with this yaw."""
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        lx, ly, lz = WX * PS, -0.995 * PS, 0.33 * PS
        return pos + V(lx * c - ly * s_, lx * s_ + ly * c, lz)

    def reset(self, f, gear=True):
        key_loc(self.rear, f, (0, 0, 0))
        key_rot(self.rear, f, (0, 0, 0))
        hide(group_objs(self.gear), f, not gear)
        hide(group_objs(self.hi), f, True)
        key_scale(self.crack, f, 0.01)


SKYC = Comet("comet_sky")
PARKED = [Comet(f"comet_park{k}") for k in range(3)]
PARK_AT = [AF + V(-75, 70, GROUND_Z), AF + V(0, 0, GROUND_Z), AF + V(75, -70, GROUND_Z)]
TANKC = Comet("comet_tank")
COMETS = [SKYC, TANKC] + PARKED

FIRE = empty("sky_fire", (0.2, 0, 0), SKYC.front)
for k in range(7):
    prim("sphere", f"fire{k}", (R4.uniform(-0.3, 0.1), R4.uniform(-0.6, 0.6), R4.uniform(-0.6, 0.6)), (R4.uniform(0.25, 0.5),) * 3,
         emat(f"fire_m{k}", hexc(("#ff5a14", "#ffb31f", "#fff0a0")[k % 3]), 8.0), FIRE, sub=2, smooth=True)
SMOKE_M = mat(hexc("#7a7c80"), rough=0.95, emit=0.25)
SMOKE = prop("smoke")
SMOKES = [prim("sphere", f"smoke{k}", (0, 0, 0), (1, 1, 1), SMOKE_M, SMOKE, sub=2, smooth=True) for k in range(18)]
DEBRIS = prop("debris")
DEBS = [box(f"deb{k}", (R4.uniform(0.8, 2.2), R4.uniform(0.6, 1.6), 0.18), (0, 0, 0), SILVER if k % 2 else CWHITE, DEBRIS, 0.05) for k in range(12)]


def smoke_trail(f0, f1, a, b, used, s_from=-0.9, size=2.4):
    used.add(SMOKE)
    key_loc(SMOKE, f0, (0, 0, 0))
    n = len(SMOKES)
    for k, o in enumerate(SMOKES):
        s = s_from + (1.0 - s_from) * k / (n - 1)
        fk = int(f0 + s * (f1 - f0))
        key_loc(o, f0, a + (b - a) * s + V(0, R4.uniform(-1, 1), R4.uniform(-1, 1)))
        grow = size * (1.0 + 0.6 * max(0.0, -s)) * R4.uniform(0.8, 1.3)
        if fk <= f0:
            key_scale(o, f0, grow)
        else:
            key_scale(o, f0, 0.01)
            key_scale(o, fk, 0.3, "BEZIER")
            key_scale(o, min(f1, fk + 14), grow, "CONSTANT")


def debris_burst(f0, f1, c, used, spread=14.0, fall=10.0):
    used.add(DEBRIS)
    key_loc(DEBRIS, f0, (0, 0, 0))
    for k, o in enumerate(DEBS):
        d = V(R4.uniform(-1, 1), R4.uniform(-1, 1), R4.uniform(-0.3, 1)).normalized() * spread * R4.uniform(0.5, 1.0)
        ease_move(o, "location", f0, f1, c, c + d - V(0, 0, fall), "LINEAR")
        ease_move(o, "rotation_euler", f0, f1, (0, 0, 0), (R4.uniform(-6, 6), R4.uniform(-6, 6), R4.uniform(-6, 6)), "LINEAR")


# clouds that travel with the sky shots
CLOUDS = prop("clouds")
CLOUD_M = mat((1, 1, 1), rough=1.0, emit=0.5)
for k in range(26):
    cx, cy, cz = R4.uniform(-260, 260), R4.choice((R4.uniform(30, 160), R4.uniform(-160, -70))), R4.uniform(-40, 10)
    for j in range(4):
        s_ = R4.uniform(8, 15)
        prim("sphere", f"cl{k}_{j}", (cx + j * 9 - 13, cy + R4.uniform(-4, 4), cz + R4.uniform(-2, 3)), (s_ * 1.4, s_, s_ * 0.7), CLOUD_M, CLOUDS, sub=2, smooth=True)


def clouds_at(f, c, used):
    used.add(CLOUDS)
    key_loc(CLOUDS, f, c)


# ----------------------------------------------------------------------------- the water tank
TANKP = prop("tank")
WATER = emat("tank_water", hexc("#3f9bd6"), 0.15, 0.32, rough=0.05)
STEEL = mat(hexc("#6c727a"), rough=0.5)
box("tank_water", (112, 22, 18), (0, 0, 9), WATER, TANKP, 0.0)
for x in (-56, 56):
    for y in (-11, 11):
        box(f"tank_post{x}{y}", (1.0, 1.0, 19), (x, y, 9.5), STEEL, TANKP, 0.1)
for z in (0.5, 18.5):
    for y in (-11, 11):
        box(f"tank_rail{z}{y}", (113, 1.0, 1.0), (0, y, z), STEEL, TANKP, 0.1)
    for x in (-56, 56):
        box(f"tank_end{z}{x}", (1.0, 23, 1.0), (x, 0, z), STEEL, TANKP, 0.1)
for x in range(-48, 49, 16):
    box(f"tank_rib{x}", (0.6, 0.6, 18), (x, -11, 9), STEEL, TANKP, 0.05)
    box(f"tank_ribb{x}", (0.6, 0.6, 18), (x, 11, 9), STEEL, TANKP, 0.05)
for y in (-11, 11):
    box(f"tank_seal{y}", (15, 1.4, 3.0), (7.2, y, 6.4), DARK, TANKP, 0.3)
PANEL_AT = V(-30, -19, 0)
box("tank_panel", (6, 1.6, 4.6), PANEL_AT + V(0, 0, 2.3), mat(hexc("#41505f"), rough=0.5), TANKP, 0.2)
box("tank_panel_top", (6.2, 1.8, 0.3), PANEL_AT + V(0, 0, 4.7), STEEL, TANKP, 0.05)
prim("cyl", "tank_gauge", PANEL_AT + V(-1.3, -0.85, 3.2), (0.9, 0.9, 0.1), C["white"], TANKP, rot=(math.radians(90), 0, 0), seg=28)
NEEDLE = empty("tank_needle", PANEL_AT + V(-1.3, -0.95, 3.2), TANKP)
box("tank_needle_b", (0.08, 0.04, 0.75), (0, 0, 0.33), C["red"], NEEDLE, 0.0)
for k, col in enumerate(("#46e07a", "#ffe14d", "#ff3a2a")):
    prim("sphere", f"tank_lamp{k}", PANEL_AT + V(1.0 + k * 0.7, -0.85, 3.6), (0.22, 0.22, 0.22), emat(f"tank_lamp_m{k}", hexc(col), 2.0), TANKP, sub=1)
LEVER = empty("tank_lever", PANEL_AT + V(1.6, 0, 4.85), TANKP)
prim("cyl", "tank_lever_s", (0, 0, 1.0), (0.12, 0.12, 2.0), STEEL, LEVER, seg=8)
prim("sphere", "tank_lever_k", (0, 0, 2.1), (0.35, 0.35, 0.35), C["red"], LEVER, sub=2, smooth=True)
BUB_M = emat("bubble", hexc("#e8f6ff"), 0.6, 0.55)
BUBS = [prim("sphere", f"bub{k}", (0, 0, 0), (0.6, 0.6, 0.6), BUB_M, TANKP, sub=2, smooth=True) for k in range(16)]
TANK_PLANE = TANK + V(4, 0, 8.2)      # the Comet's root inside the tank (wings through the seals)


def tank_on(f, used, pulse=None):
    used.add(TANKP)
    key_loc(TANKP, f, TANK)
    TANKC.at(f, TANK_PLANE, used=used)
    TANKC.reset(f, gear=False)
    key_scale(TANKC.root, f, PS)
    key_rot(NEEDLE, f, (0, 0, 0))
    key_rot(LEVER, f, (math.radians(-30), 0, 0))
    for o in BUBS:
        key_loc(o, f, V(0, 0, -30))


def pulse(f0, f1, period):
    f, s = f0, 1
    while f <= f1:
        key_scale(TANKC.root, f, PS * (1.022 if s > 0 else 1.0), "BEZIER")
        key_rot(NEEDLE, f, (0, math.radians(-70 if s > 0 else 50), 0), "BEZIER")
        f += period // 2
        s = -s


def bubbles(f0, f1, around, spread=(40, 8)):
    for k, o in enumerate(BUBS):
        st = f0 + (k * 5) % max(1, (f1 - f0))
        x, y = R4.uniform(-spread[0], spread[0]), R4.uniform(-spread[1], spread[1])
        key_loc(o, f0, V(0, 0, -30))
        key_loc(o, st, around + V(x, y, R4.uniform(1, 4)), "LINEAR")
        key_loc(o, st + 30, around + V(x, y, 17), "CONSTANT")
        key_loc(o, st + 31, V(0, 0, -30))


# ----------------------------------------------------------------------------- the engineer
ENG = stickman("Eng", "white")
for x in (-0.36, 0.36):
    box(f"eng_lens{x}", (0.5, 0.07, 0.36), (x, -0.95, 1.18), C["black"], ENG.neck, 0.05)
box("eng_bridge", (0.3, 0.06, 0.08), (0, -0.96, 1.22), C["black"], ENG.neck, 0.0)
prim("sphere", "eng_hat", (0, 0.05, 1.62), (1.08, 0.98, 0.6), C["yellow"], ENG.neck, sub=2, smooth=True)
box("eng_hatbrim", (2.3, 2.1, 0.12), (0, 0, 1.45), C["yellow"], ENG.neck, 0.06)
box("eng_pocket", (0.3, 0.05, 0.36), (0.32, -0.38, 3.45), C["blue"], ENG.root, 0.03)
box("eng_tie", (0.18, 0.05, 0.9), (0, -0.38, 3.25), C["navy"], ENG.root, 0.03)


def tracked(o):
    c_ = o.constraints.new("TRACK_TO")
    c_.target, c_.track_axis, c_.up_axis = CAM, "TRACK_Z", "UP_Y"
    return o


QMARK = tracked(text("eng_q", "?", (1.2, 0, 3.0), 1.8, emat("eng_q_m", hexc("#ffd84d"), 4.0), ENG.neck, extrude=0.12))
EBANG = tracked(text("eng_bang", "!", (1.2, 0, 3.0), 1.8, BANG_M, ENG.neck, extrude=0.12))
BULB = empty("eng_bulb", (0, 0, 3.4), ENG.neck)
prim("sphere", "bulb_glass", (0, 0, 0.35), (0.75, 0.75, 0.85), emat("bulb_m", hexc("#ffe14d"), 6.0), BULB, sub=3, smooth=True)
prim("cyl", "bulb_base", (0, 0, -0.55), (0.38, 0.38, 0.5), C["grey"], BULB, seg=16)
for k in range(8):
    a_ = k * math.tau / 8
    box(f"bulb_ray{k}", (0.12, 0.05, 0.55), (math.cos(a_) * 1.35, 0, 0.35 + math.sin(a_) * 1.35), emat(f"bulb_ray_m{k}", hexc("#fff4a0"), 5.0), BULB, 0.0, rot=(0, -a_ + math.pi / 2, 0))
tracked(BULB)


def pop(o, f, s1=1.0):
    hide(group_objs(o), f, False)
    key_scale(o, f, 0.1, "BEZIER")
    key_scale(o, f + 5, s1 * 1.25, "BEZIER")
    key_scale(o, f + 9, s1, "CONSTANT")


# ----------------------------------------------------------------------------- the newspaper
def paper_image():
    from PIL import Image, ImageDraw, ImageFont
    W_, H_ = 600, 800
    im = Image.new("RGB", (W_, H_), (238, 232, 214))
    d = ImageDraw.Draw(im)
    fb = lambda s: ImageFont.truetype(FONT, s)
    d.text((W_ // 2, 60), "THE DAILY TIMES", font=fb(54), fill=(30, 30, 30), anchor="mm")
    d.line((30, 100, W_ - 30, 100), fill=(30, 30, 30), width=4)
    d.text((W_ // 2, 125), "JANUARY 1954", font=fb(26), fill=(60, 60, 60), anchor="mm")
    d.text((W_ // 2, 215), "COMET JET", font=fb(96), fill=(180, 20, 20), anchor="mm")
    d.text((W_ // 2, 315), "BREAKS UP", font=fb(96), fill=(180, 20, 20), anchor="mm")
    d.text((W_ // 2, 405), "IN MID-AIR!", font=fb(78), fill=(20, 20, 20), anchor="mm")
    d.rectangle((60, 460, W_ - 60, 690), fill=(150, 175, 200))
    d.polygon([(150, 600), (330, 540), (450, 525), (470, 540), (340, 575), (200, 625)], fill=(245, 245, 245))
    d.polygon([(300, 560), (260, 520), (290, 518), (350, 552)], fill=(220, 220, 220))
    for k in range(5):
        d.ellipse((120 - k * 18, 610 + k * 8, 170 - k * 10, 650 + k * 6), fill=(70, 70, 70))
    for y in range(710, 780, 16):
        d.line((60, y, W_ - 60, y), fill=(120, 120, 120), width=6)
    p_ = os.path.join(BUILD, "wi4_paper.png")
    im.save(p_)
    return p_


def img_mat(name, path, strength=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.7
    return m


_pm = bpy.data.meshes.new("paperplane")
_pm.from_pydata([(-1.5, 0, -2), (1.5, 0, -2), (1.5, 0, 2), (-1.5, 0, 2)], [], [(0, 1, 2, 3)])
_uv = _pm.uv_layers.new()
for i_, c_ in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
    _uv.data[i_].uv = c_
PAPER = prop("paper4")
_po = link(bpy.data.objects.new("paper4_sheet", _pm))
_po.data.materials.append(img_mat("paper4_m", paper_image()))
_po.parent = PAPER
STAMP = tracked(text("grounded", "GROUNDED", (0, 0, 0), 4.2, emat("grounded_m", hexc("#ff2a2a"), 3.5), None, extrude=0.4))

# the flights counter over the tank
CNT_M = emat("cnt_m", hexc("#ffffff"), 3.0)
CNT_HI = emat("cnt_hi", hexc("#ffd84d"), 4.0)
COUNTS = [tracked(text(f"cnt{k}", s, (0, 0, 0), 8.0, CNT_HI if k == 6 else CNT_M, None, extrude=0.4))
          for k, s in enumerate(("250", "500", "1,000", "1,500", "2,000", "2,500", "3,000+"))]
CNT_LBL = tracked(text("cnt_lbl", "FLIGHTS", (0, 0, 0), 4.0, CNT_M, None, extrude=0.3))


# ----------------------------------------------------------------------------- the blueprint board
BOARDP = prop("board")
box("board", (64, 1, 100), (0, 0, 48), mat(hexc("#1b2f5c"), rough=0.7), BOARDP, 0.2)
GRID = mat(hexc("#3d5a93"), rough=0.7, emit=0.15)
for x in range(-30, 31, 6):
    box(f"board_gx{x}", (0.18, 0.2, 98), (x, -0.55, 48), GRID, BOARDP, 0.0)
for z in range(4, 96, 6):
    box(f"board_gz{z}", (62, 0.2, 0.18), (0, -0.55, z), GRID, BOARDP, 0.0)
FRAME_M = mat(hexc("#d9dde2"), rough=0.4)
SQ_C, RD_C = V(0, -0.9, 66), V(0, -0.9, 24)
box("board_sq", (16, 0.6, 16), SQ_C, FRAME_M, BOARDP, 0.0)
box("board_sq_in", (12, 0.7, 12), SQ_C + V(0, -0.1, 0), CGLASS, BOARDP, 0.0)
prim("cyl", "board_rd", RD_C, (8.2, 8.2, 0.6), FRAME_M, BOARDP, rot=(math.radians(90), 0, 0), seg=48)
prim("cyl", "board_rd_in", RD_C + V(0, -0.1, 0), (6.2, 6.2, 0.7), CGLASS, BOARDP, rot=(math.radians(90), 0, 0), seg=48)
text("board_t_sq", "SQUARE", SQ_C + V(0, -0.6, 13.5), 5.0, emat("bt_sq", hexc("#ff4a3a"), 2.5), BOARDP, extrude=0.2)
text("board_t_rd", "ROUND", RD_C + V(0, -0.6, 12.5), 5.0, emat("bt_rd", hexc("#46e07a"), 2.5), BOARDP, extrude=0.2)
RED_GLOW = emat("red_glow", hexc("#ff2a1a"), 6.0)
GREEN_GLOW = emat("green_glow", hexc("#46e07a"), 4.0)
SQ_GLOWS = [prim("sphere", f"sq_glow{k}", SQ_C + V(sx * 6, -0.9, sz * 6), (0.9, 0.9, 0.9), RED_GLOW, BOARDP, sub=2, smooth=True)
            for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]
SQ_ARROWS = []
for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    g = empty(f"sq_arrow{k}", SQ_C + V(sx * 12, -1.2, sz * 12), BOARDP)
    ang = math.atan2(-sz, -sx)
    g.rotation_euler = (0, -ang, 0)
    prim("cone", f"sq_arrow{k}_h", (1.6, 0, 0), (0.9, 0.9, 1.4), RED_GLOW, g, rot=(0, math.radians(90), 0), seg=12)
    box(f"sq_arrow{k}_s", (2.6, 0.3, 0.45), (-0.4, 0, 0), RED_GLOW, g, 0.0)
    SQ_ARROWS.append((g, sx, sz))
RD_RING = frame_ring("rd_ring", BOARDP, RD_C.x, RD_C.z, -1.3, 7.2, GREEN_GLOW, round_=True, n=28, t=0.45)
BCRACK = crack_group("board_crack", BOARDP, SQ_C + V(6, -1.3, 6), size=9.0, mat_=RED_GLOW, thick=0.03)


# ----------------------------------------------------------------------------- the cabin (a modern plane, in the air)
CABW = mat(hexc("#eceae4"), rough=0.6)
SEAT = mat(hexc("#2f4f86"), rough=0.7)
WIN_C = CAB + V(4.0, 0, 5.4)
_cut = prim("cyl", "cab_cutter", WIN_C, (1.6, 1.6, 6), CABW, None, rot=(math.radians(90), 0, 0), seg=40)
_cut.hide_render = True
_cut.display_type = "WIRE"
for nm, size, loc in (("cab_wall", (40, 0.8, 14), CAB + V(0, 0.4, 7)), ("cab_frame", (4.4, 0.5, 5.4), WIN_C + V(0, -0.3, 0))):
    o = box(nm, size, loc, CABW if nm == "cab_wall" else mat(hexc("#d7d3c9"), rough=0.5), None, 0.3 if nm == "cab_frame" else 0.0)
    m_ = o.modifiers.new("hole", "BOOLEAN")
    m_.object, m_.operation = _cut, "DIFFERENCE"
box("cab_shade", (3.6, 0.2, 1.1), WIN_C + V(0, -0.65, 2.2), mat(hexc("#c9c4b8"), rough=0.5), None, 0.1)
box("cab_floor", (40, 14, 0.4), CAB + V(0, -6, -0.2), mat(hexc("#5a5f6a"), rough=0.9), None, 0.0)
box("cab_bin", (40, 4, 2.2), CAB + V(0, -1.6, 12.6), CABW, None, 0.4)
CAB_HI = frame_ring("cab_hi", None, WIN_C.x, WIN_C.z, CAB.y - 0.7, 1.95, emat("cab_hi_m", hexc("#46e07a"), 4.0), round_=True, n=24, t=0.12)
CAB_HI.location = (WIN_C.x, CAB.y - 0.75, WIN_C.z)
for k, x in enumerate((-2.0, 8.5)):
    box(f"cab_seat{k}", (3.2, 3.0, 2.0), CAB + V(x, -2.6, 1.0), SEAT, None, 0.3)
    box(f"cab_back{k}", (3.2, 0.9, 5.2), CAB + V(x, -0.9 + 0.2, 3.6), SEAT, None, 0.35)
_cl = bpy.data.lights.new("cab_light", "POINT")
_cl.energy, _cl.shadow_soft_size = 2500, 3.0
link(bpy.data.objects.new("cab_light", _cl)).location = CAB + V(0, -10, 10)
CABCLOUDS = prop("cabclouds")
for k in range(10):
    s_ = R4.uniform(5, 9)
    prim("sphere", f"ccl{k}", (k * 22 - 60, R4.uniform(40, 90), R4.uniform(-14, -4)), (s_ * 1.6, s_, s_ * 0.7), CLOUD_M, CABCLOUDS, sub=2, smooth=True)


# ----------------------------------------------------------------------------- per-shot state
def sch(fn):
    def wrapped(f0, f1, used):
        exposure(f0, 0.0)
        hide(DIST_MARKS + [DIST_TXT, GSPEED, EQ_RING, BANG] + SWEAT + [QMARK, EBANG, STAMP, CNT_LBL] + COUNTS, f0, True)
        hide(group_objs(BULB) + group_objs(FIRE) + group_objs(CAB_HI), f0, True)
        winter(f0, False)
        cup(f0, False)
        for a in STICKS:
            key_rot(a.root, f0, (0, 0, 0))
        for c_ in COMETS:
            c_.reset(f0)
        key_scale(BCRACK, f0, 0.01)
        for o in SQ_GLOWS:
            key_scale(o, f0, 0.9)
        fn(f0, f1, used)
    wrapped.__name__ = fn.__name__
    SHOTS[fn.__name__] = wrapped
    return wrapped


def wf(shot, k):
    return word_f(shot, k)


@sch
def c_hook(f0, f1, used):
    a, b = SKY + V(-70, 0, 34), SKY + V(30, 0, -36)
    SKYC.at(f0, a, pitch=32, roll=-8, interp="LINEAR", used=used)
    SKYC.at(f1, b, pitch=40, roll=-14)
    hide(group_objs(SKYC.gear), f0, True)
    key_loc(SKYC.rear, f0, (-2.0, 0.4, 1.4), "LINEAR")
    key_rot(SKYC.rear, f0, (0.3, -0.9, 0.25), "LINEAR")
    key_loc(SKYC.rear, f1, (-6.0, 1.2, 4.5))
    key_rot(SKYC.rear, f1, (1.1, -2.6, 0.9))
    hide(group_objs(FIRE), f0, False)
    smoke_trail(f0, f1, a, b, used, size=3.0)
    debris_burst(f0, f1, a + V(-8, 0, 6), used, spread=26, fall=40)
    clouds_at(f0, SKY + V(0, 0, -30), used)
    cam(f0, f1, a + V(38, -44, -18), a + V(0, 0, 0), b + V(34, -36, -10), b + V(-4, 0, 2), lens=24, interp="LINEAR")


@sch
def c_window_zoom(f0, f1, used):
    a, b = SKY + V(-40, 0, 0), SKY + V(30, 0, 0)
    SKYC.at(f0, a, interp="LINEAR", used=used)
    SKYC.at(f1, b)
    hide(group_objs(SKYC.gear), f0, True)
    hide(group_objs(SKYC.hi), f0 + 30, False)
    for g in range(f0 + 30, f1, 10):
        key_scale(SKYC.hi, g, 1.0, "BEZIER")
        key_scale(SKYC.hi, g + 5, 1.25, "BEZIER")
    clouds_at(f0, SKY + V(-20, 0, -10), used)
    wa, wb = SKYC.win(a), SKYC.win(b)
    cam(f0, f1, a + V(8, -70, 10), a + V(4, 0, 2), wb + V(0.5, -11, 1.0), wb, lens=26, lens1=34, interp="LINEAR")


@sch
def c_comet_reveal(f0, f1, used):
    c_ = PARKED[1]
    c_.at(f0, PARK_AT[1], yaw=-35, used=used)
    me = AF + V(32, -52, 0.3)
    place(ENG, f0, me, -15, "grin", used)
    ENG.arms_pose(f0, (0, 0, 0), (0, 0, 0), "BEZIER")
    ENG.arms_pose(f0 + 14, (0, 0, 0), (0, 120, 0), "CONSTANT")
    cam(f0, f1, me + V(-3, -10, 4.5), me + V(-1, 0, 4.2), me + V(6, -42, 6), AF + V(10, -10, 10), lens=22)


@sch
def c_comet_fly(f0, f1, used):
    a, b = SKY + V(-170, 60, 14), SKY + V(70, -6, 0)
    SKYC.at(f0, a, yaw=-14, roll=12, interp="LINEAR", used=used)
    SKYC.at(f1, b, yaw=-4, roll=4)
    hide(group_objs(SKYC.gear), f0, True)
    clouds_at(f0, SKY + V(-60, 0, -12), used)
    c0 = SKY + V(30, -48, -4)
    cam(f0, f1, c0, a + V(10, 0, 0), c0 + V(14, 4, 1), b + V(12, 0, 0), lens=24, interp="LINEAR")


@sch
def c_cloud_flash(f0, f1, used):
    a, b = SKY + V(-30, 0, 0), SKY + V(20, 0, -4)
    fb = f0 + 18
    SKYC.at(f0, a, interp="LINEAR", used=used)
    SKYC.at(f1, b, pitch=8)
    hide(group_objs(SKYC.gear), f0, True)
    key_loc(SKYC.rear, fb, (0, 0, 0), "LINEAR")
    key_rot(SKYC.rear, fb, (0, 0, 0), "LINEAR")
    key_loc(SKYC.rear, f1, (-3.5, 0.6, 1.6))
    key_rot(SKYC.rear, f1, (0.4, -1.0, 0.3))
    hide(group_objs(FIRE), fb, False)
    exposure(fb, 3.0)
    exposure(fb + 2, 1.2, "BEZIER")
    exposure(fb + 8, 0.0)
    debris_burst(fb, f1, a + (b - a) * 0.36, used, spread=18, fall=6)
    clouds_at(f0, SKY + V(0, 0, 0), used)
    pm = a + (b - a) * (fb - f0) / (f1 - f0)
    off, toff = V(-26, -62, 24), V(2, 0, 0)
    cam(f0, fb - 1, a + off, a + toff, pm + off, pm + toff, lens=26, interp="LINEAR")
    shake(fb, fb + 12, pm + off, 1.2, pm + toff, 0.6)
    cam(fb + 13, f1, pm + off, pm + toff, b + off + V(0, 8, 0), b + toff, lens=26, interp="LINEAR")


@sch
def c_newspaper(f0, f1, used):
    for k, c_ in enumerate(PARKED):
        c_.at(f0, PARK_AT[k], yaw=-35, used=used)
    camp = AF + V(40, -95, 6)
    used.add(PAPER)
    pp = camp + V(-1.1, 9.0, -0.2)
    key_loc(PAPER, f0, pp)
    key_rot(PAPER, f0, (math.radians(-10), 0, math.radians(1080 - 12)), "BEZIER")
    key_rot(PAPER, f0 + 16, (math.radians(-4), 0, math.radians(-12 + 360 * 0 + 16)), "CONSTANT")
    key_scale(PAPER, f0, 0.1, "BEZIER")
    key_scale(PAPER, f0 + 16, 1.0, "CONSTANT")
    key_rot(PAPER, f0 + 16, (math.radians(-4), 0, math.radians(4)), "BEZIER")
    key_rot(PAPER, f1, (math.radians(-2), 0, math.radians(2)))
    cam(f0, f1, camp, camp + V(-0.9, 10, 0), camp + V(0, 1.2, 0), camp + V(-0.9, 10, 0), lens=30)


@sch
def c_grounded(f0, f1, used):
    for k, c_ in enumerate(PARKED):
        c_.at(f0, PARK_AT[k], yaw=-35, used=used)
    camp = AF + V(120, -150, 16)
    tgt = AF + V(0, -10, 6)
    hide([STAMP], f0 + 6, False)
    sp = camp + (tgt - camp).normalized() * 46 + V(0, 0, 5)
    key_loc(STAMP, f0 + 6, sp)
    key_scale(STAMP, f0 + 6, 3.0, "BEZIER")
    key_scale(STAMP, f0 + 11, 0.95, "BEZIER")
    key_scale(STAMP, f0 + 14, 1.0, "CONSTANT")
    cam(f0, f0 + 10, camp, tgt, camp + V(-4, 4, -1), tgt, lens=24)
    shake(f0 + 11, f0 + 19, camp + V(-4, 4, -1), 0.6, tgt, 0.3)
    cam(f0 + 20, f1, camp + V(-4, 4, -1), tgt, camp + V(-6, 6, -1.5), tgt, lens=24)


@sch
def c_engineer_think(f0, f1, used):
    for k, c_ in enumerate(PARKED):
        c_.at(f0, PARK_AT[k], yaw=-35, used=used)
    me = AF + V(40, -70, 0.3)
    place(ENG, f0, me, -20, "sad", used)
    ENG.arms_pose(f0, (0, 0, 0), (-120, 0, 38), "CONSTANT")
    key_rot(ENG.neck, f0, (0, math.radians(-12), 0), "BEZIER")
    key_rot(ENG.neck, f1, (0, math.radians(10), 0))
    pop(QMARK, f0 + 4, 1.0)
    cam(f0, f1, me + V(-2, -11, 5.5), me + V(0, 0, 4.8), me + V(-1, -9, 5.4), me + V(0, 0, 4.9), lens=28)


@sch
def c_idea(f0, f1, used):
    for k, c_ in enumerate(PARKED):
        c_.at(f0, PARK_AT[k], yaw=-35, used=used)
    me = AF + V(40, -70, 0.3)
    place(ENG, f0, me, -20, "neutral", used)
    ENG.arms_pose(f0, (0, 0, 0), (-120, 0, 38), "CONSTANT")
    fi = wf("c_idea", 4)
    pop(BULB, fi, 1.0)
    ENG.face(fi, "grin")
    ENG.arms_pose(fi, (0, 0, 0), (-175, 0, 0), "BEZIER")
    key_loc(ENG.root, fi, me, "BEZIER")
    key_loc(ENG.root, fi + 5, me + V(0, 0, 1.2), "BEZIER")
    key_loc(ENG.root, fi + 10, me, "CONSTANT")
    cam(f0, f1, me + V(-2, -10, 5.5), me + V(0, 0, 5.2), me + V(-2, -12, 6.2), me + V(0, 0, 6.0), lens=28)


@sch
def c_tank(f0, f1, used):
    tank_on(f0, used)
    place(ENG, f0, TANK + PANEL_AT + V(-3, -4, 0.3), 30, "grin", used)
    ENG.arms_pose(f0, (0, 0, 0), (0, 110, 0), "CONSTANT")
    cam(f0, f1, TANK + V(-80, -100, 70), TANK + V(0, 0, 6), TANK + V(-46, -62, 20), TANK + V(-4, 0, 7), lens=24)


@sch
def c_pump(f0, f1, used):
    tank_on(f0, used)
    me = TANK + PANEL_AT + V(3.2, -1.6, 0.3)
    place(ENG, f0, me, 110, "open", used)
    f, s = f0, 1
    while f <= f1:
        key_rot(LEVER, f, (math.radians(-35 if s > 0 else 35), 0, 0), "BEZIER")
        ENG.arms_pose(f, (-60, 0, 0), (-95 if s > 0 else -40, 0, 0), "BEZIER")
        f += 8
        s = -s
    pulse(f0, f1, 16)
    bubbles(f0, f1, TANK + V(-10, 0, 0))
    cam(f0, f1, me + V(4, -14, 7), me + V(-6, 8, 5), me + V(8, -18, 8), me + V(-10, 14, 6), lens=24)


@sch
def c_counter(f0, f1, used):
    tank_on(f0, used)
    place(ENG, f0, TANK + PANEL_AT + V(3.2, -1.6, 0.3), 110, "neutral", used)
    pulse(f0, f1, 8)
    bubbles(f0, f1, TANK + V(0, 0, 0), spread=(50, 9))
    top = TANK + V(0, -14, 30)
    hide([CNT_LBL], f0, False)
    key_loc(CNT_LBL, f0, top + V(0, 0, -6.5))
    step = max(6, (f1 - f0 - 14) // 6)
    for k, o in enumerate(COUNTS):
        fk = f0 + k * step
        hide([o], fk, False)
        key_loc(o, fk, top)
        key_scale(o, fk, 1.2 if k == 6 else 0.9, "BEZIER")
        key_scale(o, fk + 4, 1.4 if k == 6 else 1.0, "CONSTANT")
        if k < 6:
            hide([o], fk + step, True)
    cam(f0, f1, TANK + V(-30, -100, 34), TANK + V(0, 0, 16), TANK + V(-22, -90, 30), TANK + V(0, 0, 16), lens=26)


@sch
def c_crack(f0, f1, used):
    tank_on(f0, used)
    me = TANK + PANEL_AT + V(3.2, -1.6, 0.3)
    place(ENG, f0, me, 0, "neutral", used)
    fc = wf("c_crack", 3)
    pulse(f0, fc, 12)
    key_scale(TANKC.root, fc, PS)
    key_scale(TANKC.crack, fc, 0.01, "BEZIER")
    key_scale(TANKC.crack, fc + 4, 1.0, "CONSTANT")
    key_rot(NEEDLE, fc, (0, math.radians(-60), 0), "BEZIER")
    key_rot(NEEDLE, fc + 8, (0, math.radians(80), 0), "CONSTANT")
    w = TANKC.win(TANK_PLANE)
    for k, o in enumerate(BUBS):
        d = V(R4.uniform(-2.5, 2.5), R4.uniform(-5, -2), R4.uniform(-1, 3))
        key_loc(o, fc, w + V(0.6, -0.3, 0.6), "BEZIER")
        key_loc(o, fc + 14, w + d * 2.2 + V(0, 0, k * 0.4), "CONSTANT")
    ENG.arms_pose(fc + 14, (-150, 0, -25), (-150, 0, 25), "BEZIER")
    camw = w + V(-1.2, -11.5, 3.0)
    cam(f0, fc - 1, camw + V(-1.5, -2, 0.8), w + V(0.4, 0, 0.3), camw, w + V(0.4, 0, 0.3), lens=36)
    shake(fc, fc + 12, camw, 0.5, w, 0.3)
    exposure(fc, 1.6)
    exposure(fc + 6, 0.0, "BEZIER")
    fe = fc + 14
    ENG.face(fe, "shock")
    hide([EBANG], fc, True)
    pop(EBANG, fe, 1.0)
    cam(fe, f1, me + V(-1, -9, 5.2), me + V(0, 0, 5.0), me + V(-1, -7.5, 5.2), me + V(0, 0, 5.0), lens=28)


@sch
def c_corner(f0, f1, used):
    tank_on(f0, used)
    key_scale(TANKC.crack, f0, 1.0)
    w = TANKC.win(TANK_PLANE)
    corner = w + V(0.17 * PS, 0, 0.17 * PS)
    ring = TANKC.hi
    hide(group_objs(ring), f0, False)
    for g in range(f0, f1, 12):
        key_scale(ring, g, 1.0, "BEZIER")
        key_scale(ring, g + 6, 1.12, "BEZIER")
    cam(f0, f1, w + V(-2.5, -7.4, 1.2), w + V(0.4, 0, 0.3), corner + V(0.2, -6.4, 0.6), corner + V(-0.2, 0, -0.1), lens=24)


@sch
def c_stress(f0, f1, used):
    used.add(BOARDP)
    key_loc(BOARDP, f0, LAB)
    for g in range(f0, f1, 12):
        for o in SQ_GLOWS:
            key_scale(o, g, 0.8, "BEZIER")
            key_scale(o, g + 6, 1.5, "BEZIER")
        for (a_, sx, sz) in SQ_ARROWS:
            key_loc(a_, g, SQ_C + V(sx * 13, -1.2, sz * 13), "BEZIER")
            key_loc(a_, g + 6, SQ_C + V(sx * 9.2, -1.2, sz * 9.2), "BEZIER")
    ft = wf("c_stress", 8)
    key_scale(BCRACK, ft, 0.01, "BEZIER")
    key_scale(BCRACK, ft + 5, 1.0, "CONSTANT")
    shake(ft, ft + 10, LAB + SQ_C + V(0, -46, 0), 0.5, LAB + SQ_C, 0.2)
    cam(f0, ft - 1, LAB + SQ_C + V(0, -52, -2), LAB + SQ_C, LAB + SQ_C + V(0, -46, 0), LAB + SQ_C, lens=30)
    cam(ft + 11, f1, LAB + SQ_C + V(0, -46, 0), LAB + SQ_C, LAB + SQ_C + V(0, -44, 0), LAB + SQ_C, lens=30)


@sch
def c_round(f0, f1, used):
    used.add(BOARDP)
    key_loc(BOARDP, f0, LAB)
    key_scale(BCRACK, f0, 1.0)
    for g in range(f0, f1, 12):
        for o in SQ_GLOWS:
            key_scale(o, g, 0.8, "BEZIER")
            key_scale(o, g + 6, 1.4, "BEZIER")
        key_scale(RD_RING, g, 1.0, "BEZIER")
        key_scale(RD_RING, g + 6, 1.08, "BEZIER")
    mid = LAB + V(0, 0, 45)
    cam(f0, f0 + 24, LAB + SQ_C + V(0, -46, 0), LAB + SQ_C, mid + V(0, -84, 0), mid, lens=30)
    cam(f0 + 25, f1, mid + V(0, -84, 0), mid, LAB + RD_C + V(0, -50, 4), LAB + RD_C + V(0, 0, 3), lens=30)


@sch
def c_end(f0, f1, used):
    used.add(CABCLOUDS)
    ease_move(CABCLOUDS, "location", f0, f1, CAB + V(40, 0, 0), CAB + V(-40, 0, 0), "LINEAR")
    me = CAB + V(-2.0, -2.6, 0.0)
    place(STK, f0, me, 0, "smile", used)
    for h in STK.hips.values():
        key_rot(h, f0, (math.radians(-90), 0, 0))
    fp = f0 + 14
    STK.arms_pose(fp, (0, -95, 0), (0, 0, 0), "BEZIER")
    STK.face(fp, "grin")
    hide(group_objs(CAB_HI), fp, False)
    for g in range(fp, f1, 12):
        key_scale(CAB_HI, g, 1.0, "BEZIER")
        key_scale(CAB_HI, g + 6, 1.1, "BEZIER")
    cam(f0, f1, CAB + V(1.0, -15, 5.6), CAB + V(1.0, 0, 4.8), CAB + V(1.2, -12.5, 5.4), CAB + V(1.2, 0, 4.8), lens=26)


def EP_INIT():
    WI1_INIT()
    hide([QMARK, EBANG, STAMP, CNT_LBL] + COUNTS + group_objs(BULB) + group_objs(FIRE) + group_objs(CAB_HI), 1, True)
    for c_ in COMETS:
        c_.reset(1)
    key_scale(BCRACK, 1, 0.01)
