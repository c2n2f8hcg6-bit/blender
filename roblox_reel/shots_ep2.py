"""Episode 2, "The Million Dollar Button": extra cast, props and shots.

build_scene.py runs this file inside its own namespace (when the story names it in
"shots_module"), so every helper defined there (key, cam, Actor, PROPS, shot, ...) is in scope.
It uses its own random generator so the shared town stays exactly as in episode 1.
"""
R2 = random.Random(2024)

# ----------------------------------------------------------------------------- cast
def hoodie(a):
    box(a.name + "_hood", (1.7, 0.75, 0.75), (0, 0.6, 4.05), C["red"], a.root, 0.25)
    for x in (-0.32, 0.32):
        box(a.name + f"_string{x}", (0.09, 0.06, 0.7), (x, -0.53, 3.45), C["white"], a.root, 0.02)
    box(a.name + "_pocket", (1.2, 0.06, 0.5), (0, -0.53, 2.45), mat(hexc("#c22f2b")), a.root, 0.05)


C["fur"] = mat(hexc("#d9a066"))
C["fur_light"] = mat(hexc("#fff1dc"))
C["ear_pink"] = mat(hexc("#ff9fc0"))
C["nose"] = mat(hexc("#ff6f9a"), rough=0.3)


def bunny(a):
    """Long ears, nose, whiskers, buck teeth and a cotton tail: Patryk is a bunny."""
    for side, x in (("L", 0.34), ("R", -0.34)):
        e = empty(f"{a.name}_ear{side}", (x, 0.08, 1.25), a.neck)
        e.rotation_euler = (math.radians(-6), math.radians(-10 if x > 0 else 10), 0)
        box(f"{a.name}_earo{side}", (0.4, 0.24, 1.7), (0, 0, 0.85), C["fur"], e, 0.12)
        box(f"{a.name}_eari{side}", (0.22, 0.06, 1.25), (0, -0.12, 0.85), C["ear_pink"], e, 0.04)
        a.ears = getattr(a, "ears", []) + [e]
    box(a.name + "_nose", (0.24, 0.08, 0.17), (0, -0.72, 0.6), C["nose"], a.neck, 0.05)
    for x in (-1, 1):
        for dz in (0.55, 0.65):
            box(f"{a.name}_whisk{x}{dz}", (0.42, 0.03, 0.03), (x * 0.5, -0.71, dz), C["black"], a.neck, 0.0,
                rot=(0, x * (dz - 0.6) * 3.0, 0))
    box(a.name + "_teeth", (0.26, 0.06, 0.16), (0, -0.715, 0.33), C["white"], a.neck, 0.02)
    prim("sphere", a.name + "_tail", (0, 0.62, 2.05), (0.38, 0.38, 0.38), C["fur_light"], a.root, sub=2, smooth=True)


def hoodie_bunny(a):
    box(a.name + "_hood", (1.7, 0.75, 0.75), (0, 0.6, 4.05), C["red"], a.root, 0.25)
    for x in (-0.32, 0.32):
        box(a.name + f"_string{x}", (0.09, 0.06, 0.7), (x, -0.53, 3.45), C["white"], a.root, 0.02)


ALL_FACES = list(FACES)
PATRYK = Actor("Patryk", "red", "fur", skin="fur", hair=None, extras=[hoodie_bunny, bunny], faces=ALL_FACES)


def squeak_anim(f0, after="smile"):
    """Patryk shouts his name: mouth open, ears jump, a little hop."""
    PATRYK.face(f0, "open")
    PATRYK.face(f0 + 17, after)
    for e, sgn in zip(PATRYK.ears, (1, -1)):
        key_rot(e, f0, (math.radians(-6), math.radians(-10 * sgn), 0), "BEZIER")
        key_rot(e, f0 + 4, (math.radians(-26), math.radians(12 * sgn), 0), "BEZIER")     # spread outward
        key_rot(e, f0 + 12, (math.radians(-2), math.radians(-14 * sgn), 0), "BEZIER")
        key_rot(e, f0 + 18, (math.radians(-6), math.radians(-10 * sgn), 0), "CONSTANT")
    loc = Vector(PATRYK.root.location)
    key_loc(PATRYK.root, f0, loc, "BEZIER")
    key_loc(PATRYK.root, f0 + 5, loc + V(0, 0, 0.35), "BEZIER")
    key_loc(PATRYK.root, f0 + 10, loc, "CONSTANT")


def ear_flop(f0, f1, period=10, amt=14):
    f, s = f0, 1
    while f <= f1:
        for e, sgn in zip(PATRYK.ears, (1, -1)):
            key_rot(e, f, (math.radians(-6 - amt * (s > 0)), math.radians(-10 * sgn), 0), "BEZIER")
        f += period // 2
        s = -s
MAXB = Actor("MaxB", "blue", "navy", hair="black", extras=[glasses, vest], faces=ALL_FACES)

# ----------------------------------------------------------------------------- props
RED_DOME = mat(hexc("#ff2a22"), rough=0.25, emit=0.6)
GOLD_DOME = mat(hexc("#ffd23a"), rough=0.2, emit=1.6)
CASH = [mat(hexc("#c6f0b0")), mat(hexc("#b4e8a0")), mat(hexc("#d4f5c2"))]
CASH_BAND = mat(hexc("#2e8b3e"))
BTN = {}          # prop name -> (prop, red dome, gold dome)


