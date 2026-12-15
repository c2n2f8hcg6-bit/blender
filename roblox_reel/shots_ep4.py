"""Episode 4, "Locked In": the whole town parties every night, Leo trains on his court ("HUSS!").

Runs inside build_scene.py (story "shots_module"), so every helper there (key, cam, Actor, PROPS, shot,
set_night, ...) is in scope. Own random generator, so the shared town stays as in episode 1.
"""
R4 = random.Random(4044)
ALL_FACES = list(FACES)
EP_NIGHT = set()
EP_FLIP = set()


def rotz(v, deg):
    a = math.radians(deg)
    return V(v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


def at_(pos, facing, off):
    """World point `off` (actor-local: -Y is forward, -X is the right hand) from an actor."""
    return V(pos[0], pos[1], 0) + rotz(off, facing)


def torus(name, loc, R, r, material, parent=None, rot=(0, 0, 0), seg=24, rseg=8, arc=1.0):
    verts, faces = [], []
    n = seg + (0 if arc >= 1.0 else 1)
    for i in range(n):
        a = i / seg * math.tau * arc
        for j in range(rseg):
            b = j / rseg * math.tau
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    rows = seg if arc >= 1.0 else seg
    for i in range(rows):
        i2 = (i + 1) % n
        for j in range(rseg):
            j2 = (j + 1) % rseg
            faces.append((i * rseg + j, i2 * rseg + j, i2 * rseg + j2, i * rseg + j2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, rot
    me.materials.append(material)
    if parent:
        o.parent = parent
    return o


def see_through(rgb, alpha, emit=0.0):
    m = bpy.data.materials.new(f"glassy{len(bpy.data.materials)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.1
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.surface_render_method = "BLENDED"
    return m


def point_light(name, loc, energy, color, radius=0.5):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size, d.use_shadow = energy, color, radius, False
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    return d, o


# ----------------------------------------------------------------------------- cast
def headband(a):
    box(a.name + "_band", (1.4, 1.4, 0.24), (0, 0, 1.08), C["white"], a.neck, 0.08)


def jersey(num, col="white"):
    def fn(a):
        text(a.name + "_num", num, (0, -0.53, 3.15), 0.95, C[col], a.root, extrude=0.03)
        box(a.name + "_trim", (2.04, 1.04, 0.16), (0, 0, 3.92), C[col], a.root, 0.04)
    return fn


def scout_hat(a):
    prim("cyl", a.name + "_brim", (0, 0, 1.36), (1.05, 1.05, 0.08), C["black"], a.neck, seg=20)
    prim("cyl", a.name + "_crown", (0, 0, 1.72), (0.7, 0.7, 0.72), C["black"], a.neck, seg=20)
    prim("cyl", a.name + "_ribbon", (0, 0, 1.5), (0.72, 0.72, 0.16), C["red"], a.neck, seg=20)


def dark_shades(a):
    box(a.name + "_shades", (1.25, 0.12, 0.34), (0, -0.72, 0.8), C["black"], a.neck, 0.06)


def tie(a):
    box(a.name + "_shirt", (0.6, 0.06, 1.4), (0, -0.52, 3.3), C["white"], a.root, 0.02)
    box(a.name + "_tie", (0.24, 0.08, 1.2), (0, -0.56, 3.25), C["red"], a.root, 0.02)


LEO = Actor("Leo", "teal", "black", skin="skin2", hair="black", hair_style="spiky",
            extras=[headband, jersey("7")], faces=ALL_FACES)
MATE = Actor("Mate", "teal", "black", skin="skin", hair="brown", extras=[jersey("3")],
             faces=["smile", "shock", "open", "grin", "neutral"])
OPP1 = Actor("Opp1", "red", "white", skin="skin3", hair="black", extras=[jersey("9")],
             faces=["smirk", "shock", "sad", "open"])
OPP2 = Actor("Opp2", "red", "white", skin="skin", hair="yellow", hair_style="spiky", extras=[jersey("5")],
             faces=["smirk", "shock", "sad", "open"])
SCOUT = Actor("Scout", "black", "black", skin="skin", extras=[scout_hat, dark_shades, tie],
              faces=["smirk", "smile", "neutral", "open"])
FRIENDS = CROWD[:3]

# party hats on the whole crowd (hidden by day)
HATS = []
_hat_cols = [C[k] for k in ("pink", "yellow", "lime", "orange", "blue", "purple")]
for k, a in enumerate(CROWD):
    h = prim("cone", a.name + "_phat", (0.08, 0.05, 2.0), (0.5, 0.5, 1.15), _hat_cols[k % 6], a.neck,
             rot=(0.12, -0.1, 0), seg=14)
    prim("sphere", a.name + "_phatpom", (0, 0, 0.62), (0.3, 0.3, 0.3), C["white"], h, sub=1)
    HATS.append(h)


def hats(f, on):
    for h in HATS:
        key(h, "hide_render", f, not on)
        for c in h.children:
            key(c, "hide_render", f, not on)


# ----------------------------------------------------------------------------- props
BALL_MAT = mat(hexc("#e8762b"), rough=0.6)
p = prop("ball")
prim("sphere", "ball_body", (0, 0, 0), (0.42, 0.42, 0.42), BALL_MAT, p, sub=3, smooth=True)
torus("ball_seam1", (0, 0, 0), 0.425, 0.022, C["black"], p, seg=24, rseg=4)
torus("ball_seam2", (0, 0, 0), 0.425, 0.022, C["black"], p, rot=(math.radians(90), 0, 0), seg=24, rseg=4)
BALL = p

p = prop("contract")
box("ct_paper", (1.7, 0.06, 2.3), (0, 0, 0), C["cream"], p, 0.02)
text("ct_title", "CONTRACT", (0, -0.05, 0.8), 0.36, C["black"], p, extrude=0.01)
text("ct_amt", "$1,000,000", (0, -0.05, 0.15), 0.38, mat(hexc("#1f9a3a")), p, extrude=0.01)
for i in range(3):
    box(f"ct_line{i}", (1.2, 0.07, 0.05), (0, -0.04, -0.3 - i * 0.22), C["grey"], p, 0)
box("ct_sign", (0.9, 0.07, 0.05), (0.2, -0.04, -0.98), C["black"], p, 0)
CONTRACT = p

p = prop("autopad")
box("ap_paper", (1.3, 0.06, 1.6), (0, 0, 0), C["white"], p, 0.02)
text("ap_name", "Leo", (0, -0.05, 0.05), 0.62, C["red"], p, extrude=0.01, rot=(math.radians(90), 0.18, 0))
text("ap_star", "#7", (0.25, -0.05, -0.55), 0.3, C["blue"], p, extrude=0.01)
AUTOPAD = p
for k in range(2):
    p = prop(f"paper2_{k}")
    box(f"pp{k}_sheet", (1.2, 0.06, 1.5), (0, 0, 0), C["white"], p, 0.02)
    text(f"pp{k}_t", "SIGN?", (0, -0.05, 0.3), 0.32, C["navy"], p, extrude=0.01)

p = prop("marker")
box("mk_body", (0.16, 0.16, 0.75), (0, 0, 0), C["black"], p, 0.05)

# ----------------------------------------------------------------------------- Leo's court (on the old demo lot)
CC = V(-44, 17, 0)
COURT_Z = 0.13
RIM = V(-44, 21.75, 7.4)
COURT_FLOOR = mat(hexc("#3d5a8c"), rough=0.7)
box("Court", (15, 13, 0.12), (-44, 17, 0.06), COURT_FLOOR, bevel=0.02)
box("CourtPaint", (4.8, 5.4, 0.02), (-44, 20.8, 0.125), mat(hexc("#c0453b"), rough=0.7), bevel=0)
LINE = mat(hexc("#f4f4f4"), rough=0.6)
for (sx, sy, x, y) in ((15, 0.14, -44, 10.57), (15, 0.14, -44, 23.43), (0.14, 13, -51.43, 17), (0.14, 13, -36.57, 17),
                       (4.8, 0.12, -44, 18.1), (0.12, 5.4, -46.4, 20.8), (0.12, 5.4, -41.6, 20.8)):
    box(f"CourtLine{x}{y}{sx}", (sx, sy, 0.02), (x, y, 0.13), LINE, bevel=0)
torus("CourtFT", (-44, 18.1, 0.13), 1.75, 0.06, LINE, rot=(0, 0, math.radians(180)), seg=20, rseg=3, arc=0.5)
torus("Court3pt", (-44, 21.75, 0.13), 6.2, 0.07, LINE, rot=(0, 0, math.radians(180)), seg=30, rseg=3, arc=0.5)
# hoop (faces -Y, toward the street)
prim("cyl", "HoopPole", (-44, 23.9, 4.0), (0.22, 0.22, 8.0), C["grey"], seg=12)
box("HoopArm", (0.3, 1.6, 0.3), (-44, 23.2, 7.8), C["grey"], bevel=0.05)
box("Backboard", (3.6, 0.16, 2.4), (-44, 22.45, 8.3), C["white"], bevel=0.05)
box("BackboardSq", (1.3, 0.04, 1.0), (-44, 22.36, 7.95), mat(hexc("#d8382f"), emit=0.3), bevel=0)
box("BackboardSqIn", (1.1, 0.05, 0.82), (-44, 22.355, 7.95), C["white"], bevel=0)
RIM_MAT = mat(hexc("#ff6a1a"), rough=0.4, emit=0.4)
torus("Rim", RIM, 0.75, 0.06, RIM_MAT, seg=28, rseg=6)
box("RimBrace", (0.2, 0.9, 0.12), (-44, 22.15, 7.4), RIM_MAT, bevel=0.03)
NET_MAT = mat(hexc("#f2f2f2"), rough=0.8, emit=0.3)


def make_net(name, rim):
    """A net of strings under the rim (an empty at the rim; scale it for the swish)."""
    e = empty(name, rim)
    n = 12
    for i in range(n):
        a = i / n * math.tau
        top = V(math.cos(a) * 0.74, math.sin(a) * 0.74, -0.02)
        bot = V(math.cos(a + 0.35) * 0.46, math.sin(a + 0.35) * 0.46, -1.15)
        mid = (top + bot) / 2
        d = bot - top
        o = box(f"{name}_s{i}", (0.05, 0.05, d.length), mid, NET_MAT, e, 0)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = V(0, 0, 1).rotation_difference(d.normalized())
    for k, (r_, z_) in enumerate(((0.62, -0.45), (0.5, -0.85), (0.46, -1.15))):
        torus(f"{name}_r{k}", (0, 0, z_), r_, 0.025, NET_MAT, e, seg=16, rseg=3)
    return e


NET = make_net("Net", RIM)
# fence (back and sides)
FENCE = see_through(hexc("#b8c2cc"), 0.28)
for (sx, sy, x, y) in ((16, 0.05, -44, 24.6), (0.05, 14, -52, 17.6), (0.05, 14, -36, 17.6)):
    box(f"FenceMesh{x}{y}", (sx, sy, 5.0), (x, y, 2.5), FENCE, bevel=0)
for x in (-52, -48, -44, -40, -36):
    prim("cyl", f"FencePost{x}", (x, 24.6, 2.6), (0.1, 0.1, 5.2), C["grey"], seg=8)
for y in (10.6, 14.6, 18.6, 22.6):
    for x in (-52, -36):
        prim("cyl", f"FencePostS{x}{y}", (x, y, 2.6), (0.1, 0.1, 5.2), C["grey"], seg=8)
# court flood light
prim("cyl", "CourtLampPole", (-36.6, 23.8, 5.0), (0.16, 0.16, 10.0), C["black"], seg=10)
box("CourtLampArm", (2.2, 0.25, 0.25), (-37.6, 23.8, 9.9), C["black"], bevel=0.04)
box("CourtLampHead", (1.2, 0.8, 0.4), (-38.6, 23.4, 9.7), mat(hexc("#fff4d0"), emit=6.0), bevel=0.06)
COURT_L, COURT_LO = point_light("CourtLight", (-40.5, 18.5, 9.4), 2600, (1.0, 0.95, 0.85), 1.2)
COURT_F, COURT_FO = point_light("CourtFill", (-46, 9.5, 6.5), 500, (0.7, 0.8, 1.0), 2.0)
# a ball rack and a water bottle (detail)
box("BenchCourt", (3.2, 0.8, 0.6), (-49.5, 11.5, 0.9), C["wood"], bevel=0.05)
for bx in (-50.5, -48.5):
    box(f"BenchLeg{bx}", (0.2, 0.6, 0.6), (bx, 11.5, 0.3), C["darkwood"], bevel=0.02)
prim("cyl", "Bottle", (-48.9, 11.5, 1.55), (0.16, 0.16, 0.7), mat(hexc("#3ab4ff"), rough=0.2), seg=12)
prim("sphere", "SpareBall", (-50.3, 11.5, 1.62), (0.42, 0.42, 0.42), BALL_MAT, sub=2, smooth=True)

# ----------------------------------------------------------------------------- party street (north side, x -140..-80)
BULB_COLS = [mat(hexc(h), emit=5.0) for h in ("#ff4fa3", "#ffe14d", "#4fd8ff", "#8dff4f", "#ff8a1f", "#b77bff")]
_b = 0
for y, z0 in ((7.6, 6.6), (-7.6, 6.6)):
    for seg_ in range(3):
        x0 = -175 + seg_ * 30 + 30 * 0 + 60
        xa, xb = x0 - 30, x0
        for k in range(26):
            t = k / 25
            x = xa + (xb - xa) * t
            z = z0 - 1.3 * 4 * t * (1 - t)
            prim("sphere", f"Bulb{_b}", (x, y, z), (0.16, 0.16, 0.2), BULB_COLS[_b % 6], sub=1)
            _b += 1
for x in range(-140, -70, 12):
    for k in range(16):
        t = k / 15
        y = -7.6 + 15.2 * t
        z = 6.6 - 1.6 * 4 * t * (1 - t)
        prim("sphere", f"BulbX{_b}", (x, y, z), (0.16, 0.16, 0.2), BULB_COLS[_b % 6], sub=1)
        _b += 1
PARTY_LIGHTS = [point_light(f"Party{i}", loc, e, col, 1.0) for i, (loc, e, col) in enumerate((
    ((-92, 1, 6), 1300, (1.0, 0.3, 0.75)), ((-106, -2, 6), 1300, (0.3, 0.8, 1.0)),
    ((-120, 2, 6), 1300, (1.0, 0.85, 0.3)), ((-134, -1, 6), 1100, (0.6, 0.4, 1.0)),
    ((-88, 9, 4), 700, (0.3, 0.9, 1.0)), ((-110, 9, 4.5), 700, (1.0, 0.6, 0.3)), ((-128.5, 5.5, 6.5), 500, (1.0, 0.75, 0.55))))]

# pool party (lawn of house x=-88)
POOL = V(-88, 10.2, 0)
box("PoolRim", (9.6, 4.6, 0.36), (-88, 10.2, 0.18), C["white"], bevel=0.08)
box("PoolWater", (8.8, 3.8, 0.1), (-88, 10.2, 0.34), mat(hexc("#2fc8ff"), rough=0.05, emit=1.2), bevel=0.02)
torus("PoolRing1", (-90.2, 10.4, 0.46), 0.6, 0.2, mat(hexc("#ff4f9a"), rough=0.3), seg=18, rseg=8)
torus("PoolRing2", (-85.6, 9.8, 0.46), 0.55, 0.2, mat(hexc("#ffe14d"), rough=0.3), seg=18, rseg=8)
box("PoolFloat", (1.6, 0.8, 0.2), (-87.6, 11.2, 0.45), C["lime"], bevel=0.08)
# pizza party (lawn of house x=-110)
PIZZA = V(-110, 10.2, 0)
box("PzTable", (4.4, 2.2, 0.2), (-110, 10.2, 2.4), C["white"], bevel=0.05)
for tx in (-1.9, 1.9):
    for ty in (-0.8, 0.8):
        box(f"PzLeg{tx}{ty}", (0.18, 0.18, 2.3), (-110 + tx, 10.2 + ty, 1.15), C["grey"], bevel=0.03)
PZ = mat(hexc("#ffc04d"), rough=0.6)
for k, px in enumerate((-111, -109)):
    prim("cyl", f"Pizza{k}", (px, 10.2, 2.56), (0.85, 0.85, 0.1), PZ, seg=20)
    prim("cyl", f"PizzaCrust{k}", (px, 10.2, 2.55), (0.92, 0.92, 0.08), mat(hexc("#c97a2b")), seg=20)
    for j in range(6):
        a = j / 6 * math.tau + k
        prim("cyl", f"Pep{k}{j}", (px + math.cos(a) * 0.5, 10.2 + math.sin(a) * 0.5, 2.63), (0.16, 0.16, 0.03),
             C["red"], seg=10)
for k in range(3):
    box(f"PzBox{k}", (1.5, 1.5, 0.18), (-112.8 + k * 0.05, 9.8, 2.6 + k * 0.19), mat(hexc("#e9d2a8")), bevel=0.02)
# goldfish birthday (lawn of house x=-132)
GF = V(-132, 10.2, 0)
box("GfTable", (3.6, 2.0, 0.2), (-132, 10.2, 2.4), C["pink"], bevel=0.05)
for tx in (-1.5, 1.5):
    for ty in (-0.7, 0.7):
        box(f"GfLeg{tx}{ty}", (0.18, 0.18, 2.3), (-132 + tx, 10.2 + ty, 1.15), C["white"], bevel=0.03)
BOWL = prim("sphere", "Bowl", (-132.6, 10.2, 3.5), (1.02, 1.02, 0.96), see_through(hexc("#e6f8ff"), 0.06), sub=3,
             smooth=True)
BOWL_W = prim("cyl", "BowlWater", (-132.6, 10.2, 3.3), (0.9, 0.9, 0.72), see_through(hexc("#5cc4ff"), 0.12), seg=20)
for o_ in (BOWL, BOWL_W):              # glass must not shade the fish inside it
    o_.visible_shadow = False
    bsdf_ = o_.active_material.node_tree.nodes["Principled BSDF"]
    bsdf_.inputs["Roughness"].default_value = 0.2
    bsdf_.inputs["Specular IOR Level"].default_value = 0.08
FISH = empty("Fish", (-132.6, 10.2, 3.45))
FISH_M = mat(hexc("#ff6a00"), emit=0.5, rough=0.8)
prim("sphere", "FishBody", (0, 0, 0), (0.42, 0.23, 0.31), FISH_M, FISH, sub=2, smooth=True)
prim("cone", "FishTail", (0.5, 0, 0), (0.25, 0.08, 0.3), FISH_M, FISH, rot=(0, math.radians(-90), 0), seg=4)
prim("cone", "FishFin", (0.02, 0, 0.3), (0.16, 0.05, 0.16), FISH_M, FISH, seg=4)
for ey_ in (-1, 1):
    prim("sphere", f"FishEyeW{ey_}", (-0.25, 0.17 * ey_, 0.08), (0.09, 0.05, 0.09), C["white"], FISH, sub=1)
    prim("sphere", f"FishEye{ey_}", (-0.29, 0.2 * ey_, 0.08), (0.05, 0.03, 0.05), C["black"], FISH, sub=1)
prim("cone", "FishHat", (-0.08, 0, 0.44), (0.15, 0.15, 0.34), C["yellow"], FISH, seg=10)
prim("cyl", "GfCake", (-131.0, 10.0, 2.85), (0.55, 0.55, 0.7), C["white"], seg=16)
prim("cyl", "GfCakeTop", (-131.0, 10.0, 3.22), (0.57, 0.57, 0.08), C["pink"], seg=16)
prim("cyl", "GfCandle", (-131.0, 10.0, 3.55), (0.06, 0.06, 0.55), C["blue"], seg=8)
prim("sphere", "GfFlame", (-131.0, 10.0, 3.9), (0.08, 0.08, 0.13), mat(hexc("#ffd23a"), emit=8), sub=1)
for px in (-134.6, -129.4):
    prim("cyl", f"GfPost{px}", (px, 11.6, 2.8), (0.1, 0.1, 5.6), C["white"], seg=8)
box("GfBanner", (5.4, 0.12, 1.1), (-132, 11.6, 5.1), C["yellow"], bevel=0.05)
text("GfBannerT", "HAPPY BDAY GOLDIE!", (-132, 11.52, 5.1), 0.55, C["red"], extrude=0.02)
for k, (bx, bz, col) in enumerate(((-135, 6.2, "red"), (-134.4, 6.8, "blue"), (-129.2, 6.4, "pink"),
                                    (-128.6, 7.0, "yellow"), (-90.6, 6.0, "lime"), (-85.0, 6.4, "pink"),
                                    (-113.2, 6.1, "blue"), (-106.8, 6.5, "orange"))):
    prim("sphere", f"PBalloon{k}", (bx, 12.0, bz), (0.6, 0.6, 0.75), C[col], sub=2, smooth=True)
    prim("cyl", f"PBalloonS{k}", (bx, 12.0, bz / 2 - 0.3), (0.02, 0.02, bz - 0.8), C["white"], seg=4)

# ----------------------------------------------------------------------------- championship court (square, by day)
AC = V(100, -54, 0)
AZ = 0.43
ARIM = V(100, -62.85, 7.4)
box("ArenaFloor", (26, 20, 0.12), (100, -54, 0.37), mat(hexc("#e0a560"), rough=0.5), bevel=0.02)
for (sx, sy, x, y) in ((26, 0.16, 100, -63.92), (26, 0.16, 100, -44.08), (0.16, 20, 87.08, -54),
                       (0.16, 20, 112.92, -54), (5.0, 0.14, 100, -57.8)):
    box(f"ALine{x}{y}{sx}", (sx, sy, 0.02), (x, y, 0.44), LINE, bevel=0)
box("APaint", (5.0, 6.0, 0.02), (100, -60.9, 0.435), mat(hexc("#2f6fd0"), rough=0.6), bevel=0)
torus("A3pt", (100, -62.85, 0.44), 7.2, 0.08, LINE, seg=30, rseg=3, arc=0.5)
torus("ACenter", (100, -44.1, 0.44), 2.0, 0.08, LINE, rot=(0, 0, math.radians(180)), seg=20, rseg=3, arc=0.5)
prim("cyl", "AHoopPole", (100, -65.0, 4.0), (0.25, 0.25, 8.0), C["grey"], seg=12)
box("AHoopArm", (0.3, 1.6, 0.3), (100, -64.3, 7.8), C["grey"], bevel=0.05)
box("ABackboard", (3.6, 0.16, 2.4), (100, -63.55, 8.3), C["white"], bevel=0.05)
box("ABackboardSq", (1.3, 0.04, 1.0), (100, -63.45, 7.95), mat(hexc("#d8382f"), emit=0.3), bevel=0)
box("ABackboardSqIn", (1.1, 0.05, 0.82), (100, -63.445, 7.95), C["white"], bevel=0)
torus("ARim", ARIM, 0.75, 0.06, RIM_MAT, seg=28, rseg=6)
box("ARimBrace", (0.2, 0.9, 0.12), (100, -63.25, 7.4), RIM_MAT, bevel=0.03)
ANET = make_net("ANet", ARIM)
# bleachers on both long sides
BLEACH = mat(hexc("#9aa7b8"), rough=0.7)
BLEACH_SPOTS = {-1: [], 1: []}
for side in (-1, 1):
    for t in range(3):
        x = 100 + side * (14.6 + t * 1.6)
        box(f"Bleach{side}{t}", (1.6, 20, 0.8 * (t + 1)), (x, -54, 0.4 * (t + 1) + 0.3), BLEACH, bevel=0.04)
        for k in range(5):
            BLEACH_SPOTS[side].append(V(x, -62 + k * 4 + t * 0.8 + R4.uniform(-0.4, 0.4), 0.3 + 0.8 * (t + 1)))
# scoreboard in front of the hall banner
SB = mat(hexc("#15171c"), rough=0.5)
box("Scoreboard", (20, 0.6, 7.6), (100, -70.9, 12.8), SB, bevel=0.1)
box("ScoreboardRim", (20.6, 0.5, 8.2), (100, -71.0, 12.8), C["gold"], bevel=0.1)
_tr = (math.radians(90), 0, math.radians(180))
_ylw = mat(hexc("#ffe14d"), emit=3.0)
_red = mat(hexc("#ff3b30"), emit=3.5)
_wht = mat(hexc("#ffffff"), emit=1.5)
text("SB_home", "HOME", (106, -70.55, 15.4), 1.1, _wht, rot=_tr, extrude=0.03)
text("SB_away", "AWAY", (94, -70.55, 15.4), 1.1, _wht, rot=_tr, extrude=0.03)
SCORE_A = text("SB_scoreA", "48   49", (100, -70.55, 12.9), 3.0, _ylw, rot=_tr, extrude=0.05)
SCORE_B = text("SB_scoreB", "50   49", (100, -70.55, 12.9), 3.0, _ylw, rot=_tr, extrude=0.05)
text("SB_colon", ":", (100, -70.55, 13.1), 3.0, _ylw, rot=_tr, extrude=0.05)
CLOCK = text("SB_clock", "0:01", (100, -70.55, 10.0), 1.6, _red, rot=_tr, extrude=0.04)
CLOCK0 = text("SB_clock0", "0:00", (100, -70.55, 10.0), 1.6, _red, rot=_tr, extrude=0.04)
text("SB_title", "CHAMPIONSHIP", (100, -70.55, 16.95), 0.9, _ylw, rot=_tr, extrude=0.03)
SQUARE_HIDE = ["Podium", "PodiumTop", "Mic", "MicHead", "Stage"]

# confetti over the arena / street: reuse episode 1's confetti prop
for c_ in CONFETTI:
    c_.location.z -= 6


# ----------------------------------------------------------------------------- state
GLASS_B = C["glass"].node_tree.nodes["Principled BSDF"]
GLASS_B.inputs["Emission Color"].default_value = (*hexc("#ffcf73"), 1)
EXPO_DAY, EXPO_NIGHT = 0.15, 0.55


def night_state(f):
    set_night(f)
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 1.4)
    key(SC.view_settings, "exposure", f, EXPO_NIGHT)
    key_loc(NIGHT_LAMP, f, (-3, 8, 7))
    hats(f, True)


def day_state(f):
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 0.0)
    key(SC.view_settings, "exposure", f, EXPO_DAY)
    hats(f, False)


def EP_INIT():
    max_top(1, 9.0)
    key_scale(DEMO, 1, 0.01)
    for n in SQUARE_HIDE:
        key(bpy.data.objects[n], "hide_render", 1, True)
    key(SCORE_A, "hide_render", 1, False)
    key(SCORE_B, "hide_render", 1, True)
    key(CLOCK, "hide_render", 1, False)
    key(CLOCK0, "hide_render", 1, True)
    hats(1, True)


def scene(night=True, flip=False):
    def deco(fn):
        def wrapped(f0, f1, used):
            if night:
                night_state(f0)
            else:
                day_state(f0)
            won = fn.__name__ in ("e4_win_cheer", "e4_friends_beg", "e4_autograph")
            key(SCORE_A, "hide_render", f0, won)
            key(SCORE_B, "hide_render", f0, not won)
            key(CLOCK, "hide_render", f0, won)
            key(CLOCK0, "hide_render", f0, not won)
            key_rot(FISH, f0, (0, 0, 0))
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        if night:
            EP_NIGHT.add(fn.__name__)
        if flip:
            EP_FLIP.add(fn.__name__)
        return shot(wrapped)
    return deco


# ----------------------------------------------------------------------------- animation helpers
HAND_R = V(-1.5, -1.25, 2.35)        # right hand, arm angled forward (actor local)


def dribble(a, f0, f1, pos, facing, used, period=10, cross=False, z0=COURT_Z):
    """Ball bounces between the hand and the floor; `cross` swaps hands every bounce."""
    used.add(BALL)
    f, k = f0, 0
    while f <= f1:
        side = (-1 if k % 2 == 0 else 1) if cross else -1
        top = at_(pos, facing, V(1.5 * side, -1.3, 2.3))
        if cross:
            low = at_(pos, facing, V(0, -1.6, 0.42))
        else:
            low = at_(pos, facing, V(-1.5, -1.45, 0.42))
        top.z += z0
        low.z += z0
        key_loc(BALL, f, top, "BEZIER")
        key_loc(BALL, f + period // 2, low, "LINEAR")
        arm = "R" if side < 0 else "L"
        other = "L" if arm == "R" else "R"
        key_rot(a.arms[arm], f, (math.radians(-42), 0, 0), "BEZIER")
        key_rot(a.arms[arm], f + period // 2, (math.radians(-22), 0, 0), "BEZIER")
        key_rot(a.arms[other], f, (math.radians(-10), 0, 0), "BEZIER")
        key_rot(BALL, f, (0, 0, 0), "LINEAR")
        key_rot(BALL, f + period // 2, (math.radians(-160), 0, 0), "LINEAR")
        f += period
        k += 1
    # knees soft + low stance
    r = V(*pos)
    r.z = z0
    a.bob(f0, f1, 0.1, period)


def shoot(a, f, pos, facing, rim, used, flight=24, gather=8, z0=COURT_Z, make=True, jump=0.9):
    """Gather overhead, jump, release at f; the ball arcs into the rim and drops through the net."""
    used.add(BALL)
    root = V(*pos)
    root.z = z0
    a.arms_pose(f - gather, (-60, 0, 0), (-60, 0, 0), "BEZIER")
    a.arms_pose(f - 2, (-165, 0, -8), (-160, 0, 8), "BEZIER")
    a.arms_pose(f + 3, (-178, 0, -4), (-176, 0, 4), "BEZIER")
    a.arms_pose(f + 14, (-150, 0, 0), (-150, 0, 0), "BEZIER")
    key_loc(a.root, f - gather, root, "BEZIER")
    key_loc(a.root, f - 3, root + V(0, 0, -0.15), "BEZIER")
    key_loc(a.root, f + 3, root + V(0, 0, jump), "BEZIER")
    key_loc(a.root, f + 12, root, "CONSTANT")
    start = at_(pos, facing, V(0, -0.7, 6.1))
    start.z += z0
    held = at_(pos, facing, V(0, -1.2, 3.3))
    held.z += z0
    key_loc(BALL, f - gather, held, "BEZIER")
    key_loc(BALL, f - 2, start + V(0, 0, -0.3), "BEZIER")
    tgt = V(*rim) + V(0, 0, 0.25)
    apex = max(start.z, tgt.z) + 3.2
    p0 = start + V(0, 0, jump)
    for i in range(flight + 1):
        t = i / flight
        x = p0.x + (tgt.x - p0.x) * t
        y = p0.y + (tgt.y - p0.y) * t
        # parabola through p0, apex, tgt
        z = (1 - t) * (1 - t) * p0.z + 2 * (1 - t) * t * (2 * apex - (p0.z + tgt.z) / 2) + t * t * tgt.z
        key_loc(BALL, f + i, V(x, y, z), "LINEAR")
        key_rot(BALL, f + i, (math.radians(-28 * i), 0, 0), "LINEAR")
    fe = f + flight
    if make:
        floor = V(rim[0], rim[1] - 0.2, z0 + 0.42)
        key_loc(BALL, fe + 6, V(*rim) + V(0, 0, -1.1), "LINEAR")
        key_loc(BALL, fe + 13, floor, "BEZIER")
        key_loc(BALL, fe + 19, floor + V(0, -0.5, 1.3), "BEZIER")
        key_loc(BALL, fe + 25, floor + V(0, -0.9, 0), "CONSTANT")
    return fe


def swish(net, fe):
    key_scale(net, fe, (1, 1, 1), "BEZIER")
    key_scale(net, fe + 4, (0.88, 0.88, 1.32), "BEZIER")
    key_scale(net, fe + 10, (1.03, 1.03, 0.92), "BEZIER")
    key_scale(net, fe + 16, (1, 1, 1), "CONSTANT")


def huss_mouth(a, f0, base="smirk"):
    """Mouth opens on every HUSS of the call (two quick triplets)."""
    for dt in (0, 7, 13, 30, 37, 43):
        a.face(f0 + dt, "open")
        a.face(f0 + dt + 4, base)


HUSS_HITS = (1, 7, 13, 29, 36, 42)     # frames (from the beat start) where each HUSS of the call lands
HUSS_CUT = 29                          # second triplet: jump-cut to a new angle, like the meme edit


def huss_cam(f0, f1, a, b, punch=1.22):
    """Two angles, hard cut on the second HUSS triplet, a snap zoom on every HUSS."""
    fc = f0 + HUSS_CUT
    cam(f0, fc - 1, *a[:4], lens=a[4])
    cam(fc, f1, *b[:4], lens=b[4])
    for dt in HUSS_HITS:
        f = f0 + dt
        L = a[4] if f < fc else b[4]
        if f - 1 > f0 and f - 1 != fc - 1:
            key(cam_data, "lens", f - 1, L, "CONSTANT")
        key(cam_data, "lens", f, L * punch, "BEZIER")
        key(cam_data, "lens", f + 5, L, "CONSTANT" if f + 5 == fc - 1 else "BEZIER")
    key(cam_data, "lens", fc - 1, a[4], "CONSTANT")
    key(cam_data, "lens", f1, b[4], "CONSTANT")


def dance(a, f0, f1, k=0, used=None):
    period = 12 + (k % 3) * 2
    ph = (k * 5) % period
    a.bob(f0 + ph, f1, 0.28, period)
    f, s = f0 + ph, 1
    style = k % 3
    while f <= f1:
        if style == 0:
            a.arms_pose(f, (-170 + 20 * s, 0, 0), (-170 - 20 * s, 0, 0))
        elif style == 1:
            a.arms_pose(f, (-90, 0, -40 * s), (-30, 0, 40 * s))
        else:
            a.arms_pose(f, (0, 0, -60 - 30 * s), (0, 0, 60 + 30 * s))
        key_rot(a.root, f, (0, 0, math.radians(a._face0 + 18 * s)), "BEZIER")
        f += period // 2
        s = -s


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    a._face0 = facing
    used.add(a)


def street_dancers(f0, f1, used, xs=(-112, -84), n=16, faces=("grin", "smile", "open"), ys=(-4.0, 4.0)):
    out = []
    rr = random.Random(int(xs[0] * 7) + n)
    for k in range(n):
        a = CROWD[3 + k]
        pos = V(rr.uniform(*xs), rr.uniform(*ys), 0.1)
        place(a, f0, pos, rr.uniform(-40, 40), faces[k % len(faces)], used)
        dance(a, f0, f1, k)
        out.append((a, pos))
    return out


def confetti_fall(f0, f1, loc, used, drop=10):
    pr = PROPS["confetti"]
    key_loc(pr, f0, V(*loc) + V(0, 0, 4), "LINEAR")
    key_loc(pr, f1, V(*loc) + V(0, 0, 4 - drop), "CONSTANT")
    used.add(pr)


def leo_on_court(f0, used, pos=V(-44, 15.5, COURT_Z), facing=0, face="smirk"):
    place(LEO, f0, pos, facing, face, used)
    return pos


def fish_swim(f0, f1):
    key_rot(FISH, f0, (0, 0, 0), "LINEAR")
    key_rot(FISH, f1, (0, 0, math.radians(300)), "CONSTANT")


# ----------------------------------------------------------------------------- shots: the party
@scene()
def e4_town_dive(f0, f1, used):
    street_dancers(f0, f1, used, xs=(-122, -86), n=18)
    for k, (pos, f_) in enumerate(((V(-90.5, 10.2, 0.4), "grin"), (V(-86, 8.4, 0.3), "open"))):
        place(CROWD[22 + k], f0, pos, 10, f_, used)
        CROWD[22 + k].cheer(f0, f1, 12)
    cam(f0, f1, V(-48, -62, 46), V(-104, 2, 0), V(-95, -8, 8.5), V(-104, 3, 3.5), lens=24, lens1=30)


@scene()
def e4_street_party(f0, f1, used):
    street_dancers(f0, f1, used, xs=(-112, -94), n=16, ys=(0.5, 4.5))
    confetti_fall(f0, f1, V(-103, 0, -6), used)
    cam(f0, f1, V(-97.0, -6.4, 6.2), V(-104, 2.5, 2.8), V(-100.0, -5.4, 5.4), V(-104, 2.5, 3.0), lens=26)


@scene()
def e4_pool(f0, f1, used):
    a, b, c, d = CROWD[22], CROWD[23], CROWD[24], CROWD[25]
    place(a, f0, V(-92.6, 8.2, 0.36), 20, "grin", used)
    place(b, f0, V(-83.4, 8.2, 0.36), -25, "open", used)
    place(c, f0, V(-88.6, 10.4, -1.5), 0, "grin", used)        # standing in the water
    place(d, f0, V(-86.0, 12.9, 0.36), 0, "shock", used)       # jumps in
    a.cheer(f0, f1, 12)
    b.cheer(f0 + 4, f1, 14)
    c.arms_pose(f0, (-150, 0, 0), (-150, 0, 0), "CONSTANT")
    key_loc(d.root, f0 + 8, V(-86.0, 12.9, 0.36), "BEZIER")
    key_loc(d.root, f0 + 20, V(-86.4, 11.6, 3.0), "BEZIER")
    key_loc(d.root, f0 + 32, V(-86.6, 10.6, -2.2), "CONSTANT")
    d.arms_pose(f0 + 10, (-175, 0, 0), (-175, 0, 0))
    d.face(f0 + 14, "grin")
    cam(f0, f1, V(-91.0, -2.4, 6.4), V(-88, 10.4, 1.6), V(-90.6, -0.6, 5.6), V(-88, 10.4, 1.8), lens=28)


@scene()
def e4_pizza(f0, f1, used):
    for k, (dx, fac, fc) in enumerate(((-2.8, -70, "grin"), (2.8, 70, "open"), (0, 180, "grin"))):
        a = CROWD[26 + k]
        place(a, f0, V(-110 + dx, 10.2 + (1.9 if k == 2 else 0.2), 0.3), 0 if k == 2 else fac, fc, used)
        a.hold(f0)
        a.talk(f0 + 3 * k, f1, fc, "open", 5)
    cam(f0, f1, V(-107.6, 1.8, 5.6), V(-110, 10.4, 3.0), V(-108.6, 3.6, 5.0), V(-110, 10.4, 3.0), lens=28)


@scene()
def e4_goldfish(f0, f1, used):
    fish_swim(f0, f1)
    for k, (dx, fac) in enumerate(((-2.6, -60), (2.4, 60))):
        a = CROWD[29 - k]
        place(a, f0, V(-132 + dx, 10.6, 0.3), fac, "grin", used)
        a.cheer(f0 + 2 * k, f1, 12)
    cam(f0, f1, V(-131.7, 5.6, 4.5), V(-132.4, 10.3, 2.95), V(-132.0, 6.9, 4.2), V(-132.5, 10.3, 3.0), lens=30)


@scene()
def e4_leo_reveal(f0, f1, used):
    street_dancers(f0, f1, used, xs=(-96, -76), n=10)
    pos = leo_on_court(f0, used, V(-44, 16, COURT_Z), 0, "neutral")
    dribble(LEO, f0, f1, pos, 0, used)
    mid = f0 + int((f1 - f0) * 0.45)
    cam(f0, mid, V(-66, -5, 4.2), V(-90, 2, 3.0), V(-56, -1, 4.6), V(-62, 10, 3.2), lens=26)
    cam(mid, f1, V(-56, -1, 4.6), V(-62, 10, 3.2), V(-47.5, 6.4, 4.4), V(-44, 16.5, 3.4), lens=26, lens1=30)


@scene()
def e4_huss_dribble(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 16.5, COURT_Z), 8, "smirk")
    dribble(LEO, f0, f1, pos, 8, used, period=7)
    huss_mouth(LEO, f0)
    huss_cam(f0, f1, (V(-38.6, 8.8, 4.6), V(-44, 16.5, 3.4), V(-39.2, 9.6, 4.5), V(-44, 16.5, 3.5), 30),
             (V(-41.7, 10.2, 1.3), V(-44, 16.5, 3.6), V(-42.0, 10.9, 1.4), V(-44, 16.5, 3.7), 22))


@scene()
def e4_dancers_far(f0, f1, used):
    street_dancers(f0, f1, used, xs=(-100, -70), n=14)
    pos = leo_on_court(f0, used, V(-40.5, 14.5, COURT_Z), 120, "neutral")
    dribble(LEO, f0, f1, pos, 120, used)
    cam(f0, f1, V(-36.8, 18.6, 5.0), V(-70, 2, 2.6), V(-37.4, 18.0, 4.6), V(-74, 1, 2.6), lens=34)


@scene()
def e4_leo_shoot(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 13.4, COURT_Z), 180, "smirk")
    fe = shoot(LEO, f0 + 18, pos, 180, RIM, used, flight=26)
    swish(NET, fe)
    cam(f0, f1, V(-39.4, 21.2, 8.6), V(-44, 14.5, 4.2), V(-39.8, 20.6, 8.2), V(-44, 16.5, 4.6), lens=26)


@scene()
def e4_huss_cross(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 16, COURT_Z), -20, "smirk")
    dribble(LEO, f0, f1, pos, -20, used, period=8, cross=True)
    huss_mouth(LEO, f0)
    huss_cam(f0, f1, (V(-37.2, 10.4, 4.0), V(-44, 16, 3.4), V(-37.9, 10.9, 4.1), V(-44, 16, 3.5), 26),
             (V(-45.8, 10.0, 1.3), V(-44, 16, 3.6), V(-45.6, 10.7, 1.4), V(-44, 16, 3.7), 22))


@scene()
def e4_friends_fence(f0, f1, used):
    for k, a in enumerate(FRIENDS):
        place(a, f0, V(-46.2 + k * 2.3, 9.3, 0.27), 180 + (k - 1) * 12, "grin", used)
        a.arms_pose(f0, (-20, 0, -20), (-20, 0, 20), "CONSTANT")
        a.nod(f0 + k * 3, f1, 10, 10)
        a.talk(f0 + k * 2, f1, "grin", "open", 5)
    street_dancers(f0, f1, used, xs=(-60, -30), n=6)
    pos = leo_on_court(f0, used, V(-44, 18.2, COURT_Z), 180, "neutral")
    dribble(LEO, f0, f1, pos, 180, used)
    cam(f0, f1, V(-44.6, 15.8, 4.8), V(-44, 9.3, 4.2), V(-44.4, 14.6, 4.6), V(-44, 9.3, 4.4), lens=28)


@scene()
def e4_friend_point(f0, f1, used):
    a = FRIENDS[0]
    place(a, f0, V(-45.2, 9.3, 0.27), 180 + 8, "grin", used)
    a.arms_pose(f0, (-20, 0, -20), (-95, 0, 6))
    a.arms_pose(f0 + 8, (-20, 0, -20), (-95, 0, 6), "CONSTANT")
    a.talk(f0, f1, "grin", "open", 4)
    a.nod(f0, f1, 9, 8)
    b = FRIENDS[1]
    place(b, f0, V(-43.0, 9.5, 0.27), 200, "grin", used)
    b.arms_pose(f0, (-30, 0, -30), (-30, 0, 30), "CONSTANT")
    b.nod(f0 + 3, f1, 12, 8)
    cam(f0, f1, V(-45.8, 13.6, 4.7), V(-45.0, 9.3, 4.6), V(-45.7, 12.4, 4.7), V(-45.0, 9.3, 4.7), lens=30)


@scene()
def e4_leo_ignore(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 16.4, COURT_Z), 180, "neutral")
    dribble(LEO, f0, f1 - 20, pos, 180, used)
    fe = shoot(LEO, f1 - 16, pos, 180, RIM, used, flight=22)
    for k, a in enumerate(FRIENDS):
        place(a, f0, V(-46.2 + k * 2.3, 9.3, 0.27), 180, "open", used)
        a.talk(f0, f1, "grin", "open", 5)
    cam(f0, f1, V(-43.0, 21.0, 5.4), V(-44, 16.4, 4.6), V(-43.2, 20.4, 5.2), V(-44, 15.0, 4.4), lens=30)


@scene()
def e4_huss_swish(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44.5, 13.2, COURT_Z), 180, "smirk")
    huss_mouth(LEO, f0)
    fe = shoot(LEO, f0 + 14, pos, 180, RIM, used, flight=24)
    swish(NET, fe)
    huss_cam(f0, f1, (V(-41.2, 19.2, 6.2), V(-44.5, 13.2, 5.2), V(-41.8, 19.6, 6.8), V(-44.3, 15, 6.0), 28),
             (V(-42.4, 17.6, 4.6), V(-44, 21.6, 7.2), V(-42.6, 18.0, 4.8), V(-44, 21.7, 7.1), 30))


