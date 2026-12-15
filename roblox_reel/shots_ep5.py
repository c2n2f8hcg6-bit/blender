"""Episode 5, "Views Town": everyone lives on their phone and fights for views; Mia has none.

Runs inside build_scene.py (story "shots_module"), so every helper there (key, cam, Actor, PROPS, shot,
set_night, ...) is in scope. Own random generator, so the shared town stays as in episode 1.
"""
R5 = random.Random(5055)
ALL_FACES = list(FACES)
EP_NIGHT = set()
EP_FLIP = set()


def rotz(v, deg):
    a = math.radians(deg)
    return V(v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


def at_(pos, facing, off):
    """World point `off` (actor-local: -Y is forward) from an actor standing at pos."""
    return V(pos[0], pos[1], pos[2]) + rotz(off, facing)


def torus(name, loc, R, r, material, parent=None, rot=(0, 0, 0), seg=24, rseg=8, arc=1.0):
    verts, faces = [], []
    n = seg + (0 if arc >= 1.0 else 1)
    for i in range(n):
        a = i / seg * math.tau * arc
        for j in range(rseg):
            b = j / rseg * math.tau
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(seg if arc >= 1.0 else seg):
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


def emit_mat(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.4
    return m, b


def point_light(name, loc, energy, color, radius=0.5):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size, d.use_shadow = energy, color, radius, False
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    return d, o


def hide(objs, f, on):
    for o in objs:
        key(o, "hide_render", f, on)


def group_objs(root):
    return [root] + list(root.children_recursive)


# ----------------------------------------------------------------------------- cast
C["fur"] = mat(hexc("#d9a066"))
C["fur_light"] = mat(hexc("#fff1dc"))
C["ear_pink"] = mat(hexc("#ff9fc0"))
C["nose"] = mat(hexc("#ff6f9a"), rough=0.3)


def bunny(a):
    """Long ears, nose, whiskers, buck teeth and a cotton tail: Patryk is a bunny (episodes 2-3)."""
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


def hood_up(a):
    """A dark hood pulled over the head: only the face plate shows."""
    hm = mat(hexc("#2a2440"))
    box(a.name + "_hoodtop", (1.62, 1.5, 0.3), (0, 0.06, 1.42), hm, a.neck, 0.12)
    for x in (-0.76, 0.76):
        box(a.name + f"_hoodside{x}", (0.2, 1.5, 1.5), (x, 0.06, 0.72), hm, a.neck, 0.08)
    box(a.name + "_hoodback", (1.62, 0.22, 1.6), (0, 0.72, 0.72), hm, a.neck, 0.08)
    box(a.name + "_hoodrim", (1.66, 0.12, 0.2), (0, -0.7, 1.32), mat(hexc("#151221")), a.neck, 0.04)


def bow(a):
    box(a.name + "_bowL", (0.4, 0.2, 0.3), (-0.28, 0.2, 1.45), C["pink"], a.neck, 0.08, rot=(0, 0.4, 0))
    box(a.name + "_bowR", (0.4, 0.2, 0.3), (0.28, 0.2, 1.45), C["pink"], a.neck, 0.08, rot=(0, -0.4, 0))
    box(a.name + "_bowC", (0.16, 0.22, 0.2), (0, 0.2, 1.45), C["red"], a.neck, 0.05)


def cap(col):
    def fn(a):
        box(a.name + "_cap", (1.45, 1.45, 0.4), (0, 0.04, 1.42), C[col], a.neck, 0.15)
        box(a.name + "_capbill", (1.2, 0.8, 0.12), (0, -0.9, 1.28), C[col], a.neck, 0.05)
    return fn


C["hoodie"] = mat(hexc("#2a2440"))
PATRYK = Actor("Patryk", "red", "fur", skin="fur", hair=None, extras=[hoodie_bunny, bunny], faces=ALL_FACES)
MIA = Actor("Mia", "yellow", "blue", skin="skin2", hair="brown", hair_style="long", extras=[bow], faces=ALL_FACES)
ZOE = Actor("Zoe", "pink", "white", skin="skin", hair="yellow", hair_style="long", faces=ALL_FACES)
KAI = Actor("Kai", "lime", "black", skin="skin3", hair="orange", hair_style="spiky", extras=[cap("blue")],
            faces=ALL_FACES)
BO = Actor("Bo", "purple", "grey", skin="skin", hair="black", faces=ALL_FACES)
HOOD = Actor("Hood", "hoodie", "black", skin="skin", extras=[hood_up], faces=["smirk", "neutral", "grin"])
CREATORS = [ZOE, KAI, BO]


def squeak_anim(f0, after="smile"):
    """Patryk shouts his name: mouth open, ears jump, a little hop."""
    PATRYK.face(f0, "open")
    PATRYK.face(f0 + 17, after)
    for e, sgn in zip(PATRYK.ears, (1, -1)):
        key_rot(e, f0, (math.radians(-6), math.radians(-10 * sgn), 0), "BEZIER")
        key_rot(e, f0 + 4, (math.radians(-26), math.radians(12 * sgn), 0), "BEZIER")
        key_rot(e, f0 + 12, (math.radians(-2), math.radians(-14 * sgn), 0), "BEZIER")
        key_rot(e, f0 + 18, (math.radians(-6), math.radians(-10 * sgn), 0), "CONSTANT")
    loc = Vector(PATRYK.root.location)
    key_loc(PATRYK.root, f0, loc, "BEZIER")
    key_loc(PATRYK.root, f0 + 5, loc + V(0, 0, 0.35), "BEZIER")
    key_loc(PATRYK.root, f0 + 10, loc, "CONSTANT")


def ears_rest(f):
    for e, sgn in zip(PATRYK.ears, (1, -1)):
        key_rot(e, f, (math.radians(-6), math.radians(-10 * sgn), 0))


# ---- Sardino Sprintino: a sardine on two legs in big red sneakers (an original meme creature)
SARD = prop("sardino")
FISH_SKIN = mat(hexc("#8fb4d9"), rough=0.35)
FISH_BELLY = mat(hexc("#e6f0fa"), rough=0.4)
FISH_DARK = mat(hexc("#3e6a9e"), rough=0.4)
SNEAK = mat(hexc("#ff2d3a"), rough=0.45)
SARD_BODY = empty("SardBody", (0, 0, 3.7), SARD)
prim("sphere", "sd_body", (0, 0, 0), (0.95, 2.0, 1.05), FISH_SKIN, SARD_BODY, sub=3, smooth=True)
prim("sphere", "sd_belly", (0, -0.15, -0.32), (0.86, 1.75, 0.72), FISH_BELLY, SARD_BODY, sub=3, smooth=True)
prim("sphere", "sd_back", (0, 0.1, 0.42), (0.7, 1.7, 0.6), FISH_DARK, SARD_BODY, sub=2, smooth=True)
for k, sgn in enumerate((-1, 1)):
    box(f"sd_tail{k}", (0.12, 1.3, 0.55), (0, 2.45, 0.35 * sgn), FISH_DARK, SARD_BODY, 0.1,
        rot=(math.radians(-35 * sgn), 0, 0))
box("sd_fin", (0.1, 1.0, 0.7), (0, 0.3, 1.1), FISH_DARK, SARD_BODY, 0.08, rot=(math.radians(-20), 0, 0))
SARD_FINS = []
for x in (-1, 1):
    e = empty(f"sd_pfin{x}", (0.9 * x, -0.4, -0.2), SARD_BODY)
    box(f"sd_pfinb{x}", (0.5, 0.7, 0.1), (0.25 * x, 0, 0), FISH_DARK, e, 0.04)
    SARD_FINS.append(e)
    prim("sphere", f"sd_eye{x}", (0.55 * x, -1.45, 0.38), (0.36, 0.3, 0.36), C["white"], SARD_BODY, sub=2, smooth=True)
    prim("sphere", f"sd_pupil{x}", (0.62 * x, -1.72, 0.4), (0.17, 0.08, 0.17), C["black"], SARD_BODY, sub=1)
SARD_TEARS = [prim("sphere", f"sd_tear{x}", (0.62 * x, -1.7, 0.05), (0.1, 0.1, 0.16),
                   mat(hexc("#7fd3ff"), emit=1.5), SARD_BODY, sub=1) for x in (-1, 1)]
box("sd_mouth", (0.6, 0.1, 0.12), (0, -1.92, -0.12), mat(hexc("#c0394a")), SARD_BODY, 0.04)
torus("sd_chain", (0, -0.9, -0.5), 0.75, 0.06, C["gold"], SARD_BODY, rot=(math.radians(70), 0, 0), seg=20, rseg=4)
SARD_HIPS = []
for x in (-1, 1):
    h = empty(f"sd_hip{x}", (0.42 * x, 0, 2.7), SARD)
    box(f"sd_leg{x}", (0.42, 0.42, 2.0), (0, 0, -1.0), FISH_SKIN, h, 0.1)
    box(f"sd_sock{x}", (0.48, 0.48, 0.34), (0, 0, -1.9), C["white"], h, 0.05)
    box(f"sd_shoe{x}", (0.7, 1.15, 0.46), (0, -0.22, -2.28), SNEAK, h, 0.14)
    box(f"sd_sole{x}", (0.74, 1.2, 0.14), (0, -0.22, -2.5), C["white"], h, 0.05)
    box(f"sd_stripe{x}", (0.73, 0.5, 0.12), (0, -0.1, -2.18), C["white"], h, 0.03, rot=(math.radians(25), 0, 0))
    SARD_HIPS.append(h)


def sard_place(f, pos, facing, used):
    key_loc(SARD, f, pos)
    key_rot(SARD, f, (0, 0, math.radians(facing)))
    key_rot(SARD_BODY, f, (0, 0, 0))
    key_loc(SARD_BODY, f, (0, 0, 3.7))
    for h in SARD_HIPS:
        key_rot(h, f, (0, 0, 0))
    hide(SARD_TEARS, f, True)
    used.add(SARD)


def sard_dance(f0, f1, period=8, wiggle=14, sprint=False):
    f, s = f0, 1
    while f <= f1:
        sw = math.radians((55 if sprint else 30) * s)
        key_rot(SARD_HIPS[0], f, (sw, 0, 0), "BEZIER")
        key_rot(SARD_HIPS[1], f, (-sw, 0, 0), "BEZIER")
        key_rot(SARD_BODY, f, (0, math.radians(wiggle * s), math.radians(8 * s)), "BEZIER")
        key_loc(SARD_BODY, f, (0, 0, 3.7 + (0.25 if s > 0 else 0.0)), "BEZIER")
        for e, sgn in zip(SARD_FINS, (-1, 1)):
            key_rot(e, f, (0, math.radians(35 * s * sgn), 0), "BEZIER")
        f += period // 2
        s = -s


# ----------------------------------------------------------------------------- phones (every creator has one)
SCREEN_M, SCREEN_B = emit_mat("screen", hexc("#8fdcff"), 2.2)
PHONE_BODY = mat(hexc("#1b1c22"), rough=0.3)
PHONES = {}


def give_phone(a):
    p = empty(a.name + "_phone", (0, -0.62, -1.9), a.arms["R"])
    p.rotation_euler = (math.radians(-20), 0, 0)
    box(a.name + "_ph_body", (0.62, 0.14, 1.05), (0, 0, 0), PHONE_BODY, p, 0.06)
    box(a.name + "_ph_scr", (0.52, 0.03, 0.9), (0, -0.075, 0), SCREEN_M, p, 0.02)
    PHONES[a.name] = p


for a_ in CROWD + CREATORS + [PATRYK, HOOD]:
    give_phone(a_)


def phones(f, on, who=None):
    for n, p in PHONES.items():
        if who is None or n in who:
            hide(group_objs(p), f, not on)


def screens(f, ok=True):
    key(SCREEN_B.inputs["Base Color"], "default_value", f, (*hexc("#8fdcff" if ok else "#ff4a4a"), 1))
    key(SCREEN_B.inputs["Emission Color"], "default_value", f, (*hexc("#8fdcff" if ok else "#ff4a4a"), 1))
    key(SCREEN_B.inputs["Emission Strength"], "default_value", f, 2.2 if ok else 1.2)


def on_phone(a, f, look=28, high=False):
    """Head down, phone up in the right hand."""
    if high:   # filming: phone held up at eye level
        a.arms_pose(f, (0, 0, 0), (-110, 0, 18), "CONSTANT")
        key_rot(a.neck, f, (0, 0, 0))
    else:
        a.arms_pose(f, (-35, 0, 10), (-62, 0, 22), "CONSTANT")
        key_rot(a.neck, f, (math.radians(look), 0, 0))


def phone_walk(a, f0, f1, p0, p1, period=12, look=28):
    d = V(*p1) - V(*p0)
    heading = math.degrees(math.atan2(d.x, -d.y))
    key_rot(a.root, f0, (0, 0, math.radians(heading)))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    on_phone(a, f0, look)
    f, s = f0, 1
    while f <= f1:
        g = math.radians(24) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        f += period // 2
        s = -s


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    a._face0 = facing
    used.add(a)


def dance(a, f0, f1, k=0):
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


def sit(a, f, pos, facing, face, used, look=28, phone=True):
    """Sitting on the ground (or a bench at pos.z), legs forward."""
    place(a, f, V(pos[0], pos[1], pos[2] - 1.75), facing, face, used)
    for h in a.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))
    if phone:
        a.arms_pose(f, (-40, 0, 10), (-70, 0, 24), "CONSTANT")
        key_rot(a.neck, f, (math.radians(look), 0, 0))