def make_button(name):
    p = prop(name)
    prim("cyl", name + "_base", (0, 0, 0.08), (0.7, 0.7, 0.16), C["black"], p, seg=16)
    prim("cyl", name + "_pole", (0, 0, 1.2), (0.17, 0.17, 2.2), C["grey"], p, seg=10)
    box(name + "_top", (1.25, 1.25, 0.42), (0, 0, 2.42), C["yellow"], p, 0.08)
    box(name + "_stripe", (1.29, 1.29, 0.12), (0, 0, 2.3), C["black"], p, 0.03)
    red = prim("sphere", name + "_dome", (0, 0, 2.66), (0.46, 0.46, 0.3), RED_DOME, p, sub=2, smooth=True)
    gold = prim("sphere", name + "_gold", (0, 0, 2.66), (0.46, 0.46, 0.3), GOLD_DOME, p, sub=2, smooth=True)
    gold.hide_render = True
    BTN[name] = (p, red, gold)
    return p


for i in range(12):
    make_button(f"btn{i}")
make_button("pbutton")      # Patryk's
make_button("mbutton")      # Max's


def brick(name, loc, parent, rot=0.0, band=True):
    b = box(name, (1.4, 0.7, 0.34), loc, R2.choice(CASH), parent, 0.05, rot=(0, 0, rot))
    if band:
        box(name + "_band", (0.3, 0.74, 0.37), (0, 0, 0), CASH_BAND, b, 0.02)
    return b


def cash_pile(name, parent, center, n):
    """A small heap of cash bricks around `center` (local to parent)."""
    cx, cy = center
    for k in range(n):
        layer = k // 4
        brick(f"{name}_{k}", (cx + R2.uniform(-0.8, 0.8) * (1 - layer * 0.25), cy + R2.uniform(-0.5, 0.5),
                              0.17 + layer * 0.33), parent, R2.uniform(-0.5, 0.5))


# cash heaps that pop up beside whoever presses
for i in range(6):
    p = prop(f"cash{i}")
    cash_pile(f"cash{i}", p, (0, 0), 9)

# cash heaps on every lawn (the "money everywhere" street); Patryk's lawn (x=0) stays empty
p = prop("streetcash")
for x in range(-176, 177, 22):
    if x in (0, 22) or abs(x) > 132:
        continue
    for dx in (-6.5, 0, 6.5):
        cash_pile(f"sc_n{x}_{dx}", p, (x + dx + R2.uniform(-1, 1), 10.3 + R2.uniform(-0.8, 0.8)), R2.randint(9, 14))
for x in range(-132, 57, 22):
    if -50 <= x <= 30:
        continue
    for dx in (-6.5, 0, 6.5):
        cash_pile(f"sc_s{x}_{dx}", p, (x + dx + R2.uniform(-1, 1), -10.3 + R2.uniform(-0.8, 0.8)), R2.randint(9, 14))

# Max's money mountain (stepped heap of bricks), top at z ~3.7
p = prop("moneymtn")
MTN_TOP = 0.0
for L in range(11):
    h = 5.6 * (1 - L / 15)
    hy = h * 0.85
    z = 0.17 + L * 0.34
    MTN_TOP = z + 0.17
    nx = max(1, int(2 * h / 1.45))
    ny = max(1, int(2 * hy / 0.72))
    for ix in range(nx):
        for iy in range(ny):
            x = -h + (ix + 0.5) * 2 * h / nx + R2.uniform(-0.1, 0.1)
            y = -hy + (iy + 0.5) * 2 * hy / ny + R2.uniform(-0.05, 0.05)
            if L < 9 and 0 < ix < nx - 1 and 0 < iy < ny - 1 and (ix + iy + L) % 3:
                continue   # hollow inside, keep a few for the silhouette
            brick(f"mtn{L}_{ix}_{iy}", (x, y, z), p, R2.uniform(-0.08, 0.08),
                  band=ix in (0, nx - 1) or iy in (0, ny - 1) or L >= 9)
    if L < 10:
        box(f"mtn_core{L}", (2 * h - 1.0, 2 * hy - 0.6, 0.34), (0, 0, z), CASH[1], p, 0.0)

# poof clouds (pool)
POOFS = []
poof_mat = mat(hexc("#ffffff"), rough=1.0, emit=0.8)
for i in range(6):
    p = prop(f"poof{i}")
    balls = []
    for j in range(9):
        a = j / 9 * math.tau
        balls.append(prim("sphere", f"poof{i}_{j}", (math.cos(a) * 1.1, math.sin(a) * 0.9, 1.0 + (j % 3) * 1.2),
                          (0.9, 0.9, 0.8), poof_mat, p, sub=1))
    for j in range(5):
        a = j / 5 * math.tau + 0.3
        balls.append(prim("sphere", f"poofs{i}_{j}", (math.cos(a) * 2.2, math.sin(a) * 2.0, 2.4 + 0.6 * (j % 2)),
                          (0.22, 0.22, 0.22), mat(hexc("#fff27a"), emit=3.0), p, sub=1))
    POOFS.append(balls)

# sparkles for the golden button
p = prop("sparkle")
SPARKS = []
for j in range(10):
    a = j / 10 * math.tau
    r = 1.1 + 0.5 * (j % 2)
    SPARKS.append(box(f"spark{j}", (0.14, 0.14, 0.55), (math.cos(a) * r, math.sin(a) * r, 2.8 + 0.5 * math.sin(a * 2)),
                      mat(hexc("#fff2a0"), emit=4.0), p, 0.02, rot=(0, 0.6, a)))

COIN_Z0 = {c.name: c.location.z for c in COINS}

# ----------------------------------------------------------------------------- helpers
EP_NIGHT = {"night_street", "night_patryk"}
EP_FLIP = {"patryk_podium", "patryk_shout"}


def EP_INIT():
    max_top(1, 9.0)
    for balls in POOFS:
        for b in balls:
            key_scale(b, 1, 0.01)
    for s_ in SPARKS:
        key_scale(s_, 1, 0.01)
    for n, (p_, red, gold) in BTN.items():
        key(red, "hide_render", 1, False)
        key(gold, "hide_render", 1, True)
        key_loc(red, 1, (0, 0, 2.66))
    for i in range(6):
        key_scale(PROPS[f"cash{i}"], 1, 1.0)