@scene()
def e4_day1(f0, f1, used):
    pos = leo_on_court(f0, used, V(-45, 15, COURT_Z), 20, "neutral")
    dribble(LEO, f0, f1, pos, 20, used, period=8)
    cam(f0, f1, V(-39.5, 9.5, 5.2), V(-45, 15.5, 3.2), V(-40.5, 10.2, 5.0), V(-45, 15.5, 3.4), lens=30)


@scene()
def e4_day100(f0, f1, used):
    pos = leo_on_court(f0, used, V(-41, 15.2, COURT_Z), 200, "smirk")
    fe = shoot(LEO, f0 + 8, pos, 200, RIM, used, flight=20)
    swish(NET, fe)
    cam(f0, f1, V(-36.4, 10.2, 3.2), V(-42.5, 18.0, 5.2), V(-36.8, 10.8, 3.4), V(-43, 19, 5.8), lens=26)


@scene()
def e4_day365(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 12.4, COURT_Z), 180, "smirk")
    dribble(LEO, f0, f0 + 16, pos, 180, used, period=7)
    fe = shoot(LEO, f0 + 28, pos, 180, RIM, used, flight=28, jump=1.2)
    swish(NET, fe)
    cam(f0, f1, V(-45.6, 6.2, 2.0), V(-44, 18, 5.2), V(-45.3, 7.4, 2.8), V(-44, 21, 6.8), lens=24)