def run_panic(a, f0, f1, p0, p1, period=8):
    d = V(*p1) - V(*p0)
    key_rot(a.root, f0, (0, 0, math.radians(math.degrees(math.atan2(d.x, -d.y)))))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    f, s = f0, 1
    while f <= f1:
        g = math.radians(40) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        a.arms_pose(f, (-160 + 20 * s, 0, -10), (-160 - 20 * s, 0, 10))
        f += period // 2
        s = -s


# ----------------------------------------------------------------------------- floating view bubbles
BUBBLE_M = mat(hexc("#ff2d55"), rough=0.4, emit=0.5)
BUBBLES = {}
for txt in ("10M", "+1M", "+5M", "50M", "2.4M", "980K", "5.1M", "+10M", "+2M"):
    p = prop("bub_" + txt)
    w = 0.55 + 0.36 * len(txt)
    box(f"bub_{txt}_bg", (w, 0.3, 1.0), (0, 0, 0), BUBBLE_M, p, 0.28)
    prim("cone", f"bub_{txt}_play", (-w / 2 + 0.42, -0.17, 0), (0.24, 0.24, 0.05), C["white"], p,
         rot=(math.radians(90), math.radians(90), 0), seg=3)
    text(f"bub_{txt}_t", txt, (0.2, -0.17, -0.02), 0.62, C["white"], p, extrude=0.03)
    BUBBLES[txt] = p


def bubble(txt, f0, f1, loc, used, rise=2.0, facing=0, delay=0):
    p = BUBBLES[txt]
    used.add(p)
    key_rot(p, f0, (0, 0, math.radians(facing)))
    key_loc(p, f0, V(*loc) + V(0, 0, -300))
    key_scale(p, f0, 0.01)
    key_loc(p, f0 + delay, loc, "LINEAR")
    key_scale(p, f0 + delay, 0.01, "BEZIER")
    key_scale(p, f0 + delay + 6, 1.15, "BEZIER")
    key_scale(p, f0 + delay + 10, 1.0, "CONSTANT")
    key_loc(p, f1, V(*loc) + V(0, 0, rise), "CONSTANT")


# ----------------------------------------------------------------------------- the big screen on the town hall
BB = empty("Billboard", (100, -70.4, 0))
BB_FRAME = mat(hexc("#15161c"), rough=0.4)
box("bb_frame", (27, 0.8, 14.5), (0, 0, 13.2), BB_FRAME, BB, 0.2)
for x in (-9, 9):
    box(f"bb_leg{x}", (0.8, 0.8, 6.0), (x, 0, 3.0), BB_FRAME, BB, 0.1)
BB_SCREEN_M, BB_SCREEN_B = emit_mat("bb_screen", hexc("#101a3a"), 1.0)
BB_SCR = box("bb_screen", (25.6, 0.1, 13.1), (0, 0.42, 13.2), BB_SCREEN_M, BB, 0.02)
R_BB = (math.radians(90), 0, math.radians(180))
BB_Y = 0.5


def bb_text(name, body, x, z, size, col, parent):
    return text(name, body, (x, BB_Y, z), size, col, parent, rot=R_BB, extrude=0.04)


W_EM = mat(hexc("#ffffff"), emit=2.0)
Y_EM = mat(hexc("#ffe14d"), emit=2.2)
P_EM = mat(hexc("#ff5fa2"), emit=2.2)
G_EM = mat(hexc("#5cff7a"), emit=2.2)
R_EM = mat(hexc("#ff3b3b"), emit=3.0)


def rank_board(name, rows):
    g = empty(name, (0, 0, 0), BB)
    bb_text(name + "_title", "TOP CREATORS", 0, 18.0, 1.9, Y_EM, g)
    for i, (who, views, col) in enumerate(rows):
        z = 14.6 - i * 3.0
        box(f"{name}_row{i}", (22, 0.06, 2.4), (0, BB_Y - 0.02, z), mat(hexc("#22305e"), emit=0.6), g, 0.1)
        bb_text(f"{name}_n{i}", f"#{i + 1}", 9.0, z, 1.5, Y_EM if i == 0 else W_EM, g)
        bb_text(f"{name}_w{i}", who, 0.5, z, 1.4, col, g)
        bb_text(f"{name}_v{i}", views, -8.2, z, 1.4, G_EM, g)
    return g