def rotz(v, deg):
    a = math.radians(deg)
    return V(v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z)


STAND_OFF = V(-1.3, -1.55, 0)   # in front of the right hand, actor facing 0


def with_button(a, f, pos, facing, bname, used, face="smile"):
    """Place an actor with their button stand in front of the right hand."""
    a.place(f, pos, facing, face)
    bp = BTN[bname][0]
    key_loc(bp, f, V(*pos) + rotz(STAND_OFF, facing))
    key_rot(bp, f, (0, 0, math.radians(facing)))
    used.update([a, bp])
    return bp


def press(a, f, bname, hover_from=None):
    """Right arm reaches over the dome and pushes it down at frame f."""
    red = BTN[bname][1]
    f_h = hover_from if hover_from is not None else f - 6
    a.arms_pose(f_h, (0, 0, 0), (-82, 0, 8))
    a.arms_pose(f, (0, 0, 0), (-62, 0, 8))
    a.arms_pose(f + 5, (0, 0, 0), (-80, 0, 8))
    key_loc(red, f - 1, (0, 0, 2.66), "BEZIER")
    key_loc(red, f + 1, (0, 0, 2.52), "BEZIER")
    key_loc(red, f + 6, (0, 0, 2.66), "CONSTANT")


def cash_pop(i, f, loc, used, size=1.0, rot=0.0):
    p_ = PROPS[f"cash{i}"]
    key_loc(p_, f - 1, loc)
    key_rot(p_, f - 1, (0, 0, rot))
    key_scale(p_, f - 1, 0.01)
    key_scale(p_, f, 0.01, "BEZIER")
    key_scale(p_, f + 6, size * 1.15, "BEZIER")
    key_scale(p_, f + 10, size, "CONSTANT")
    used.add(p_)


def cash_at(i, f, loc, used, size=1.0, rot=0.0):
    p_ = PROPS[f"cash{i}"]
    key_loc(p_, f, loc)
    key_rot(p_, f, (0, 0, rot))
    key_scale(p_, f, size)
    used.add(p_)


def vanish(a, f, k, pos, used):
    """Actor shrinks into a white poof at frame f (poof pool slot k)."""
    key_scale(a.root, f, 1.0, "BEZIER")
    key_scale(a.root, f + 2, 1.15, "BEZIER")
    key_scale(a.root, f + 5, 0.01, "CONSTANT")
    a.face(f, "shock")
    p_ = PROPS[f"poof{k}"]
    key_loc(p_, f, V(*pos))
    for b in POOFS[k]:
        key_scale(b, f - 1, 0.01, "CONSTANT")
        key_scale(b, f, 0.25, "BEZIER")
        key_scale(b, f + 7, 1.0 if "poofs" in b.name else 1.25, "BEZIER")
        key_scale(b, f + 16, 0.01, "CONSTANT")
    used.add(p_)


def street(f, used, cash=True):
    if cash:
        key_loc(PROPS["streetcash"], f, (0, 0, 0))
        used.add(PROPS["streetcash"])


P_YARD = V(0, 10.5, 0.25)      # Patryk's front lawn
M_YARD = V(24, 10.5, 0.25)     # Max's front lawn
MTN = V(27, 10.8, 0.25)        # money mountain centre
P_ROAD = V(2, 0.5, 0.1)

ROAD_CASH = [(-4, 3.6, 1.3), (-1, -3.8, 1.2), (6, 4.2, 1.4), (9, -3.5, 1.2), (13, 3.9, 1.3), (17, -4.0, 1.4)]


def road_cash(f0, used):
    for k, (x, y, s_) in enumerate(ROAD_CASH):
        cash_at(k, f0, V(x, y, 0.1), used, s_, k * 0.7)


# ----------------------------------------------------------------------------- shots
@shot
def hook_alone(f0, f1, used):
    street(f0, used)
    road_cash(f0, used)
    PATRYK.place(f0, P_ROAD, -70, "sad")
    used.add(PATRYK)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])
    max_top(f0, 90.0)
    cam(f0, f1, V(-14, -2.5, 2.4), V(4, 1.5, 3.8), V(-9, -1.4, 3.0), V(2, 0.6, 4.0), lens=21, lens1=24)


@shot
def hook_aerial(f0, f1, used):
    street(f0, used)
    road_cash(f0, used)
    PATRYK.place(f0, P_ROAD, -20, "sad")
    used.add(PATRYK)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])
    max_top(f0, 90.0)
    cam(f0, f1, V(-4, -22, 14), V(2, 0.5, 2), V(-18, -70, 62), V(4, 6, 0), lens=26, interp="LINEAR")


@shot
def hook_button(f0, f1, used):
    street(f0, used)
    road_cash(f0, used)
    max_top(f0, 90.0)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])
    PATRYK.place(f0, V(2, 2.0, 0.1), 0, "sad")
    used.add(PATRYK)
    bp = BTN["pbutton"][0]
    key_loc(bp, f0, V(1.2, -0.4, 0.1))
    key_rot(bp, f0, (0, 0, 0))
    used.add(bp)
    cam(f0, f1, V(0.6, -6.5, 3.6), V(1.3, -0.4, 2.9), V(1.0, -3.4, 3.15), V(1.2, -0.4, 2.75), lens=30, lens1=40)


