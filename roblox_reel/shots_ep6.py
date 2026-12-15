"""Episode 6, "Don't Open the Door": at 3 AM Tung Tung Tung Sahur knocks, and every brainrot meme in town
comes to life. Leo runs, hides... and his phone starts playing the call.

Runs inside build_scene.py (story "shots_module"), so every helper there (key, cam, Actor, PROPS, shot,
set_night, ...) is in scope. Own random generator, so the shared town stays as in episode 1.
"""
R6 = random.Random(606)
EP_NIGHT = set()
EP_FLIP = set()


def rotz(v, deg):
    a = math.radians(deg)
    return V(v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


def torus(name, loc, R, r, material, parent=None, rot=(0, 0, 0), seg=24, rseg=8):
    verts, faces = [], []
    for i in range(seg):
        a = i / seg * math.tau
        for j in range(rseg):
            b = j / rseg * math.tau
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        i2 = (i + 1) % seg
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


def emit_mat(name, rgb, strength, rough=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = rough
    return m, b


def point_light(name, loc, energy, color, radius=0.5, parent=None):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size, d.use_shadow = energy, color, radius, False
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    if parent:
        o.parent = parent
    return d, o


def hide(objs, f, on):
    for o in objs:
        key(o, "hide_render", f, on)


def group_objs(root):
    return [root] + list(root.children_recursive)


def wf(beat, k):
    """Frame of word k of beat `beat` (from timings.json)."""
    return frame(T["beats"][beat]["words"][k]["start"])


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    a._face0 = facing
    used.add(a)


def sit(a, f, pos, facing, face, used):
    """Sitting (on the ground or a bed at pos.z), legs forward."""
    place(a, f, V(pos[0], pos[1], pos[2] - 1.75), facing, face, used)
    for h in a.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


def bob(a, f0, f1, amt, period):
    base = V(*a.root.location)
    a.bob(f0, f1, amt, period)
    key_loc(a.root, f1, base, "CONSTANT")        # hold still at the end (no drift toward the next key)


def run(a, f0, f1, p0, p1, period=8, arms=True):
    d = V(*p1) - V(*p0)
    key_rot(a.root, f0, (0, 0, math.atan2(d.x, -d.y)))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    f, s = f0, 1
    while f <= f1:
        g = math.radians(45) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        if arms:
            a.arms_pose(f, (-g * 57, 0, 0), (g * 57, 0, 0))
        f += period // 2
        s = -s


def zombie_walk(a, f0, f1, p0, p1, period=16):
    d = V(*p1) - V(*p0)
    key_rot(a.root, f0, (0, 0, math.atan2(d.x, -d.y)))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    a.arms_pose(f0, (-85, 0, 0), (-85, 0, 0), "CONSTANT")
    f, s = f0, 1
    while f <= f1:
        g = math.radians(18) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        key_rot(a.neck, f, (0, math.radians(10 * s), 0), "BEZIER")
        f += period // 2
        s = -s


# ----------------------------------------------------------------------------- night look + lights
GLASS_B = C["glass"].node_tree.nodes["Principled BSDF"]
GLASS_B.inputs["Emission Color"].default_value = (*hexc("#ffcf73"), 1)
EXPO = 0.75
FILL_D, FILL = point_light("CamFill", (0, 0.6, 0), 0, (0.78, 0.84, 1.0), 1.5, CAM)
LAMP_LIGHTS = {}
for (lx, ly) in ((-145, 7.6), (-115, 7.6), (-85, 7.6), (-160, -7.6), (-130, -7.6), (-100, -7.6)):
    LAMP_LIGHTS[(lx, ly)] = point_light(f"LampL{lx}_{ly}", (lx, ly, 6.6), 0, (1.0, 0.8, 0.5), 0.6)[0]
PORCH_D, _ = point_light("PorchLeo", (-110, 11.6, 4.4), 0, (1.0, 0.72, 0.42), 0.4)
SAMPORCH_D, _ = point_light("PorchSam", (-154, 11.6, 4.4), 0, (1.0, 0.72, 0.42), 0.4)
PINK_D, PINK_O = point_light("PinkSpill", (-154, 12.4, 2.6), 0, hexc("#ff5fc8"), 0.8)
KEY_D, KEY_O = point_light("KeyLight", PARK, 0, (0.75, 0.85, 1.0), 1.0)
GLOW_D, GLOW_O = point_light("PhoneGlow", PARK, 0, hexc("#9fd8ff"), 0.3)


def fill(f, e, interp="CONSTANT"):
    key(FILL_D, "energy", f, e, interp)


def lamps(f, e=900):
    for d in LAMP_LIGHTS.values():
        key(d, "energy", f, e)


def flicker(d, f0, f1, base=900, seed=1):
    rr = random.Random(seed)
    f = f0
    while f <= f1:
        key(d, "energy", f, base if rr.random() > 0.35 else base * 0.05)
        f += rr.choice((2, 3, 4, 6))
    key(d, "energy", f1, base)


def key_light(f, loc, e):
    key_loc(KEY_O, f, loc)
    key(KEY_D, "energy", f, e)


def glow(f, loc, e=60):
    key_loc(GLOW_O, f, loc)
    key(GLOW_D, "energy", f, e)


# ----------------------------------------------------------------------------- Leo (his skin can turn to wood)
C["leoskin"] = mat(hexc("#f5cd30"), rough=0.56)
LEO_SKIN_B = C["leoskin"].node_tree.nodes["Principled BSDF"]
WOOD_L = mat(hexc("#c48a52"), rough=0.75)
WOOD_D = mat(hexc("#6e4120"), rough=0.8)
WOOD_TOP = mat(hexc("#ecc895"), rough=0.7)
LEO = Actor("Leo", "red", "navy", skin="leoskin", hair="black", hair_style="spiky",
            faces=["smile", "grin", "open", "shock", "sad", "neutral", "sleep"])
LEO_BARK = []
for side in ("L", "R"):
    for k, z in enumerate((-1.55, -1.85)):
        LEO_BARK.append(box(f"leo_bark{side}{k}", (0.93, 0.93, 0.07), (0, 0, z), WOOD_D, LEO.arms[side], 0.01))
for k, (x, z, w, h) in enumerate(((-0.52, 0.7, 0.07, 0.7), (0.52, 0.62, 0.07, 0.55), (0.05, 1.18, 0.55, 0.07))):
    LEO_BARK.append(box(f"leo_barkh{k}", (w, 0.08, h), (x, -0.67, z), WOOD_D, LEO.neck, 0.01))
LEO_PHONE = empty("leo_phone", (0, -0.62, -1.9), LEO.arms["R"])
LEO_PHONE.rotation_euler = (math.radians(-20), 0, 0)
PHONE_BODY = mat(hexc("#1b1c22"), rough=0.3)
SCREEN_M, SCREEN_B = emit_mat("screen", hexc("#bfe6ff"), 3.0)
box("leo_ph_body", (0.62, 0.14, 1.05), (0, 0, 0), PHONE_BODY, LEO_PHONE, 0.06)
box("leo_ph_scr", (0.52, 0.03, 0.9), (0, -0.075, 0), SCREEN_M, LEO_PHONE, 0.02)
SKIN_RGB, WOOD_RGB = hexc("#f5cd30"), hexc("#b9854f")


def leo_wood(f, amt, interp="CONSTANT"):
    c = tuple(SKIN_RGB[i] + (WOOD_RGB[i] - SKIN_RGB[i]) * amt for i in range(3))
    key(LEO_SKIN_B.inputs["Base Color"], "default_value", f, (*c, 1), interp)
    for o in LEO_BARK:
        key_scale(o, f, max(0.01, min(1.0, (amt - 0.35) / 0.5)), interp)


def leo_phone(f, on):
    hide(group_objs(LEO_PHONE), f, not on)


# ----------------------------------------------------------------------------- Tung Tung Tung Sahur: a walking log with a bat
TUNG = prop("tung")
TB = empty("TungBody", (0, 0, 0), TUNG)
prim("cyl", "tg_log", (0, 0, 4.7), (1.05, 1.05, 4.6), WOOD_L, TB, seg=18)
prim("cyl", "tg_cap", (0, 0, 7.01), (1.0, 1.0, 0.04), WOOD_TOP, TB, seg=18)
for k, r in enumerate((0.25, 0.5, 0.75)):
    torus(f"tg_ring{k}", (0, 0, 7.04), r, 0.025, WOOD_D, TB, seg=20, rseg=4)
for k, z in enumerate((2.55, 6.85)):
    torus(f"tg_band{k}", (0, 0, z), 1.06, 0.06, WOOD_D, TB, seg=20, rseg=5)
for k in range(9):
    a = math.radians(-40 + k * 32)        # bark lines around the back and sides (the face is at -Y)
    box(f"tg_bark{k}", (0.1, 0.06, 3.6 - (k % 3) * 0.7), (math.sin(a) * 1.04, math.cos(a) * 1.04, 4.6 + (k % 2) * 0.4),
        WOOD_D, TB, 0.02, rot=(0, 0, -a))
TUNG_EYE_M = mat(hexc("#ffffff"), rough=0.3, emit=0.25)
for x in (-1, 1):
    prim("sphere", f"tg_eye{x}", (0.42 * x, -0.95, 5.85), (0.36, 0.22, 0.44), TUNG_EYE_M, TB, sub=2, smooth=True)
    box(f"tg_brow{x}", (0.62, 0.12, 0.14), (0.42 * x, -1.06, 6.45), WOOD_D, TB, 0.03, rot=(0, math.radians(14 * x), 0))
TG_PUPILS = [prim("sphere", f"tg_pupil{x}", (0.42 * x, -1.13, 5.8), (0.15, 0.08, 0.17), C["black"], TB, sub=1)
             for x in (-1, 1)]
TG_MOUTH = box("tg_mouth", (0.55, 0.08, 0.1), (0, -1.06, 5.0), WOOD_D, TB, 0.03)
TG_GRIN = empty("tg_grin", (0, -1.05, 5.05), TB)
for k in range(5):
    a = (k - 2) * 0.32
    box(f"tg_grin{k}", (0.26, 0.08, 0.11), (math.sin(a) * 0.62, 0, 0.62 - math.cos(a) * 0.62), C["black"], TG_GRIN, 0.02,
        rot=(0, -a, 0))
TG_ARMS, TG_HIPS = {}, {}
for side, x in (("L", 1.05), ("R", -1.05)):
    sh = empty(f"tg_sh{side}", (x, 0, 5.3), TB)
    prim("cyl", f"tg_arm{side}", (0, 0, -1.3), (0.17, 0.17, 2.6), WOOD_L, sh, seg=8)
    prim("sphere", f"tg_hand{side}", (0, 0, -2.65), (0.27, 0.27, 0.27), WOOD_L, sh, sub=1)
    TG_ARMS[side] = sh
for side, x in (("L", 0.45), ("R", -0.45)):
    hp = empty(f"tg_hip{side}", (x, 0, 2.45), TUNG)
    prim("cyl", f"tg_leg{side}", (0, 0, -1.15), (0.2, 0.2, 2.3), WOOD_L, hp, seg=8)
    box(f"tg_foot{side}", (0.45, 0.75, 0.24), (0, -0.18, -2.3), WOOD_D, hp, 0.06)
    TG_HIPS[side] = hp
BAT = empty("tg_bat", (0, 0, -2.65), TG_ARMS["R"])
prim("cone", "tg_batbody", (0, 0, -1.6), (0.24, 0.24, 3.2), WOOD_D, BAT, seg=10, r2=0.45)
prim("sphere", "tg_batend", (0, 0, -3.2), (0.24, 0.24, 0.12), WOOD_D, BAT, sub=1)


def tung_place(f, pos, facing, used, grin=False):
    used.add(TUNG)
    key_loc(TUNG, f, pos)
    key_rot(TUNG, f, (0, 0, math.radians(facing)))
    key_rot(TB, f, (0, 0, 0))
    key_loc(TB, f, (0, 0, 0))
    for e in list(TG_ARMS.values()) + list(TG_HIPS.values()):
        key_rot(e, f, (0, 0, 0))
    key_rot(TG_ARMS["R"], f, (math.radians(-25), 0, 0))
    key_rot(BAT, f, (math.radians(-35), 0, 0))
    tung_grin(f, grin)
    tung_look(f, 0, 0)


def tung_grin(f, on):
    hide(group_objs(TG_GRIN), f, not on)
    key(TG_MOUTH, "hide_render", f, on)


def tung_look(f, dx, dz, interp="CONSTANT"):
    for p, x in zip(TG_PUPILS, (-1, 1)):
        key_loc(p, f, (0.42 * x + dx, -1.13, 5.8 + dz), interp)


def tung_walk(f0, f1, p0, p1, period=18, drag=True):
    d = V(*p1) - V(*p0)
    key_rot(TUNG, f0, (0, 0, math.atan2(d.x, -d.y)))
    ease_move(TUNG, "location", f0, f1, p0, p1, "LINEAR")
    f, s = f0, 1
    while f <= f1:
        g = math.radians(22) * s
        key_rot(TG_HIPS["L"], f, (g, 0, 0), "BEZIER")
        key_rot(TG_HIPS["R"], f, (-g, 0, 0), "BEZIER")
        key_rot(TB, f, (0, math.radians(4 * s), 0), "BEZIER")
        key_rot(TG_ARMS["L"], f, (-g, 0, 0), "BEZIER")
        f += period // 2
        s = -s
    if drag:      # bat hangs and trails on the ground
        key_rot(TG_ARMS["R"], f0, (math.radians(15), 0, 0))
        key_rot(BAT, f0, (math.radians(40), 0, 0))


def tung_slam(f):
    """Raise the bat over the head, then bring it down hard at frame f."""
    key_rot(TG_ARMS["R"], f - 9, (math.radians(-20), 0, 0), "BEZIER")
    key_rot(BAT, f - 9, (math.radians(-30), 0, 0), "BEZIER")
    key_rot(TG_ARMS["R"], f - 3, (math.radians(-175), 0, math.radians(-10)), "BEZIER")
    key_rot(BAT, f - 3, (math.radians(-10), 0, 0), "BEZIER")
    key_rot(TG_ARMS["R"], f, (math.radians(-40), 0, 0), "BEZIER")
    key_rot(BAT, f, (math.radians(-35), 0, 0), "BEZIER")
    key_rot(TB, f - 3, (math.radians(-6), 0, 0), "BEZIER")
    key_rot(TB, f, (math.radians(8), 0, 0), "BEZIER")
    key_rot(TB, f + 5, (0, 0, 0), "BEZIER")


def tung_raise(f, up=True, interp="BEZIER"):
    key_rot(TG_ARMS["R"], f, (math.radians(-165 if up else -25), 0, math.radians(-12 if up else 0)), interp)
    key_rot(BAT, f, (math.radians(-15 if up else -35), 0, 0), interp)


# ----------------------------------------------------------------------------- brainrot heads (for townsfolk who heard the call)
CUP_M = mat(hexc("#fbf7f0"), rough=0.25)
COFFEE_M = mat(hexc("#8a5a2b"), rough=0.4)
FOAM_M = mat(hexc("#f3e2c6"), rough=0.6)
BANANA_M = mat(hexc("#ffd93b"), rough=0.5)
MONKEY_M = mat(hexc("#7a4a2a"), rough=0.7)
MONKEY_FACE = mat(hexc("#e8b98a"), rough=0.7)


def cup_head(name, parent, z0=0.0):
    g = empty(name, (0, 0, z0), parent)
    prim("cyl", name + "_saucer", (0, 0, 0.06), (1.0, 1.0, 0.1), CUP_M, g, seg=20)
    prim("cyl", name + "_cup", (0, 0, 0.72), (0.74, 0.74, 1.25), CUP_M, g, seg=20)
    prim("cyl", name + "_coffee", (0, 0, 1.33), (0.66, 0.66, 0.05), COFFEE_M, g, seg=20)
    prim("sphere", name + "_foam1", (-0.12, -0.08, 1.37), (0.26, 0.22, 0.05), FOAM_M, g, sub=1)
    prim("sphere", name + "_foam2", (0.12, -0.08, 1.37), (0.26, 0.22, 0.05), FOAM_M, g, sub=1)
    torus(name + "_handle", (0.86, 0, 0.75), 0.3, 0.08, CUP_M, g, rot=(math.radians(90), 0, 0), seg=14, rseg=5)
    return g


def log_head(name, parent):
    g = empty(name, (0, 0, 0), parent)
    prim("cyl", name + "_log", (0, 0, 0.72), (0.72, 0.72, 1.4), WOOD_L, g, seg=14)
    prim("cyl", name + "_cap", (0, 0, 1.43), (0.68, 0.68, 0.03), WOOD_TOP, g, seg=14)
    for x in (-1, 1):
        prim("sphere", f"{name}_eye{x}", (0.28 * x, -0.66, 0.85), (0.22, 0.12, 0.27), TUNG_EYE_M, g, sub=1)
        prim("sphere", f"{name}_pup{x}", (0.28 * x, -0.75, 0.82), (0.09, 0.05, 0.1), C["black"], g, sub=1)
    box(name + "_mouth", (0.36, 0.06, 0.07), (0, -0.72, 0.38), WOOD_D, g, 0.02)
    return g


def banana_head(name, parent):
    g = empty(name, (0, 0, 0), parent)
    box(name + "_face", (1.2, 1.2, 1.2), (0, 0, 0.68), MONKEY_M, g, 0.3)
    box(name + "_muzzle", (0.9, 0.2, 0.7), (0, -0.62, 0.5), MONKEY_FACE, g, 0.15)
    for x in (-1, 1):
        prim("sphere", f"{name}_eye{x}", (0.26 * x, -0.62, 0.98), (0.14, 0.08, 0.16), C["black"], g, sub=1)
        prim("sphere", f"{name}_ear{x}", (0.72 * x, 0, 0.8), (0.2, 0.12, 0.25), MONKEY_FACE, g, sub=1)
    for k in range(4):     # banana peel petals around the head
        a = k / 4 * math.tau + math.pi / 4
        box(f"{name}_peel{k}", (0.55, 0.18, 1.6), (math.cos(a) * 0.62, math.sin(a) * 0.62, 1.0), BANANA_M, g, 0.08,
            rot=(math.sin(a) * -0.35, math.cos(a) * 0.35, 0))
    prim("cone", name + "_tip", (0, 0, 1.9), (0.22, 0.22, 0.5), MONKEY_M, g, seg=6)
    return g


BRAIN_MAKERS = {"log": log_head, "cup": cup_head, "banana": banana_head}
TOWNFOLK = [CROWD[k] for k in range(12)]
HUMAN = {}
BRAIN = {}
for k, a in enumerate(TOWNFOLK):
    face_objs = set(a.faces.values())
    HUMAN[a.name] = [c for c in a.neck.children if c not in face_objs]
    BRAIN[a.name] = {kind: mk(f"bh_{a.name}_{kind}", a.neck) for kind, mk in BRAIN_MAKERS.items()}


def brain(a, f, kind):
    """kind None: normal head. Otherwise the head becomes a log, a coffee cup or a banana monkey."""
    for kd, g in BRAIN[a.name].items():
        hide(group_objs(g), f, kd != kind)
    if kind:
        hide(HUMAN[a.name] + list(a.faces.values()), f, True)
    else:
        hide(HUMAN[a.name], f, False)


# ----------------------------------------------------------------------------- Sam = Ballerina Cappuccina
SAM_TUTU = mat(hexc("#ffb3dc"), rough=0.6)


def tutu(a):
    prim("cyl", a.name + "_tutu1", (0, 0, 2.15), (1.75, 1.75, 0.22), SAM_TUTU, a.root, seg=20)
    prim("cyl", a.name + "_tutu2", (0, 0, 2.38), (1.45, 1.45, 0.2), C["pink"], a.root, seg=20)


SAM = Actor("Sam", "pink", "pink", skin="skin", extras=[tutu], faces=["smile"])
SAM_CUP = cup_head("sam_cup", SAM.neck)
SAM_HIDE = [SAM.head] + list(SAM.faces.values())
SAM.faces = {}


def ballet(a, f0, f1, spin_per=18, center=None):
    """Arms up in a circle, one leg tucked, spinning."""
    a.arms_pose(f0, (-172, 18, 0), (-172, -18, 0), "CONSTANT")
    key_rot(a.hips["L"], f0, (math.radians(-55), 0, math.radians(-20)))
    f, ang = f0, a._face0
    while f <= f1 + spin_per:
        key_rot(a.root, f, (0, 0, math.radians(ang)), "LINEAR")
        f += spin_per // 2
        ang += 180


# ----------------------------------------------------------------------------- Tralalero Tralala: a shark on three legs in blue sneakers
TRA = prop("tralalero")
SHARK = mat(hexc("#7f9fc6"), rough=0.35)
SHARK_D = mat(hexc("#4d6f9c"), rough=0.4)
BELLY = mat(hexc("#eef4fb"), rough=0.4)
SNEAK_B = mat(hexc("#2f6bff"), rough=0.45)
TRA_BODY = empty("TraBody", (0, 0, 3.9), TRA)
prim("sphere", "tr_body", (0, 0, 0), (1.05, 2.6, 1.15), SHARK, TRA_BODY, sub=3, smooth=True)
prim("sphere", "tr_belly", (0, -0.25, -0.35), (0.92, 2.2, 0.78), BELLY, TRA_BODY, sub=3, smooth=True)
prim("cone", "tr_fin", (0, 0.4, 1.35), (0.16, 1.0, 1.4), SHARK_D, TRA_BODY, seg=3, rot=(math.radians(-15), 0, 0))
for k, sgn in enumerate((-1, 1)):
    box(f"tr_tail{k}", (0.14, 1.4, 0.6), (0, 3.0, 0.45 * sgn), SHARK_D, TRA_BODY, 0.1, rot=(math.radians(-40 * sgn), 0, 0))
TRA_FINS = []
for x in (-1, 1):
    e = empty(f"tr_pfin{x}", (0.95 * x, -0.6, -0.3), TRA_BODY)
    box(f"tr_pfinb{x}", (0.7, 0.8, 0.1), (0.35 * x, 0, 0), SHARK_D, e, 0.04)
    TRA_FINS.append(e)
    prim("sphere", f"tr_eye{x}", (0.62 * x, -1.95, 0.42), (0.16, 0.12, 0.18), C["black"], TRA_BODY, sub=1)
    prim("sphere", f"tr_eyeh{x}", (0.66 * x, -2.04, 0.48), (0.05, 0.03, 0.05), C["white"], TRA_BODY, sub=1)
box("tr_mouth", (1.0, 0.3, 0.16), (0, -2.38, -0.3), mat(hexc("#7a2033")), TRA_BODY, 0.05)
for k in range(6):
    prim("cone", f"tr_tooth{k}", (-0.42 + k * 0.17, -2.48, -0.2), (0.07, 0.07, 0.16), C["white"], TRA_BODY, seg=4,
         rot=(math.radians(180), 0, 0))
TRA_HIPS = []
for k, x in enumerate((-0.6, 0.0, 0.6)):
    h = empty(f"tr_hip{k}", (x, 0.3 * (k == 1), 2.8), TRA)
    box(f"tr_leg{k}", (0.4, 0.4, 2.1), (0, 0, -1.05), SHARK, h, 0.1)
    box(f"tr_sock{k}", (0.46, 0.46, 0.3), (0, 0, -1.95), C["white"], h, 0.05)
    box(f"tr_shoe{k}", (0.62, 1.1, 0.44), (0, -0.2, -2.3), SNEAK_B, h, 0.14)
    box(f"tr_sole{k}", (0.66, 1.16, 0.14), (0, -0.2, -2.52), C["white"], h, 0.05)
    box(f"tr_stripe{k}", (0.64, 0.45, 0.1), (0, -0.12, -2.22), C["white"], h, 0.03, rot=(math.radians(25), 0, 0))
    TRA_HIPS.append(h)


def tra_place(f, pos, facing, used):
    used.add(TRA)
    key_loc(TRA, f, pos)
    key_rot(TRA, f, (0, 0, math.radians(facing)))
    key_rot(TRA_BODY, f, (0, 0, 0))
    key_loc(TRA_BODY, f, (0, 0, 3.9))


def tra_run(f0, f1, period=6):
    f, s = f0, 1
    while f <= f1:
        for k, h in enumerate(TRA_HIPS):
            key_rot(h, f, (math.radians(50 * s * (1 if k != 1 else -1)), 0, 0), "BEZIER")
        key_rot(TRA_BODY, f, (0, math.radians(12 * s), math.radians(10 * s)), "BEZIER")
        key_loc(TRA_BODY, f, (0, 0, 3.9 + (0.35 if s > 0 else 0)), "BEZIER")
        for e, sg in zip(TRA_FINS, (-1, 1)):
            key_rot(e, f, (0, math.radians(40 * s * sg), 0), "BEZIER")
        f += period // 2
        s = -s


# ----------------------------------------------------------------------------- Bombardiro Crocodilo: a crocodile bomber plane
BOMBER = prop("bombardiro")
CROC = mat(hexc("#4f9a3c"), rough=0.5)
CROC_L = mat(hexc("#9fd46a"), rough=0.5)
PLANE_M = mat(hexc("#6d7a58"), rough=0.45)
PLANE_D = mat(hexc("#3b4236"), rough=0.4)
prim("cyl", "bd_fus", (0, 0.4, 0), (1.3, 1.3, 7.6), CROC, BOMBER, seg=16, rot=(math.radians(90), 0, 0))
prim("sphere", "bd_neck", (0, -3.5, 0), (1.3, 1.3, 1.3), CROC, BOMBER, sub=2, smooth=True)
box("bd_jawU", (1.7, 3.4, 0.62), (0, -5.3, 0.3), CROC, BOMBER, 0.2)
box("bd_jawL", (1.55, 3.1, 0.45), (0, -5.15, -0.45), CROC_L, BOMBER, 0.15)
box("bd_mouth", (1.45, 3.0, 0.2), (0, -5.15, -0.08), mat(hexc("#b8324a")), BOMBER, 0.05)
for k in range(7):
    for x in (-1, 1):
        prim("cone", f"bd_toothU{k}{x}", (0.7 * x, -3.9 - k * 0.42, -0.05), (0.09, 0.09, 0.22), C["white"], BOMBER,
             seg=4, rot=(math.radians(180), 0, 0))
for x in (-1, 1):
    prim("sphere", f"bd_bump{x}", (0.5 * x, -4.0, 0.85), (0.38, 0.38, 0.38), CROC, BOMBER, sub=1)
    prim("sphere", f"bd_eye{x}", (0.52 * x, -4.2, 1.02), (0.26, 0.2, 0.26), C["white"], BOMBER, sub=1)
    prim("sphere", f"bd_pupil{x}", (0.52 * x, -4.4, 1.05), (0.1, 0.06, 0.16), C["black"], BOMBER, sub=1)
    prim("sphere", f"bd_nost{x}", (0.3 * x, -6.85, 0.62), (0.09, 0.09, 0.06), C["black"], BOMBER, sub=1)
for k in range(6):
    prim("cone", f"bd_scute{k}", (0, -2.0 + k * 1.1, 1.25), (0.25, 0.25, 0.4), CROC_L, BOMBER, seg=4)
box("bd_wing", (15.0, 2.8, 0.32), (0, -0.4, 0.1), PLANE_M, BOMBER, 0.12)
box("bd_wingstripe", (15.04, 0.6, 0.34), (0, -1.2, 0.1), mat(hexc("#e8d24a")), BOMBER, 0.05)
BD_PROPS = []
for x in (-4.4, 4.4):
    prim("cyl", f"bd_eng{x}", (x, -1.4, -0.15), (0.6, 0.6, 2.4), PLANE_D, BOMBER, seg=12, rot=(math.radians(90), 0, 0))
    pr = empty(f"bd_prop{x}", (x, -2.7, -0.15), BOMBER)
    box(f"bd_blade{x}", (0.22, 0.08, 2.8), (0, 0, 0), PLANE_D, pr, 0.04)
    box(f"bd_blade2{x}", (2.8, 0.08, 0.22), (0, 0, 0), PLANE_D, pr, 0.04)
    BD_PROPS.append(pr)
box("bd_tailfin", (0.26, 2.0, 2.4), (0, 4.0, 1.5), PLANE_M, BOMBER, 0.1)
box("bd_tailplane", (5.6, 1.5, 0.22), (0, 4.1, 0.35), PLANE_M, BOMBER, 0.08)
prim("cone", "bd_tailcone", (0, 4.9, 0), (1.2, 1.2, 1.6), CROC, BOMBER, seg=16, rot=(math.radians(-90), 0, 0), r2=0.3)

BOMB = prop("bomb")
prim("sphere", "bm_body", (0, 0, 0), (0.55, 0.55, 1.0), mat(hexc("#2a2d33"), rough=0.35), BOMB, sub=2, smooth=True)
prim("cone", "bm_tip", (0, 0, -0.9), (0.3, 0.3, 0.3), C["red"], BOMB, seg=10, rot=(math.radians(180), 0, 0))
for k in range(4):
    box(f"bm_fin{k}", (0.06, 0.7, 0.6), (0, 0, 0.95), PLANE_D, BOMB, 0.02, rot=(0, 0, k * math.pi / 2))


def bomber_fly(f0, f1, p0, p1, used, bank=10):
    used.add(BOMBER)
    d = V(*p1) - V(*p0)
    key_rot(BOMBER, f0, (0, math.radians(bank), math.atan2(d.x, -d.y)))
    ease_move(BOMBER, "location", f0, f1, p0, p1, "LINEAR")
    for pr in BD_PROPS:
        key_rot(pr, f0, (0, 0, 0), "LINEAR")
        key_rot(pr, f1, (0, math.radians((f1 - f0) * 60), 0), "LINEAR")


# ----------------------------------------------------------------------------- poof cloud (brainrot transformation)
POOF = prop("poof")
POOF_BITS = []
for j in range(12):
    a_ = j / 12 * math.tau
    col = ("#ff7ad9", "#b48cff", "#ffd1f2", "#8fe3ff")[j % 4]
    POOF_BITS.append(prim("sphere", f"pf{j}", (math.cos(a_) * 1.2, math.sin(a_) * 1.2, (j % 3) * 1.0 + 0.6),
                          (1.3, 1.3, 1.2), mat(hexc(col), rough=0.9, emit=0.6), POOF, sub=2, smooth=True))
STARS = []
for j in range(10):
    a_ = j / 10 * math.tau
    STARS.append(box(f"pfstar{j}", (0.3, 0.3, 0.3), (math.cos(a_) * 2.6, math.sin(a_) * 2.6, 1.5 + (j % 3) * 1.2),
                     mat(hexc("#fff2a0"), emit=5.0), POOF, 0.02, rot=(0.6, 0.6, 0)))


def poof(f0, center, used, dur=16):
    used.add(POOF)
    key_loc(POOF, f0, center)
    for b in POOF_BITS:
        key_scale(b, f0, 0.05, "BEZIER")
        key_scale(b, f0 + 6, 1.25, "BEZIER")
        key_scale(b, f0 + dur, 0.01, "CONSTANT")
    for b in STARS:
        key_scale(b, f0, 0.01, "BEZIER")
        key_scale(b, f0 + 8, 1.0, "BEZIER")
        key_scale(b, f0 + dur + 8, 0.01, "CONSTANT")


# ----------------------------------------------------------------------------- props in town
LEO_HOUSE = V(-110, 18, 0)
SAM_HOUSE = V(-154, 18, 0)
NOTE = empty("door_note", (-110, 12.78, 2.9))
box("note_paper", (1.7, 0.05, 1.2), (0, 0, 0), C["cream"], NOTE, 0.02, rot=(0, math.radians(4), 0))
text("note_t1", "DON'T OPEN", (0, -0.05, 0.22), 0.3, C["red"], NOTE, extrude=0.01)
text("note_t2", "AT 3 AM!", (0, -0.05, -0.22), 0.3, C["red"], NOTE, extrude=0.01)
SAM_DOOR = [bpy.data.objects["H1_-154_door"], bpy.data.objects["H1_-154_knob"]]
SAM_DARK = box("sam_doorway", (2.2, 0.3, 3.6), (-154, 12.98, 1.8), mat(hexc("#2a0f24"), emit=0.6), bevel=0.02)
BINS = V(-146.5, 9.2, 0)
for k, dx in enumerate((-1.1, 1.1)):
    prim("cyl", f"bin{k}", (BINS.x + dx, BINS.y, 1.15), (0.95, 0.95, 2.3), mat(hexc("#2f7d4a"), rough=0.6), seg=14)
    prim("cyl", f"binlid{k}", (BINS.x + dx, BINS.y, 2.38), (1.02, 1.02, 0.18), mat(hexc("#245f38")), seg=14)
SHARDS = prop("shards")
SHARD_BITS = [box(f"shard{j}", (0.28, 0.06, 0.4), (0, 0, 0), mat(hexc("#cdeeff"), rough=0.1, emit=0.6), SHARDS, 0.01,
                  rot=(j, j * 0.7, j * 1.3)) for j in range(10)]


def shards(f0, center, used, dur=14):
    used.add(SHARDS)
    key_loc(SHARDS, f0, center)
    rr = random.Random(3)
    for b in SHARD_BITS:
        key_loc(b, f0, (0, 0, 0), "LINEAR")
        key_loc(b, f0 + dur, (rr.uniform(-2.5, 2.5), rr.uniform(-4.0, -1.5), rr.uniform(-4.0, -1.0)), "CONSTANT")


# ----------------------------------------------------------------------------- Leo's room (built away from the town)
ROOM = V(-60, 150, 0)
RW = mat(hexc("#5b6aa8"), rough=0.8)
box("rm_floor", (16.4, 12.4, 0.3), ROOM + V(0, 0, 0.15), mat(hexc("#8a5a34"), rough=0.7), bevel=0.02)
box("rm_back", (16.8, 0.4, 8.8), ROOM + V(0, 6.2, 4.4), RW, bevel=0.02)
box("rm_front", (16.8, 0.4, 8.8), ROOM + V(0, -6.2, 4.4), RW, bevel=0.02)
box("rm_left", (0.4, 12.4, 8.8), ROOM + V(-8.2, 0, 4.4), RW, bevel=0.02)
box("rm_right", (0.4, 12.4, 8.8), ROOM + V(8.2, 0, 4.4), RW, bevel=0.02)
box("rm_ceil", (16.8, 12.8, 0.3), ROOM + V(0, 0, 8.8), mat(hexc("#3c467a")), bevel=0.02)
# window (night outside) on the back wall
box("rm_win", (3.4, 0.1, 3.0), ROOM + V(1.6, 5.96, 5.0), mat(hexc("#1a2a66"), emit=0.9), bevel=0.02)
box("rm_winV", (0.16, 0.14, 3.0), ROOM + V(1.6, 5.9, 5.0), C["white"], bevel=0.02)
box("rm_winH", (3.4, 0.14, 0.16), ROOM + V(1.6, 5.9, 5.0), C["white"], bevel=0.02)
for dx, dz in ((-1.7, 0), (1.7, 0), (0, -1.5), (0, 1.5)):
    box(f"rm_winF{dx}{dz}", (0.2 if dx else 3.6, 0.2, 3.2 if dx else 0.2), ROOM + V(1.6 + dx, 5.9, 5.0 + dz), C["white"],
        bevel=0.02)
prim("sphere", "rm_moon", ROOM + V(2.3, 5.88, 5.7), (0.42, 0.05, 0.42), mat((1, 0.96, 0.8), emit=4.0), sub=2)
# door with a peephole on the right wall
RDOOR = empty("rm_door", ROOM + V(7.95, 0, 0.3))
box("rm_doorp", (0.22, 2.8, 5.4), (0, 0, 2.7), C["darkwood"], RDOOR, 0.06)
for dz in (1.2, 3.8):
    box(f"rm_doorpanel{dz}", (0.26, 2.0, 1.6), (-0.02, 0, dz), C["wood"], RDOOR, 0.04)
prim("sphere", "rm_knob", (-0.22, -0.95, 2.5), (0.16, 0.16, 0.16), C["gold"], RDOOR, sub=1)
prim("cyl", "rm_peep", (-0.13, 0, 4.4), (0.11, 0.11, 0.08), C["gold"], RDOOR, seg=12, rot=(0, math.radians(90), 0))
# bed, nightstand, clock, rug, poster
BED = ROOM + V(-5.0, 2.4, 0)
box("bd_frame", (3.8, 6.6, 1.0), BED + V(0, 0, 0.8), C["darkwood"], bevel=0.08)
box("bd_mattress", (3.6, 6.4, 0.6), BED + V(0, 0, 1.55), C["white"], bevel=0.15)
box("bd_head", (3.8, 0.3, 3.2), BED + V(0, 3.4, 1.9), C["darkwood"], bevel=0.1)
box("bd_pillow", (2.6, 1.1, 0.5), BED + V(0, 2.6, 2.05), C["white"], bevel=0.2)
BLANKET = box("bd_blanket", (3.7, 3.8, 0.9), BED + V(0, -0.9, 2.2), mat(hexc("#3a5bd9"), rough=0.8), bevel=0.25)
NS = ROOM + V(-2.2, 4.9, 0)
box("ns_body", (1.6, 1.4, 1.9), NS + V(0, 0, 1.25), C["wood"], bevel=0.06)
box("clk_body", (1.3, 0.55, 0.75), NS + V(0, -0.1, 2.58), C["black"], bevel=0.08)
CLK_RED = mat(hexc("#ff3b3b"), emit=4.0)
CLK_259 = text("clk_259", "2:59", NS + V(0, -0.39, 2.56), 0.5, CLK_RED, extrude=0.01)
CLK_300 = text("clk_300", "3:00", NS + V(0, -0.39, 2.56), 0.5, CLK_RED, extrude=0.01)
prim("cyl", "ns_lampbase", NS + V(0.45, 0.3, 2.35), (0.18, 0.18, 0.3), C["grey"], seg=10)
prim("cone", "ns_shade", NS + V(0.45, 0.3, 2.95), (0.45, 0.45, 0.6), mat(hexc("#ffe7a8"), emit=1.2), seg=14, r2=0.55)
box("rm_rug", (5.0, 3.6, 0.05), ROOM + V(1.5, -0.8, 0.32), mat(hexc("#e86fa8"), rough=0.9), bevel=0.02)
box("rm_poster", (0.06, 2.4, 3.0), ROOM + V(-7.96, -1.5, 5.0), mat(hexc("#ffcc22"), emit=0.3), bevel=0.02)
text("rm_poster_t", "GG", ROOM + V(-7.92, -1.5, 5.0), 1.1, C["red"], rot=(math.radians(90), 0, math.radians(-90)),
     extrude=0.02)
ROOM_LAMP_D, _ = point_light("RoomLamp", NS + V(0.45, -0.6, 3.4), 0, (1.0, 0.75, 0.45), 0.6)
MOON_D, _ = point_light("RoomMoon", ROOM + V(1.6, 4.2, 5.6), 0, (0.55, 0.65, 1.0), 1.5)
DOOR_GAP_M, DOOR_GAP_B = emit_mat("doorgap", hexc("#ff4a2a"), 0.0)
DOOR_GAP = box("rm_doorgap", (0.1, 2.6, 0.1), ROOM + V(7.82, 0, 0.36), DOOR_GAP_M, bevel=0)


def room_on(f, lamp=220, moon=300):
    key(ROOM_LAMP_D, "energy", f, lamp)
    key(MOON_D, "energy", f, moon)


def clock(f, three):
    key(CLK_259, "hide_render", f, three)
    key(CLK_300, "hide_render", f, not three)


def door_shake(f, amp=5):
    for k, a in enumerate((amp, -amp * 0.7, amp * 0.4, 0)):
        key_rot(RDOOR, f + k * 2, (0, 0, math.radians(a)), "BEZIER" if k < 3 else "CONSTANT")
    key_loc(RDOOR, f, ROOM + V(7.95, 0, 0.3), "BEZIER")
    key_loc(RDOOR, f + 1, ROOM + V(7.75, 0, 0.3), "BEZIER")
    key_loc(RDOOR, f + 5, ROOM + V(7.95, 0, 0.3), "CONSTANT")


# ----------------------------------------------------------------------------- the big phone (close-ups)
BIGP = prop("bigphone")
box("bp_body", (3.3, 0.3, 6.2), (0, 0, 0), PHONE_BODY, BIGP, 0.35)
box("bp_screen", (3.0, 0.05, 5.6), (0, -0.16, 0), mat(hexc("#0d1226"), emit=0.9), BIGP, 0.2)
W_EM = mat(hexc("#ffffff"), emit=2.0)
R_EM = mat(hexc("#ff3b3b"), emit=3.0)
BP_LOCK = empty("bp_lock", (0, -0.2, 0), BIGP)
text("bp_time", "3:07", (0, 0, 1.6), 1.0, W_EM, BP_LOCK, extrude=0.01)
text("bp_date", "AM", (0, 0, 0.85), 0.35, W_EM, BP_LOCK, extrude=0.01)
BP_NOTE = empty("bp_note", (0, -0.24, -0.4), BIGP)
box("bpn_card", (2.7, 0.04, 1.2), (0, 0, 0), mat(hexc("#f4f6fb"), emit=0.9), BP_NOTE, 0.25)
box("bpn_icon", (0.6, 0.05, 0.6), (-0.9, -0.03, 0.12), R_EM, BP_NOTE, 0.12)
prim("cone", "bpn_play", (-0.88, -0.07, 0.12), (0.18, 0.18, 0.03), C["white"], BP_NOTE, rot=(math.radians(90), math.radians(90), 0), seg=3)
text("bpn_t1", "NEW VIDEO", (0.35, -0.04, 0.2), 0.3, mat(hexc("#15161c"), emit=0.2), BP_NOTE, extrude=0.005)
text("bpn_t2", "tung tung tung...", (0.35, -0.04, -0.2), 0.2, mat(hexc("#555b66"), emit=0.2), BP_NOTE, extrude=0.005)
BP_VID = empty("bp_vid", (0, -0.2, 0), BIGP)
box("bpv_bg", (3.0, 0.03, 3.2), (0, 0, 0.9), mat(hexc("#0a0a10"), emit=0.5), BP_VID, 0.05)
box("bpv_log", (1.6, 0.04, 3.0), (0, -0.02, 0.9), mat(hexc("#c48a52"), emit=0.8), BP_VID, 0.2)
for x in (-1, 1):
    prim("sphere", f"bpv_eye{x}", (0.36 * x, -0.06, 1.5), (0.28, 0.03, 0.34), mat(hexc("#ffffff"), emit=1.5), BP_VID, sub=1)
    prim("sphere", f"bpv_pup{x}", (0.36 * x, -0.09, 1.46), (0.12, 0.02, 0.14), C["black"], BP_VID, sub=1)
box("bpv_mouth", (0.5, 0.03, 0.08), (0, -0.06, 0.8), mat(hexc("#5a3418")), BP_VID, 0.01)
box("bpv_bat", (0.22, 0.03, 2.2), (1.05, -0.04, 0.9), mat(hexc("#6e4120"), emit=0.6), BP_VID, 0.05,
    rot=(0, math.radians(-20), 0))
box("bpv_barbg", (2.6, 0.03, 0.1), (0, -0.04, -1.0), mat(hexc("#444a58"), emit=0.6), BP_VID, 0.01)
BP_BAR = box("bpv_bar", (2.6, 0.04, 0.12), (-1.3, -0.05, -1.0), R_EM, BP_VID, 0.01)
BP_BAR.data = BP_BAR.data.copy()
for o_ in BP_BAR.data.vertices:            # grow from the left edge
    o_.co.x += 1.3
text("bpv_title", "TUNG TUNG TUNG SAHUR", (0, -0.04, -1.5), 0.2, W_EM, BP_VID, extrude=0.005)
text("bpv_views", "1 view", (0, -0.04, -1.85), 0.18, mat(hexc("#9aa0a8"), emit=1.0), BP_VID, extrude=0.005)


def bigphone(f, mode):
    hide(group_objs(BP_LOCK), f, mode == "video")
    hide(group_objs(BP_NOTE), f, mode != "note")
    hide(group_objs(BP_VID), f, mode != "video")


# ----------------------------------------------------------------------------- peephole mask (a black ring in front of the lens)
def _ring_mesh(r0, r1, seg=48):
    vs, fs = [], []
    for i in range(seg):
        a = i / seg * math.tau
        vs += [(math.cos(a) * r0, math.sin(a) * r0, 0), (math.cos(a) * r1, math.sin(a) * r1, 0)]
    for i in range(seg):
        j = (i + 1) % seg
        fs.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    me = bpy.data.meshes.new("ring")
    me.from_pydata(vs, [], fs)
    return me


MASK = link(bpy.data.objects.new("PeepMask", _ring_mesh(0.34, 3.0)))
MASK.data.materials.append(mat((0, 0, 0), rough=1.0))
MASK.parent = CAM
MASK.location = (0, 0, -0.5)
MASK_RIM = torus("PeepRim", (0, 0, -0.5), 0.34, 0.025, mat(hexc("#141414"), rough=0.3), CAM, seg=40, rseg=6)


# ----------------------------------------------------------------------------- per-shot state
def night_state(f):
    set_night(f)
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 1.0)
    key(SC.view_settings, "exposure", f, EXPO)


def EP_INIT():
    max_top(1, 9.0)
    hide(SAM_HIDE, 1, True)
    leo_wood(1, 0)


ALL_EXTRA_LIGHTS = [PORCH_D, SAMPORCH_D, PINK_D, KEY_D, GLOW_D, ROOM_LAMP_D, MOON_D]


def scene(fill_e=1200, wood=0.0, town_lamps=True):
    def deco(fn):
        def wrapped(f0, f1, used):
            night_state(f0)
            fill(f0, fill_e)
            lamps(f0, 900 if town_lamps else 0)
            for d in ALL_EXTRA_LIGHTS:
                key(d, "energy", f0, 0)
            key(PORCH_D, "energy", f0, 220)
            key(SAMPORCH_D, "energy", f0, 160)
            key_loc(KEY_O, f0, PARK)
            key_loc(GLOW_O, f0, PARK)
            hide([MASK, MASK_RIM], f0, True)
            hide(SAM_DOOR, f0, False)
            key(SAM_DARK, "hide_render", f0, True)
            leo_phone(f0, False)
            leo_wood(f0, wood)
            clock(f0, True)
            key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 0.0)
            key_rot(RDOOR, f0, (0, 0, 0))
            key_loc(RDOOR, f0, ROOM + V(7.95, 0, 0.3))
            for a in TOWNFOLK:
                brain(a, f0, None)
            key_rot(SAM_CUP, f0, (0, 0, 0))
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        EP_NIGHT.add(fn.__name__)
        return shot(wrapped)
    return deco