BB_RANK1 = rank_board("bbR1", (("PATRYK", "10M", P_EM), ("DJ TOAST", "8M", W_EM), ("SLIME KING", "5M", W_EM),
                               ("ZOE", "2.4M", W_EM)))
BB_RANK2 = rank_board("bbR2", (("SARDINO", "50M", P_EM), ("PATRYK", "10M", W_EM), ("SLIME KING", "9M", W_EM),
                               ("ZOE", "2.4M", W_EM)))
BB_DEAD = empty("bbDead", (0, 0, 0), BB)
bb_text("bbDead_t", "NO SIGNAL", 0, 14.2, 3.0, R_EM, BB_DEAD)
bb_text("bbDead_s", "WIFI DOWN", 0, 10.4, 1.4, W_EM, BB_DEAD)
BB_MIA = empty("bbMia", (0, 0, 0), BB)
bb_text("bbMia_t", "#1  MIA", 0, 17.4, 2.7, Y_EM, BB_MIA)
bb_text("bbMia_v", "VIEWS", 0, 8.4, 1.4, W_EM, BB_MIA)
# kite icon next to her name
kic = empty("bbMia_kite", (-7.5, BB_Y, 17.4), BB_MIA)
box("bbMia_kb", (1.6, 0.05, 1.6), (0, 0, 0), P_EM, kic, 0.02, rot=(0, math.radians(45), 0))
COUNT_STEPS = ["12,404,551", "98,770,213", "384,105,990", "771,002,446", "1,000,000,000"]
BB_COUNT = [bb_text(f"bbMia_c{i}", s_, 0, 12.0, 2.5 if i < 4 else 2.7, G_EM if i < 4 else Y_EM, BB_MIA)
            for i, s_ in enumerate(COUNT_STEPS)]
BB_GROUPS = {"rank1": BB_RANK1, "rank2": BB_RANK2, "dead": BB_DEAD, "mia": BB_MIA, "off": None}
BB_ALL = {k: group_objs(g) for k, g in BB_GROUPS.items() if g}


def board(f, state, count=None):
    for k, objs in BB_ALL.items():
        hide(objs, f, k != state)
    key(BB_SCREEN_B.inputs["Emission Strength"], "default_value", f, 0.0 if state == "off" else 1.0)
    if state == "mia":
        for i, o in enumerate(BB_COUNT):
            key(o, "hide_render", f, i != (len(BB_COUNT) - 1 if count is None else count))


SQUARE_HIDE = ["Podium", "PodiumTop", "Mic", "MicHead", "Stage", "Banner", "BannerText", "BannerSub"]

# ----------------------------------------------------------------------------- the WiFi tower (east of the square)
TW = V(134, -70, 0)
TW_M = mat(hexc("#c7ccd6"), rough=0.5)
for k, (dx, dy) in enumerate(((-1.4, -1.4), (1.4, -1.4), (1.4, 1.4), (-1.4, 1.4))):
    prim("cyl", f"tw_leg{k}", (TW.x + dx * 0.55, TW.y + dy * 0.55, 13), (0.22, 0.22, 26), TW_M, seg=8,
         rot=(math.radians(-dy * 1.4), math.radians(dx * 1.4), 0))
for z in range(3, 26, 3):
    w = 2.6 - z * 0.06
    box(f"tw_ring{z}", (w, w, 0.2), (TW.x, TW.y, z), TW_M, bevel=0.04)
    box(f"tw_x{z}", (w * 1.3, 0.12, 0.12), (TW.x, TW.y - w / 2, z + 1.5), TW_M, bevel=0,
        rot=(0, math.radians(45 if z % 2 else -45), 0))
box("tw_cab", (1.6, 1.6, 2.2), (TW.x, TW.y, 26.6), mat(hexc("#ffffff")), bevel=0.1)
WIFI_M, WIFI_B = emit_mat("wifi", hexc("#4ce0ff"), 4.0)
WIFI_ARCS = []
for k, R in enumerate((1.2, 2.3, 3.4)):
    WIFI_ARCS.append(torus(f"wifi_arc{k}", (TW.x, TW.y + 0.2, 28.4), R, 0.22, WIFI_M, seg=20, rseg=6, arc=0.25,
                           rot=(math.radians(90), math.radians(45), math.radians(180))))
WIFI_DOT = prim("sphere", "wifi_dot", (TW.x, TW.y + 0.2, 28.4), (0.42, 0.42, 0.42), WIFI_M, sub=2, smooth=True)
WIFI_L, WIFI_LO = point_light("WifiGlow", (TW.x, TW.y + 3, 29), 2500, hexc("#4ce0ff"), 2.0)
p = prop("sparks")
SPARK_BITS = []
for j in range(16):
    a_ = j / 16 * math.tau
    SPARK_BITS.append(box(f"twspark{j}", (0.14, 0.14, 0.9), (math.cos(a_) * 0.6, math.sin(a_) * 0.6, 0),
                          mat(hexc("#fff2a0"), emit=6.0), p, 0.02, rot=(math.cos(a_) * 1.2, math.sin(a_) * 1.2, a_)))
SMOKE = []
p = prop("smoke")
for j in range(8):
    a_ = j / 8 * math.tau
    SMOKE.append(prim("sphere", f"twsmoke{j}", (math.cos(a_) * 1.0, math.sin(a_) * 1.0, (j % 3) * 0.8),
                      (1.0, 1.0, 0.9), mat(hexc("#555a64"), rough=1.0), p, sub=1))


def wifi(f, on, interp="CONSTANT"):
    key(WIFI_B.inputs["Emission Strength"], "default_value", f, 4.0 if on else 0.0, interp)
    key(WIFI_B.inputs["Base Color"], "default_value", f, (*hexc("#4ce0ff" if on else "#3a3f48"), 1), interp)
    key(WIFI_L, "energy", f, 2500 if on else 0, interp)


def sparks_burst(f0, center, used, dur=14):
    pr = PROPS["sparks"]
    used.add(pr)
    key_loc(pr, f0, center)
    for j, b in enumerate(SPARK_BITS):
        a_ = j / 16 * math.tau
        key_loc(b, f0, (math.cos(a_) * 0.3, math.sin(a_) * 0.3, 0), "LINEAR")
        key_scale(b, f0, 1.0)
        key_loc(b, f0 + dur, (math.cos(a_) * 3.4, math.sin(a_) * 3.4, -1.6 + (j % 4) * 0.9), "CONSTANT")
        key_scale(b, f0 + dur, 0.01)


def smoke_rise(f0, f1, center, used):
    pr = PROPS["smoke"]
    used.add(pr)
    key_loc(pr, f0, center, "LINEAR")
    key_loc(pr, f1, V(*center) + V(0, 0, 4), "CONSTANT")
    for s_ in SMOKE:
        key_scale(s_, f0, 0.2, "BEZIER")
        key_scale(s_, f0 + 14, 1.2, "BEZIER")
        key_scale(s_, f1, 1.6, "CONSTANT")


# ----------------------------------------------------------------------------- props for the shots
# Patryk's studio on his lawn: ring light + phone on a tripod
PSTUDIO = V(0, 10.6, 0.25)
RING_M, RING_B = emit_mat("ringlight", hexc("#fff6e8"), 6.0)
RL = empty("RingLight", (0.0, 6.9, 0.25))
prim("cyl", "rl_pole", (0, 0, 2.3), (0.08, 0.08, 4.6), C["black"], RL, seg=8)
for k in range(3):
    a_ = k / 3 * math.tau
    box(f"rl_foot{k}", (0.1, 1.2, 0.1), (math.sin(a_) * 0.55, math.cos(a_) * 0.55, 0.1), C["black"], RL, 0,
        rot=(0, 0, -a_))
torus("rl_ring", (0, 0, 4.9), 1.15, 0.13, RING_M, RL, rot=(math.radians(90), 0, 0), seg=28, rseg=6)
box("rl_phone", (0.62, 0.14, 1.05), (0, 0, 4.9), PHONE_BODY, RL, 0.06)
box("rl_phscr", (0.52, 0.03, 0.9), (0, 0.075, 4.9), SCREEN_M, RL, 0.02)
RL_LIGHT, RL_LO = point_light("RingGlow", (0, 7.6, 5.2), 500, (1.0, 0.95, 0.9), 1.0)

# picnic table on a lawn (x=-110)
PT = V(-110, 10.4, 0)
box("pt_top", (6.0, 2.6, 0.24), (PT.x, PT.y, 2.3), C["wood"], bevel=0.05)
for tx in (-2.6, 2.6):
    box(f"pt_leg{tx}", (0.3, 2.2, 2.2), (PT.x + tx, PT.y, 1.1), C["darkwood"], bevel=0.04)
for ty in (-2.0, 2.0):
    box(f"pt_bench{ty}", (6.0, 0.9, 0.2), (PT.x, PT.y + ty, 1.2), C["wood"], bevel=0.04)
    for tx in (-2.4, 2.4):
        box(f"pt_bleg{ty}{tx}", (0.2, 0.7, 1.1), (PT.x + tx, PT.y + ty, 0.55), C["darkwood"], bevel=0.03)
