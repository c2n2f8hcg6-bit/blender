"""What If #1, "What if Earth stopped spinning for 1 second?": the pilot of the stickman What-If series.
Stick figures (white heads with an outline, thin limbs, a jacket) in the shared 3D town, plus a globe in
space, a speedometer, flying cars, trees and houses, wind, a tornado, a giant wave and the North Pole.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
import bmesh as _bm
RW = random.Random(4242)
EP_NIGHT = set()
EP_FLIP = set()
SX = -100.0                         # the street the stickman lives on


# ----------------------------------------------------------------------------- helpers
def emat(name, rgb, strength, alpha=1.0, rough=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = rough
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    return m


def hide(objs, f, on):
    for o in objs:
        key(o, "hide_render", f, on)


def group_objs(root):
    return [root] + list(root.children_recursive)


def heading(p, q):
    return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    key_rot(a.root, f, (0, 0, math.radians(facing)))
    used.add(a)


def word_f(shot_name, k):
    b = next(b for b in T["beats"] if shot_name in b["shots"])
    return frame(b["words"][k]["start"])


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


def noshadow(o):
    for x in group_objs(o):
        if hasattr(x, "visible_shadow"):
            x.visible_shadow = False


# ----------------------------------------------------------------------------- a city of its own (the Roblox town is hidden)
for _o in list(COL.objects):
    if _o.type not in ("LIGHT", "CAMERA"):
        _o.hide_render = True
        _o.hide_viewport = True
CITY = bpy.data.collections.new("City")
SC.collection.children.link(CITY)
RC = random.Random(77)


def facade(name, wall_hex, glass_hex="#3d5f86", bw=2.6, rh=3.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(sp.outputs["X"], ad.inputs[0])
    nt.links.new(sp.outputs["Y"], ad.inputs[1])
    nt.links.new(ad.outputs[0], cb.inputs["X"])
    nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    nt.links.new(cb.outputs[0], br.inputs["Vector"])
    g = (*hexc(glass_hex), 1)
    br.inputs["Color1"].default_value = g
    br.inputs["Color2"].default_value = tuple(min(1, c * 1.25) for c in g[:3]) + (1,)
    br.inputs["Mortar"].default_value = (*hexc(wall_hex), 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.55
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(br.outputs["Fac"], rmap.inputs["Value"])
    rmap.inputs["To Min"].default_value = 0.18
    rmap.inputs["To Max"].default_value = 0.75
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    return m


WALLS9 = ["#e8d8c3", "#cdbca8", "#d9a88c", "#efe7da", "#b9c4cf", "#c98f6d", "#e2cfb0", "#9aa8b5"]
FACADES = [facade(f"facade{k}", w, RC.choice(["#3d5f86", "#4b6f8f", "#2f4a66", "#5a7d96"])) for k, w in enumerate(WALLS9)]
SHOP = [mat(hexc(h), rough=0.52) for h in ("#3a3f47", "#5b3b2e", "#2f4f4a", "#4a3a5c")]
AWN = [mat(hexc(h), rough=0.6) for h in ("#e05a47", "#2f8f6f", "#f0b23c", "#3d6fd0")]
SHOPGLASS = mat(hexc("#9fc3dc"), rough=0.08)
ROOF9 = mat(hexc("#6f747c"), rough=0.8)


def cbox(name, size, loc, material, bevel=0.06, rot=(0, 0, 0)):
    o = box(name, size, loc, material, None, bevel, rot)
    COL.objects.unlink(o)
    CITY.objects.link(o)
    return o


def cprim(kind, name, loc, scale, material, rot=(0, 0, 0), **kw):
    o = prim(kind, name, loc, scale, material, None, rot, **kw)
    COL.objects.unlink(o)
    CITY.objects.link(o)
    return o


def building(name, x, y, w, d, h, side):
    fm = RC.choice(FACADES)
    cbox(name + "_b", (w, d, h), (x, y, h / 2), fm, 0.1)
    fy = y - side * d / 2                                   # the street face
    cbox(name + "_shop", (w + 0.1, 0.4, 4.0), (x, fy - side * 0.05, 2.0), RC.choice(SHOP), 0.05)
    cbox(name + "_win", (w * 0.7, 0.2, 2.6), (x - w * 0.08, fy - side * 0.3, 1.9), SHOPGLASS, 0.03)
    cbox(name + "_awn", (w * 0.8, 1.6, 0.25), (x, fy - side * 1.0, 4.2), RC.choice(AWN), 0.06, rot=(math.radians(-12 * side), 0, 0))
    cbox(name + "_par", (w + 0.4, d + 0.4, 0.8), (x, y, h + 0.4), ROOF9, 0.08)
    for k in range(RC.randint(0, 2)):
        cbox(f"{name}_ac{k}", (RC.uniform(1.5, 3), RC.uniform(1.5, 3), RC.uniform(1, 2)),
             (x + RC.uniform(-w / 3, w / 3), y + RC.uniform(-d / 3, d / 3), h + 1.2), C["grey"], 0.1)
    if RC.random() < 0.15:
        cprim("cyl", f"{name}_tank", (x + w / 4, y, h + 2.6), (1.4, 1.4, 3.0), mat(hexc("#7a5a3a"), rough=0.81), seg=12)


CONC = mat(hexc("#c7c0b4"), rough=0.88)
ASPH = mat(hexc("#3b3e44"), rough=0.86)
WALK9 = mat(hexc("#ddd6ca"), rough=0.82)
CURB = mat(hexc("#a9a397"), rough=0.8)
LINEW = mat(hexc("#f3f3f0"), rough=0.6)
LINEY = mat(hexc("#f2c230"), rough=0.6)
cbox("city_ground", (1400, 1400, 1), (0, 0, -0.5), CONC, 0)
cbox("city_avenue", (1400, 10, 0.1), (0, 0, 0.02), ASPH, 0)
for sd in (1, -1):
    cbox(f"city_walk{sd}", (1400, 5.6, 0.3), (0, sd * 7.8, 0.12), WALK9, 0)
    cbox(f"city_curb{sd}", (1400, 0.35, 0.34), (0, sd * 5.15, 0.14), CURB, 0)
    cbox(f"city_line{sd}", (1400, 0.18, 0.02), (0, sd * 0.22, 0.08), LINEY, 0)
for x in range(-600, 601, 9):
    for yy in (-2.5, 2.5):
        cbox(f"city_dash{x}_{yy}", (3.4, 0.2, 0.02), (x, yy, 0.08), LINEW, 0)
CROSS_X = [SX - 150, SX - 50, SX + 50, SX + 150]
for cx in CROSS_X:
    cbox(f"city_cross{cx}", (10, 1400, 0.1), (cx, 0, 0.03), ASPH, 0)
    for k in range(7):
        for sd in (1, -1):
            cbox(f"city_zebra{cx}_{k}_{sd}", (0.9, 3.6, 0.02), (cx - 3.6 + k * 1.2, sd * 7.0, 0.31), LINEW, 0)
    for sd in (1, -1):                                      # traffic lights
        px, py = cx + 6.2, sd * 9.8
        cprim("cyl", f"tl_pole{cx}{sd}", (px, py, 2.6), (0.14, 0.14, 5.2), mat(hexc("#2b2d31"), rough=0.5), seg=8)
        cbox(f"tl_box{cx}{sd}", (0.7, 0.6, 1.9), (px, py, 5.6), mat(hexc("#2b2d31"), rough=0.5), 0.1)
        for j, col in enumerate(("#ff3b30", "#ffcc00", "#34c759")):
            cprim("sphere", f"tl_l{cx}{sd}{j}", (px, py - sd * 0.32, 6.2 - j * 0.6), (0.2, 0.08, 0.2),
                  emat(f"tl_m{cx}{sd}{j}", hexc(col), 3.0 if j == 2 else 0.3), sub=1)
# buildings: three rows each side, gaps for the cross streets and for the two houses that fly away
SKIP_N = [(SX - 19, SX + 21)]
for sd in (1, -1):
    for row, y0 in enumerate((11.0, 34.0, 57.0)):
        x = -330.0
        while x < 330:
            w = RC.uniform(9, 16)
            if any(abs(x + w / 2 - cx) < 5 + w / 2 + 0.5 for cx in CROSS_X):
                x += 3
                continue
            if sd == 1 and row == 0 and any(a - 1 < x + w and x < b + 1 for a, b in SKIP_N):
                x = SKIP_N[0][1] + 1
                continue
            d = RC.uniform(14, 19)
            h = RC.choice([10, 14, 18, 22, 26, 32, 40, 48]) + (6 if row else 0)
            building(f"bd{sd}_{row}_{int(x)}", x + w / 2, sd * (y0 + d / 2), w, d, h, sd)
            x += w + RC.uniform(0.4, 1.6)
# street lamps, benches, trees in planters
LAMPG = mat(hexc("#5d6168"), rough=0.4)
LAMPH = emat("lamp9h", hexc("#fff1c9"), 2.5)
for x in range(int(SX) - 300, int(SX) + 301, 20):
    for sd in (1, -1):
        y = sd * 7.6
        cprim("cyl", f"lp_pole{x}{sd}", (x, y, 3.8), (0.12, 0.12, 7.6), LAMPG, seg=10)
        cbox(f"lp_arm{x}{sd}", (0.14, 1.8, 0.14), (x, y - sd * 0.9, 7.55), LAMPG, 0.03)
        cbox(f"lp_head{x}{sd}", (0.5, 0.9, 0.22), (x, y - sd * 1.75, 7.45), LAMPH, 0.06)
TREE_LEAF = [mat(hexc(h), rough=0.75) for h in ("#5fb04a", "#4e9f45", "#6cbf55")]
for x in range(int(SX) - 290, int(SX) + 291, 20):
    for sd in (1, -1):
        if (sd == -1 and x == int(SX) + 10) or any(abs(x - cx) < 7 for cx in CROSS_X):
            continue
        y = sd * 9.4
        cbox(f"pl_box{x}{sd}", (1.8, 1.8, 0.8), (x, y, 0.4), mat(hexc("#8d8578"), rough=0.86), 0.1)
        cprim("cyl", f"pl_tr{x}{sd}", (x, y, 2.4), (0.18, 0.18, 3.6), mat(hexc("#5a4030"), rough=0.81), seg=8)
        cprim("sphere", f"pl_lf{x}{sd}", (x, y, 5.0), (1.9, 1.9, 1.7), RC.choice(TREE_LEAF), sub=3, smooth=True)
for k, x in enumerate(range(int(SX) - 245, int(SX) + 246, 40)):
    cbox(f"bench9_{k}", (3.2, 0.9, 0.18), (x, 8.8, 1.0), C["wood"], 0.05)
    cbox(f"bench9b_{k}", (3.2, 0.15, 0.7), (x, 9.3, 1.5), C["wood"], 0.05)
# a far skyline and soft clouds
SKYL = mat(hexc("#8fa3ba"), rough=0.9)
for k in range(80):
    a_ = k / 80 * math.tau + RC.uniform(-0.03, 0.03)
    r_ = RC.uniform(380, 480)
    hh = RC.uniform(50, 170)
    cbox(f"skyline{k}", (RC.uniform(18, 40), RC.uniform(18, 40), hh), (math.cos(a_) * r_, math.sin(a_) * r_, hh / 2), SKYL, 0.5,
         rot=(0, 0, a_))
CLOUD9 = mat((1, 1, 1), rough=1.0, emit=0.42)
for k in range(36):
    cx_, cy_ = RC.uniform(-300, 200), RC.uniform(-150, 250)
    for j in range(4):
        cprim("sphere", f"cloud9_{k}_{j}", (cx_ + RC.uniform(-7, 7), cy_ + RC.uniform(-3, 3), 120 + RC.uniform(-3, 4)),
              (RC.uniform(6, 10), RC.uniform(4, 6), RC.uniform(2.4, 3.6)), CLOUD9, sub=3, smooth=True)


# ----------------------------------------------------------------------------- stick figures
OUTLINE = mat(hexc("#141416"), rough=0.97)
OUTLINE.use_backface_culling = True
HEADW = mat(hexc("#ffffff"), rough=0.6)
_hull_me = None


def hull_mesh():
    global _hull_me
    if _hull_me is None:
        me = bpy.data.meshes.new("hull")
        bm = _bm.new()
        _bm.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        _bm.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(OUTLINE)
        _hull_me = me
    return _hull_me


STICKS = []


def stickman(name, jacket, cap=None):
    a = Actor(name, "white", "black", skin="white", faces=FACES)
    for o in a.root.children_recursive:
        if o.type == "MESH" and o not in a.faces.values():
            o.hide_render = True
            o.hide_viewport = True
    for side, x in (("L", 0.62), ("R", -0.62)):
        a.arms[side].location = (x, 0, 3.75)
        prim("cyl", f"{name}_arm{side}s", (0, 0, -0.85), (0.08, 0.08, 1.7), C["black"], a.arms[side], seg=8)
        prim("sphere", f"{name}_hand{side}s", (0, 0, -1.78), (0.2, 0.2, 0.2), HEADW, a.arms[side], sub=2, smooth=True)
    for side, x in (("L", 0.24), ("R", -0.24)):
        a.hips[side].location = (x, 0, 2.0)
        prim("cyl", f"{name}_leg{side}s", (0, 0, -1.0), (0.09, 0.09, 2.0), C["black"], a.hips[side], seg=8)
        box(f"{name}_foot{side}s", (0.3, 0.55, 0.18), (0, -0.14, -2.0), C["black"], a.hips[side], 0.06)
    box(f"{name}_jacket", (1.22, 0.72, 1.75), (0, 0, 3.0), C[jacket], a.root, 0.28)
    prim("cyl", f"{name}_necks", (0, 0, -0.05), (0.08, 0.08, 0.35), C["black"], a.neck, seg=8)
    head = prim("sphere", f"{name}_heads", (0, 0, 1.0), (1.05, 0.92, 1.0), HEADW, a.neck, sub=3, smooth=True)
    hull = link(bpy.data.objects.new(f"{name}_hull", hull_mesh()))
    hull.parent = a.neck
    hull.location, hull.scale = (0, 0, 1.0), (1.1, 0.97, 1.05)
    for o in a.faces.values():
        o.location = (0, -0.95, 1.02)
        o.scale = (1.22, 1.22, 1.22)
    if cap:
        prim("sphere", f"{name}_cap", (0, 0.05, 1.62), (1.0, 0.92, 0.55), C[cap], a.neck, sub=2, smooth=True)
        box(f"{name}_brim", (1.0, 0.7, 0.1), (0, -0.85, 1.55), C[cap], a.neck, 0.05)
    STICKS.append(a)
    return a


STK = stickman("Stick", "orange", cap="blue")
FOLK = [stickman(f"Folk{k}", c, cap=cp) for k, (c, cp) in enumerate(
    (("teal", None), ("purple", "red"), ("green", None), ("pink", None), ("yellow", "navy"), ("navy", None)))]
BEANIE = empty("stick_beanie", (0, 0, 1.6), STK.neck)
prim("sphere", "beanie_hat", (0, 0.05, 0.05), (1.04, 0.95, 0.6), C["red"], BEANIE, sub=2, smooth=True)
prim("sphere", "beanie_pom", (0, 0.05, 0.7), (0.3, 0.3, 0.3), C["white"], BEANIE, sub=1)
CAP_OBJS = [o for o in STK.neck.children if o.name in ("Stick_cap", "Stick_brim")]
CUP = empty("stick_cup", (0, -0.15, -1.95), STK.arms["R"])
prim("cyl", "cup_body", (0, 0, 0), (0.22, 0.22, 0.45), C["white"], CUP, seg=12)
prim("cyl", "cup_lid", (0, 0, 0.26), (0.24, 0.24, 0.08), C["brown"], CUP, seg=12)


BANG_M = emat("bang", hexc("#ff2a2a"), 4.0)
BANG = text("stick_bang", "!", (1.15, 0, 2.6), 1.6, BANG_M, STK.neck, extrude=0.12)
_bc = BANG.constraints.new("TRACK_TO")
_bc.target, _bc.track_axis, _bc.up_axis = CAM, "TRACK_Z", "UP_Y"
SWEAT_M = emat("sweat", hexc("#8fd8ff"), 1.2)
SWEAT = [prim("sphere", f"sweat{k}", (x, -0.75, 1.4), (0.12, 0.08, 0.2), SWEAT_M, STK.neck, sub=2, smooth=True) for k, x in enumerate((-0.85, 0.8))]
CUP_FLY = prop("cup_fly")
prim("cyl", "cupf_body", (0, 0, 0), (0.22, 0.22, 0.45), C["white"], CUP_FLY, seg=12)
prim("cyl", "cupf_lid", (0, 0, 0.26), (0.24, 0.24, 0.08), C["brown"], CUP_FLY, seg=12)


def bang(f, dur=24):
    hide([BANG], f, False)
    key_scale(BANG, f, 0.2, "BEZIER")
    key_scale(BANG, f + 4, 1.2, "BEZIER")
    key_scale(BANG, f + 8, 1.0, "CONSTANT")
    hide([BANG], f + dur, True)


def sweat(f0, f1):
    hide(SWEAT, f0, False)
    for k, o in enumerate(SWEAT):
        x = o.location.x
        key_loc(o, f0, (x, -0.75, 1.5), "LINEAR")
        key_loc(o, f1, (x * 1.05, -0.7, 0.6), "CONSTANT")


def winter(f, on):
    hide(group_objs(BEANIE), f, not on)
    hide(CAP_OBJS, f, on)


def cup(f, on):
    hide(group_objs(CUP), f, not on)


def flail(a, f0, f1, period=6):
    f, s = f0, 1
    while f <= f1:
        a.arms_pose(f, (-150 + 40 * s, 0, -30), (-150 - 40 * s, 0, 30))
        key_rot(a.hips["L"], f, (math.radians(30 * s), 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (math.radians(-30 * s), 0, 0), "BEZIER")
        f += period // 2
        s = -s


def fling(a, f0, f1, p0, p1, used, face="shock", tilt=65):
    """Thrown east, body leaning into the flight, limbs flailing."""
    used.add(a)
    a.place(f0, p0, 0, face)
    key_rot(a.root, f0, (0, math.radians(tilt), 0))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    key_loc(a.root, f1 + 1, p1)
    flail(a, f0, f1)


# ----------------------------------------------------------------------------- props
def car_prop(name, col):
    p = prop(name)
    box(f"{name}_body", (4.2, 2.0, 1.1), (0, 0, 0.95), C[col], p, 0.25)
    box(f"{name}_cab", (2.4, 1.8, 0.9), (-0.3, 0, 1.9), C["glass"], p, 0.2)
    for x in (-1.4, 1.4):
        for y in (-1.0, 1.0):
            prim("cyl", f"{name}_w{x}{y}", (x, y, 0.45), (0.45, 0.45, 0.3), C["black"], p, rot=(math.radians(90), 0, 0), seg=12)
    return p


CARS = [car_prop(f"car{k}", c) for k, c in enumerate(("red", "blue", "yellow"))]


def tree_prop(name, s=1.0):
    p = prop(name)
    box(f"{name}_pl", (1.8 * s, 1.8 * s, 0.8 * s), (0, 0, 0.4 * s), mat(hexc("#8d8578"), rough=0.86), p, 0.1)
    prim("cyl", f"{name}_tr", (0, 0, 2.4 * s), (0.18 * s, 0.18 * s, 3.6 * s), mat(hexc("#5a4030"), rough=0.81), p, seg=8)
    prim("sphere", f"{name}_lf", (0, 0, 5.0 * s), (1.9 * s, 1.9 * s, 1.7 * s), TREE_LEAF[0], p, sub=3, smooth=True)
    return p


TREES = [tree_prop(f"ftree{k}", RW.uniform(0.95, 1.15)) for k in range(4)]


def little_building(name, wall, accent):
    g = empty(name, (0, 0, 0))
    box(f"{name}_b", (12, 12, 9), (0, 0, 4.5), facade(f"{name}_f", wall, "#4b6f8f", 2.4, 3.0), g, 0.15)
    box(f"{name}_shop", (12.1, 0.4, 3.8), (0, -6.05, 1.9), C[accent], g, 0.05)
    box(f"{name}_door", (2.2, 0.3, 3.0), (-3.0, -6.2, 1.5), C["white"], g, 0.05)
    box(f"{name}_win", (5.5, 0.2, 2.6), (2.2, -6.3, 1.9), SHOPGLASS, g, 0.03)
    box(f"{name}_awn", (10, 1.6, 0.25), (0, -7.0, 4.1), C[accent], g, 0.06, rot=(math.radians(-12), 0, 0))
    box(f"{name}_par", (12.4, 12.4, 0.7), (0, 0, 9.35), ROOF9, g, 0.06)
    return g


FH_HOME = [V(SX - 12, 17.0, 0), V(SX + 14, 17.0, 0)]
FHOUSES = [little_building("FH0", "#f3e3cf", "red"), little_building("FH1", "#dfe9e4", "teal")]
for _h, _p in zip(FHOUSES, FH_HOME):
    _h.location = _p


def jet_prop():
    p = prop("jet")
    prim("cyl", "jet_body", (0, 0, 0), (1.1, 1.1, 14), C["white"], p, rot=(0, math.radians(90), 0), seg=16)
    prim("cone", "jet_nose", (7.6, 0, 0), (1.1, 1.1, 1.6), C["white"], p, rot=(0, math.radians(90), 0), seg=16)
    box("jet_wing", (3.2, 15, 0.25), (0.5, 0, -0.3), C["white"], p, 0.08)
    box("jet_tail", (2.2, 0.25, 3.0), (-6.4, 0, 1.6), C["blue"], p, 0.08)
    box("jet_stab", (1.6, 5.0, 0.2), (-6.4, 0, 0.3), C["white"], p, 0.05)
    box("jet_stripe", (12, 2.25, 0.3), (0, 0, 0.1), C["blue"], p, 0.05)
    for y in (-3.2, 3.2):
        prim("cyl", f"jet_eng{y}", (1.2, y, -1.0), (0.55, 0.55, 2.2), C["grey"], p, rot=(0, math.radians(90), 0), seg=12)
    return p


JET = jet_prop()
STREAK_M = emat("wind_streak", hexc("#ffffff"), 1.6, 0.6)


def streaks_prop(name, n, spread):
    p = prop(name)
    for k in range(n):
        L = RW.uniform(4, 12)
        box(f"{name}{k}", (L, 0.06, 0.06), (RW.uniform(-spread[0], spread[0]), RW.uniform(-spread[1], spread[1]),
                                              RW.uniform(0.3, spread[2])), STREAK_M, p, 0.0)
    return p


WIND = streaks_prop("wind", 90, (40, 14, 14))


def wind(f0, f1, center, used, cycle=8):
    used.add(WIND)
    c = V(*center)
    f = f0
    while f <= f1:
        key_loc(WIND, f, c - V(20, 0, 0), "LINEAR")
        key_loc(WIND, f + cycle - 1, c + V(20, 0, 0), "CONSTANT")
        f += cycle


def tornado_prop():
    p = prop("tornado")
    m = emat("tornado_m", hexc("#8b8f99"), 0.15, 0.7, rough=1.0)
    for k in range(7):
        prim("cyl", f"tor{k}", (math.sin(k) * 0.4, 0, 2 + k * 3.2), (1.2 + k * 1.1, 1.2 + k * 1.1, 3.4), m, p, seg=20)
    return p


TORNADO = tornado_prop()


def wave_prop():
    p = prop("wave")
    water = emat("wave_water", hexc("#2a7fd6"), 0.25, 0.92, rough=0.2)
    foam = mat(hexc("#e9f6ff"), rough=0.88)
    box("wave_wall", (16, 80, 34), (0, 0, 17), water, p, 1.5)
    prim("cyl", "wave_curl", (4, 0, 32), (7, 7, 80), water, p, rot=(math.radians(90), 0, 0), seg=16)
    for k in range(18):
        prim("sphere", f"wave_foam{k}", (RW.uniform(2, 9), -40 + k * 4.7, RW.uniform(35, 39)), (2.2, 2.6, 1.6), foam, p, sub=1)
    return p


WAVE = wave_prop()


def speedo_prop():
    p = prop("speedo")
    box("sp_back", (7.0, 0.3, 7.0), (0, 0.1, 0), C["black"], p, 1.2)
    prim("cyl", "sp_face", (0, -0.1, 0), (3.1, 3.1, 0.2), C["white"], p, rot=(math.radians(90), 0, 0), seg=40)
    for k in range(11):
        a_ = math.radians(-135 + k * 27)
        box(f"sp_tick{k}", (0.12, 0.12, 0.6), (math.sin(a_) * 2.6, -0.25, math.cos(a_) * 2.6), C["black"], p, 0.0, rot=(0, a_, 0))
    needle = empty("sp_needle", (0, -0.3, 0), p)
    box("sp_needle_m", (0.16, 0.1, 2.6), (0, 0, 1.2), C["red"], needle, 0.02)
    prim("cyl", "sp_hub", (0, -0.35, 0), (0.3, 0.3, 0.2), C["black"], p, rot=(math.radians(90), 0, 0), seg=16)
    text("sp_text", "1,670 KM/H", (0, -0.3, -1.7), 0.75, C["red"], p, extrude=0.03)
    return p, needle


SPEEDO, NEEDLE = speedo_prop()

# ----------------------------------------------------------------------------- the globe in space
G0 = V(0, 0, 5000)
SPACE = empty("space_root", G0)
GTILT = empty("globe_tilt", G0)
GTILT.rotation_euler = (math.radians(23.4), 0, 0)
GLOBE = empty("globe", (0, 0, 0), GTILT)
prim("sphere", "globe_sea", (0, 0, 0), (30, 30, 30), mat(hexc("#2462c9"), rough=0.35), GLOBE, sub=5, smooth=True)
LAND = mat(hexc("#4fae4a"), rough=0.8)
for k in range(11):
    lat, lon = math.radians(RW.uniform(-55, 60)), RW.uniform(0, math.tau)
    n = V(math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
    o = prim("sphere", f"globe_land{k}", n * 28.6, (RW.uniform(6, 11), RW.uniform(5, 9), 2.4), LAND, GLOBE, sub=2, smooth=True)
    o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
for z in (29.0, -29.0):
    prim("sphere", f"globe_ice{z}", (0, 0, z * 0.98), (11, 11, 3.0), C["white"], GLOBE, sub=2, smooth=True)
for k in range(14):
    lat, lon = math.radians(RW.uniform(-60, 60)), RW.uniform(0, math.tau)
    n = V(math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
    o = prim("sphere", f"globe_cloud{k}", n * 30.6, (RW.uniform(3, 6), RW.uniform(2, 4), 0.6), C["cloud"], GLOBE, sub=2, smooth=True)
    o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
STAR = emat("star", hexc("#ffffff"), 6.0)
for k in range(260):
    d = V(RW.uniform(-1, 1), RW.uniform(-1, 1), RW.uniform(-1, 1)).normalized()
    o = prim("sphere", f"star{k}", G0 + d * 600, (RW.uniform(0.6, 1.6),) * 3, STAR, None, sub=1)
    o.visible_shadow = False
EQ_RING = prim("cyl", "globe_eq", (0, 0, 0), (31.0, 31.0, 0.5), emat("eq_glow", hexc("#ffd84d"), 4.0), GLOBE, seg=64)
GSPEED = text("globe_speed", "1,670 KM/H", G0 + V(0, -36, -26), 5.0, emat("gs_text", hexc("#ffd84d"), 4.0), None, extrude=0.3)


def globe_spin(f0, f1, turns, interp="LINEAR", start=None):
    r0 = GLOBE.rotation_euler.z if start is None else start
    key_rot(GLOBE, f0, (0, 0, r0), interp)
    key_rot(GLOBE, f1, (0, 0, r0 + turns * math.tau), "CONSTANT")
    return r0 + turns * math.tau


SKY_SPACE = ("#000004", "#02030a")


def space_sky(f):
    key(BGL.inputs["Color"], "default_value", f, (*hexc(SKY_SPACE[0]), 1))
    key(BG.inputs["Color"], "default_value", f, (*hexc(SKY_SPACE[1]), 1))
    key(sun_data, "energy", f, 4.2)
    key(sun_data, "color", f, (1.0, 0.97, 0.92))
    key_rot(SUN, f, SUN_ROT)
    key(night_lamp_data, "energy", f, 0.0)
    key(MOON, "hide_render", f, True)


# ----------------------------------------------------------------------------- the North Pole (far out on the ice)
PL = V(3000, 0, 0)
SNOW = mat(hexc("#f4f8ff"), rough=0.9)
prim("cyl", "pole_ice", PL + V(0, 0, -0.5), (500, 500, 1.0), SNOW, None, seg=48)
for k in range(30):
    a_, r_ = RW.uniform(0, math.tau), RW.uniform(30, 300)
    prim("sphere", f"pole_drift{k}", PL + V(math.cos(a_) * r_, math.sin(a_) * r_, -1), (RW.uniform(8, 24), RW.uniform(8, 24), RW.uniform(2, 6)), SNOW, None, sub=2, smooth=True)
for k in range(6):
    box(f"pole_ice{k}", (RW.uniform(2, 4), RW.uniform(2, 4), RW.uniform(1.5, 3.5)), PL + V(RW.uniform(-18, 18), RW.uniform(6, 22), 0.8),
        mat(hexc("#cfe9ff"), rough=0.3), None, 0.3)
prim("cyl", "pole_stick", PL + V(4.5, 3.0, 3.5), (0.15, 0.15, 7.0), C["white"], None, seg=12)
for k in range(5):
    prim("cyl", f"pole_stripe{k}", PL + V(4.5, 3.0, 0.8 + k * 1.4), (0.17, 0.17, 0.6), C["red"], None, seg=12)
box("pole_sign", (4.2, 0.2, 1.4), PL + V(4.5, 2.85, 6.6), C["white"], None, 0.1)
text("pole_sign_t", "NORTH POLE", PL + V(4.5, 2.7, 6.6), 0.62, C["red"], None, extrude=0.03)
BEAR = empty("bear", PL + V(-6.5, 6.0, 0))
BEARW = mat(hexc("#f2efe6"), rough=0.85)
box("bear_body", (5.0, 2.6, 2.6), (0, 0, 2.6), BEARW, BEAR, 0.9)
box("bear_head", (1.8, 1.8, 1.6), (3.1, 0, 3.2), BEARW, BEAR, 0.6)
box("bear_snout", (0.8, 0.9, 0.7), (4.2, 0, 3.0), BEARW, BEAR, 0.3)
box("bear_nose", (0.3, 0.4, 0.3), (4.65, 0, 3.15), C["black"], BEAR, 0.1)
for y in (-0.5, 0.5):
    box(f"bear_eye{y}", (0.1, 0.18, 0.18), (3.95, y * 0.9 if False else y * 0.8, 3.65), C["black"], BEAR, 0.03)
    box(f"bear_ear{y}", (0.5, 0.5, 0.5), (2.8, y * 1.5, 4.1), BEARW, BEAR, 0.2)
for x in (-1.6, 1.6):
    for y in (-0.8, 0.8):
        box(f"bear_leg{x}{y}", (0.9, 0.9, 1.6), (x, y, 0.8), BEARW, BEAR, 0.3)
BEAR.rotation_euler.z = math.radians(-150)
SKY_POLE = ("#eaf3ff", "#a9cdf5", 3.2, (1.0, 0.97, 0.94))


def pole_sky(f):
    key(BGL.inputs["Color"], "default_value", f, (*hexc(SKY_POLE[0]), 1))
    key(BG.inputs["Color"], "default_value", f, (*hexc(SKY_POLE[1]), 1))
    key(sun_data, "energy", f, SKY_POLE[2])
    key(sun_data, "color", f, SKY_POLE[3])
    key_rot(SUN, f, (math.radians(70), 0, math.radians(-30)))
    key(night_lamp_data, "energy", f, 0.0)
    key(MOON, "hide_render", f, True)


# ----------------------------------------------------------------------------- per-shot state
def scw(kind="day"):
    def deco(fn):
        def wrapped(f0, f1, used):
            if kind == "space":
                space_sky(f0)
            elif kind == "pole":
                pole_sky(f0)
            exposure(f0, 0.0)
            for h_, p_ in zip(FHOUSES, FH_HOME):
                key_loc(h_, f0, p_)
                key_rot(h_, f0, (0, 0, 0))
            winter(f0, False)
            cup(f0, False)
            hide(DIST_MARKS + [DIST_TXT, GSPEED, EQ_RING, BANG] + SWEAT, f0, True)
            for a in STICKS:
                key_rot(a.root, f0, (0, 0, 0))
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        SHOTS[fn.__name__] = wrapped
        if kind != "day":
            EP_NIGHT.add(fn.__name__)
        return wrapped
    return deco


def folk_around(f, used, spots, face="smile"):
    for a, (x, y, fc) in zip(FOLK, spots):
        z = 0.27 if abs(y) > 5 else 0.07
        place(a, f, V(SX + x, y, z), fc, face, used)


def jolt(f, base, tgt, amp=0.9):
    shake(f, f + 10, base, amp, tgt, amp * 0.5)


# ----------------------------------------------------------------------------- shots
@scw()
def s_hook(f0, f1, used):
    # the payoff first: flung east down the street with a car and a tree
    fling(STK, f0, f1, V(SX - 14, 0.5, 4.0), V(SX + 14, 0.5, 6.0), used)
    for k, (o, dz, dy) in enumerate(((CARS[0], 1.5, 4.5), (TREES[0], 0.0, -5.0))):
        used.add(o)
        ease_move(o, "location", f0, f1, V(SX - 22 - k * 6, dy, dz), V(SX + 10 - k * 6, dy, dz + 3), "LINEAR")
        ease_move(o, "rotation_euler", f0, f1, (0, 0, 0), (0.3, -1.4 - k, 0.2), "LINEAR")
    cam(f0, f1, V(SX - 8, -7.8, 4.6), V(SX - 9, 0.5, 6.0), V(SX + 15, -7.8, 5.4), V(SX + 17, 0.5, 8.0), lens=22, interp="LINEAR")


@scw("space")
def s_globe_stop(f0, f1, used):
    stop = word_f("s_globe_stop", 6) - 2 if False else f0 + (f1 - f0) * 2 // 3
    r = globe_spin(f0, stop, 0.35)
    key_rot(GLOBE, stop, (0, 0, r))
    hide([GSPEED, EQ_RING], f0, True)
    cam(f0, f1, G0 + V(0, -95, 12), G0, G0 + V(0, -88, 10), G0, lens=40)
    jolt(stop, G0 + V(0, -88, 10), G0, 1.4)


@scw("space")
def s_globe_speed(f0, f1, used):
    globe_spin(f0, f1, 0.3, start=0.0)
    hide([GSPEED, EQ_RING], f0, False)
    cam(f0, f1, G0 + V(-30, -92, 6), G0 + V(0, 0, -4), G0 + V(10, -96, 2), G0 + V(0, 0, -6), lens=36)


@scw()
def s_speed_meter(f0, f1, used):
    used.add(SPEEDO)
    key_loc(SPEEDO, f0, V(SX + 2.0, -1.0, 4.2))
    key_scale(SPEEDO, f0, 0.6)
    key_rot(NEEDLE, f0, (0, math.radians(-135), 0), "BEZIER")
    key_rot(NEEDLE, f0 + 28, (0, math.radians(118), 0), "BEZIER")
    key_rot(NEEDLE, f0 + 34, (0, math.radians(110), 0), "BEZIER")
    key_rot(NEEDLE, f0 + 40, (0, math.radians(113), 0), "CONSTANT")
    place(STK, f0, V(SX - 1.8, -1.0, 0.07), 20, "smile", used)
    STK.arms_pose(f0, (0, 0, 0), (-40, 0, 25), "CONSTANT")
    STK.face(f0 + 30, "shock")
    cam(f0, f1, V(SX + 0.6, -8.0, 4.6), V(SX + 0.6, -1.0, 3.8), V(SX + 0.6, -7.4, 4.6), V(SX + 0.6, -1.0, 3.8), lens=24)


@scw()
def s_calm_wide(f0, f1, used):
    used.add(JET)
    ease_move(JET, "location", f0, f1, V(SX - 70, 30, 46), V(SX + 70, 30, 50), "LINEAR")
    folk_around(f0, used, [(-6, 6.4, 0), (-3, 6.4, 20), (3, 6.4, -20), (6, -6.4, 180), (9, 6.4, 0), (-9, -6.4, 180)])
    place(STK, f0, V(SX, 6.4, 0.27), 0, "smile", used)
    for k, a in enumerate(FOLK[:4]):
        a.wave(f0 + k * 3, f1 - 4, 12)
    cam(f0, f1, V(SX + 1.5, -8.0, 2.2), V(SX, 6, 9.0), V(SX + 1.0, -7.2, 2.4), V(SX, 6, 10.0), lens=22)


@scw()
def s_calm_sip(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "smile", used)
    cup(f0, True)
    STK.arms_pose(f0, (0, 0, 0), (-70, 0, 20), "BEZIER")
    STK.arms_pose(f0 + 14, (0, 0, 0), (-150, 0, 30), "BEZIER")
    STK.arms_pose(f0 + 34, (0, 0, 0), (-70, 0, 20), "CONSTANT")
    STK.face(f0 + 36, "grin")
    cam(f0, f1, V(SX - 0.4, 1.0, 5.2), V(SX, 6.4, 5.0), V(SX - 0.3, 1.8, 5.2), V(SX, 6.4, 5.0), lens=30)


@scw()
def s_count_city(f0, f1, used):
    STK.walk(f0, f1, V(SX - 5, 6.4, 0.27), V(SX - 1, 6.4, 0.27), 28, 14)
    used.add(STK)
    cup(f0, True)
    STK.face(f0, "smile")
    folk_around(f0, used, [(-9, 6.4, 20), (6, 6.4, -20), (8, -6.4, 180), (-6, -6.4, 180)])
    cam(f0, f1, V(SX - 2, -6.0, 6.0), V(SX - 3, 6.4, 4.0), V(SX - 2.2, -4.0, 5.4), V(SX - 2.5, 6.4, 4.2), lens=26)


@scw("space")
def s_count3(f0, f1, used):
    r = globe_spin(f0, f1, 0.04, start=1.0)
    cam(f0, f1, G0 + V(0, -78, 6), G0, G0 + V(0, -68, 5), G0, lens=40)


@scw()
def s_count2(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "open", used)
    key_rot(STK.neck, f0, (math.radians(-14), 0, 0))
    sweat(f0, f1)
    cam(f0, f1, V(SX, 2.2, 5.5), V(SX, 6.4, 5.3), V(SX, 3.0, 5.4), V(SX, 6.4, 5.3), lens=30)


@scw()
def s_count1(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "shock", used)
    sweat(f0, f1)
    shake(f0 + 12, f1, V(SX, 4.2, 5.3), 0.05, V(SX, 6.4, 5.3), 0.03)
    cam(f0, f0 + 11, V(SX, 3.4, 5.3), V(SX, 6.4, 5.3), V(SX, 4.2, 5.3), V(SX, 6.4, 5.3), lens=34)


@scw()
def s_stop(f0, f1, used):
    place(STK, f0, V(SX, 0.5, 0.07), 90, "shock", used)
    key_rot(STK.root, f0, (math.radians(28), 0, math.radians(90)))
    STK.arms_pose(f0, (-150, 0, -30), (-150, 0, 30), "CONSTANT")
    bang(f0)
    used.add(CUP_FLY)
    key_loc(CUP_FLY, f0, V(SX + 1.8, 0.5, 4.0), "LINEAR")
    key_loc(CUP_FLY, f1, V(SX + 9, 0.5, 7.0), "CONSTANT")
    key_rot(CUP_FLY, f0, (0, 0, 0), "LINEAR")
    key_rot(CUP_FLY, f1, (0, 6.0, 0), "CONSTANT")
    folk_around(f0, used, [(-6, 6.4, 0), (5, 6.4, 0), (7, -6.4, 180)], "shock")
    exposure(f0, 2.6)
    exposure(f0 + 1, 2.6, "LINEAR")
    exposure(f0 + 7, 0.0, "CONSTANT")
    jolt(f0, V(SX + 1.0, -7.4, 4.0), V(SX + 1.5, 0.5, 3.8), 1.2)
    cam(f0 + 11, f1, V(SX + 1.0, -7.4, 4.0), V(SX + 1.5, 0.5, 3.8), V(SX + 1.0, -6.4, 4.1), V(SX + 2.0, 0.5, 3.8), lens=26)


@scw()
def s_feet(f0, f1, used):
    place(STK, f0, V(SX + 1, 0.5, 0.07), 90, "shock", used)
    key_rot(STK.root, f0, (0, 0, math.radians(90)), "BEZIER")
    key_rot(STK.root, f1, (math.radians(35), 0, math.radians(90)), "CONSTANT")
    for h, s in (("L", 1), ("R", -1)):
        key_rot(STK.hips[h], f0, (0, 0, 0))
    STK.arms_pose(f0, (-30, 0, 0), (-30, 0, 0), "BEZIER")
    STK.arms_pose(f1, (-120, 0, -20), (-120, 0, 20), "CONSTANT")
    cam(f0, f1, V(SX + 1, -4.0, 1.0), V(SX + 1, 0.5, 1.2), V(SX + 1.2, -3.4, 1.4), V(SX + 1.5, 0.5, 2.0), lens=28)


@scw()
def s_launch(f0, f1, used):
    fling(STK, f0, f1, V(SX + 1, 0.5, 0.6), V(SX + 16, 0.5, 4.5), used)
    bang(f0, f1 - f0)
    sweat(f0, f1)
    cam(f0, f1, V(SX - 2, -7.6, 3.0), V(SX + 3, 0.5, 3.4), V(SX + 6, -7.8, 4.0), V(SX + 17, 0.5, 6.0), lens=24)


@scw()
def s_fly(f0, f1, used):
    x0, x1 = SX - 30, SX + 90
    fling(STK, f0, f1, V(x0, 0.5, 9.0), V(x1, 0.5, 10.5), used, tilt=78)
    cam(f0, f1, V(x0 - 2, -8.5, 10.5), V(x0, 0.5, 9.8), V(x1 - 2, -8.5, 11.5), V(x1, 0.5, 11.0), lens=28, interp="LINEAR")


@scw()
def s_fly_jet(f0, f1, used):
    x0, x1 = SX - 20, SX + 110
    fling(STK, f0, f1, V(x0, 0.5, 70.0), V(x1, 0.5, 71.0), used, tilt=80)
    STK.face(f0 + 20, "grin")
    used.add(JET)
    ease_move(JET, "location", f0, f1, V(x0 + 13, 12, 73), V(x0 + 13 + (x1 - x0) * 0.85, 12, 73), "LINEAR")
    cam(f0, f1, V(x0 + 4, -12, 73), V(x0 + 6, 4, 71), V(x1 - 6, -12, 73), V(x1 - 4, 4, 71), lens=26, interp="LINEAR")


@scw()
def s_distance(f0, f1, used):
    # top view: a red line from where he stood to where he lands, half a kilometre away
    used.add(STK)
    fling(STK, f0, f0 + 40, V(SX - 60, 0.5, 0.6), V(SX + 60, 0.5, 0.6), used, tilt=85)
    for k in range(13):
        hide([DIST_MARKS[k]], f0 + 3 + k * 3, False)
    hide([DIST_TXT], f0 + 42, False)
    cam(f0, f1, V(SX - 40, -6, 40), V(SX - 20, 0.5, 0), V(SX, -22, 104), V(SX, 0.5, 0), lens=22)


DIST_MARKS = []
_dm = emat("dist_line", hexc("#ff2a2a"), 3.0)
for k in range(13):
    DIST_MARKS.append(box(f"dist{k}", (8.2, 0.9, 0.12), (SX - 56 + k * 9.4, -1.5, 0.16), _dm, None, 0.0))
DIST_TXT = text("dist_txt", "464 m", (SX, -9.0, 0.3), 9.0, emat("dist_txt_m", hexc("#ff2a2a"), 3.0), None,
                rot=(0, 0, 0), extrude=0.2)


@scw()
def s_cars(f0, f1, used):
    for k, c in enumerate(CARS):
        used.add(c)
        y = (-2.5, 2.5, 0.0)[k]
        ease_move(c, "location", f0 + k * 4, f1, V(SX - 30 - k * 8, y, 0.4), V(SX + 30 - k * 8, y, 6 + k * 3), "LINEAR")
        ease_move(c, "rotation_euler", f0 + k * 4, f1, (0, 0, 0), (2.6 * (k - 1), -2.0, 0.4), "LINEAR")
        key_loc(c, f0, V(SX - 30 - k * 8, y, 0.4))
    cam(f0, f1, V(SX + 2, -8.0, 3.6), V(SX - 4, 0, 4.0), V(SX + 4, -8.0, 4.0), V(SX + 4, 0, 6.0), lens=22)


@scw()
def s_trees(f0, f1, used):
    for k, t in enumerate(TREES):
        used.add(t)
        y = (-5.6, 5.8, -6.0, 6.2)[k]
        x0 = SX + 4 + k * 6
        key_loc(t, f0, V(x0, y, 0), "BEZIER")
        key_rot(t, f0, (0, 0, 0), "BEZIER")
        ease_move(t, "location", f0 + 4 + k * 3, f1, V(x0, y, 0), V(x0 + 34, y, 9 + k * 2), "LINEAR")
        ease_move(t, "rotation_euler", f0 + 4 + k * 3, f1, (0, 0, 0), (0.4, 2.4, 0.3), "LINEAR")
    cam(f0, f1, V(SX - 6, -3, 3.0), V(SX + 6, 0, 6.0), V(SX - 4, -3, 3.2), V(SX + 10, 0, 8.0), lens=22)


@scw()
def s_houses(f0, f1, used):
    for k, h in enumerate(FHOUSES):
        used.add(h)
        x0, y = FH_HOME[k].x, FH_HOME[k].y
        key_loc(h, f0, V(x0, y, 0), "BEZIER")
        key_rot(h, f0, (0, 0, 0), "BEZIER")
        ease_move(h, "location", f0 + 6 + k * 4, f1, V(x0, y, 0), V(x0 + 40, y - 2, 14), "LINEAR")
        ease_move(h, "rotation_euler", f0 + 6 + k * 4, f1, (0, 0, 0), (0.6, 1.6, 0.4), "LINEAR")
    jolt(f0 + 6, V(SX + 5, -7.8, 9), V(SX + 14, 18, 8), 0.8)
    cam(f0, f0 + 5, V(SX + 5, -7.8, 9), V(SX + 14, 18, 8))
    cam(f0 + 17, f1, V(SX + 5, -7.8, 9), V(SX + 14, 18, 8), V(SX + 6, -7.0, 9.5), V(SX + 24, 18, 12), lens=22)


@scw()
def s_wind(f0, f1, used):
    wind(f0, f1, V(SX, 0, 0), used)
    place(STK, f0, V(SX + 5.4, -7.4, 4.6), 0, "shock", used)       # hanging on to the lamp post
    key_rot(STK.root, f0, (0, math.radians(-82), 0))
    STK.arms_pose(f0, (-175, 0, 0), (-175, 0, 0), "CONSTANT")
    flail(STK, f0, f1, 4)
    STK.arms_pose(f0, (-175, 0, 0), (-175, 0, 0), "CONSTANT")
    for k, a in enumerate(FOLK[:3]):
        fling(a, f0 + k * 6, f1, V(SX - 30 - k * 5, 2.0 - k * 2, 2 + k), V(SX + 10 - k * 5, 2.0 - k * 2, 6 + k), used)
    cam(f0, f1, V(SX + 7.5, -9.6, 5.6), V(SX + 2.5, -7.4, 5.0), V(SX + 7.0, -9.4, 5.8), V(SX + 2.5, -7.4, 5.0), lens=24)


@scw()
def s_tornado(f0, f1, used):
    used.add(TORNADO)
    key_loc(TORNADO, f0, V(SX + 47, 92, 0), "LINEAR")
    key_loc(TORNADO, f1, V(SX + 62, 92, 0), "CONSTANT")
    key_scale(TORNADO, f0, 1.8)
    key_rot(TORNADO, f0, (0, 0, 0), "LINEAR")
    key_rot(TORNADO, f1, (0, math.radians(35), math.radians(720)), "CONSTANT")
    wind(f0, f1, V(SX + 50, 20, 0), used)
    cam(f0, f1, V(SX + 49, 1.0, 6.0), V(SX + 50, 92, 20), V(SX + 49, 2.0, 6.5), V(SX + 55, 92, 20), lens=30)


@scw()
def s_wave_far(f0, f1, used):
    used.add(WAVE)
    ease_move(WAVE, "location", f0, f1, V(SX - 150, 0, 0), V(SX - 40, 0, 0), "LINEAR")
    cam(f0, f1, V(SX + 40, -6, 36), V(SX - 80, 0, 12), V(SX + 36, -6, 34), V(SX - 80, 0, 14), lens=24)


@scw()
def s_wave_town(f0, f1, used):
    used.add(WAVE)
    ease_move(WAVE, "location", f0, f1, V(SX - 50, 0, 0), V(SX + 10, 0, 0), "LINEAR")
    STK.walk(f0, f1, V(SX - 4, 0.5, 0.07), V(SX + 6, 0.5, 0.07), 45, 6)
    used.add(STK)
    STK.face(f0, "shock")
    STK.arms_pose(f0, (-160, 0, -20), (-160, 0, 20), "CONSTANT")
    cam(f0, f1, V(SX + 12, -7, 3.0), V(SX - 6, 0, 8.0), V(SX + 14, -7, 3.2), V(SX - 6, 0, 12.0), lens=22)


@scw("pole")
def s_pole_wide(f0, f1, used):
    place(STK, f0, PL + V(0, 0, 0.05), 0, "smile", used)
    winter(f0, True)
    STK.wave(f0 + 10, f1 - 4, 12)
    cam(f0, f1, PL + V(6, -26, 9), PL + V(0, 4, 3.0), PL + V(3, -20, 7), PL + V(0, 4, 3.4), lens=24)


@scw("pole")
def s_pole_spin(f0, f1, used):
    place(STK, f0, PL + V(0, 0, 0.05), 0, "neutral", used)
    winter(f0, True)
    key_rot(STK.root, f0, (0, 0, 0), "LINEAR")
    key_rot(STK.root, f1, (0, 0, math.tau), "CONSTANT")
    STK.face(f0 + 30, "grin")
    cam(f0, f1, PL + V(0.4, -8.5, 5.4), PL + V(0, 0, 4.4), PL + V(0.4, -7.5, 5.6), PL + V(0, 0, 4.6), lens=28)


@scw()
def s_relax(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "smile", used)
    cup(f0, True)
    STK.arms_pose(f0, (0, 0, 0), (-70, 0, 20), "CONSTANT")
    STK.arms_pose(f0 + 30, (-150, 0, -40), (-70, 0, 20), "BEZIER")       # a thumbs-up wave
    STK.arms_pose(f0 + 60, (0, 0, 0), (-70, 0, 20), "BEZIER")
    STK.face(f0 + 26, "grin")
    folk_around(f0, used, [(-5, 6.4, 0), (5, 6.4, 0)])
    for a in FOLK[:2]:
        a.wave(f0 + 10, f1 - 10, 12)
    cam(f0, f1, V(SX - 5, -6.0, 4.6), V(SX, 6.4, 4.0), V(SX + 5, -5.0, 4.8), V(SX, 6.4, 4.2), lens=26)


@scw()
def s_question(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "smile", used)
    STK.arms_pose(f0 + 6, (0, 0, 0), (-92, 0, 0), "BEZIER")
    STK.arms_pose(f0, (0, 0, 0), (0, 0, 0), "BEZIER")
    STK.face(f0 + 8, "grin")
    cam(f0, f1, V(SX - 0.6, 0.4, 5.0), V(SX - 0.4, 6.4, 4.6), V(SX - 0.4, 1.4, 5.0), V(SX - 0.4, 6.4, 4.7), lens=28)


@scw()
def s_end(f0, f1, used):
    place(STK, f0, V(SX, 6.4, 0.27), 0, "grin", used)
    STK.wave(f0 + 4, f1 - 4, 12)
    cam(f0, f1, V(SX - 0.4, 1.4, 5.0), V(SX - 0.4, 6.4, 4.6), V(SX - 0.4, -1.6, 5.6), V(SX - 0.4, 6.4, 4.4), lens=28)


_tree0, _house0 = tree, house


def tree(*a, **k):
    r = _tree0(*a, **k)
    for o in group_objs(r):
        o.hide_render = True
    return r


def house(*a, **k):
    r = _house0(*a, **k)
    for o in group_objs(r):
        o.hide_render = True
    return r


def EP_INIT():
    max_top(1, -12.0)                 # Max's mansion (episode 1) stays underground here
    exposure(1, 0.0)
    winter(1, False)
    cup(1, False)
    for o in DIST_MARKS:
        hide([o], 1, True)