# ============================================================================= shots
# 0: hook -- the door with the note, the clock flips to 3:00
@scene()
def b6_door_dive(f0, f1, used):
    tung_place(f0, V(-112.2, 6.8, 0.1), 160, used)     # already in the yard, staring at the door
    cam(f0, f1, V(-104.5, -4.0, 6.5), V(-110, 12.8, 2.9), V(-109.2, 7.6, 3.6), V(-110, 12.8, 2.9), lens=22, lens1=30)


@scene(fill_e=150)
def b6_clock(f0, f1, used):
    room_on(f0, 120, 260)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "sleep", used)
    LEO.arms_pose(f0, (0, 0, 0), (0, 0, 0), "CONSTANT")
    clock(f0, False)
    clock(f0 + 14, True)
    key(CLK_RED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", f0, 4.0)
    key(CLK_RED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", f0 + 14, 9.0, "BEZIER")
    key(CLK_RED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", f0 + 24, 4.0)
    cam(f0, f1, NS + V(-0.6, -3.4, 3.2), NS + V(0, -0.3, 2.55), NS + V(-0.2, -2.3, 2.9), NS + V(0, -0.3, 2.55), lens=38)


# 1: he comes -- Tung walks down the dark street, the lamps flicker as he passes
@scene()
def b6_street_shadow(f0, f1, used):
    tung_place(f0, V(-141, 0.5, 0.1), 90, used)
    tung_walk(f0, f1, V(-141, 0.5, 0.1), V(-135.5, 0.5, 0.1))
    flicker(LAMP_LIGHTS[(-145, 7.6)], f0, f1, seed=4)
    flicker(LAMP_LIGHTS[(-130, -7.6)], f0 + 10, f1, seed=8)
    key_light(f0, V(-137, -3, 10), 900)
    cam(f0, f1, V(-127.0, -3.0, 1.2), V(-137, 0.5, 4.6), V(-128.0, -2.6, 1.3), V(-136, 0.5, 4.8), lens=26)


# 2: TUNG TUNG TUNG SAHUR
TUNG_SPOT = V(-128, 2.0, 0.1)


@scene()
def b6_tung_reveal(f0, f1, used):
    tung_place(f0, TUNG_SPOT, 0, used)
    for w in range(3):
        tung_slam(max(f0 + 9, wf(2, w) + 3))
    f = wf(2, 3)
    while f < f1 - 2:                     # the fast tung-tung-tung
        tung_slam(f + 3)
        f += 9
    key_light(f0, TUNG_SPOT + V(2, -5, 9), 1400)
    cam(f0, f1, V(-127.2, -10.5, 1.8), TUNG_SPOT + V(0, 0, 4.6), V(-127.6, -7.5, 2.4), TUNG_SPOT + V(0, 0, 4.9), lens=24)


@scene()
def b6_tung_close(f0, f1, used):
    tung_place(f0, TUNG_SPOT, 0, used)
    f = f0 + 2
    while f < wf(2, 4) - 10:
        tung_slam(f + 3)
        f += 9
    fs = wf(2, 4)
    tung_raise(fs - 6, False)
    tung_raise(fs, True)
    tung_look(f0, 0.0, 0.0)
    tung_look(fs, 0.0, -0.06)
    tung_grin(fs, True)
    key_rot(TB, fs, (math.radians(10), 0, 0), "BEZIER")
    key_light(f0, TUNG_SPOT + V(2.5, -6, 9), 600)
    cam(f0, fs, TUNG_SPOT + V(0.4, -7.4, 5.2), TUNG_SPOT + V(0, 0, 5.4), TUNG_SPOT + V(0.2, -5.6, 5.5),
        TUNG_SPOT + V(0, 0, 5.6), lens=26)
    shake(fs, f1, TUNG_SPOT + V(0.1, -5.0, 5.5), amp=0.12)
    key_loc(TGT, fs, TUNG_SPOT + V(0, 0, 5.8))


# 3: Leo laughs at the meme in bed
@scene(fill_e=150)
def b6_leo_bed(f0, f1, used):
    room_on(f0)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "grin", used)
    leo_phone(f0, True)
    LEO.arms_pose(f0, (-35, 0, 10), (-62, 0, 22), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(20), 0, 0))
    LEO.talk(f0 + 4, f1, base="grin", open_="open", step=5)
    bob(LEO, f0, f1, 0.1, 8)
    glow(f0, BED + V(0, -0.4, 4.0), 40)
    cam(f0, f1, BED + V(1.6, -6.0, 4.6), BED + V(0, 1.6, 3.3), BED + V(1.0, -4.6, 4.3), BED + V(0, 1.6, 3.4), lens=28)


# 4: knock. knock. KNOCK!
@scene(fill_e=120)
def b6_door_knock(f0, f1, used):
    room_on(f0)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "smile", used)
    leo_phone(f0, True)
    LEO.arms_pose(f0, (-35, 0, 10), (-62, 0, 22), "CONSTANT")
    key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 2.0)
    door_shake(wf(4, 1))
    cam(f0, f1, ROOM + V(1.5, -4.0, 4.4), ROOM + V(7.9, 0, 3.0), ROOM + V(3.0, -2.6, 4.0), ROOM + V(7.9, 0, 2.9),
        lens=24)