for k, tx in enumerate((-1.6, 0.0, 1.6)):
    prim("cyl", f"pt_plate{k}", (PT.x + tx, PT.y - 0.5 + (k % 2), 2.44), (0.55, 0.55, 0.05), C["white"], seg=16)
    prim("cyl", f"pt_pizza{k}", (PT.x + tx, PT.y - 0.5 + (k % 2), 2.48), (0.45, 0.45, 0.05), mat(hexc("#f2b33d")),
         seg=8)

# trampoline in front of house x=-66 (stunt)
TRAMP = V(-66, 9.4, 0)
prim("cyl", "tr_bed", (TRAMP.x, TRAMP.y, 1.0), (2.2, 2.2, 0.06), C["black"], seg=24)
torus("tr_rim", (TRAMP.x, TRAMP.y, 1.02), 2.3, 0.16, C["blue"], seg=28, rseg=6)
for k in range(6):
    a_ = k / 6 * math.tau
    prim("cyl", f"tr_leg{k}", (TRAMP.x + math.cos(a_) * 2.2, TRAMP.y + math.sin(a_) * 2.2, 0.5), (0.07, 0.07, 1.0),
         C["grey"], seg=6)
HELMET = prim("sphere", "stunt_helmet", (0, 0.05, 1.05), (0.82, 0.82, 0.6), C["orange"], CROWD[7].neck, sub=2,
              smooth=True)

# slime bucket on a frame (in front of house x=-22)
SLIME_AT = V(-22, 10.2, 0.25)
box("sl_postL", (0.2, 0.2, 9.0), (SLIME_AT.x - 2.2, SLIME_AT.y + 0.8, 4.5), C["grey"], bevel=0.03)
box("sl_postR", (0.2, 0.2, 9.0), (SLIME_AT.x + 2.2, SLIME_AT.y + 0.8, 4.5), C["grey"], bevel=0.03)
box("sl_bar", (4.6, 0.2, 0.2), (SLIME_AT.x, SLIME_AT.y + 0.8, 9.0), C["grey"], bevel=0.03)
BUCKET = empty("Bucket", (SLIME_AT.x, SLIME_AT.y + 0.4, 8.6))
prim("cyl", "bk_body", (0, 0, -0.7), (0.9, 0.9, 1.3), C["blue"], BUCKET, seg=14)
prim("cyl", "bk_slime", (0, 0, -0.08), (0.82, 0.82, 0.1), C["lime"], BUCKET, seg=14)
SLIME_M = mat(hexc("#7dff3a"), rough=0.15, emit=0.4)
p = prop("slimefall")
SLIME_BLOBS = []
for j in range(12):
    SLIME_BLOBS.append(prim("sphere", f"slb{j}", (R5.uniform(-0.8, 0.8), R5.uniform(-0.6, 0.6), R5.uniform(0, 2.5)),
                            (0.35, 0.35, 0.5), SLIME_M, p, sub=1))
SLIMED = CROWD[8]
SLIME_COAT = [box("slc_head", (1.42, 1.42, 0.7), (0, 0, 1.2), SLIME_M, SLIMED.neck, 0.3),
              box("slc_drip1", (0.3, 0.3, 0.8), (0.4, -0.68, 0.9), SLIME_M, SLIMED.neck, 0.12),
              box("slc_drip2", (0.25, 0.25, 0.6), (-0.35, -0.68, 1.0), SLIME_M, SLIMED.neck, 0.1),
              box("slc_sh", (2.15, 1.15, 0.5), (0, 0, 3.85), SLIME_M, SLIMED.root, 0.2)]

# Mia's kite (an empty at her hand; the kite flies up and to the side)
KITE = prop("kite")
KITE_POS = V(5.0, 9.0, 13.0)
KITE_BODY = empty("KiteBody", KITE_POS, KITE)
box("kt_sail", (2.2, 0.06, 2.2), (0, 0, 0), C["pink"], KITE_BODY, 0.02, rot=(0, math.radians(45), 0))
box("kt_sail2", (1.1, 0.07, 1.1), (0, -0.02, 0.0), C["yellow"], KITE_BODY, 0.02, rot=(0, math.radians(45), 0))
box("kt_stickV", (0.08, 0.1, 3.1), (0, -0.05, 0), C["darkwood"], KITE_BODY, 0)
box("kt_stickH", (3.1, 0.1, 0.08), (0, -0.05, 0), C["darkwood"], KITE_BODY, 0)
for j in range(5):
    box(f"kt_bow{j}", (0.45, 0.06, 0.22), (0.15 * j, 0, -1.8 - j * 0.75), [C["red"], C["blue"], C["lime"]][j % 3],
        KITE_BODY, 0.03)
    box(f"kt_tail{j}", (0.04, 0.04, 0.78), (0.15 * j, 0, -1.45 - j * 0.75), C["white"], KITE_BODY, 0)
d_ = KITE_POS
s_ = box("kt_string", (0.035, 0.035, d_.length), d_ / 2, C["white"], KITE, 0)
s_.rotation_mode = "QUATERNION"
s_.rotation_quaternion = V(0, 0, 1).rotation_difference(d_.normalized())


def kite_fly(f0, f1, hand, used, sway=1.0):
    used.add(KITE)
    key_loc(KITE, f0, hand)
    f, s = f0, 1
    while f <= f1:
        key_rot(KITE_BODY, f, (math.radians(8 * s * sway), math.radians(10 * s * sway), 0), "BEZIER")
        key_loc(KITE_BODY, f, KITE_POS + V(0.4 * s * sway, 0, 0.35 * s * sway), "BEZIER")
        f += 14
        s = -s


def mia_hand(pos, facing):
    """Mia holds the kite line up in her right hand."""
    return at_(pos, facing, V(-1.55, -0.7, 5.2))


def mia_kite_pose(f):
    MIA.arms_pose(f, (-20, 0, -15), (-160, 0, 10), "CONSTANT")
    key_rot(MIA.neck, f, (math.radians(-22), 0, 0))


# bushes + the secret phone (beat "someone was secretly filming")
BUSH_AT = V(30, 9.2, 0)
for k, (dx, dz, s) in enumerate(((0, 1.3, 1.6), (-1.5, 1.0, 1.2), (1.5, 1.0, 1.25), (0.4, 2.3, 1.1))):
    prim("sphere", f"bush{k}", (BUSH_AT.x + dx, BUSH_AT.y, dz), (s, s * 0.9, s * 0.95), C["leaf2"], sub=2)
REC = prop("recphone")
box("rec_body", (0.62, 0.14, 1.05), (0, 0, 0), PHONE_BODY, REC, 0.06)
box("rec_scr", (0.52, 0.03, 0.9), (0, -0.075, 0), mat(hexc("#2a3446"), emit=1.2), REC, 0.02)
REC_DOT = prim("sphere", "rec_dot", (-0.12, -0.1, 0.32), (0.08, 0.04, 0.08), R_EM, REC, sub=1)
text("rec_txt", "REC", (0.1, -0.1, 0.31), 0.16, W_EM, REC, extrude=0.005)
box("rec_hand", (0.7, 0.5, 0.6), (0, 0.32, -0.45), C["hoodie"], REC, 0.12)


def rec_blink(f0, f1):
    f, on = f0, True
    while f <= f1:
        key(REC_DOT, "hide_render", f, not on)
        f += 8
        on = not on


# ----------------------------------------------------------------------------- state per shot
GLASS_B = C["glass"].node_tree.nodes["Principled BSDF"]
GLASS_B.inputs["Emission Color"].default_value = (*hexc("#ffcf73"), 1)
EXPO_DAY, EXPO_NIGHT = 0.15, 0.55
PHONE_FACE_L, PHONE_FACE_LO = point_light("PhoneFace", PARK, 0, hexc("#8fdcff"), 0.4)


def night_state(f):
    set_night(f)
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 1.2)
    key(SC.view_settings, "exposure", f, EXPO_NIGHT)


def day_state(f):
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 0.0)
    key(SC.view_settings, "exposure", f, EXPO_DAY)


def EP_INIT():
    max_top(1, 9.0)
    for n in SQUARE_HIDE:
        key(bpy.data.objects[n], "hide_render", 1, True)
    board(1, "rank1")
    wifi(1, True)
    screens(1, True)
    phones(1, True)
    hide(SLIME_COAT, 1, True)
    hide(SARD_TEARS, 1, True)
    key(HELMET, "hide_render", 1, True)
    for s_ in SMOKE:
        key_scale(s_, 1, 0.01)
    for b in SPARK_BITS:
        key_scale(b, 1, 0.01)