@shot
def town_dive(f0, f1, used):
    max_top(f0, 9.0)
    xs = [-41, -36.5, -32, -27.5]
    for k, x in enumerate(xs):
        a = CROWD[k]
        with_button(a, f0, V(x, 10.5, 0.25), R2.uniform(-12, 12), f"btn{k}", used, "grin")
        a.cheer(f0 + k * 2, f1, 8)
    for k, x in enumerate((-66, -44, -88, 0, 44, 66)):
        a = CROWD[20 + k]
        with_button(a, f0, V(x + (3 if x == 0 else 0), 10.5, 0.25), 0, f"btn{4 + k}", used, "grin")
        a.cheer(f0 + k, f1, 10)
    mid = f0 + int((f1 - f0) * 0.75)
    cam(f0, mid, V(-44, -30, 26), V(-34.5, 10.5, 1.5), V(-35, -3.5, 6.5), V(-34.5, 10.5, 3.4), lens=24, lens1=26)
    shake(mid, f1, V(-35, -3.5, 6.5), 0.12)


def yard_crowd(f0, used, xs, faces, pressing=False):
    for k, (x, fc) in enumerate(zip(xs, faces)):
        a = CROWD[k]
        with_button(a, f0, V(x, 10.5, 0.25), R2.uniform(-12, 12), f"btn{k}", used, fc)


@shot
def street_buttons(f0, f1, used):
    max_top(f0, 9.0)
    xs = [-41, -36.5, -32, -27.5, 66, 88]
    yard_crowd(f0, used, xs, ["smile", "grin", "shock", "smile", "grin", "smile"])
    for k in range(6):
        CROWD[k].bob(f0 + k * 2, f1, 0.1, 14)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    with_button(MAXB, f0, M_YARD, -8, "mbutton", used, "grin")
    cam(f0, f1, V(-37.5, -1.5, 6.0), V(-36.5, 10.5, 3.2), V(-31.5, -1.5, 6.0), V(-32, 10.5, 3.2), lens=24, interp="LINEAR")


@shot
def porch_button(f0, f1, used):
    max_top(f0, 9.0)
    a = CROWD[2]
    with_button(a, f0, V(-22, 10.5, 0.25), 0, "btn2", used, "shock")
    key_rot(a.neck, f0, (math.radians(18), 0, 0))
    a.arms_pose(f0, (-30, 0, -20), (-30, 0, 20), "CONSTANT")
    cam(f0, f1, V(-25.5, 4.0, 4.2), V(-22.8, 9.4, 3.2), V(-24.6, 5.4, 4.3), V(-22.6, 9.6, 3.4), lens=30)


@shot
def press_demo(f0, f1, used):
    max_top(f0, 9.0)
    a = CROWD[5]
    pos = V(-44, 10.5, 0.25)
    with_button(a, f0, pos, 0, "btn5", used, "grin")
    press(a, f0 + 18, "btn5", f0 + 4)
    cash_pop(0, f0 + 22, pos + V(2.4, 0.6, 0), used, 1.1)
    cash_pop(1, f0 + 26, pos + V(-2.6, 0.2, 0), used, 0.9, 0.6)
    a.face(f0 + 22, "shock")
    a.face(f0 + 34, "grin")
    a.cheer(f0 + 36, f1)
    key_loc(PROPS["coins"], f0, (-44, 9, -8))
    for c in COINS:
        z0 = COIN_Z0[c.name]
        key(c, "location", f0 + 22, Vector((c.location.x, c.location.y, z0)), "LINEAR")
        key(c, "location", f1, Vector((c.location.x, c.location.y, z0 - 18)), "CONSTANT")
        key(c, "rotation_euler", f0 + 22, Vector(c.rotation_euler), "LINEAR")
        key(c, "rotation_euler", f1, Vector(c.rotation_euler) + V(0, 0, 9), "CONSTANT")
    used.add(PROPS["coins"])
    cam(f0, f1, V(-41, 1.5, 4.6), V(-44.6, 10.5, 3.4), V(-42, 3.2, 4.4), V(-44.6, 10.5, 3.6), lens=28)


@shot
def poof_demo(f0, f1, used):
    max_top(f0, 9.0)
    a, b = CROWD[7], CROWD[8]
    v = 0.11
    a0, b0 = V(-33, 5.0, 0.3), V(-33, 7.0, 0.3)
    fp = f0 + 14
    a.walk(f0, fp, a0, a0 + V(v * 14, 0, 0))
    a.face(f0, "smile")
    vanish(a, fp, 0, a0 + V(v * 14, 0, 0), used)
    b.walk(f0, f0 + 20, b0, b0 + V(v * 20, 0, 0))
    b.face(f0, "smile")
    b.place(f0 + 21, b0 + V(v * 20, 0, 0), -20, "shock")
    b.arms_pose(f0 + 24, (0, -35, 0), (0, 35, 0))
    used.update([a, b])
    cam(f0, f1, V(-23, -6.5, 4.0), V(-30.5, 6.2, 3.0), V(-24.5, -5.5, 3.8), V(-30.5, 6.2, 3.1), lens=30)


@shot
def press_row(f0, f1, used):
    max_top(f0, 9.0)
    xs = [-71, -66.5, -62, -57.5]
    for k, x in enumerate(xs):
        a = CROWD[16 + k]
        pos = V(x, 10.8, 0.25)
        with_button(a, f0, pos, 0, f"btn{k}", used, "grin")
        fpress = f0 + 8 + k * 2
        press(a, fpress, f"btn{k}", f0)
        cash_pop(k, fpress + 3, pos + V(1.2, 2.2, 0), used, 0.8, k)
        a.cheer(fpress + 10, f1)
    cam(f0, f1, V(-64, -5, 4.8), V(-64.2, 10.5, 3.3), V(-64, -2.5, 4.6), V(-64.2, 10.5, 3.4), lens=28)