@scene(fill_e=150)
def b6_leo_shock(f0, f1, used):
    room_on(f0)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "shock", used)
    k2, k3 = wf(4, 2), wf(4, 3)
    LEO.arms_pose(f0, (-35, 0, 10), (-62, 0, 22), "CONSTANT")
    for k in (k2, k3):
        LEO.arms_pose(k, (-40, 0, -70), (-40, 0, 70), "BEZIER")
        key_loc(LEO.root, k, BED + V(0, 1.7, 0.35), "BEZIER")
        key_loc(LEO.root, k + 3, BED + V(0, 1.7, 0.75), "BEZIER")
        key_loc(LEO.root, k + 8, BED + V(0, 1.7, 0.35), "CONSTANT")
        door_shake(k, 7 if k == k3 else 5)
    key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 2.0)
    cam(f0, f1, ROOM + V(1.0, -3.2, 4.6), BED + V(1.4, 1.3, 3.2), ROOM + V(0.0, -2.2, 4.4), BED + V(1.4, 1.3, 3.2),
        lens=22)


# 5: the peephole
@scene(fill_e=120)
def b6_leo_peep(f0, f1, used):
    room_on(f0)
    p = ROOM + V(6.8, 0, 0.3)
    place(LEO, f0, p, 90, "shock", used)
    key_loc(LEO.root, f0, p - V(0.7, 0, 0), "BEZIER")
    key_loc(LEO.root, f1, p, "CONSTANT")
    LEO.arms_pose(f0, (-80, 0, -20), (-80, 0, 20), "CONSTANT")
    key_rot(LEO.neck, f0, (0, 0, 0))
    key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 2.0)
    cam(f0, f1, ROOM + V(2.4, -5.4, 5.6), ROOM + V(7.2, 0, 4.4), ROOM + V(3.0, -4.8, 5.4), ROOM + V(7.4, 0, 4.5), lens=24)