def scene(night=False, bb="rank1", wifi_on=True, phones_on=True, flip=False):
    def deco(fn):
        def wrapped(f0, f1, used):
            (night_state if night else day_state)(f0)
            board(f0, bb)
            wifi(f0, wifi_on)
            screens(f0, wifi_on)
            phones(f0, phones_on)
            hide(SLIME_COAT, f0, True)
            key(HELMET, "hide_render", f0, True)
            key_loc(PHONE_FACE_LO, f0, PARK)
            key(PHONE_FACE_L, "energy", f0, 0)
            key(RL_LIGHT, "energy", f0, 500)
            ears_rest(f0)
            key_rot(BUCKET, f0, (0, 0, 0))
            for o in (MIA, PATRYK):
                pass
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        if night:
            EP_NIGHT.add(fn.__name__)
        if flip:
            EP_FLIP.add(fn.__name__)
        return shot(wrapped)
    return deco


def walkers(f0, f1, used, xs=(-124, -78), n=22, seed=1, speed=0.11, idx0=0):
    """People walking both ways on the sidewalks and the road, all staring at their phones."""
    rr = random.Random(seed)
    out = []
    for k in range(n):
        a = CROWD[(idx0 + k) % len(CROWD)]
        lane = rr.choice((-6.4, -5.6, 5.6, 6.4, -2.6, 2.6))
        x0 = rr.uniform(*xs)
        d = rr.choice((-1, 1))
        dist = (f1 - f0) * speed * rr.uniform(0.8, 1.2)
        p0 = V(x0, lane + rr.uniform(-0.3, 0.3), 0.24 if abs(lane) > 4 else 0.1)
        p1 = p0 + V(d * dist, 0, 0)
        used.add(a)
        a.place(f0, p0, 0, rr.choice(("smile", "open", "grin", "smile")))
        a._face0 = 0
        phone_walk(a, f0, f1, p0, p1, period=rr.choice((10, 12, 14)))
        out.append(a)
    return out


# ----------------------------------------------------------------------------- 0-1: hook, everyone on the phone
@scene()
def v5_town_dive(f0, f1, used):
    walkers(f0, f1, used, xs=(-130, -76), n=26, seed=3)
    cam(f0, f1, V(-70, -46, 40), V(-104, 2, 0), V(-93, -8.5, 7.0), V(-104, 1, 3.4), lens=24, lens1=28)


@scene()
def v5_phone_walkers(f0, f1, used):
    ws = [CROWD[k] for k in (0, 1, 2)]
    for k, (a, y) in enumerate(zip(ws, (-6.0, -3.4, -0.8))):
        p0 = V(-100 + k * 0.9, y + 1.0, 0.24 if k == 0 else 0.1)
        a.place(f0, p0, 0, ("smile", "open", "grin")[k])
        used.add(a)
        phone_walk(a, f0, f1, p0, p0 + V(4.2, 0, 0), period=12)
    walkers(f0, f1, used, xs=(-120, -112), n=10, seed=5, idx0=6)
    cam(f0, f1, V(-87.6, -2.2, 3.4), V(-98.5, -2.6, 3.8), V(-88.4, -2.2, 3.2), V(-97.5, -2.6, 3.8), lens=30)


@scene()
def v5_lamp_bump(f0, f1, used):
    a = BO
    used.add(a)
    p0, hit = V(-77.0, 7.0, 0.24), V(-84.2, 7.0, 0.24)
    a.place(f0, p0, 0, "smile")
    fh = f0 + 30
    phone_walk(a, f0, fh, p0, hit, period=12)
    # bonk: snap back, fall on the bottom
    a.face(fh, "shock")
    key_loc(a.root, fh, hit, "BEZIER")
    key_loc(a.root, fh + 8, hit + V(1.8, 0, -0.9), "CONSTANT")
    key_rot(a.root, fh, (0, 0, math.radians(90)), "BEZIER")
    key_rot(a.root, fh + 8, (math.radians(0), math.radians(-24), math.radians(90)), "CONSTANT")
    for h in a.hips.values():
        key_rot(h, fh + 8, (math.radians(-80), 0, 0), "CONSTANT")
    a.arms_pose(fh + 2, (-120, 0, -30), (-120, 0, 30))
    key_rot(a.neck, fh, (math.radians(-10), 0, 0))
    # stars spin over his head
    for k, w in enumerate(walkers(f0, f1, used, xs=(-96, -88), n=4, seed=11, idx0=12)):
        pass
    cam(f0, f1, V(-78.6, -3.0, 4.4), V(-83.6, 7.2, 3.2), V(-79.4, -2.0, 4.0), V(-84.0, 7.2, 2.8), lens=26)


@scene()
def v5_phone_dinner(f0, f1, used):
    seats = ((-1.8, 2.0, 0), (1.8, 2.0, 0), (-1.8, -2.0, 180), (1.8, -2.0, 180))
    for k, ((dx, dy, fac), a) in enumerate(zip(seats, (ZOE, KAI, CROWD[3], CROWD[4]))):
        sit(a, f0, V(PT.x + dx, PT.y + dy * 0.98, 1.32), fac, ("smile", "neutral", "open", "smile")[k], used, look=30)
        a.arms_pose(f0, (-40, 0, 10), (-75, 0, 26), "CONSTANT")
    # the only one who looks up: grandpa waves, nobody notices
    g = CROWD[5]
    place(g, f0, V(PT.x + 1.0, PT.y + 4.0, 0.3), -150, "open", used)
    g.wave(f0 + 6, f1, 10)
    phones(f0, False, {g.name})
    cam(f0, f1, V(PT.x + 9.6, PT.y - 4.2, 6.6), V(PT.x, PT.y + 0.4, 2.6), V(PT.x + 8.6, PT.y - 3.6, 6.0),
        V(PT.x, PT.y + 0.4, 2.8), lens=24)


# ----------------------------------------------------------------------------- 2: views are everything
SQ_ROWS = [(x, y) for y in (-49, -45.5, -42) for x in (90, 94, 98, 102, 106, 110)]


def square_crowd(f0, f1, used, face="smile", up=False, n=18, idx0=0, film=False, facing=180):
    rr = random.Random(77)
    out = []
    for k, (x, y) in enumerate(SQ_ROWS[:n]):
        a = CROWD[(idx0 + k) % len(CROWD)]
        pos = V(x + rr.uniform(-0.6, 0.6), y + rr.uniform(-0.5, 0.5), 0.3)
        place(a, f0, pos, facing + rr.uniform(-15, 15), face if isinstance(face, str) else face[k % len(face)], used)
        if film:
            on_phone(a, f0, high=True)
        elif up:
            key_rot(a.neck, f0, (math.radians(-18), 0, 0))
        else:
            on_phone(a, f0)
        out.append(a)
    return out


@scene()
def v5_billboard_wide(f0, f1, used):
    square_crowd(f0, f1, used, face=("smile", "open", "grin"))
    cam(f0, f1, V(100, -30.0, 3.4), V(100, -62, 9.5), V(100, -37.0, 6.4), V(100, -70, 13.0), lens=24, lens1=26)


@scene()
def v5_billboard_close(f0, f1, used):
    cam(f0, f1, V(103.6, -56.0, 14.2), V(100.6, -70.4, 13.8), V(101.4, -57.5, 14.0), V(99.6, -70.4, 13.6), lens=32)


# ----------------------------------------------------------------------------- 3-4: Patryk
@scene()
def v5_patryk_setup(f0, f1, used):
    place(PATRYK, f0, PSTUDIO, 0, "grin", used)
    phones(f0, False, {"Patryk"})
    f = f0 + 6
    for k in range(4):
        PATRYK.arms_pose(f, ((-150, 0, -20), (-60, 0, -60), (-170, 0, 0), (-90, 0, -40))[k],
                         ((-30, 0, 30), (-60, 0, 60), (-170, 0, 0), (-150, 0, 20))[k])
        PATRYK.face(f, ("grin", "open", "smile", "grin")[k])
        f += 14
    bubble("+1M", f0, f1, V(-1.6, 10.0, 7.2), used, delay=10)
    bubble("+5M", f0, f1, V(1.9, 10.0, 6.4), used, delay=26)
    cam(f0, f1, V(2.6, 3.2, 5.2), V(0, 10.6, 3.8), V(1.6, 4.2, 5.0), V(0, 10.6, 4.0), lens=26)


@scene()
def v5_patryk_ring(f0, f1, used):
    place(PATRYK, f0, PSTUDIO, 0, "smile", used)
    phones(f0, False, {"Patryk"})
    PATRYK.bob(f0, f1, 0.15, 14)
    PATRYK.arms_pose(f0, (-30, 0, -20), (-150, 0, 20), "CONSTANT")
    PATRYK.wave(f0 + 10, f1, 12)
    bubble("10M", f0, f1, V(0.4, 9.6, 7.6), used, delay=4, rise=1.2)
    # through the ring light: the ring frames his face
    cam(f0, f1, V(-1.5, 7.3, 5.3), V(0, 10.6, 4.8), V(-1.2, 7.7, 5.2), V(0, 10.6, 4.85), lens=28)