@shot
def patryk_intro(f0, f1, used):
    max_top(f0, 9.0)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    f = f0 + 8
    for s_ in (1, -1, 1, -1):
        key_rot(PATRYK.neck, f, (0, 0, math.radians(14 * s_)), "BEZIER")
        f += 7
    key_rot(PATRYK.neck, f, (0, 0, 0), "CONSTANT")
    a = CROWD[2]
    a.place(f0, V(-22, 10.5, 0.25), 25, "grin")
    a.cheer(f0, f1)
    cash_at(0, f0, V(-19.5, 11.5, 0.25), used, 1.1)
    used.add(a)
    with_button(MAXB, f0, M_YARD, -15, "mbutton", used, "grin")
    MAXB.cheer(f0 + 4, f1)
    cash_at(1, f0, V(21, 11.6, 0.25), used, 1.2, 0.8)
    cam(f0, f1, V(0.4, 0.5, 4.6), V(0, 10.5, 4.1), V(0.3, 3.6, 4.7), V(0, 10.5, 4.3), lens=28, lens1=32)


@shot
def patryk_bunny(f0, f1, used):
    max_top(f0, 9.0)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    squeak_anim(f0, "smile")
    ear_flop(f0 + 20, f1, 10, 16)
    h = P_YARD + V(0, 0, 5.2)
    cam(f0, f1, h + V(0.4, -5.2, -0.1), h, h + V(0.3, -4.2, -0.1), h, lens=32)


@shot
def max_press_fast(f0, f1, used):
    max_top(f0, 9.0)
    with_button(MAXB, f0, M_YARD, 0, "mbutton", used, "grin")
    for k in range(8):
        press(MAXB, f0 + 4 + k * 4, "mbutton", f0 + 1 if k == 0 else f0 + 1 + k * 4)
    for k in range(4):
        cash_pop(k, f0 + 7 + k * 7, M_YARD + V((-2.6, 2.6, -3.4, 3.2)[k], (1.0, 1.4, 2.2, 2.6)[k], 0), used, 0.9, k)
    cam(f0, f1, V(20.2, 5.2, 4.9), V(23.2, 9.2, 3.6), V(20.8, 6.2, 4.8), V(23.2, 9.2, 3.6), lens=30)


@shot
def max_cash(f0, f1, used):
    max_top(f0, 9.0)
    MAXB.place(f0, M_YARD + V(0, -1.5, 0), 0, "grin")
    MAXB.cheer(f0, f1, 8)
    used.add(MAXB)
    spots = [(-2.6, 1.0), (2.6, 1.4), (-3.4, 2.2), (3.2, 2.6), (-0.6, 3.4), (1.4, 0.0)]
    for k, (dx, dy) in enumerate(spots):
        if k < 4:
            cash_at(k, f0, M_YARD + V(dx, dy, 0), used, 0.9, k)
        else:
            cash_pop(k, f0 + 4 + (k - 4) * 8, M_YARD + V(dx, dy, 0), used, 1.0, k)
    cam(f0, f1, V(24, -1, 5.0), V(24, 10, 3.4), V(24, 1, 5.2), V(24, 10, 3.6), lens=26)


@shot
def mansion_rise(f0, f1, used):
    max_top(f0, 9.0)
    MAXB.place(f0, V(24, 8.5, 0.25), 0, "grin")
    MAXB.cheer(f0, f1)
    used.add(MAXB)
    pop_scale(MAX_STACK, f0 + 4, f1 - 4, 9.0, 90.0, lambda f, v, i: max_top(f, v, i))
    dust_puff(f0 + 4, (24, 18, 0), 16)
    used.add(PROPS["dust"])
    cam(f0, f1, V(16.5, -7, 2.4), V(24, 18, 12), V(15.5, -9, 3.0), V(24, 18, 60), lens=21)


@shot
def poof_walker(f0, f1, used):
    street(f0, used)
    a = CROWD[10]
    v = 0.12
    p0 = V(-14, 5.4, 0.3)
    fp = f0 + 14
    a.walk(f0, fp + 4, p0, p0 + V(-v * 18, 0, 0))
    a.face(f0, "neutral")
    vanish(a, fp, 1, p0 + V(-v * 14, 0, 0), used)
    b = CROWD[11]
    b.place(f0, V(-44, 10.5, 0.25), 10, "neutral")
    used.update([a, b])
    cam(f0, f1, V(-9, -5, 4.6), V(-16.5, 5.4, 3.0), V(-10, -4.5, 4.4), V(-16.5, 5.4, 3.0), lens=28)


@shot
def night_street(f0, f1, used):
    set_night(f0)
    street(f0, used)
    max_top(f0, 90.0)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])
    cam(f0, f1, V(-34, -2.5, 6.5), V(10, 10, 3), V(-30, -2.5, 6.0), V(12, 10, 3), lens=24, interp="LINEAR")


@shot
def night_patryk(f0, f1, used):
    set_night(f0)
    max_top(f0, 90.0)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "sad")
    key_rot(PATRYK.neck, f0, (math.radians(16), 0, 0))
    cam(f0, f1, V(3.2, 3.0, 4.6), V(-0.4, 10.4, 3.6), V(2.6, 4.2, 4.5), V(-0.4, 10.4, 3.7), lens=30)


@shot
def patryk_think(f0, f1, used):
    street(f0, used)
    max_top(f0, 90.0)
    PATRYK.place(f0, P_YARD + V(0, -2.5, 0), 0, "neutral")
    used.add(PATRYK)
    key_rot(PATRYK.neck, f0, (0, 0, math.radians(-20)), "BEZIER")
    key_rot(PATRYK.neck, f0 + 16, (0, 0, math.radians(22)), "BEZIER")
    key_rot(PATRYK.neck, f1 - 4, (0, 0, 0), "CONSTANT")
    PATRYK.arms_pose(f0, (0, 0, 0), (-140, 0, 35), "CONSTANT")
    cam(f0, f1, V(2.6, 2.0, 4.7), V(0, 8, 4.3), V(2.1, 3.0, 4.7), V(0, 8, 4.4), lens=32)