@scene(fill_e=0)
def b6_peephole(f0, f1, used):
    tung_place(f0, V(-110, 9.3, 0.25), 180, used)
    key_loc(TUNG, f0, V(-110, 9.3, 0.25), "BEZIER")
    key_loc(TUNG, f1, V(-110, 9.8, 0.25), "CONSTANT")
    key_rot(TB, f0, (math.radians(6), 0, 0), "BEZIER")       # leans into the door
    key_rot(TB, f1, (math.radians(10), 0, 0), "CONSTANT")
    tung_look(f0, 0, -0.02)
    tung_grin(f0, True)
    tung_raise(f0, True, "CONSTANT")
    hide([MASK, MASK_RIM], f0, False)
    key_light(f0, V(-110, 11.6, 6.0), 300)
    cam(f0, f1, V(-110, 12.55, 5.0), V(-110, 9.0, 5.7), V(-110, 12.55, 5.0), V(-110, 9.0, 5.8), lens=11)


# 6: ...and RAN! (out of the window)
@scene()
def b6_window_jump(f0, f1, used):
    tung_place(f0, V(-110, 10.4, 0.25), 180, used)
    key_rot(TUNG, f0 + 6, (0, 0, math.radians(180)), "BEZIER")
    key_rot(TUNG, f0 + 16, (0, 0, math.radians(240)), "CONSTANT")
    w = V(-113.8, 13.4, 2.6)
    place(LEO, f0, w, 0, "shock", used)
    LEO.arms_pose(f0, (-170, 0, -10), (-170, 0, 10), "CONSTANT")
    key_rot(LEO.root, f0, (math.radians(35), 0, 0), "BEZIER")
    key_loc(LEO.root, f0, w, "BEZIER")
    key_loc(LEO.root, f0 + 6, V(-114.6, 10.6, 2.2), "BEZIER")
    key_loc(LEO.root, f0 + 12, V(-115.4, 8.8, 0.24), "BEZIER")
    key_rot(LEO.root, f0 + 12, (0, 0, math.radians(-90)), "CONSTANT")
    run(LEO, f0 + 12, f1, V(-115.4, 8.8, 0.24), V(-122.0, 7.0, 0.24))
    shards(f0 + 3, V(-113.8, 12.7, 4.6), used)
    cam(f0, f1, V(-103.5, -1.5, 3.6), V(-112.5, 11.0, 3.0), V(-104.5, -1.0, 3.4), V(-114.5, 10.0, 2.8), lens=22)