@scene()
def v5_patryk_call(f0, f1, used):
    place(PATRYK, f0, PSTUDIO, 0, "smile", used)
    phones(f0, False, {"Patryk"})
    PATRYK.arms_pose(f0, (-170, 0, -10), (-170, 0, 10), "CONSTANT")
    squeak_anim(f0 + 1, "grin")
    cam(f0, f1, V(0.6, 6.6, 4.6), V(0, 10.6, 4.9), V(0.5, 7.2, 4.7), V(0, 10.6, 5.0), lens=26)


# ----------------------------------------------------------------------------- 5-7: Sardino Sprintino
SARD_AT = V(-22, 0.1, 0.1)


@scene()
def v5_sneakers(f0, f1, used):
    sard_place(f0, SARD_AT + V(0, 3.0, 0), 0, used)
    ease_move(SARD, "location", f0, f1, SARD_AT + V(0, 3.0, 0), SARD_AT + V(0, 1.2, 0), "LINEAR")
    sard_dance(f0, f1, period=10, wiggle=4)
    cam(f0, f1, V(-20.6, -4.2, 0.55), V(-22, 1.8, 0.7), V(-20.9, -3.6, 0.6), V(-22, 1.6, 0.8), lens=26)


@scene()
def v5_sardino_reveal(f0, f1, used):
    sard_place(f0, SARD_AT + V(0, 1.2, 0), 0, used)
    sard_dance(f0, f1, period=12, wiggle=6)
    for k, (x, y, fac) in enumerate(((-28, -4.6, 60), (-16, -4.4, -60), (-27.0, 5.0, 120))):
        place(CROWD[10 + k], f0, V(x, y, 0.24), fac, "shock", used)
        on_phone(CROWD[10 + k], f0, high=True)
    cam(f0, f1, V(-22, -7.6, 1.2), V(-22, 1.2, 1.4), V(-22, -8.8, 3.4), V(-22, 1.2, 4.6), lens=26)


def film_circle(f0, f1, used, center, r=6.5, n=10, idx0=10, faces=("shock", "grin", "open")):
    for k in range(n):
        a_ = k / n * math.tau + 0.35
        pos = V(center.x + math.cos(a_) * r, center.y + math.sin(a_) * r * 0.75, 0.15)
        fac = math.degrees(math.atan2(-(center.x - pos.x), (center.y - pos.y))) + 180
        a = CROWD[(idx0 + k) % len(CROWD)]
        place(a, f0, pos, fac, faces[k % len(faces)], used)
        on_phone(a, f0, high=True)
        a.bob(f0 + k, f1, 0.12, 14)


@scene()
def v5_sardino_dance(f0, f1, used):
    sard_place(f0, SARD_AT, 0, used)
    sard_dance(f0, f1, period=8, wiggle=16)
    film_circle(f0, f1, used, SARD_AT)
    cam(f0, f1, V(-23.9, -3.6, 3.0), V(-22, 0.1, 4.2), V(-23.5, -3.1, 3.0), V(-22, 0.1, 4.3), lens=20)


@scene()
def v5_sardino_dance2(f0, f1, used):
    sard_place(f0, SARD_AT, -20, used)
    sard_dance(f0, f1, period=6, wiggle=10, sprint=True)
    film_circle(f0, f1, used, SARD_AT)
    bubble("+10M", f0, f1, V(-24.6, -1.0, 6.8), used, delay=6, facing=-15)
    cam(f0, f1, V(-20.4, -3.0, 1.3), V(-22, 0.1, 3.6), V(-20.6, -2.6, 1.3), V(-22, 0.1, 3.8), lens=20)


@scene()
def v5_sardino_counter(f0, f1, used):
    board(f0, "rank1")
    board(f0 + 22, "rank2")
    sard_place(f0, V(114.0, -55.0, 0.35), 150, used)
    sard_dance(f0, f1, period=10, wiggle=12)
    square_crowd(f0, f1, used, face=("shock", "grin"), up=True, n=12, idx0=12)
    bubble("50M", f0, f1, V(114.0, -55.0, 7.8), used, delay=4, rise=1.0, facing=150)
    cam(f0, f1, V(118.4, -44.0, 3.0), V(106, -66, 8.5), V(118.0, -45.0, 3.4), V(105, -67, 9.5), lens=24)


# ----------------------------------------------------------------------------- 8: the fight for number one
@scene(bb="rank2")
def v5_rank_fight(f0, f1, used):
    place(PATRYK, f0, V(97.6, -52.0, 0.35), -90, "disgust", used)
    phones(f0, False, {"Patryk"})
    PATRYK.arms_pose(f0, (-20, 0, -40), (-20, 0, 40), "CONSTANT")
    sard_place(f0, V(102.6, -52.0, 0.35), 90, used)
    sard_dance(f0, f1, period=10, wiggle=6)
    PATRYK.nod(f0, f1, 6, 8)
    cam(f0, f1, V(100.0, -40.0, 3.8), V(100, -54, 4.6), V(100.0, -42.5, 4.2), V(100, -56, 5.4), lens=26)


@scene()
def v5_stunt_roof(f0, f1, used):
    a = CROWD[7]
    used.add(a)
    key(HELMET, "hide_render", f0, False)
    top = V(-66, 13.6, 8.0)
    a.place(f0, top, 0, "grin")
    a.arms_pose(f0, (-170, 0, -20), (-110, 0, 18), "CONSTANT")
    fj, fl = f0 + 6, f0 + 22
    key_loc(a.root, fj, top, "BEZIER")
    key_loc(a.root, fj + 8, V(-66, 11.6, 10.4), "BEZIER")
    key_loc(a.root, fl, TRAMP + V(0, 0, 0.9), "BEZIER")
    key_loc(a.root, fl + 8, TRAMP + V(0, -0.4, 4.4), "BEZIER")
    key_loc(a.root, f1, TRAMP + V(0, -0.8, 1.4), "CONSTANT")
    key_rot(a.root, fj, (0, 0, 0), "BEZIER")
    key_rot(a.root, fl, (math.radians(-360), 0, 0), "CONSTANT")
    a.face(fj + 4, "shock")
    a.face(fl + 4, "grin")
    a.arms_pose(fl, (-170, 0, -30), (-170, 0, 30))
    for k, (x, fac) in enumerate(((-70.5, -130), (-61.6, 130))):
        place(CROWD[14 + k], f0, V(x, 6.4, 0.24), fac, "open", used)
        on_phone(CROWD[14 + k], f0, high=True)
    bubble("+2M", f0, f1, V(-63.0, 9.4, 7.0), used, delay=26, facing=0)
    cam(f0, f1, V(-60.0, -0.4, 4.4), V(-66, 11, 5.2), V(-60.8, 0.2, 3.8), V(-66, 10, 3.6), lens=24)


@scene()
def v5_slime(f0, f1, used):
    a = SLIMED
    place(a, f0, SLIME_AT, 0, "grin", used)
    on_phone(a, f0, high=True)
    key_rot(a.arms["R"], f0, (math.radians(-140), 0, math.radians(20)))
    ft = f0 + 6
    key_rot(BUCKET, ft, (0, 0, 0), "BEZIER")
    key_rot(BUCKET, ft + 6, (math.radians(-120), 0, 0), "CONSTANT")
    pr = PROPS["slimefall"]
    used.add(pr)
    key_loc(pr, ft + 4, SLIME_AT + V(0, 0, 8.0), "LINEAR")
    key_loc(pr, ft + 12, SLIME_AT + V(0, 0, 3.6), "CONSTANT")
    key_loc(pr, ft + 13, PARK)
    hide(SLIME_COAT, ft + 11, False)
    a.face(ft + 10, "shock")
    a.face(ft + 26, "grin")
    a.cheer(ft + 26, f1, 10)
    bubble("+1M", f0, f1, V(-19.8, 10.0, 7.0), used, delay=28)
    cam(f0, f1, V(-20.6, 2.0, 4.6), V(-22, 10.2, 5.4), V(-21.0, 3.0, 4.4), V(-22, 10.2, 5.0), lens=26)


# ----------------------------------------------------------------------------- 9: lonely at night
LONELY = ((ZOE, V(-110, 10.8, 0.25), 10, "sad"), (KAI, V(-88, 10.4, 0.25), -15, "sad"), (BO, V(-132, 10.6, 0.25), 8, "sad"))


@scene(night=True)
def v5_lonely_wide(f0, f1, used):
    for a, pos, fac, fc in LONELY:
        sit(a, f0, pos, fac, fc, used, look=32)
    bubble("2.4M", f0, f1, V(-110, 10.8, 5.6), used, delay=8, rise=0.6)
    bubble("5.1M", f0, f1, V(-88, 10.4, 5.6), used, delay=14, rise=0.6)
    bubble("980K", f0, f1, V(-132, 10.6, 5.6), used, delay=20, rise=0.6)
    key_loc(PHONE_FACE_LO, f0, V(-110, 8.6, 2.6))
    key(PHONE_FACE_L, "energy", f0, 120)
    cam(f0, f1, V(-104, -5.5, 7.0), V(-112, 10, 2.0), V(-105, -4.0, 6.2), V(-112, 10, 2.0), lens=24)