@shot
def patryk_shock_zoom(f0, f1, used):
    max_top(f0, 90.0)
    PATRYK.place(f0, P_YARD + V(0, -2.5, 0), 0, "shock")
    PATRYK.arms_pose(f0, (0, -40, 0), (0, 40, 0), "CONSTANT")
    squeak_anim(f0, "shock")
    used.add(PATRYK)
    cam(f0, f0 + 6, V(0, 0.5, 4.9), V(0, 8, 4.9), V(0, 4.8, 4.9), V(0, 8, 4.9), lens=30, lens1=40)
    shake(f0 + 6, f1, V(0, 4.8, 4.9), 0.08)


def flash_poof(f0, f1, used, a, pos, facing, bname, fpress, fpoof, k, campos, tgt, extra=None):
    max_top(f0, 90.0)
    with_button(a, f0, pos, facing, bname, used, "grin")
    press(a, f0 + fpress, bname, f0)
    vanish(a, f0 + fpoof, k, pos, used)
    if extra:
        extra()
    cam(f0, f1, campos, tgt, campos + V(0, 1.0, -0.1), tgt, lens=30)


@shot
def flash_poof1(f0, f1, used):
    flash_poof(f0, f1, used, CROWD[12], V(-88, 10.5, 0.25), 0, "btn6", 4, 14, 2,
               V(-85, 3.2, 4.4), V(-88.4, 10.5, 3.2))


@shot
def flash_poof2(f0, f1, used):
    b = CROWD[14]

    def extra():
        b.place(f0, V(49.5, 10.5, 0.25), -40, "smile")
        b.face(f0 + 14, "shock")
        used.add(b)
    flash_poof(f0, f1, used, CROWD[13], V(44, 10.5, 0.25), 10, "btn7", 3, 12, 3,
               V(48, 2.8, 4.6), V(45.5, 10.5, 3.3), extra)


@shot
def button_extreme(f0, f1, used):
    max_top(f0, 90.0)
    bp = BTN["btn8"][0]
    key_loc(bp, f0, V(-44, 9.0, 0.25))
    key_rot(bp, f0, (0, 0, 0))
    used.add(bp)
    cam(f0, f1, V(-45.2, 5.0, 3.6), V(-44, 9, 2.85), V(-44.6, 7.0, 3.25), V(-44, 9, 2.85), lens=32, lens1=48)


@shot
def patryk_run(f0, f1, used):
    PATRYK.face(f0, "open")
    PATRYK.walk(f0, f1, V(58, -1.2, 0.3), V(70, -1.2, 0.3), swing=55, period=8)
    used.add(PATRYK)
    key_rot(PATRYK.neck, f0, (0, 0, 0))
    cam(f0, f1, V(73, -6, 3.8), V(60, -1.2, 3.6), V(78, -6.5, 3.8), V(69, -1.2, 3.6), lens=28)


def square_crowd(f0, used, n=16, face="smile"):
    picks = [3, 4, 6, 9, 15, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 18]
    for k, s_ in zip(picks[:n], [SQ_SPOTS[i] for i in (0, 2, 3, 5, 7, 9, 10, 12, 13, 14, 17, 19, 20, 22, 25, 27, 29, 30)]):
        a = CROWD[k]
        a.place(f0, V(*s_), R2.uniform(-10, 10), face)
        used.add(a)


@shot
def patryk_podium(f0, f1, used):
    square_crowd(f0, used)
    PATRYK.place(f0, V(100, -64.5, 0.8), 180, "open")
    PATRYK.talk(f0, f1, "shock")
    used.add(PATRYK)
    cam(f0, f1, V(100, -51, 5.6), V(100, -64.5, 5.0), V(100, -54.5, 5.6), V(100, -64.5, 5.2), lens=30)


@shot
def patryk_shout(f0, f1, used):
    PATRYK.place(f0, V(100, -64.5, 0.8), 180, "open")
    PATRYK.talk(f0, f1, "shock", "open", 4)
    PATRYK.arms_pose(f0, (-120, 0, -15), (-120, 0, 15), "CONSTANT")
    PATRYK.arms_pose(f0 + 10, (-150, 0, -15), (-150, 0, 15))
    PATRYK.arms_pose(f0 + 20, (-120, 0, -15), (-120, 0, 15))
    PATRYK.arms_pose(f0 + 30, (-150, 0, -15), (-150, 0, 15))
    PATRYK.arms_pose(f0 + 40, (-120, 0, -15), (-120, 0, 15))
    used.add(PATRYK)
    cam(f0, f1, V(101.2, -59.8, 6.3), V(100, -64.5, 5.6), V(100.8, -60.8, 6.1), V(100, -64.5, 5.7), lens=32)


@shot
def crowd_poof(f0, f1, used):
    square_crowd(f0, used, 14, "grin")
    for k in range(14):
        a = CROWD[[3, 4, 6, 9, 15, 17, 19, 20, 21, 22, 23, 24, 25, 26][k]]
        a.bob(f0 + k % 4, f1, 0.18, 8)
    front = [(CROWD[29], V(90.5, -50.2, 0.3)), (CROWD[0], V(97.0, -50.2, 0.3)),
             (CROWD[1], V(103.0, -50.2, 0.3)), (CROWD[18], V(109.5, -50.2, 0.3))]
    for k, (a, pos) in enumerate(front):
        with_button(a, f0, pos, 0, f"btn{k}", used, "grin")
        a.bob(f0, f0 + 6, 0.15, 6)
        press(a, f0 + 4 + k * 2, f"btn{k}", f0)
    for k, i in enumerate((1, 2, 0, 3)):
        a, pos = front[i]
        vanish(a, f0 + 8 + k * 6, k, pos, used)
    cam(f0, f1, V(100, -61, 6.8), V(100, -45, 4.2), V(100, -59.5, 6.3), V(100, -45, 4.4), lens=25)