# 7: running to Sam's
@scene()
def b6_run_street(f0, f1, used):
    place(LEO, f0, V(-126.0, 6.3, 0.24), -90, "shock", used)
    run(LEO, f0, f1, V(-126.0, 6.3, 0.24), V(-136.5, 6.3, 0.24), period=8)
    tung_place(f0, V(-112.5, 8.0, 0.25), -90, used)
    tung_walk(f0, f1, V(-112.5, 8.0, 0.25), V(-115.5, 8.0, 0.25))
    cam(f0, f1, V(-139.5, 1.2, 3.4), V(-127.5, 6.3, 3.6), V(-142.5, 1.4, 3.4), V(-136.0, 6.3, 3.6), lens=26)


@scene()
def b6_sam_door(f0, f1, used):
    p = V(-154, 10.9, 0.24)
    place(LEO, f0, p, 180, "shock", used)
    f, s = f0, 1
    while f <= f1:
        LEO.arms_pose(f, (-120 - 40 * s, 0, 0), (-120 + 40 * s, 0, 0), "BEZIER")
        f += 4
        s = -s
    key(SAMPORCH_D, "energy", f0, 260)
    cam(f0, f1, V(-148.2, 3.6, 4.4), V(-154, 12.0, 3.2), V(-149.0, 4.6, 4.2), V(-154, 12.0, 3.2), lens=26)