@scene(night=True)
def v5_lonely_close(f0, f1, used):
    a, pos, fac, fc = LONELY[0]
    sit(a, f0, pos, 0, "sad", used, look=20)
    key_loc(PHONE_FACE_LO, f0, at_(pos, 0, V(-0.6, -1.9, 2.4)))
    key(PHONE_FACE_L, "energy", f0, 180)
    cam(f0, f1, V(-109.2, 5.6, 3.2), V(-110, 10.8, 2.7), V(-109.5, 6.6, 3.0), V(-110, 10.8, 2.75), lens=30)


# ----------------------------------------------------------------------------- 10-11: Mia
MIA_AT = V(44, 9.6, 0.25)


def mia_with_kite(f0, f1, used, pos=MIA_AT, facing=0, face="grin", run=None):
    place(MIA, f0, pos, facing, face, used)
    mia_kite_pose(f0)
    if run:
        p1 = V(*pos) + V(*run)
        ease_move(MIA.root, "location", f0, f1, pos, p1, "LINEAR")
        f, s = f0, 1
        while f <= f1:
            g = math.radians(32) * s
            key_rot(MIA.hips["L"], f, (g, 0, 0), "BEZIER")
            key_rot(MIA.hips["R"], f, (-g, 0, 0), "BEZIER")
            f += 5
            s = -s
        ease_move(KITE, "location", f0, f1, mia_hand(pos, facing), mia_hand(p1, facing), "LINEAR")
        kite_fly(f0, f1, mia_hand(pos, facing), used)
        key_loc(KITE, f0, mia_hand(pos, facing), "LINEAR")
        key_loc(KITE, f1, mia_hand(p1, facing), "CONSTANT")
    else:
        MIA.bob(f0, f1, 0.1, 16)
        kite_fly(f0, f1, mia_hand(pos, facing), used)


@scene()
def v5_mia_reveal(f0, f1, used):
    mia_with_kite(f0, f1, used, pos=MIA_AT + V(4, 0, 0), facing=-60, run=(-6, 0, 0))
    MIA.talk(f0, f1, "grin", "open", 6)
    cam(f0, f1, V(38.4, 3.4, 2.2), V(46, 9.8, 4.6), V(38.6, 4.0, 2.4), V(43, 9.8, 5.0), lens=24)


@scene()
def v5_mia_kite(f0, f1, used):
    mia_with_kite(f0, f1, used)
    walkers(f0, f1, used, xs=(34, 56), n=10, seed=23, idx0=4)
    cam(f0, f1, V(44.5, -9.0, 3.0), V(46, 12, 9.5), V(44.0, -7.5, 3.2), V(47, 14, 11.0), lens=22)


@scene()
def v5_mia_smile(f0, f1, used):
    mia_with_kite(f0, f1, used, face="grin")
    MIA.talk(f0 + 10, f1, "grin", "smile", 8)
    cam(f0, f1, V(43.0, 5.2, 4.4), V(44, 9.6, 5.0), V(43.3, 5.8, 4.5), V(44, 9.6, 5.1), lens=30)


# ----------------------------------------------------------------------------- 12-13: the WiFi goes down
@scene()
def v5_wifi_tower(f0, f1, used):
    for k, f in enumerate((f0 + 8, f0 + 12, f0 + 15, f0 + 20, f0 + 24, f0 + 30)):
        wifi(f, k % 2 == 1)
    wifi(f0 + 34, True)
    sparks_burst(f0 + 8, V(TW.x, TW.y + 1.2, 27.6), used)
    cam(f0, f1, V(125.0, -60.0, 3.2), V(TW.x, TW.y, 21), V(125.8, -61.0, 4.0), V(TW.x, TW.y, 24.5), lens=24)


@scene(wifi_on=False)
def v5_wifi_dead(f0, f1, used):
    wifi(f0, True)
    wifi(f0 + 2, False)
    sparks_burst(f0 + 2, V(TW.x, TW.y + 1.2, 28.0), used, dur=16)
    smoke_rise(f0 + 4, f1, V(TW.x, TW.y + 0.4, 27.0), used)
    key_loc(CAM, f0, V(129.0, -58.0, 22.0))
    shake(f0 + 2, f0 + 14, V(129.0, -58.0, 22.0), 0.35)
    cam(f0 + 16, f1, V(129.0, -58.0, 22.0), V(TW.x, TW.y, 27.4), V(129.4, -59.0, 22.6), V(TW.x, TW.y, 27.6), lens=30)
    key_loc(TGT, f0, V(TW.x, TW.y, 27.4))
    key(cam_data, "lens", f0, 30)


@scene(bb="dead", wifi_on=False)
def v5_panic_street(f0, f1, used):
    rr = random.Random(41)
    for k in range(16):
        a = CROWD[k]
        used.add(a)
        p0 = V(rr.uniform(-118, -92), rr.uniform(-6, 6), 0.1)
        p1 = p0 + V(rr.uniform(-7, 7), rr.uniform(-4, 4), 0)
        a.place(f0, p0, 0, "shock")
        run_panic(a, f0, f1, p0, p1, period=rr.choice((6, 8)))
    phones(f0, False, {CROWD[k].name for k in range(0, 16, 2)})
    cam(f0, f1, V(-96, -15, 6.5), V(-105, 0, 3.0), V(-98, -13, 5.8), V(-105, 0, 3.0), lens=24)


@scene(bb="dead", wifi_on=False)
def v5_phone_shake(f0, f1, used):
    place(PATRYK, f0, V(-104, 2.0, 0.1), 0, "shock", used)
    f, s = f0, 1
    while f <= f1:
        PATRYK.arms_pose(f, (-30, 0, -10), (-100 + 22 * s, 0, 20 + 10 * s), "LINEAR")
        f += 3
        s = -s
    PATRYK.face(f0 + 14, "disgust")
    sard_place(f0, V(-108.2, 5.6, 0.1), 20, used)
    hide(SARD_TEARS, f0, False)
    for k, t_ in enumerate(SARD_TEARS):
        key_loc(t_, f0, (0.62 * (-1 if k == 0 else 1), -1.72, 0.05), "LINEAR")
        key_loc(t_, f1, (0.62 * (-1 if k == 0 else 1), -1.72, -0.9), "CONSTANT")
    sard_dance(f0, f1, period=6, wiggle=4)
    cam(f0, f1, V(-102.4, -3.6, 4.6), V(-104.6, 2.0, 4.6), V(-102.8, -2.8, 4.6), V(-104.8, 2.0, 4.8), lens=28)