# ----------------------------------------------------------------------------- shots: the championship (day)
def arena_crowd(f0, f1, used, cheer=False, face="smile", n=26, skip=()):
    k = 0
    for side in (-1, 1):
        for i, spot in enumerate(BLEACH_SPOTS[side]):
            if k >= n:
                break
            a = CROWD[(k + 4) % 30]
            if a in skip or a in FRIENDS:
                k += 1
                continue
            place(a, f0, spot, -90 * side, face, used)
            if cheer:
                a.cheer(f0 + (k % 5), f1, 10 + k % 4)
            k += 1


def arena_players(f0, used, leo=V(100, -50, AZ), leo_face="neutral", ball=True):
    place(LEO, f0, leo, 0, leo_face, used)
    place(MATE, f0, V(106.5, -50.5, AZ), -25, "neutral", used)
    place(OPP1, f0, V(101.8, -54.6, AZ), 180, "smirk", used)
    place(OPP2, f0, V(94.0, -52.0, AZ), 160, "smirk", used)
    for a in (OPP1, OPP2):
        a.arms_pose(f0, (0, 0, -55), (0, 0, 55), "CONSTANT")


@scene(night=False)
def e4_arena_wide(f0, f1, used):
    arena_crowd(f0, f1, used, cheer=True, face="open")
    arena_players(f0, used)
    dribble(MATE, f0, f1, V(106.5, -50.5, AZ), -25, used, z0=AZ)
    cam(f0, f1, V(100, -16, 34), V(100, -56, 2), V(100, -30, 17), V(100, -57, 4), lens=26)