# 8: BALLERINA CAPPUCCINA
@scene(fill_e=600)
def b6_door_open(f0, f1, used):
    fo = f0 + 5
    hide(SAM_DOOR, fo, True)
    key(SAM_DARK, "hide_render", f0, True)
    key(SAM_DARK, "hide_render", fo, False)
    key(PINK_D, "energy", fo, 0)
    key(PINK_D, "energy", fo + 6, 700, "BEZIER")
    key(PINK_D, "energy", f1, 700)
    p_leo = V(-154, 10.9, 0.24)
    place(LEO, f0, p_leo, 180, "shock", used)
    key_loc(LEO.root, fo, p_leo, "BEZIER")
    key_loc(LEO.root, fo + 14, p_leo - V(0, 2.4, 0), "CONSTANT")
    LEO.arms_pose(fo, (-60, 0, -30), (-60, 0, 30), "BEZIER")
    s0 = V(-154, 13.6, 0.24)
    place(SAM, f0, s0, 0, "smile", used)
    key_loc(SAM.root, fo, s0, "BEZIER")
    key_loc(SAM.root, fo + 16, V(-154, 11.6, 0.24), "CONSTANT")
    ballet(SAM, fo, f1, spin_per=16)
    cam(f0, f1, V(-148.2, 4.0, 4.6), V(-154.4, 11.0, 3.6), V(-148.8, 4.8, 4.5), V(-154.4, 11.0, 3.8), lens=24)