@shot
def empty_square(f0, f1, used):
    PATRYK.place(f0, V(100, -48, 0.3), 30, "sad")
    used.add(PATRYK)
    for k in range(12):
        s_ = SQ_SPOTS[(k * 5) % len(SQ_SPOTS)]
        bp = BTN[f"btn{k}"][0]
        key_loc(bp, f0, V(s_[0] + 1, s_[1] - 1.2, 0.3))
        key_rot(bp, f0, (0, 0, R2.uniform(-0.4, 0.4)))
        used.add(bp)
    cam(f0, f1, V(120, -28, 17), V(100, -52, 0), V(117, -30, 15), V(100, -51, 0), lens=24)


@shot
def empty_aerial(f0, f1, used):
    street(f0, used)
    max_top(f0, 90.0)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])
    cam(f0, f1, V(-30, -150, 115), V(20, 0, 0), V(-15, -140, 108), V(22, 4, 0), lens=30, interp="LINEAR")


def mtn(f0, used):
    max_top(f0, 90.0)
    key_loc(PROPS["moneymtn"], f0, MTN)
    used.add(PROPS["moneymtn"])


TOPZ = MTN.z + MTN_TOP
M_TOP = V(MTN.x, MTN.y, TOPZ)


@shot
def two_shot(f0, f1, used):
    mtn(f0, used)
    with_button(MAXB, f0, M_TOP, -20, "mbutton", used, "grin")
    PATRYK.place(f0, V(21.5, 5.5, 0.25), 35, "neutral")
    used.add(PATRYK)
    cam(f0, f1, V(19, -6.5, 4.6), V(24.5, 8, 5.0), V(19.6, -5.5, 4.6), V(24.5, 8, 5.0), lens=26)


@shot
def money_mountain(f0, f1, used):
    mtn(f0, used)
    with_button(MAXB, f0, M_TOP, -10, "mbutton", used, "grin")
    MAXB.cheer(f0, f1 - 10)
    MAXB.rest(f1 - 9)
    cam(f0, f1, V(21.5, 0.5, 2.0), V(27, 10.8, 7.5), V(23.5, 0.0, 2.6), V(27, 10.8, 7.0), lens=22)


@shot
def max_reach(f0, f1, used):
    mtn(f0, used)
    with_button(MAXB, f0, M_TOP, -10, "mbutton", used, "grin")
    MAXB.arms_pose(f0, (0, 0, 0), (-70, 0, 8), "CONSTANT")
    MAXB.arms_pose(f0 + 14, (0, 0, 0), (-84, 0, 8))
    cam(f0, f1, V(24.0, 5.6, TOPZ + 4.6), V(26.2, 9.6, TOPZ + 3.3), V(24.4, 6.4, TOPZ + 4.4),
        V(26.2, 9.6, TOPZ + 3.2), lens=32)


@shot
def patryk_no(f0, f1, used):
    mtn(f0, used)
    PATRYK.place(f0, V(21.5, 5.0, 0.25), 25, "shock")
    PATRYK.arms_pose(f0, (-70, 0, -10), (-70, 0, 10), "CONSTANT")
    key_rot(PATRYK.neck, f0, (math.radians(-14), 0, 0))
    squeak_anim(f0, "shock")
    used.add(PATRYK)
    cam(f0, f1, V(23.4, 1.2, 4.2), V(21.5, 5.0, 4.9), V(23.1, 2.0, 4.3), V(21.5, 5.0, 4.9), lens=32)


@shot
def patryk_beg(f0, f1, used):
    mtn(f0, used)
    PATRYK.place(f0, V(21.5, 5.0, 0.25), 25, "sad")
    PATRYK.talk(f0 + 4, f0 + 30, "sad", "open")
    PATRYK.arms_pose(f0, (-80, 0, -10), (-80, 0, 10), "CONSTANT")
    PATRYK.arms_pose(f0 + 12, (-95, 0, -10), (-95, 0, 10))
    PATRYK.arms_pose(f0 + 24, (-80, 0, -10), (-80, 0, 10))
    used.add(PATRYK)
    cam(f0, f1, V(22.3, 1.6, 4.9), V(21.4, 5.0, 4.7), V(22.0, 2.4, 4.9), V(21.4, 5.0, 4.7), lens=34)


@shot
def max_smile(f0, f1, used):
    mtn(f0, used)
    with_button(MAXB, f0, M_TOP, -10, "mbutton", used, "neutral")
    MAXB.face(f0 + 10, "smirk")
    MAXB.arms_pose(f0, (0, 0, 0), (-84, 0, 8), "CONSTANT")
    h = M_TOP + V(0, 0, 4.7)
    cam(f0, f1, h + V(-1.8, -4.4, 0.2), h, h + V(-1.4, -3.4, 0.1), h, lens=36)


@shot
def press_close(f0, f1, used):
    mtn(f0, used)
    bp = with_button(MAXB, f0, M_TOP, -10, "mbutton", used, "smirk")
    press(MAXB, f0 + 10, "mbutton", f0)
    d = M_TOP + rotz(STAND_OFF, -10) + V(0, 0, 2.7)
    cam(f0, f1, d + V(-1.9, -2.6, 1.1), d + V(0, 0, 0.3), d + V(-1.6, -2.2, 0.9), d + V(0, 0, 0.3), lens=30)


@shot
def max_poof(f0, f1, used):
    mtn(f0, used)
    with_button(MAXB, f0, M_TOP, -10, "mbutton", used, "smirk")
    MAXB.arms_pose(f0, (0, 0, 0), (-80, 0, 8), "CONSTANT")
    vanish(MAXB, f0 + 6, 4, M_TOP, used)
    PATRYK.place(f0, V(21.5, 5.0, 0.25), 25, "shock")
    used.add(PATRYK)
    cam(f0, f1, V(18.5, -4.5, 4.4), V(25, 9.5, 5.6), V(18.8, -4.0, 4.4), V(25, 9.5, 5.6), lens=26)
    shake(f0 + 6, f0 + 18, V(18.5, -4.2, 4.4), 0.15)