@scene(night=False)
def e4_arena_crowd(f0, f1, used):
    arena_crowd(f0, f1, used, cheer=True, face="open")
    cam(f0, f1, V(96.0, -48.0, 4.8), V(85.5, -55, 4.6), V(95.0, -50.0, 5.0), V(85.5, -56, 4.8), lens=28)


@scene(night=False)
def e4_scoreboard(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    cam(f0, f1, V(100, -52, 10.6), V(100, -70.9, 12.9), V(100, -59, 12.0), V(100, -70.9, 12.9), lens=30)


@scene(night=False)
def e4_leo_team(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    place(LEO, f0, V(100.3, -54.0, AZ), -5, "neutral", used)
    place(MATE, f0, V(102.8, -53.2, AZ), 15, "shock", used)
    LEO.face(f0 + 30, "smirk")
    LEO.nod(f0 + 30, f0 + 44, 7, 14)
    cam(f0, f1, V(101.4, -60.0, 5.1), V(101.3, -53.8, 4.4), V(101.1, -58.8, 4.9), V(101.2, -53.8, 4.5), lens=28)


@scene(night=False)
def e4_pass_to_leo(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    arena_players(f0, used)
    used.add(BALL)
    m = at_(V(106.5, -50.5, AZ), -25, V(0, -1.2, 3.2)) + V(0, 0, AZ)
    l_ = at_(V(100, -50, AZ), 0, V(0, -1.2, 3.2)) + V(0, 0, AZ)
    MATE.arms_pose(f0 + 6, (-70, 0, 0), (-70, 0, 0))
    MATE.arms_pose(f0 + 14, (-95, 0, 0), (-95, 0, 0))
    for i in range(17):
        t = i / 16
        p_ = m.lerp(l_, t)
        p_.z += 1.2 * 4 * t * (1 - t)
        key_loc(BALL, f0 + 10 + i, p_, "LINEAR")
    key_loc(BALL, f0, m, "CONSTANT")
    LEO.arms_pose(f0 + 18, (-60, 0, 0), (-60, 0, 0))
    LEO.arms_pose(f0 + 26, (-75, 0, -8), (-75, 0, 8), "CONSTANT")
    key_loc(BALL, f0 + 27, l_, "CONSTANT")
    LEO.face(f0 + 28, "smirk")
    cam(f0, f1, V(110.0, -56.4, 6.6), V(103, -50.5, 3.4), V(108.4, -55.8, 6.0), V(101.5, -50.3, 3.6), lens=28)


@scene(night=False)
def e4_crowd_breath(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    cam(f0, f1, V(104.0, -45.5, 4.4), V(115.2, -54, 4.2), V(104.8, -46.5, 4.4), V(115.2, -54, 4.4), lens=26)


@scene(night=False)
def e4_final_shot(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    arena_players(f0, used, leo_face="smirk")
    huss_mouth(LEO, f0)
    LEO_P = V(100, -50, AZ)
    key_loc(BALL, f0, at_(LEO_P, 0, V(0, -1.2, 3.3)) + V(0, 0, AZ), "CONSTANT")
    OPP1.arms_pose(f0 + 12, (-170, 0, 0), (-170, 0, 0))
    key_loc(OPP1.root, f0 + 12, V(101.8, -54.6, AZ), "BEZIER")
    key_loc(OPP1.root, f0 + 22, V(101.4, -53.8, AZ + 0.9), "BEZIER")
    key_loc(OPP1.root, f0 + 32, V(101.4, -53.8, AZ), "CONSTANT")
    fe = shoot(LEO, f0 + 20, LEO_P, 0, ARIM, used, flight=46, gather=10, z0=AZ, make=False, jump=1.3)
    huss_cam(f0, f1, (V(106.4, -46.4, 3.0), V(100, -50.5, 5.0), V(105.8, -47.4, 3.6), V(100, -51.5, 5.8), 26),
             (V(95.6, -49.0, 4.6), V(100, -55.0, 7.6), V(96.6, -54.0, 6.6), V(100, -61.0, 8.2), 26))


@scene(night=False)
def e4_swish(f0, f1, used):
    arena_crowd(f0, f1, used, face="shock")
    used.add(BALL)
    key_loc(BALL, f0, ARIM + V(0, 1.4, 1.8), "LINEAR")
    key_loc(BALL, f0 + 5, ARIM + V(0, 0, 0.3), "LINEAR")
    key_loc(BALL, f0 + 11, ARIM + V(0, 0, -1.2), "LINEAR")
    key_loc(BALL, f0 + 20, V(100, -62.4, AZ + 0.42), "BEZIER")
    key_loc(BALL, f0 + 26, V(100, -61.6, AZ + 1.4), "CONSTANT")
    swish(ANET, f0 + 5)
    key(SCORE_A, "hide_render", f0 + 12, True)
    key(SCORE_B, "hide_render", f0 + 12, False)
    key(CLOCK, "hide_render", f0 + 12, True)
    key(CLOCK0, "hide_render", f0 + 12, False)
    cam(f0, f1, V(101.4, -59.4, 6.0), V(100, -62.85, 7.0), V(101.2, -59.9, 6.2), V(100, -62.85, 6.8), lens=30)


@scene(night=False)
def e4_win_cheer(f0, f1, used):
    arena_crowd(f0, f1, used, cheer=True, face="grin")
    key(SCORE_A, "hide_render", f0, True)
    key(SCORE_B, "hide_render", f0, False)
    place(LEO, f0, V(100, -52, AZ), 0, "grin", used)
    place(MATE, f0, V(102.6, -52.8, AZ), -20, "grin", used)
    LEO.cheer(f0, f1, 8)
    MATE.cheer(f0 + 2, f1, 10)
    key_loc(LEO.root, f0, V(100, -52, AZ), "BEZIER")
    key_loc(LEO.root, f0 + 8, V(100, -52, AZ + 1.4), "BEZIER")
    key_loc(LEO.root, f0 + 16, V(100, -52, AZ), "CONSTANT")
    place(OPP1, f0, V(96.2, -50.0, AZ), 30, "sad", used)
    confetti_fall(f0, f1, V(100, -53, -5), used, drop=6)
    cam(f0, f1, V(100.6, -57.6, 4.4), V(100.8, -52, 4.6), V(100.8, -58.8, 4.2), V(100.8, -52, 4.8), lens=26)


@scene(night=False)
def e4_friends_beg(f0, f1, used):
    place(LEO, f0, V(100, -52, AZ), 0, "smirk", used)
    for k, a in enumerate(FRIENDS):
        place(a, f0, V(98.0 + k * 2.0, -55.4 + abs(k - 1) * 0.5, AZ), 180 + (k - 1) * 18, "shock", used)
        a.arms_pose(f0, (-80, 0, -10), (-80, 0, 10), "CONSTANT")
        a.bob(f0 + k * 2, f1, 0.18, 8)
    for k in range(2):
        pp = PROPS[f"paper2_{k}"]
        a = FRIENDS[k * 2]
        key_loc(pp, f0, at_(a.root.location, 180 + (k * 2 - 1) * 18, V(0, -1.6, 3.0)))
        key_rot(pp, f0, (0, 0, math.radians(180 + (k * 2 - 1) * 18)))
        used.add(pp)
    arena_crowd(f0, f1, used, cheer=True, face="grin", n=14)
    cam(f0, f1, V(97.2, -49.4, 5.6), V(100, -55.2, 4.2), V(97.7, -50.0, 5.3), V(100, -55.2, 4.3), lens=28)


@scene(night=False)
def e4_autograph(f0, f1, used):
    place(LEO, f0, V(100, -52, AZ), 0, "smirk", used)
    a = FRIENDS[1]
    place(a, f0, V(100.2, -55.2, AZ), 180, "grin", used)
    a.arms_pose(f0, (-80, 0, -12), (-80, 0, 12), "CONSTANT")
    key_loc(AUTOPAD, f0, V(100.1, -53.75, 3.6))
    key_rot(AUTOPAD, f0, (math.radians(-35), 0, math.radians(180)))
    used.add(AUTOPAD)
    mk = PROPS["marker"]
    used.add(mk)
    LEO.arms_pose(f0, (0, 0, 0), (-70, 0, 14), "CONSTANT")
    for i in range(0, f1 - f0, 4):
        dx = 0.28 * math.sin(i * 0.7)
        key_loc(mk, f0 + i, V(100.25 + dx, -53.55, 3.85 + 0.12 * math.cos(i * 1.1)), "BEZIER")
        key_rot(LEO.arms["R"], f0 + i, (math.radians(-70 + 4 * math.cos(i)), 0, math.radians(14 + 5 * math.sin(i * 0.7))),
                "BEZIER")
    key_rot(mk, f0, (math.radians(25), 0, 0))
    cam(f0, f1, V(102.7, -51.2, 6.7), V(100.1, -53.7, 3.6), V(102.4, -51.5, 6.4), V(100.1, -53.7, 3.6), lens=30)


# ----------------------------------------------------------------------------- shots: that night
@scene()
def e4_night_party2(f0, f1, used):
    street_dancers(f0, f1, used, xs=(-120, -84), n=18)
    cam(f0, f1, V(-82, -26, 18), V(-104, 2, 2), V(-64, -6, 9.5), V(-52, 16, 2), lens=26)


@scene()
def e4_huss_alone(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 15.8, COURT_Z), 0, "smirk")
    dribble(LEO, f0, f1, pos, 0, used, period=7)
    huss_mouth(LEO, f0)
    huss_cam(f0, f1, (V(-44.8, 4.2, 6.0), V(-44, 16, 3.6), V(-44.6, 6.0, 5.6), V(-44, 16, 3.7), 30),
             (V(-41.6, 9.8, 1.3), V(-44, 15.8, 3.6), V(-41.9, 10.5, 1.4), V(-44, 15.8, 3.7), 22))


def scout_dark(f0, used, pos=V(-50.4, 26.4, 0.25), facing=35):
    place(SCOUT, f0, pos, facing, "neutral", used)
    SCOUT.arms_pose(f0, (-8, 0, 0), (-8, 0, 0), "CONSTANT")


@scene()
def e4_shadow_figure(f0, f1, used):
    pos = leo_on_court(f0, used, V(-39.6, 17.6, COURT_Z), 180, "neutral")
    dribble(LEO, f0, f1, pos, 180, used, period=9)
    scout_dark(f0, used)
    key_loc(NIGHT_LAMP, f0, (60, 60, 7))
    cam(f0, f1, V(-41.4, 11.0, 4.6), V(-48.8, 25.4, 3.9), V(-42.0, 12.2, 4.6), V(-49.8, 26.2, 4.1), lens=34, lens1=42)


@scene()
def e4_shadow_close(f0, f1, used):
    scout_dark(f0, used)
    key_loc(NIGHT_LAMP, f0, (60, 60, 7))
    SCOUT.face(f0 + 18, "smirk")
    cam(f0, f1, V(-48.2, 22.4, 4.8), V(-50.3, 26.3, 4.7), V(-48.7, 23.4, 4.8), V(-50.3, 26.3, 4.75), lens=32)


@scene()
def e4_scout_reveal(f0, f1, used):
    leo_on_court(f0, used, V(-42.0, 16.0, COURT_Z), -120, "shock")
    LEO.hold(f0)
    key_loc(BALL, f0, at_(V(-42, 16, COURT_Z), -120, V(0, -1.25, 2.6)) + V(0, 0, COURT_Z))
    used.add(BALL)
    place(SCOUT, f0, V(-50.2, 22.6, COURT_Z), 140, "smirk", used)
    SCOUT.walk(f0 + 4, f0 + 40, V(-50.2, 22.6, COURT_Z), V(-46.8, 18.8, COURT_Z))
    key_rot(SCOUT.root, f0 + 41, (0, 0, math.radians(60)))
    SCOUT.arms_pose(f0 + 42, (0, 0, 0), (-62, 0, 6))
    key_loc(CONTRACT, f0 + 42, at_(V(-46.8, 18.8, COURT_Z), 60, V(-1.25, -2.15, 3.35)) + V(0, 0, COURT_Z))
    key_rot(CONTRACT, f0 + 42, (0, 0, math.radians(60)))
    key_loc(CONTRACT, f0, PARK)
    used.add(CONTRACT)
    cam(f0, f1, V(-43.4, 12.8, 4.8), V(-48.8, 21.0, 4.0), V(-43.9, 13.6, 4.7), V(-47.6, 19.6, 4.4), lens=30)


@scene()
def e4_contract(f0, f1, used):
    place(SCOUT, f0, V(-46.8, 18.8, COURT_Z), 60, "smirk", used)
    SCOUT.arms_pose(f0, (0, 0, 0), (-62, 0, 6), "CONSTANT")
    cp = at_(V(-46.8, 18.8, COURT_Z), 60, V(-1.25, -2.15, 3.35)) + V(0, 0, COURT_Z)
    key_loc(CONTRACT, f0, cp)
    key_rot(CONTRACT, f0, (0, 0, math.radians(60)))
    used.add(CONTRACT)
    d = rotz(V(0, -1, 0), 60)
    eye = cp + d * 3.4 + V(0, 0, 0.5)
    cam(f0, f1, eye + d * 0.8, cp + V(0, 0, 0.1), eye, cp + V(0, 0, 0.05), lens=34)


@scene()
def e4_leo_decide(f0, f1, used):
    leo_on_court(f0, used, V(-42.0, 16.0, COURT_Z), -120, "shock")
    LEO.hold(f0)
    key_loc(BALL, f0, at_(V(-42, 16, COURT_Z), -120, V(0, -1.25, 2.6)) + V(0, 0, COURT_Z))
    used.add(BALL)
    LEO.face(f0 + 22, "smirk")
    d = rotz(V(0, -1, 0), -120)
    h = V(-42.0, 16.0, COURT_Z + 4.6)
    cam(f0, f1, h + d * 4.6 + V(0.4, 0, 0.1), h, h + d * 3.8 + V(0.3, 0, 0.05), h, lens=32)


@scene()
def e4_end(f0, f1, used):
    leo_on_court(f0, used, V(-42.0, 16.0, COURT_Z), -120, "smirk")
    LEO.hold(f0)
    key_loc(BALL, f0, at_(V(-42, 16, COURT_Z), -120, V(0, -1.25, 2.6)) + V(0, 0, COURT_Z))
    used.add(BALL)
    place(SCOUT, f0, V(-46.8, 18.8, COURT_Z), 60, "smirk", used)
    SCOUT.arms_pose(f0, (0, 0, 0), (-62, 0, 6), "CONSTANT")
    key_loc(CONTRACT, f0, at_(V(-46.8, 18.8, COURT_Z), 60, V(-1.25, -2.15, 3.35)) + V(0, 0, COURT_Z))
    key_rot(CONTRACT, f0, (0, 0, math.radians(60)))
    used.add(CONTRACT)
    cam(f0, f1, V(-41.0, 8.5, 4.4), V(-44.4, 17.4, 3.8), V(-38.0, 2.0, 11.0), V(-44.4, 17.4, 3.4), lens=28)


@scene()
def e4_court_far(f0, f1, used):
    pos = leo_on_court(f0, used, V(-44, 16.5, COURT_Z), 15, "neutral")
    dribble(LEO, f0, f1, pos, 15, used, period=9)
    cam(f0, f1, V(-28, -10, 7.0), V(-44, 17, 3.0), V(-31, -6, 5.6), V(-44, 17, 3.2), lens=30)