@scene(fill_e=400)
def b6_ballerina_spin(f0, f1, used):
    hide(SAM_DOOR, f0, True)
    key(SAM_DARK, "hide_render", f0, False)
    key(PINK_D, "energy", f0, 400)
    s0 = V(-154, 11.6, 0.24)
    place(SAM, f0, s0, 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=14)
    bob(SAM, f0, f1, 0.25, 14)
    key_light(f0, V(-150, 5, 8), 300)
    cam(f0, f1, V(-150.0, 2.8, 3.4), V(-154, 11.6, 3.6), V(-150.8, 4.0, 3.6), V(-154, 11.6, 3.8), lens=26)


# 9: Sam was already BRAINROT
@scene()
def b6_leo_shock2(f0, f1, used):
    hide(SAM_DOOR, f0, True)
    key(SAM_DARK, "hide_render", f0, False)
    key(PINK_D, "energy", f0, 400)
    p = V(-154, 8.4, 0.24)
    place(LEO, f0, p, 180, "shock", used)
    LEO.arms_pose(f0, (0, 0, -55), (0, 0, 55), "CONSTANT")
    key_light(f0, V(-154, 11.2, 5.4), 200)
    cam(f0, f1, V(-154.3, 12.2, 5.2), p + V(0, 0, 4.6), V(-154.2, 11.0, 4.9), p + V(0, 0, 4.7), lens=26, lens1=34)


@scene(fill_e=300)
def b6_ballerina_close(f0, f1, used):
    hide(SAM_DOOR, f0, True)
    key(SAM_DARK, "hide_render", f0, False)
    key(PINK_D, "energy", f0, 400)
    s0 = V(-154, 11.6, 0.24)
    place(SAM, f0, s0, 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=20)
    key_light(f0, V(-152, 6.0, 7.5), 250)
    cam(f0, f1, V(-152.4, 5.4, 5.6), s0 + V(0, 0, 4.4), V(-152.8, 6.4, 5.5), s0 + V(0, 0, 4.6), lens=30)


# 10-12: the whole town changed; Tralalero; Bombardiro
KINDS = ["log", "cup", "banana"]


def brainrot_crowd(f0, f1, used, spots, seed=1):
    rr = random.Random(seed)
    out = []
    for k, (p0, d) in enumerate(spots):
        a = TOWNFOLK[k % len(TOWNFOLK)]
        place(a, f0, p0, 0, "smile", used)
        zombie_walk(a, f0, f1, p0, p0 + d, period=rr.choice((14, 16, 18)))
        brain(a, f0, KINDS[k % 3])
        out.append(a)
    return out


@scene()
def b6_town_changed(f0, f1, used):
    spots = [(V(-118, -2.5, 0.1), V(2.5, 0, 0)), (V(-124, 1.5, 0.1), V(-2, 0.5, 0)), (V(-112, 3.0, 0.1), V(1.0, 2.0, 0)),
             (V(-130, -4.0, 0.1), V(2.0, 1.0, 0)), (V(-121, 6.2, 0.24), V(-2.5, 0, 0)), (V(-134, 2.0, 0.1), V(2, -1, 0)),
             (V(-108, -5.8, 0.24), V(-2.5, 0, 0)), (V(-127, -6.4, 0.24), V(2.0, 0, 0)), (V(-140, -1.0, 0.1), V(2, 1, 0))]
    brainrot_crowd(f0, f1, used, spots)
    tung_place(f0, V(-146, 2.5, 0.1), 60, used)
    tung_walk(f0, f1, V(-146, 2.5, 0.1), V(-143, 1.5, 0.1))
    place(SAM, f0, V(-138, 5.0, 0.24), 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=16)
    cam(f0, f1, V(-103.0, -5.0, 10.0), V(-124, 1.0, 2.5), V(-105.0, -4.0, 7.5), V(-125, 1.0, 3.0), lens=24)


@scene()
def b6_tralalero(f0, f1, used):
    p0, p1 = V(-126.0, -0.5, 0.1), V(-109.0, -0.5, 0.1)
    tra_place(f0, p0, 90, used)
    ease_move(TRA, "location", f0, f1, p0, p1, "LINEAR")
    tra_run(f0, f1, period=6)
    spots = [(V(-122, 4.5, 0.1), V(1.5, 0, 0)), (V(-128, -4.2, 0.1), V(-1.5, 0, 0)), (V(-116, -5.6, 0.24), V(1.0, 0, 0))]
    brainrot_crowd(f0, f1, used, spots, seed=3)
    key_loc(KEY_O, f0, p0 + V(3, -5, 8), "LINEAR")
    key_loc(KEY_O, f1, p1 + V(3, -5, 8), "CONSTANT")
    key(KEY_D, "energy", f0, 700)
    cam(f0, f1, V(-107.0, -6.0, 2.2), V(-120, -0.5, 3.8), V(-106.0, -5.0, 2.2), V(-111.0, -0.5, 3.9), lens=28)


@scene()
def b6_bombardiro(f0, f1, used):
    p0, p1 = V(-130, -6, 17), V(-94, 8, 19)
    bomber_fly(f0, f1, p0, p1, used)
    key_loc(KEY_O, f0, p0 + V(0, -4, -5), "LINEAR")
    key_loc(KEY_O, f1, p1 + V(0, -4, -5), "CONSTANT")
    key(KEY_D, "energy", f0, 1600)
    spots = [(V(-108, 6.0, 0.24), V(0, 0, 0)), (V(-118, 3.0, 0.1), V(0, 0, 0))]
    for a in brainrot_crowd(f0, f1, used, spots, seed=5):
        key_rot(a.neck, f0, (math.radians(-30), 0, 0))
        a.arms_pose(f0, (-170, 0, -10), (-170, 0, 10), "CONSTANT")
    cam(f0, f1, V(-112, -9.0, 1.6), V(-118, 0, 18), V(-112, -9.0, 1.6), V(-108, 2, 19), lens=20)


# 13: anyone who heard the call turned into brainrot
VICTIM = TOWNFOLK[10]
VSPOT = V(-108, 5.8, 0.24)


@scene()
def b6_bomb_drop(f0, f1, used):
    fh = f0 + 22
    place(VICTIM, f0, VSPOT, -20, "shock", used)
    key_rot(VICTIM.neck, f0, (math.radians(-35), 0, 0))
    VICTIM.arms_pose(f0, (-30, 0, -40), (-30, 0, 40), "CONSTANT")
    VICTIM.arms_pose(fh - 6, (-160, 0, -20), (-160, 0, 20), "BEZIER")
    bomber_fly(f0, f1, V(-124, -6, 24), V(-90, 8, 25), used)
    used.add(BOMB)
    key_loc(BOMB, f0, VSPOT + V(-6, -3, 22), "BEZIER")
    key_loc(BOMB, fh, VSPOT + V(0, 0, 0.5), "LINEAR")
    key_loc(BOMB, fh + 1, PARK, "CONSTANT")
    poof(fh, VSPOT, used, dur=18)
    brain(VICTIM, fh + 4, "log")
    key_light(f0, VSPOT + V(2, -5, 7), 400)
    cam(f0, f1, V(-103.5, -3.0, 3.4), VSPOT + V(-1, 0, 6.0), V(-104.0, -2.2, 3.4), VSPOT + V(-0.5, 0, 3.5), lens=22)