# ----------------------------------------------------------------------------- 14-16: they look up
def street_group(f0, used, n=12, face="sad", center=V(32, 2.0, 0.1), look=None, phone_down=True, idx0=0):
    rr = random.Random(55)
    out = []
    for k in range(n):
        a = CROWD[(idx0 + k) % len(CROWD)]
        pos = center + V((k % 6) * 2.6 - 6.5 + rr.uniform(-0.4, 0.4), -(k // 6) * 2.8 + rr.uniform(-0.3, 0.3), 0)
        place(a, f0, pos, rr.uniform(-20, 20), face, used)
        if look is not None:
            key_rot(a.neck, f0, (math.radians(look), 0, 0))
        out.append(a)
    if phone_down:
        phones(f0, False, {a.name for a in out})
    return out


@scene(wifi_on=False)
def v5_heads_turn(f0, f1, used):
    g = street_group(f0, used, face="sad", look=22)
    ft = f0 + 18
    for k, a in enumerate(g):
        key_rot(a.root, ft + k % 4, (0, 0, math.radians(a._face0)), "BEZIER")
        key_rot(a.root, ft + 10 + k % 4, (0, 0, math.radians(-70 + (k % 3) * 8)), "CONSTANT")
        key_rot(a.neck, ft + k % 4, (math.radians(22), 0, 0), "BEZIER")
        key_rot(a.neck, ft + 10 + k % 4, (0, 0, 0), "CONSTANT")
        a.face(ft + 6 + k % 4, "open" if k % 2 else "shock")
    cam(f0, f1, V(18.0, -3.0, 4.2), V(30, 1.2, 4.2), V(19.2, -2.2, 4.2), V(30, 1.2, 4.4), lens=26)


@scene(wifi_on=False)
def v5_look_up(f0, f1, used):
    g = street_group(f0, used, n=8, face="open", look=-8, center=V(38, 4.0, 0.1), idx0=3)
    for k, a in enumerate(g):
        key_rot(a.root, f0, (0, 0, math.radians(150 + k * 5)))
        key_rot(a.neck, f0 + 4 + k, (math.radians(-8), 0, 0), "BEZIER")
        key_rot(a.neck, f0 + 16 + k, (math.radians(-35), 0, 0), "CONSTANT")
        a.face(f0 + 16 + k, "grin" if k % 2 else "smile")
    cam(f0, f1, V(40.0, 12.0, 12.0), V(37.5, 3.2, 4.4), V(39.6, 11.4, 11.0), V(37.5, 3.2, 4.6), lens=24)


@scene(wifi_on=False)
def v5_kite_sky(f0, f1, used):
    hand = mia_hand(MIA_AT, 0)
    kite_fly(f0, f1, hand, used, sway=1.6)
    place(MIA, f0, MIA_AT, 0, "grin", used)
    mia_kite_pose(f0)
    kp = hand + KITE_POS
    cam(f0, f1, V(40.0, 4.0, 2.0), kp + V(0, 0, -1.2), V(40.6, 4.6, 2.2), kp + V(0.4, 0, -0.6), lens=34)


@scene(wifi_on=False, phones_on=False)
def v5_play_tag(f0, f1, used):
    c = V(36, 4.0, 0.1)
    kids = [MIA, ZOE, KAI, BO, CROWD[0], CROWD[1]]
    for k, a in enumerate(kids):
        used.add(a)
        a0 = k / len(kids) * math.tau
        pts = [c + V(math.cos(a0 + t) * 5.0, math.sin(a0 + t) * 3.2, 0) for t in (0, 0.9, 1.8)]
        a.place(f0, pts[0], 0, "grin")
        a._face0 = 0
        mid = f0 + (f1 - f0) // 2
        run_panic(a, f0, mid, pts[0], pts[1], period=8)
        run_panic(a, mid, f1, pts[1], pts[2], period=8)
    cam(f0, f1, V(36, -9.0, 5.4), V(36, 4, 2.6), V(34, -8.0, 5.0), V(36, 4, 2.8), lens=24)


@scene(wifi_on=False, phones_on=False)
def v5_play_dance(f0, f1, used):
    place(PATRYK, f0, V(34.0, 4.0, 0.1), 15, "grin", used)
    dance(PATRYK, f0, f1, 0)
    sard_place(f0, V(38.4, 4.4, 0.1), -15, used)
    sard_dance(f0, f1, period=8, wiggle=16)
    for k, (x, y) in enumerate(((30.5, 6.6), (41.8, 6.8), (36.2, 8.4))):
        a = CROWD[k + 2]
        place(a, f0, V(x, y, 0.1), R5.uniform(-20, 20), "grin", used)
        dance(a, f0, f1, k + 1)
    cam(f0, f1, V(36.2, -6.0, 3.6), V(36, 4.4, 3.6), V(36.2, -4.6, 3.4), V(36, 4.4, 3.8), lens=26)


@scene(wifi_on=False, phones_on=False)
def v5_friends_group(f0, f1, used):
    row = [ZOE, KAI, MIA, PATRYK, BO]
    for k, a in enumerate(row):
        pos = V(32.0 + k * 2.3, 5.0 + abs(k - 2) * 0.5, 0.1)
        place(a, f0, pos, (k - 2) * -8, "grin", used)
        a.arms_pose(f0, (-15, 0, -70), (-15, 0, 70), "CONSTANT")
        a.bob(f0 + k * 2, f1, 0.1, 12)
    sard_place(f0, V(36.6, 9.0, 0.1), 0, used)
    sard_dance(f0, f1, period=10, wiggle=8)
    cam(f0, f1, V(36.6, -6.0, 4.0), V(36.6, 5.4, 4.0), V(36.6, -3.8, 4.2), V(36.6, 5.4, 4.2), lens=26)


# ----------------------------------------------------------------------------- 17: someone is filming
def play_background(f0, f1, used):
    c = V(36, 4.0, 0.1)
    kids = [MIA, ZOE, KAI, BO]
    for k, a in enumerate(kids):
        used.add(a)
        a0 = k / len(kids) * math.tau
        p0 = c + V(math.cos(a0) * 4.0, math.sin(a0) * 2.6, 0)
        p1 = c + V(math.cos(a0 + 1.0) * 4.0, math.sin(a0 + 1.0) * 2.6, 0)
        a.place(f0, p0, 0, "grin")
        run_panic(a, f0, f1, p0, p1, period=8)


@scene(wifi_on=False, phones_on=False)
def v5_bush_phone(f0, f1, used):
    play_background(f0, f1, used)
    used.add(REC)
    p0 = BUSH_AT + V(-0.4, -2.6, 1.0)
    key_rot(REC, f0, (0, 0, math.radians(200)))
    key_loc(REC, f0, p0 + V(0, 0.6, -0.8), "BEZIER")
    key_loc(REC, f0 + 12, p0, "CONSTANT")
    rec_blink(f0 + 12, f1)
    cam(f0, f1, V(30.8, 3.0, 2.4), V(29.8, 9.2, 1.9), V(30.7, 3.6, 2.3), V(29.8, 9.2, 1.9), lens=28)


@scene(wifi_on=False, phones_on=False)
def v5_rec_close(f0, f1, used):
    play_background(f0, f1, used)
    used.add(REC)
    pr = BUSH_AT + V(-0.4, -2.6, 1.0)
    key_rot(REC, f0, (0, 0, math.radians(200)))
    key_loc(REC, f0, pr)
    rec_blink(f0, f1)
    cam(f0, f1, at_(pr, 200, V(0.0, -0.95, 0.35)), at_(pr, 200, V(0, 3.0, -0.2)), at_(pr, 200, V(0.0, -0.8, 0.3)),
        at_(pr, 200, V(0, 3.0, -0.2)), lens=24)


# ----------------------------------------------------------------------------- 18-19: one billion views
@scene(bb="off", flip=True)
def v5_billboard_on(f0, f1, used):
    board(f0 + 14, "mia", count=4)
    square_crowd(f0, f1, used, face="shock", film=True, n=18, facing=0)
    for k, a in enumerate(CROWD[:18]):
        a.face(f0 + 18 + k % 5, ("shock", "open", "grin")[k % 3])
    cam(f0, f1, V(100, -32, 2.6), V(100, -64, 11.0), V(100, -36, 3.6), V(100, -68, 13.2), lens=24)


@scene(bb="mia", flip=True)
def v5_counter_spin(f0, f1, used):
    for i in range(len(COUNT_STEPS)):
        board(f0 + i * 7, "mia", count=i)
    pr = PROPS["confetti"]
    used.add(pr)
    key_loc(pr, f0 + 28, V(100, -64, 6), "LINEAR")
    key_loc(pr, f1, V(100, -64, -2), "CONSTANT")
    cam(f0, f1, V(100.0, -52.0, 12.8), V(100, -70.4, 13.0), V(100.0, -54.5, 12.9), V(100, -70.4, 13.0), lens=30)


@scene(bb="mia", flip=True)
def v5_crowd_billboard(f0, f1, used):
    square_crowd(f0, f1, used, face=("shock", "grin", "open"), film=True, n=18, facing=0)
    cam(f0, f1, V(95.0, -56.5, 2.2), V(101, -45, 5.0), V(95.6, -55.8, 2.4), V(101, -45, 5.4), lens=22)


@scene(wifi_on=True, phones_on=False)
def v5_mia_oblivious(f0, f1, used):
    mia_with_kite(f0, f1, used, face="grin")
    MIA.talk(f0 + 6, f1, "grin", "smile", 9)
    cam(f0, f1, V(48.6, 2.6, 2.6), V(44, 10, 5.0), V(47.6, 3.2, 2.8), V(44, 10, 5.4), lens=26)


# ----------------------------------------------------------------------------- 20: who filmed it?
HOOD_AT = V(60.0, 12.6, 0.25)


@scene(night=True)
def v5_hood_reveal(f0, f1, used):
    place(HOOD, f0, HOOD_AT, 160, "neutral", used)
    phones(f0, True, {"Hood"})
    HOOD.arms_pose(f0, (-10, 0, 0), (-100, 0, 18), "CONSTANT")
    key_rot(HOOD.root, f0 + 10, (0, 0, math.radians(160)), "BEZIER")
    key_rot(HOOD.root, f0 + 22, (0, 0, math.radians(0)), "CONSTANT")
    HOOD.face(f0 + 24, "smirk")
    key_loc(PHONE_FACE_LO, f0, HOOD_AT + V(0.4, -2.2, 4.6))
    key(PHONE_FACE_L, "energy", f0, 220)
    cam(f0, f1, V(60.6, 5.2, 4.6), V(60, 12.6, 4.6), V(60.4, 6.6, 4.7), V(60, 12.6, 4.75), lens=30)


@scene(night=True)
def v5_end(f0, f1, used):
    place(HOOD, f0, HOOD_AT, 0, "smirk", used)
    phones(f0, True, {"Hood"})
    HOOD.arms_pose(f0, (-10, 0, 0), (-100, 0, 18), "CONSTANT")
    key_loc(PHONE_FACE_LO, f0, HOOD_AT + V(0.4, -2.2, 4.6))
    key(PHONE_FACE_L, "energy", f0, 220)
    cam(f0, f1, V(60.5, 6.8, 4.7), V(60, 12.6, 4.6), V(60.4, 8.0, 4.8), V(60, 12.6, 4.7), lens=30)
