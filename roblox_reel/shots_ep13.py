"""Episode 13, "She Called Her Teacher MOM": an everyday embarrassing moment, frame one. New girl Mia raises her
hand: "Mom, can I go to the bathroom?" The class laughs, the nickname follows her down the hall and to lunch.
Next class, cool kid Jay raises his hand: "DAD! Can I sharpen my pencil?" Then Sam: "Grandma..." One by one
the whole class does it, the teacher laughs, nobody remembers what Mia said. Jay winks.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
R13 = random.Random(1313)
EP_NIGHT = set()
EP_FLIP = set()
CL = V(0.0, 160.0, 0.0)                   # the classroom
HW = V(70.0, 160.0, 0.0)                  # the hallway
CF = V(140.0, 160.0, 0.0)                 # the cafeteria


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


def point_light(name, loc, energy, color=(1.0, 0.95, 0.88), radius=2.0):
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


def ghide(root, f, on):
    hide(group_objs(root), f, on)


def heading(p, q):
    return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    used.add(a)


def sit(a, f, pos, facing, face, used):
    place(a, f, V(pos[0], pos[1], pos[2] - 1.75), facing, face, used)
    for h in a.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


def word_f(shot, k):
    b = next(b for b in T["beats"] if shot in b["shots"])
    return frame(b["words"][k]["start"])


def beat_end(shot):
    b = next(b for b in T["beats"] if shot in b["shots"])
    return frame(b["words"][-1]["end"])


def pop(o, f, s1=1.0):
    ghide(o, f, False)
    key_scale(o, f, 0.1, "BEZIER")
    key_scale(o, f + 5, s1 * 1.2, "BEZIER")
    key_scale(o, f + 9, s1, "CONSTANT")


# ----------------------------------------------------------------------------- the classroom
WALLC = mat(hexc("#f1e4c4"), rough=0.86)
box("cl_floor", (32, 26, 0.2), CL + V(0, 0, 0.1), mat(hexc("#b9875a"), rough=0.78), bevel=0)
box("cl_front", (32, 0.4, 12), CL + V(0, 13, 6), WALLC, bevel=0)
box("cl_back", (32, 0.4, 12), CL + V(0, -13, 6), WALLC, bevel=0)
box("cl_left", (0.4, 26, 12), CL + V(-16, 0, 6), WALLC, bevel=0)
box("cl_right", (0.4, 26, 12), CL + V(16, 0, 6), WALLC, bevel=0)
box("cl_ceil", (32.4, 26.4, 0.3), CL + V(0, 0, 12.1), C["white"], bevel=0)
box("cl_board", (16, 0.3, 5.4), CL + V(0, 12.75, 6.2), mat(hexc("#2f5a3f"), rough=0.7), bevel=0.05)
box("cl_board_frame", (16.6, 0.25, 6.0), CL + V(0, 12.85, 6.2), C["wood"], bevel=0.05)
text("cl_board_t1", "MRS. GREEN", CL + V(-3.2, 12.55, 7.7), 0.9, C["white"], None, extrude=0.02)
text("cl_board_t2", "2 + 2 = 4", CL + V(3.5, 12.55, 5.6), 0.8, C["yellow"], None, extrude=0.02)
text("cl_board_t3", "MATH", CL + V(-3.8, 12.55, 5.2), 0.7, C["white"], None, extrude=0.02)
for k, y in enumerate((-7, 0, 7)):
    box(f"cl_win{k}", (0.2, 4.4, 4.0), CL + V(-15.75, y, 6.6), emat(f"cl_win_m{k}", hexc("#bfe6ff"), 1.4), bevel=0.05)
box("cl_door", (0.25, 3.6, 7.6), CL + V(15.75, -8, 3.8), C["darkwood"], bevel=0.05)
box("cl_clock", (1.6, 0.2, 1.6), CL + V(8, 12.7, 10.2), C["white"], bevel=0.6)
box("cl_poster", (3, 0.15, 4), CL + V(15.75 - 0.0, 4, 7), C["yellow"], bevel=0.05, rot=(0, 0, math.radians(90)))
box("cl_tdesk", (6, 2.8, 2.6), CL + V(7.5, 8.5, 1.3), C["darkwood"], bevel=0.1)
prim("sphere", "cl_apple", CL + V(6.0, 8.2, 2.95), (0.35, 0.35, 0.35), C["red"], None, sub=2, smooth=True)
DESKS = {}
DESK_M = mat(hexc("#e8c48a"), rough=0.6)
CHAIR_M = mat(hexc("#3d6fd0"), rough=0.6)
for ix, x in enumerate((-8.5, 0.0, 8.5)):
    for iy, y in enumerate((3.5, -3.0, -9.5)):
        dp = CL + V(x, y, 0)
        box(f"cl_desk{ix}{iy}", (3.8, 2.2, 0.22), dp + V(0, 0, 2.95), DESK_M, None, 0.06)
        for sx in (-1.7, 1.7):
            box(f"cl_dleg{ix}{iy}{sx}", (0.2, 1.8, 2.8), dp + V(sx, 0, 1.45), mat(hexc("#7a5a3a"), rough=0.6), None, 0.03)
        sp = dp + V(0, -2.3, 0)
        box(f"cl_seat{ix}{iy}", (2.0, 2.0, 0.22), sp + V(0, 0, 1.85), CHAIR_M, None, 0.05)
        box(f"cl_cback{ix}{iy}", (2.0, 0.22, 2.4), sp + V(0, -1.0, 3.0), CHAIR_M, None, 0.05)
        for sx in (-0.85, 0.85):
            box(f"cl_cleg{ix}{iy}{sx}", (0.18, 0.18, 1.8), sp + V(sx, 0, 0.9), C["grey"], None, 0.02)
        DESKS[(ix, iy)] = sp + V(0, 0, 1.97)
CL_LIGHT, _ = point_light("cl_light", CL + V(0, -2, 10.5), 2200)
CL_LIGHT2, _ = point_light("cl_light2", CL + V(0, 9, 9.5), 900)

# ----------------------------------------------------------------------------- the hallway
box("hw_floor", (44, 12, 0.2), HW + V(0, 0, 0.1), mat(hexc("#9aa3ad"), rough=0.5), bevel=0)
box("hw_back", (44, 0.4, 11), HW + V(0, 6, 5.5), mat(hexc("#e9edf1"), rough=0.8), bevel=0)
box("hw_ceil", (44, 12, 0.3), HW + V(0, 0, 11.1), C["white"], bevel=0)
for k in range(18):
    x = -20 + k * 2.3
    col = ("#3d6fd0", "#e8413c", "#2fb34f", "#ffcc22")[k % 4]
    box(f"hw_locker{k}", (2.1, 1.2, 7.0), HW + V(x, 5.3, 3.6), mat(hexc(col), rough=0.5), None, 0.08)
    box(f"hw_lockv{k}", (1.2, 0.1, 0.15), HW + V(x, 4.68, 6.2), C["black"], None, 0.0)
for k in range(5):
    box(f"hw_lamp{k}", (3, 1, 0.2), HW + V(-16 + k * 8, 0, 10.9), emat(f"hw_lamp_m{k}", hexc("#fff6dd"), 2.0), None, 0.05)
HW_LIGHT, _ = point_light("hw_light", HW + V(0, -2, 9.5), 1100)

# ----------------------------------------------------------------------------- the cafeteria
box("cf_floor", (40, 26, 0.2), CF + V(0, 0, 0.1), mat(hexc("#b98f62"), rough=0.6), bevel=0)
box("cf_back", (40, 0.4, 11), CF + V(0, 13, 5.5), mat(hexc("#bcd7f2"), rough=0.8), bevel=0)
box("cf_left", (0.4, 26, 11), CF + V(-20, 0, 5.5), mat(hexc("#bcd7f2"), rough=0.8), bevel=0)
box("cf_ceil", (40, 26, 0.3), CF + V(0, 0, 11.1), C["white"], bevel=0)
text("cf_sign", "CAFETERIA", CF + V(0, 12.7, 9.0), 1.4, C["red"], None, extrude=0.04)
TABLE_A, TABLE_B = CF + V(-8, 2, 0), CF + V(8, 4, 0)
for nm, tp in (("a", TABLE_A), ("b", TABLE_B)):
    box(f"cf_table_{nm}", (12, 3.6, 0.3), tp + V(0, 0, 2.9), C["white"], None, 0.06)
    for sx in (-5, 5):
        box(f"cf_tleg_{nm}{sx}", (0.3, 3.0, 2.8), tp + V(sx, 0, 1.45), C["grey"], None, 0.03)
    for sy in (-2.6, 2.6):
        box(f"cf_bench_{nm}{sy}", (12, 1.4, 0.3), tp + V(0, sy, 1.85), CHAIR_M, None, 0.05)
for k, x in enumerate((-12.5, 4.0, 8.0, 12.0)):
    tp = TABLE_A if k == 0 else TABLE_B
    box(f"cf_tray{k}", (1.8, 1.3, 0.12), V(CF.x + x, tp.y - 0.8, 3.12), C["orange"], None, 0.04)
    prim("sphere", f"cf_food{k}", V(CF.x + x, tp.y - 0.8, 3.3), (0.45, 0.35, 0.2), C["green"], None, sub=2, smooth=True)
CF_LIGHT, _ = point_light("cf_light", CF + V(0, -2, 9.5), 1300)


# ----------------------------------------------------------------------------- cast
def jay_extras(a):
    box(a.name + "_shades", (1.25, 0.1, 0.32), (0, -0.7, 0.85), C["black"], a.neck, 0.06)
    box(a.name + "_cap", (1.46, 1.46, 0.36), (0, 0.04, 1.5), C["red"], a.neck, 0.12)
    box(a.name + "_brim", (1.4, 0.9, 0.1), (0, -1.0, 1.36), C["red"], a.neck, 0.04)


MIA = Actor("Mia", "pink", "purple", hair="brown", hair_style="long")
box("mia_bag", (1.6, 0.8, 1.9), (0, 0.85, 3.0), C["blue"], MIA.root, 0.2)
BLUSH = empty("mia_blush", (0, 0, 0), MIA.neck)
for x in (-0.4, 0.4):
    box(f"mia_blush{x}", (0.34, 0.03, 0.2), (x, -0.685, 0.5), emat(f"blush_m{x}", hexc("#ff4a5a"), 0.8), BLUSH, 0.06)
REDFACE = box("mia_redface", (1.34, 1.34, 1.34), (0, 0, 0.68), emat("redface_m", hexc("#ff5a5a"), 0.4, 0.45), MIA.neck, 0.33)
JAY = Actor("Jay", "black", "blue", hair="black", hair_style="short", extras=[jay_extras])
SAM = Actor("Sam", "green", "brown", hair="orange", hair_style="spiky")
TOM = Actor("Tom", "blue", "black", hair="brown", hair_style="spiky")
TEACH = Actor("MrsGreen", "teal", "navy", hair="brown", hair_style="long", extras=[glasses])
KIDS = [Actor(f"Kid13_{k}", sh, pa, skin=sk, hair=hr, hair_style=hs) for k, (sh, pa, sk, hr, hs) in enumerate((
    ("orange", "navy", "skin", "black", "short"), ("white", "black", "skin2", "brown", "long"),
    ("purple", "grey", "skin", "yellow", "long"), ("lime", "navy", "skin3", "black", "short"),
    ("red", "brown", "skin2", "black", "spiky")))]
SEAT = {"mia": DESKS[(1, 0)], "jay": DESKS[(2, 1)], "sam": DESKS[(0, 1)], "tom": DESKS[(1, 1)]}
KID_SEATS = [DESKS[(0, 0)], DESKS[(2, 0)], DESKS[(0, 2)], DESKS[(1, 2)], DESKS[(2, 2)]]
TEACH_AT = CL + V(-9.5, 9.0, 0.2)
CLASS = [MIA, JAY, SAM, TOM] + KIDS


def seat_class(f, used, faces=None, skip=()):
    faces = faces or {}
    for a, sp in [(MIA, SEAT["mia"]), (JAY, SEAT["jay"]), (SAM, SEAT["sam"]), (TOM, SEAT["tom"])] + list(zip(KIDS, KID_SEATS)):
        if a in skip:
            continue
        sit(a, f, sp, 180, faces.get(a, "smile"), used)
    place(TEACH, f, TEACH_AT, 0, faces.get(TEACH, "smile"), used)


_orig_place = Actor.place


def _place(self, f, loc, facing=0.0, face="smile"):
    self._facing = facing
    self._loc = V(*loc)
    _orig_place(self, f, loc, facing, face)


Actor.place = _place


def look(a, f, target, interp="BEZIER"):
    want = heading(a._loc, target)
    d = (want - a._facing + 540) % 360 - 180
    d = max(-80, min(80, d))
    key_rot(a.neck, f, (0, 0, math.radians(d)), interp)


def laugh(a, f0, f1, point_at=None, step=3, bob_amt=0.25):
    a.talk(f0, f1, "grin", "open", step)
    f, s = f0, 1
    while f <= f1:
        key_rot(a.neck, f, (math.radians(-12 if s > 0 else 6), 0, a.neck.rotation_euler.z), "BEZIER")
        f += 5
        s = -s
    if point_at is not None:
        a.arms_pose(f0, (0, 0, 0), (-95, 0, 0), "CONSTANT")
    else:
        a.arms_pose(f0, (-30, 0, 20), (-30, 0, -20), "CONSTANT")


def raise_hand(a, f, interp="BEZIER"):
    a.arms_pose(f, (0, 0, 0), (0, 0, 0), interp)
    a.arms_pose(f + 6, (0, 0, 0), (-172, 0, 0), "CONSTANT")


HEAD = lambda a: a._loc + V(0, 0, 4.7)


# ----------------------------------------------------------------------------- per-shot state
def sc13(fn):
    def wrapped(f0, f1, used):
        exposure(f0, 0.0)
        ghide(BLUSH, f0, True)
        hide([REDFACE], f0, True)
        for a in CLASS + [TEACH]:
            key_rot(a.neck, f0, (0, 0, 0))
            key_scale(a.root, f0, 1.0)
        fn(f0, f1, used)
    wrapped.__name__ = fn.__name__
    SHOTS[fn.__name__] = wrapped
    return wrapped


BOARD_CAM = CL + V(0, 11.0, 6.0)


@sc13
def c_hook(f0, f1, used):
    seat_class(f0, used, {MIA: "open"})
    MIA.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    MIA.talk(f0, f0 + 50, "smile", "open", 4)
    fe = min(f1 - 8, f0 + 54)
    MIA.face(fe, "shock")
    ghide(BLUSH, fe, False)
    for k, a in enumerate([JAY, SAM, TOM] + KIDS):
        look(a, fe + 1 + k, MIA._loc)
        a.face(fe + 1 + k, "shock")
    TEACH.face(fe, "shock")
    m = HEAD(MIA)
    cam(f0, fe, m + V(2.0, 9.0, 0.6), m + V(0, 0, -0.4), m + V(1.2, 6.2, 0.4), m + V(0, 0, -0.3), lens=28)
    cam(fe + 1, f1, m + V(1.2, 6.2, 0.4), m + V(0, 0, -0.3), m + V(0.6, 3.6, 0.2), m + V(0, 0, -0.2), lens=30, interp="LINEAR")
    exposure(fe, 0.6)
    exposure(fe + 4, 0.0, "BEZIER")


@sc13
def c_laugh(f0, f1, used):
    seat_class(f0, used, {MIA: "shock"})
    ghide(BLUSH, f0, False)
    for k, a in enumerate([JAY, SAM, TOM] + KIDS):
        look(a, f0, MIA._loc, "CONSTANT")
        laugh(a, f0 + k, f1, point_at=MIA if k % 2 == 0 else None)
    TEACH.face(f0, "shock")
    cam(f0, f1, CL + V(-1, 9.0, 7.0), CL + V(0, -4, 3.5), CL + V(1.5, 8.5, 6.5), CL + V(0, -3, 3.5), lens=22)


@sc13
def c_shrink(f0, f1, used):
    seat_class(f0, used, {MIA: "sad"})
    ghide(BLUSH, f0, False)
    hide([REDFACE], f0 + 6, False)
    for a in [SAM, TOM] + KIDS[:2]:
        look(a, f0, MIA._loc, "CONSTANT")
        laugh(a, f0, f1)
    key_scale(MIA.root, f0 + 4, 1.0, "BEZIER")
    key_scale(MIA.root, f0 + 30, 0.62, "CONSTANT")
    key_loc(MIA.root, f0 + 4, MIA._loc, "BEZIER")
    key_loc(MIA.root, f0 + 30, MIA._loc + V(0, 0, 0.75), "CONSTANT")
    key_rot(MIA.neck, f0 + 4, (0, 0, 0), "BEZIER")
    key_rot(MIA.neck, f0 + 20, (math.radians(-20), 0, 0), "CONSTANT")
    m = HEAD(MIA)
    cam(f0, f1, m + V(1.0, 5.2, 0.3), m + V(0, 0, -0.6), m + V(0.8, 4.4, -0.2), m + V(0, 0, -1.2), lens=28)


@sc13
def c_hall(f0, f1, used):
    a, b = HW + V(-14, -1.5, 0.2), HW + V(2, -1.5, 0.2)
    used.add(MIA)
    MIA.place(f0, a, heading(a, b), "sad")
    MIA.walk(f0, f1, a, b, 22, 14)
    key_rot(MIA.neck, f0, (math.radians(-18), 0, 0))
    for k, (kid, x) in enumerate(((TOM, -6), (KIDS[0], -2), (KIDS[1], 2.5), (KIDS[3], 6))):
        p = HW + V(x, 3.2, 0.2)
        place(kid, f0, p, 20 if k % 2 else -20, "grin", used)
        laugh(kid, f0 + k * 2, f1, point_at=MIA)
    cam(f0, f1, a + V(3, -10, 5.0), a + V(1, 1.5, 3.4), b + V(3, -10, 5.0), b + V(1, 1.5, 3.4), lens=24, interp="LINEAR")


@sc13
def c_tease(f0, f1, used):
    p = HW + V(-2, 3.2, 0.2)
    place(TOM, f0, p, -10, "grin", used)
    TOM.talk(f0, f1, "grin", "open", 4)
    TOM.arms_pose(f0, (-30, 0, 20), (-95, 0, 0), "CONSTANT")
    h = p + V(0, 0, 4.7)
    cam(f0, f1, h + V(-1.6, -7.6, 0.2), h + V(0, 0, -0.8), h + V(-1.2, -6.4, 0.2), h + V(0, 0, -0.8), lens=28)


@sc13
def c_lunch(f0, f1, used):
    sp = TABLE_A + V(-4.5, 2.6, 2.1)
    sit(MIA, f0, sp, 0, "sad", used)
    key_rot(MIA.neck, f0, (math.radians(-22), 0, 0))
    MIA.arms_pose(f0, (-80, 0, 0), (-80, 0, 0), "CONSTANT")
    for k, (kid, dx) in enumerate(((TOM, -4.0), (KIDS[0], 0.0), (KIDS[1], 4.0))):
        p = TABLE_B + V(dx, 2.6, 2.1)
        sit(kid, f0, p, 0, "grin", used)
        laugh(kid, f0 + k * 3, f1)
    key_scale(MIA.root, f0 + 30, 1.0, "BEZIER")
    key_scale(MIA.root, f1, 0.8, "CONSTANT")
    m = sp + V(0, 0, 3.0)
    cam(f0, f1, m + V(5.0, -12, 3.5), m + V(1.5, 0, 0), m + V(2.6, -6.5, 1.2), m + V(0, 0, 0.2), lens=26)


@sc13
def c_jay(f0, f1, used):
    seat_class(f0, used, {MIA: "sad", JAY: "smirk"})
    key_rot(MIA.neck, f0, (math.radians(-18), 0, 0))
    raise_hand(JAY, f0 + 30)
    j = HEAD(JAY)
    cam(f0, f1, CL + V(-3, 11.5, 7.5), MIA._loc + V(0, 0, 3.5), j + V(-2.5, 7.0, 0.8), j + V(0, 0, -0.3), lens=26)


@sc13
def c_jay_call(f0, f1, used):
    seat_class(f0, used, {MIA: "sad", JAY: "open"})
    JAY.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    JAY.talk(f0, f1, "smirk", "open", 4)
    j = HEAD(JAY)
    cam(f0, f1, j + V(-1.6, 5.6, 0.4), j + V(0, 0, -0.2), j + V(-1.2, 4.6, 0.3), j + V(0, 0, -0.2), lens=28)


@sc13
def c_teacher_face(f0, f1, used):
    seat_class(f0, used, {MIA: "shock", JAY: "smirk", TEACH: "neutral"})
    JAY.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    TEACH.arms_pose(f0, (-60, 0, -30), (-60, 0, 30), "CONSTANT")
    t = HEAD(TEACH)
    TEACH.face(f1 - 18, "smirk")
    cam(f0, f1, t + V(0.6, -6.0, 0.2), t + V(0, 0, -0.2), t + V(0.3, -3.6, 0.1), t + V(0, 0, -0.1), lens=28, interp="LINEAR")


@sc13
def c_laugh2(f0, f1, used):
    seat_class(f0, used, {MIA: "open", JAY: "grin"})
    for k, a in enumerate([SAM, TOM] + KIDS):
        look(a, f0, JAY._loc, "CONSTANT")
        laugh(a, f0 + k, f1, point_at=JAY if k % 2 == 0 else None)
    look(MIA, f0 + 10, JAY._loc)
    MIA.face(f0 + 20, "smile")
    JAY.arms_pose(f0, (-150, 0, -30), (-150, 0, 30), "CONSTANT")
    laugh(TEACH, f0 + 10, f1)
    cam(f0, f1, CL + V(6, 11.0, 8.0), CL + V(2, -3, 3.5), CL + V(3.5, 10.0, 7.2), CL + V(3, -3, 3.5), lens=22)


@sc13
def c_sam(f0, f1, used):
    seat_class(f0, used, {MIA: "open", SAM: "grin", JAY: "grin"})
    raise_hand(SAM, f0 + 6)
    s = HEAD(SAM)
    cam(f0, f1, s + V(2.0, 7.0, 0.8), s + V(0, 0, -0.3), s + V(1.4, 5.4, 0.5), s + V(0, 0, -0.3), lens=28)


@sc13
def c_sam_call(f0, f1, used):
    seat_class(f0, used, {MIA: "open", SAM: "open", JAY: "grin"})
    SAM.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    SAM.talk(f0, f1, "grin", "open", 4)
    s = HEAD(SAM)
    cam(f0, f1, s + V(1.4, 5.0, 0.3), s + V(0, 0, -0.2), s + V(1.0, 4.2, 0.3), s + V(0, 0, -0.2), lens=28)


@sc13
def c_all(f0, f1, used):
    seat_class(f0, used, {MIA: "open", JAY: "grin", SAM: "grin"})
    JAY.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    SAM.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    for k, a in enumerate([TOM] + KIDS):
        fk = f0 + 6 + k * 9
        raise_hand(a, fk)
        a.talk(fk + 4, fk + 14, "grin", "open", 3)
        a.face(fk + 15, "grin")
    look(MIA, f0, CL + V(0, -6, 0))
    cam(f0, f1, CL + V(-9, 11.5, 9.0), CL + V(-2, -4, 3.5), CL + V(9, 11.5, 9.0), CL + V(2, -4, 3.5), lens=22, interp="LINEAR")


@sc13
def c_teacher_laugh(f0, f1, used):
    seat_class(f0, used, {MIA: "grin", JAY: "grin"})
    laugh(TEACH, f0, f1, step=3)
    TEACH.arms_pose(f0, (-40, 0, 30), (-40, 0, -30), "CONSTANT")
    for g in range(f0, f1, 8):
        key_loc(TEACH.root, g, TEACH._loc, "BEZIER")
        key_loc(TEACH.root, g + 4, TEACH._loc + V(0, 0, 0.3), "BEZIER")
    t = HEAD(TEACH)
    cam(f0, f1, t + V(2.0, -7.0, 0.4), t + V(0, 0, -0.6), t + V(1.4, -5.6, 0.2), t + V(0, 0, -0.6), lens=26)


@sc13
def c_mia_smile(f0, f1, used):
    seat_class(f0, used, {MIA: "sad", JAY: "grin"})
    for k, a in enumerate([SAM, TOM] + KIDS):
        laugh(a, f0 + k, f1)
        a.arms_pose(f0, (0, 0, 0), (-172, 0, 0), "CONSTANT")
    MIA.face(f0 + 18, "smile")
    MIA.face(f0 + 40, "grin")
    m = HEAD(MIA)
    cam(f0, f1, m + V(1.2, 4.6, 0.3), m + V(0, 0, -0.3), m + V(0.8, 3.6, 0.2), m + V(0, 0, -0.2), lens=28)


@sc13
def c_wink(f0, f1, used):
    seat_class(f0, used, {MIA: "grin", JAY: "smirk"})
    look(MIA, f0, JAY._loc, "CONSTANT")
    look(JAY, f0, MIA._loc, "CONSTANT")
    JAY.arms_pose(f0 + 6, (0, 0, 0), (0, 150, 0), "CONSTANT")
    JAY.face(f0 + 8, "grin")
    j = HEAD(JAY)
    cam(f0, f1, j + V(-3.2, 5.0, 0.6), j + V(0, 0, -0.4), j + V(-2.6, 4.2, 0.5), j + V(0, 0, -0.4), lens=28)


@sc13
def c_end(f0, f1, used):
    seat_class(f0, used, {MIA: "grin", JAY: "grin", SAM: "grin"})
    for k, a in enumerate([MIA, JAY, SAM, TOM] + KIDS):
        laugh(a, f0 + k * 2, f1 - 30)
        a.face(f1 - 29, "grin")
    laugh(TEACH, f0, f1 - 30)
    cam(f0, f1, CL + V(0, 6.5, 6.0), MIA._loc + V(0, 0, 4.0), CL + V(-1, 11.5, 9.5), CL + V(0, -3, 3.5), lens=22)


def EP_INIT():
    ghide(BLUSH, 1, True)
    hide([REDFACE], 1, True)