@scene()
def b6_poof_turn(f0, f1, used):
    place(VICTIM, f0, VSPOT, -20, "smile", used)
    brain(VICTIM, f0, "log")
    used.add(POOF)
    key_loc(POOF, f0, VSPOT)
    for b in POOF_BITS:
        key_scale(b, f0, 1.0, "BEZIER")
        key_scale(b, f0 + 10, 0.01, "CONSTANT")
    for b in STARS:
        key_scale(b, f0, 1.0, "BEZIER")
        key_scale(b, f0 + 16, 0.01, "CONSTANT")
    VICTIM.arms_pose(f0, (-170, 0, -20), (-170, 0, 20), "CONSTANT")
    VICTIM._face0 = -20
    f, s = f0, 1
    while f <= f1:
        VICTIM.arms_pose(f, (-170 + 30 * s, 0, -20), (-170 - 30 * s, 0, 20), "BEZIER")
        key_rot(VICTIM.root, f, (0, 0, math.radians(-20 + 25 * s)), "BEZIER")
        f += 7
        s = -s
    bob(VICTIM, f0, f1, 0.3, 14)
    key_light(f0, VSPOT + V(2, -4, 7), 600)
    cam(f0, f1, VSPOT + V(1.6, -6.4, 4.4), VSPOT + V(0, 0, 4.2), VSPOT + V(1.0, -5.2, 4.6), VSPOT + V(0, 0, 4.4), lens=28)


# 14-15: Leo hides behind the bins
HIDE = V(-146.5, 12.2, 0.5)


def leo_hiding(f0, used, face="shock", ears=True):
    sit(LEO, f0, HIDE, 0, face, used)
    if ears:
        LEO.arms_pose(f0, (-150, 0, -38), (-150, 0, 38), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(12), 0, 0))


@scene()
def b6_leo_hide(f0, f1, used):
    leo_hiding(f0, used)
    f, s = f0, 1
    while f <= f1:                          # trembling
        key_rot(LEO.root, f, (0, 0, math.radians(3 * s)), "LINEAR")
        f += 2
        s = -s
    key_light(f0, HIDE + V(1.5, -3.5, 5), 260)
    cam(f0, f1, V(-142.6, 6.0, 3.0), HIDE + V(0, 0, 1.8), V(-143.6, 7.2, 2.8), HIDE + V(0, 0, 1.6), lens=24)


@scene()
def b6_empty_street(f0, f1, used):
    leo_hiding(f0, used)
    flicker(LAMP_LIGHTS[(-130, -7.6)], f0, f1, seed=12)
    cam(f0, f1, V(-127.0, -5.0, 3.0), V(-146, 4.0, 2.4), V(-128.0, -4.6, 3.0), V(-146.5, 5.0, 2.4), lens=26)


@scene()
def b6_leo_peek(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    LEO.arms_pose(f0, (-60, 0, -10), (-60, 0, 10), "CONSTANT")
    key_loc(LEO.root, f0, HIDE + V(0, 0, -1.75), "BEZIER")
    key_loc(LEO.root, f0 + 12, HIDE + V(0, 0, -0.95), "CONSTANT")
    key_rot(LEO.neck, f0 + 14, (0, 0, math.radians(25)), "BEZIER")
    key_rot(LEO.neck, f0 + 24, (0, 0, math.radians(-25)), "CONSTANT")
    key_light(f0, BINS + V(0, -4, 5), 300)
    cam(f0, f1, BINS + V(0.2, -5.2, 2.6), BINS + V(0, 1.4, 2.7), BINS + V(0.1, -4.6, 2.7), BINS + V(0, 1.4, 2.8), lens=30)


# 16-18: the phone
BP_AT = V(-146.5, 7.8, 3.6)


@scene(fill_e=250)
def b6_phone_buzz(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    used.add(BIGP)
    key_loc(BIGP, f0, BP_AT)
    key_rot(BIGP, f0, (0, 0, math.radians(6)))
    bigphone(f0, "lock")
    b1, b2 = f0 + 6, f0 + 30
    bigphone(b1, "note")
    for b in (b1, b2):
        for k in range(8):
            key_loc(BIGP, b + k, BP_AT + V(0.08 * (1 if k % 2 else -1), 0, 0), "LINEAR")
        key_loc(BIGP, b + 8, BP_AT, "CONSTANT")
    key_loc(BP_NOTE, f0, (0, -0.24, 1.2), "BEZIER")
    key_loc(BP_NOTE, b1 + 6, (0, -0.24, -0.4), "CONSTANT")
    glow(f0, BP_AT + V(0, -2.0, 0), 80)
    cam(f0, f1, BP_AT + V(0.3, -6.6, 0.4), BP_AT + V(0, 0, 0.2), BP_AT + V(0.1, -5.0, 0.1), BP_AT + V(0, 0, -0.3),
        lens=27)


@scene(fill_e=250)
def b6_phone_play(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    used.add(BIGP)
    key_loc(BIGP, f0, BP_AT)
    key_rot(BIGP, f0, (0, 0, math.radians(6)))
    bigphone(f0, "note")
    bigphone(f0 + 6, "video")
    key_scale(BP_BAR, f0 + 6, (0.01, 1, 1), "LINEAR")
    key_scale(BP_BAR, f1, (0.35, 1, 1), "CONSTANT")
    glow(f0, BP_AT + V(0, -2.0, 0), 80)
    cam(f0, f1, BP_AT + V(0.2, -5.0, 0.8), BP_AT + V(0, 0, 0.8), BP_AT + V(0.1, -4.0, 0.9), BP_AT + V(0, 0, 0.9), lens=28)


@scene(fill_e=200)
def b6_leo_listen(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    leo_phone(f0, True)
    LEO.arms_pose(f0, (-35, 0, 10), (-75, 0, 24), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(22), 0, 0))
    for w in range(3):                        # a twitch on every "tung"
        k = wf(18, w)
        key_rot(LEO.neck, k, (math.radians(22), math.radians(8 * (1 if w % 2 else -1)), 0), "BEZIER")
        key_rot(LEO.neck, k + 6, (math.radians(22), 0, 0), "BEZIER")
    glow(f0, HIDE + V(0, -1.6, 2.0), 120)
    leo_wood(f0, 0.0)
    leo_wood(f1, 0.15, "LINEAR")
    cam(f0, f1, HIDE + V(0.8, -4.6, 3.2), HIDE + V(0, 0, 2.8), HIDE + V(0.4, -3.4, 3.1), HIDE + V(0, 0, 2.9), lens=28)


# 19: his hands are turning into WOOD
def leo_hands_up(f0, used, face="open"):
    sit(LEO, f0, HIDE, 0, face, used)
    LEO.arms_pose(f0, (-140, 0, -45), (-140, 0, 45), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(8), 0, 0))


@scene(fill_e=200, wood=0.15)
def b6_hands(f0, f1, used):
    leo_hands_up(f0, used)
    leo_wood(f0, 0.15)
    leo_wood(f1, 0.45, "LINEAR")
    glow(f0, HIDE + V(0, -2.4, 2.6), 90)
    cam(f0, f1, HIDE + V(0.5, -5.0, 4.6), HIDE + V(0, -1.1, 3.5), HIDE + V(0.4, -4.2, 4.5), HIDE + V(0, -1.1, 3.5), lens=30)


@scene(fill_e=200, wood=0.45)
def b6_hands_wood(f0, f1, used):
    leo_hands_up(f0, used)
    leo_wood(f0, 0.45, "LINEAR")
    leo_wood(f0 + 22, 1.0, "CONSTANT")
    glow(f0, HIDE + V(0, -3.4, 2.4), 90)
    cam(f0, f1, HIDE + V(-0.4, -3.4, 4.1), HIDE + V(0, -1.1, 3.6), HIDE + V(-0.3, -2.9, 4.0), HIDE + V(0, -1.1, 3.6),
        lens=32)


@scene(fill_e=250, wood=1.0)
def b6_leo_scream(f0, f1, used):
    sit(LEO, f0, HIDE, 0, "shock", used)
    LEO.arms_pose(f0, (-150, 0, -38), (-150, 0, 38), "CONSTANT")
    key_light(f0, HIDE + V(0, -3, 4), 250)
    cam(f0, f0 + 8, HIDE + V(0, -5.0, 2.9), HIDE + V(0, 0, 2.9), HIDE + V(0, -3.6, 2.9), HIDE + V(0, 0, 2.9), lens=28)
    shake(f0 + 8, f1, HIDE + V(0, -3.6, 2.9), amp=0.1)


# 20: is it too late for Leo? (Tung behind him)
STAND = V(-146.5, 6.6, 0.3)


@scene(fill_e=300, wood=1.0)
def b6_tung_behind(f0, f1, used):
    place(LEO, f0, STAND, 0, "shock", used)
    LEO.arms_pose(f0, (-20, 0, -15), (-20, 0, 15), "CONSTANT")
    tp = STAND + V(-2.3, 4.4, -0.2)
    tung_place(f0, tp - V(0, 0, 7.5), 0, used, grin=True)
    key_loc(TUNG, f0 + 4, tp - V(0, 0, 7.5), "BEZIER")
    key_loc(TUNG, f0 + 26, tp, "CONSTANT")
    tung_raise(f0 + 26, False)
    tung_raise(f0 + 38, True)
    key_light(f0, STAND + V(0, -3, 6), 350)
    cam(f0, f1, STAND + V(0.3, -7.0, 4.2), STAND + V(0, 2.0, 5.0), STAND + V(0.2, -6.0, 4.6), STAND + V(0, 2.0, 5.4),
        lens=28)


@scene(fill_e=300, wood=1.0)
def b6_end(f0, f1, used):
    tp = V(-147.1, 11.0, 0.1)
    tung_place(f0, tp, 0, used, grin=True)
    tung_raise(f0, True, "CONSTANT")
    tung_look(f0, 0, -0.04)
    key_rot(TB, f0, (math.radians(8), 0, 0), "BEZIER")
    key_rot(TB, f0 + 20, (math.radians(14), 0, 0), "CONSTANT")
    key_light(f0, tp + V(0, -4, 8), 900)
    cam(f0, f1, tp + V(0.2, -6.8, 5.8), tp + V(0, 0, 5.8), tp + V(0.1, -4.4, 5.9), tp + V(0, 0, 5.9), lens=28)