@shot
def patryk_alone(f0, f1, used):
    mtn(f0, used)
    bp = BTN["mbutton"][0]
    key_loc(bp, f0, M_TOP + rotz(STAND_OFF, -10))
    key_rot(bp, f0, (0, 0, math.radians(-10)))
    used.add(bp)
    PATRYK.place(f0, V(21.5, 5.0, 0.25), 15, "shock")
    squeak_anim(f0, "sad")
    used.add(PATRYK)
    cam(f0, f1, V(21.0, 1.5, 4.7), V(21.5, 5.0, 4.4), V(19.5, -3.5, 5.6), V(21.5, 5.0, 4.0), lens=32, lens1=28)


@shot
def final_aerial(f0, f1, used):
    street(f0, used)
    mtn(f0, used)
    PATRYK.place(f0, V(21.5, 5.0, 0.25), 15, "sad")
    used.add(PATRYK)
    cam(f0, f1, V(18, -8, 10), V(21.5, 5, 2), V(4, -60, 58), V(16, 6, 0), lens=26, interp="LINEAR")


@shot
def gold_reveal(f0, f1, used):
    mtn(f0, used)
    bp = with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    _, red, gold = BTN["pbutton"]
    fg = f0 + 6
    key(red, "hide_render", f0, False)
    key(gold, "hide_render", f0, True)
    key(red, "hide_render", fg, True)
    key(gold, "hide_render", fg, False)
    PATRYK.face(fg + 6, "shock")
    sp = PROPS["sparkle"]
    key_loc(sp, f0, P_YARD + STAND_OFF)
    used.add(sp)
    for j, s_ in enumerate(SPARKS):
        key_scale(s_, fg - 1, 0.01, "CONSTANT")
        key_scale(s_, fg + 2 + j % 3, 1.3, "BEZIER")
        key_scale(s_, fg + 20 + j % 4, 0.7, "BEZIER")
        key_scale(s_, f1, 1.0, "CONSTANT")
    d = P_YARD + STAND_OFF + V(0, 0, 2.7)
    cam(f0, f1, d + V(1.2, -5.4, 1.6), d + V(0.4, 0, 0.4), d + V(0.9, -4.2, 1.2), d + V(0.3, 0, 0.3), lens=30, lens1=34)


@shot
def gold_message(f0, f1, used):
    mtn(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "shock")
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", f0, True)
    key(gold, "hide_render", f0, False)
    sp = PROPS["sparkle"]
    key_loc(sp, f0, P_YARD + STAND_OFF)
    used.add(sp)
    for s_ in SPARKS:
        key_scale(s_, f0, 1.0, "CONSTANT")
    d = P_YARD + STAND_OFF + V(0, 0, 2.7)
    cam(f0, f1, d + V(-2.4, -2.6, 1.6), d + V(0, 0, 0.6), d + V(-0.6, -3.4, 1.4), d + V(0, 0, 0.6), lens=28)


@shot
def patryk_hope(f0, f1, used):
    mtn(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    PATRYK.face(f0 + 18, "smile")
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", f0, True)
    key(gold, "hide_render", f0, False)
    h = P_YARD + V(0, 0, 4.7)
    cam(f0, f1, h + V(0.5, -4.6, 0.0), h, h + V(0.4, -3.8, 0.0), h, lens=34)


@shot
def money_everywhere(f0, f1, used):
    street(f0, used)
    mtn(f0, used)
    cam(f0, f1, V(-118, 1.5, 3.6), V(-114, 10.3, 1.0), V(-96, 1.5, 3.6), V(-92, 10.3, 1.0), lens=22, interp="LINEAR")


@shot
def patryk_camera(f0, f1, used):
    mtn(f0, used)
    street(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", f0, True)
    key(gold, "hide_render", f0, False)
    PATRYK.arms_pose(f0, (0, 0, 0), (-70, 0, 8), "CONSTANT")
    PATRYK.arms_pose(f0 + 20, (0, 0, 0), (-80, 0, 8))
    PATRYK.face(f0 + 26, "smirk")
    sp = PROPS["sparkle"]
    key_loc(sp, f0, P_YARD + STAND_OFF)
    used.add(sp)
    for s_ in SPARKS:
        key_scale(s_, f0, 0.8, "CONSTANT")
    cam(f0, f1, V(-0.6, 3.5, 4.8), V(-0.4, 10.5, 3.9), V(-0.5, 5.0, 4.7), V(-0.4, 10.5, 4.0), lens=30)


@shot
def patryk_squeak_podium(f0, f1, used):
    PATRYK.place(f0, V(100, -64.5, 0.8), 180, "open")
    PATRYK.arms_pose(f0, (-150, 0, -15), (-150, 0, 15), "CONSTANT")
    squeak_anim(f0, "shock")
    used.add(PATRYK)
    h = V(100, -64.5, 5.9)
    cam(f0, f1, h + V(0.6, 3.6, 0.1), h, h + V(0.4, 2.9, 0.1), h, lens=32)


@shot
def patryk_wave(f0, f1, used):
    mtn(f0, used)
    street(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "grin")
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", f0, True)
    key(gold, "hide_render", f0, False)
    squeak_anim(f0, "grin")
    PATRYK.wave(f0 + 2, f1, 10)
    sp = PROPS["sparkle"]
    key_loc(sp, f0, P_YARD + STAND_OFF)
    used.add(sp)
    for s_ in SPARKS:
        key_scale(s_, f0, 0.8, "CONSTANT")
    h = P_YARD + V(0, 0, 4.4)
    cam(f0, f1, h + V(0.3, -6.2, 0.2), h, h + V(0.2, -7.2, 0.4), h, lens=30)
