"""Episode 11, "Wrong Chat": the first of the everyday-disaster format. No slow intro: frame one is Leo's face
and the message he just sent to the class group chat, with the teacher in it. No signal to delete it, so he
runs across town... and Mr. Brown turns his phone around: he sent one to the same chat too.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
from PIL import Image, ImageDraw, ImageFont
R11 = random.Random(1111)
EP_NIGHT = set()
EP_FLIP = set()
LEO_HX, BROWN_HX = -110.0, -66.0          # the two houses on the north side of the main street
RM = V(0.0, 160.0, 0.0)                   # Leo's bedroom
PO = V(70.0, 160.0, 0.0)                  # the principal's office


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


def heading(p, q):
    return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    used.add(a)


def sit(a, f, pos, facing, face, used):
    place(a, f, V(pos[0], pos[1], pos[2] - 1.75), facing, face, used)
    for h in a.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


def run(a, f0, f1, p0, p1, used, period=8):
    used.add(a)
    d = V(*p1) - V(*p0)
    key_rot(a.root, f0, (0, 0, math.atan2(d.x, -d.y)))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    key_loc(a.root, f1 + 1, p1)
    f, s = f0, 1
    while f <= f1:
        g = math.radians(48) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        a.arms_pose(f, (-48 * s, 0, 0), (48 * s, 0, 0))
        f += period // 2
        s = -s


def bob(a, f0, f1, amt, period):
    base = V(*a.root.location)
    a.bob(f0, f1, amt, period)
    key_loc(a.root, f1, base, "CONSTANT")


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


def word_f(shot, k):
    b = next(b for b in T["beats"] if shot in b["shots"])
    return frame(b["words"][k]["start"])


# ----------------------------------------------------------------------------- phone screens (drawn with PIL)
UI = os.path.join(BUILD, "screens")
os.makedirs(UI, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(sz, bold=True):
    return ImageFont.truetype(FB if bold else FR, sz)


def bubble(d, x, y, w, lines, me, who=None, ticks=True, hi=False):
    lh = 62
    h = 26 + lh * len(lines) + (44 if who else 0) + 34
    col = (205, 248, 172) if me else (255, 255, 255)
    if hi:
        col = (255, 236, 120)
    x0 = x if not me else 600 - 24 - w
    d.rounded_rectangle((x0, y, x0 + w, y + h), 26, fill=col)
    yy = y + 14
    if who:
        d.text((x0 + 24, yy), who, font=F(36), fill=(214, 64, 64) if who.startswith("Mr") else (40, 120, 220))
        yy += 44
    for ln in lines:
        d.text((x0 + 24, yy), ln, font=F(50), fill=(20, 20, 24))
        yy += lh
    d.text((x0 + w - (150 if me else 100), y + h - 40), "9:41" + ("  \u2713\u2713" if me and ticks else ""), font=F(26),
           fill=(70, 140, 230) if me else (120, 120, 130))
    return y + h + 18


def chat(name, sub, msgs, status=True, dim=None, signal=True, members=False):
    im = Image.new("RGB", (600, 1200), (230, 221, 210))
    d = ImageDraw.Draw(im)
    for k in range(40):                                  # wallpaper doodles
        x, y = R11.randint(0, 600), R11.randint(140, 1200)
        d.ellipse((x, y, x + 14, y + 14), outline=(214, 204, 192), width=3)
    d.rectangle((0, 0, 600, 150), fill=(18, 140, 126))
    d.text((24, 12), "9:41", font=F(26), fill="white")
    if signal:
        for k in range(4):
            d.rectangle((470 + k * 14, 34 - k * 7, 480 + k * 14, 38), fill="white")
    else:
        d.text((410, 12), "No Service", font=F(24), fill=(255, 210, 210))
    d.rounded_rectangle((540, 16, 584, 36), 5, outline="white", width=3)
    d.rectangle((544, 20, 568, 32), fill="white")
    d.text((20, 70), "<", font=F(46), fill="white")
    d.ellipse((60, 66, 124, 130), fill=(255, 196, 64))
    d.text((74, 76), "6B", font=F(30), fill=(40, 40, 40))
    d.text((140, 64), name, font=F(38), fill="white")
    d.text((140, 110), sub, font=F(24, False), fill=(214, 255, 244))
    y = 180
    for m in msgs:
        y = bubble(d, 24, y, m.get("w", 460), m["lines"], m.get("me", False), m.get("who"), m.get("ticks", True), m.get("hi", False))
    d.rectangle((0, 1110, 600, 1200), fill=(246, 246, 246))
    d.rounded_rectangle((20, 1124, 500, 1186), 30, fill="white")
    d.text((44, 1138), "Message", font=F(28, False), fill=(160, 160, 160))
    d.ellipse((516, 1122, 580, 1186), fill=(18, 140, 126))
    if members:
        d.rectangle((0, 150, 600, 1110), fill=(250, 250, 250))
        d.text((30, 180), "Group info", font=F(40), fill=(30, 30, 30))
        d.text((30, 236), "CLASS 6B  \u2022  28 members", font=F(28, False), fill=(110, 110, 110))
        rows = [("Mr. Brown", "Teacher", True), ("Sam", "", False), ("Mia", "", False), ("Jay", "", False), ("Lily", "", False),
                ("Max", "", False), ("Leo (you)", "", False), ("+ 21 more", "", False)]
        for k, (n, t, hi) in enumerate(rows):
            yy = 300 + k * 96
            if hi:
                d.rectangle((0, yy - 10, 600, yy + 80), fill=(255, 236, 120))
            d.ellipse((30, yy, 100, yy + 70), fill=(120 + k * 15, 160, 220 - k * 12))
            d.text((122, yy + 6), n, font=F(34), fill=(30, 30, 30))
            if t:
                d.rounded_rectangle((380, yy + 10, 560, yy + 56), 20, fill=(214, 64, 64))
                d.text((406, yy + 14), t.upper(), font=F(26), fill="white")
    if dim:
        ov = Image.new("RGBA", im.size, (0, 0, 0, 150))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((50, 430, 550, 760), 30, fill="white")
        d.text((90, 466), "Delete message?", font=F(38), fill=(30, 30, 30))
        d.text((90, 560), "DELETE FOR EVERYONE", font=F(32), fill=(214, 40, 40))
        d.text((90, 640), "Cancel", font=F(32), fill=(18, 140, 126))
        d.rounded_rectangle((40, 820, 560, 940), 24, fill=(214, 40, 40))
        d.text((88, 846), "NO SIGNAL!", font=F(54), fill="white")
    p = os.path.join(UI, name.replace(" ", "_") + "_" + str(abs(hash((sub, len(msgs), dim, members)))) + ".png")
    im.save(p)
    return p


BEFORE = [{"who": "Sam", "lines": ["homework??"], "w": 360}]
LEO_MSG = {"me": True, "lines": ["Mr. Brown is", "the WORST", "teacher ever", "lol"], "w": 470, "hi": False}
SCREENS = {
    "sent": chat("CLASS 6B", "Mr. Brown, Sam, Mia +25", BEFORE + [LEO_MSG]),
    "online": chat("CLASS 6B", "Mr. Brown is online", BEFORE + [LEO_MSG]),
    "members": chat("CLASS 6B", "Mr. Brown, Sam, Mia +25", BEFORE, members=True),
    "delete": chat("CLASS 6B", "Mr. Brown is typing...", BEFORE + [LEO_MSG], dim=True, signal=False),
    "brown": chat("CLASS 6B", "Leo, Sam, Mia +25",
                  [{"who": "Leo", "lines": ["Mr. Brown is", "the WORST", "teacher ever"], "w": 440},
                   {"me": True, "lines": ["Class 6B is", "the WORST", "class ever"], "w": 440, "hi": True}]),
}


def screen_mat(name, path, strength=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.3
    return m


_scr_mesh = bpy.data.meshes.new("screenplane")
_scr_mesh.from_pydata([(-1, 0, -2), (1, 0, -2), (1, 0, 2), (-1, 0, 2)], [], [(0, 1, 2, 3)])
_uv = _scr_mesh.uv_layers.new()
for i_, c_ in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
    _uv.data[i_].uv = c_


def phone_prop(name, scale=1.0):
    p = prop(name)
    box(f"{name}_body", (2.25 * scale, 0.22 * scale, 4.45 * scale), (0, 0.1 * scale, 0), mat(hexc("#18191d"), rough=0.31), p, 0.3 * scale)
    scr = {}
    for k, path in SCREENS.items():
        o = link(bpy.data.objects.new(f"{name}_{k}", _scr_mesh))
        o.data.materials.append(screen_mat(f"{name}_m_{k}", path)) if not o.data.materials else None
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = screen_mat(f"{name}_m_{k}", path)
        o.parent = p
        o.location = (0, -0.03 * scale, 0)
        o.scale = (1.0 * scale, 1, 1.0 * scale)
        scr[k] = o
    return p, scr


BIGP, BIGP_SCR = phone_prop("bigphone", 1.0)


def bigp(f, mode, used, loc, rot=(0, 0, 0)):
    used.add(BIGP)
    key_loc(BIGP, f, loc)
    key_rot(BIGP, f, rot)
    for k, o in BIGP_SCR.items():
        key(o, "hide_render", f, k != mode)


def bigp_screen(f, mode):
    for k, o in BIGP_SCR.items():
        key(o, "hide_render", f, k != mode)


# ----------------------------------------------------------------------------- cast
LEO = Actor("Leo11", "red", "navy", hair="black", hair_style="spiky")
BROWN = Actor("MrBrown", "green", "brown", hair="brown", extras=[glasses, mustache])
PRINC = Actor("Principal", "purple", "black", hair="grey", extras=[glasses],
              faces=["neutral", "disgust", "open", "shock", "smile"])
GRANNY = Actor("Granny", "pink", "grey", skin="skin2", hair="white", hair_style="long", faces=["smile", "shock", "open"])
SCREEN_GLOW = emat("hand_screen", hexc("#bfe6ff"), 3.0)


def hand_phone(a, name):
    g = empty(name, (0, -0.55, -1.95), a.arms["R"])
    box(f"{name}_b", (0.6, 0.12, 1.05), (0, 0, 0), mat(hexc("#18191d"), rough=0.31), g, 0.06)
    box(f"{name}_s", (0.5, 0.03, 0.9), (0, -0.07, 0), SCREEN_GLOW, g, 0.02)
    return g


LEO_PH = hand_phone(LEO, "leo_phone")
BROWN_PH = hand_phone(BROWN, "brown_phone")
GLOW_D, GLOW_O = point_light("phone_glow", PARK, 0, hexc("#bfe6ff"), 0.4)


def phones(f, leo=False, brown=False):
    hide(group_objs(LEO_PH), f, not leo)
    hide(group_objs(BROWN_PH), f, not brown)


def glow(f, loc, e=80):
    key_loc(GLOW_O, f, loc)
    key(GLOW_D, "energy", f, e)


# grandma's shopping bags
BAGS = []
for side in ("L", "R"):
    g = empty(f"granny_bag{side}", (0, 0, -2.2), GRANNY.arms[side])
    box(f"granny_bag{side}_b", (0.9, 0.6, 1.0), (0, 0, -0.3), mat(hexc("#c79a5b"), rough=0.81), g, 0.05)
    prim("sphere", f"granny_bag{side}_l", (0, 0, 0.3), (0.35, 0.3, 0.3), C["lime"], g, sub=1)
    BAGS.append(g)
GRANNY_AT = V(-77.0, 6.3, 0.27)


def dog_prop():
    p = prop("dog")
    fur = mat(hexc("#b7773c"), rough=0.86)
    box("dog_body", (2.6, 1.2, 1.2), (0, 0, 1.4), fur, p, 0.3)
    head = empty("dog_head", (1.5, 0, 2.0), p)
    box("dog_skull", (1.1, 1.0, 1.0), (0.2, 0, 0.1), fur, head, 0.25)
    box("dog_snout", (0.6, 0.6, 0.45), (0.85, 0, -0.1), mat(hexc("#e8c9a0"), rough=0.8), head, 0.15)
    box("dog_nose", (0.2, 0.3, 0.2), (1.15, 0, 0.0), C["black"], head, 0.06)
    for y in (-0.28, 0.28):
        box(f"dog_eye{y}", (0.1, 0.14, 0.18), (0.7, y, 0.35), C["black"], head, 0.03)
        box(f"dog_ear{y}", (0.35, 0.18, 0.6), (0.0, y * 1.9, 0.5), mat(hexc("#7a4a22"), rough=0.86), head, 0.08)
    for x in (-0.9, 0.9):
        for y in (-0.4, 0.4):
            box(f"dog_leg{x}{y}", (0.35, 0.35, 0.9), (x, y, 0.45), fur, p, 0.08)
    box("dog_tail", (0.9, 0.2, 0.2), (-1.6, 0, 2.0), fur, p, 0.08, rot=(0, -0.6, 0))
    return p, head


DOG, DOG_HEAD = dog_prop()
FENCE_X = -88.0
FENCE = empty("fence", (FENCE_X, 6.3, 0.27))
for k in range(7):
    box(f"fence_p{k}", (0.25, 0.25, 2.2), (0, -1.8 + k * 0.6, 1.1), C["white"], FENCE, 0.05)
    prim("cone", f"fence_t{k}", (0, -1.8 + k * 0.6, 2.35), (0.2, 0.2, 0.35), C["white"], FENCE, seg=4)
for z in (0.7, 1.7):
    box(f"fence_r{z}", (0.12, 4.0, 0.22), (-0.15, 0, z), C["white"], FENCE, 0.03)
BENCH = empty("porch_bench", (BROWN_HX + 3.2, 10.6, 0))
BR_AT = V(BROWN_HX + 2.2, 10.4, 1.7)
LEO_AT = V(BROWN_HX - 1.5, 7.6, 0.0)
BR_FACE = heading(BR_AT, LEO_AT)
LEO_FACE = heading(LEO_AT, BR_AT)
_bfw = V(math.sin(math.radians(BR_FACE)), -math.cos(math.radians(BR_FACE)), 0)
BENCH.location = BR_AT.xy.to_3d() - _bfw * 0.35
BENCH.rotation_euler.z = math.radians(BR_FACE)
for x in (-1.6, 1.6):
    box(f"pb_leg{x}", (0.25, 1.0, 1.5), (x, 0, 0.75), C["black"], BENCH, 0.04)
box("pb_seat", (3.8, 1.1, 0.2), (0, 0, 1.6), C["wood"], BENCH, 0.04)
box("pb_back", (3.8, 0.15, 0.9), (0, 0.55, 2.2), C["wood"], BENCH, 0.04)
CUPB = empty("brown_mug", (BROWN_HX + 4.6, 10.4, 1.7))
prim("cyl", "mug_b", (0, 0, 0.3), (0.3, 0.3, 0.6), C["white"], CUPB, seg=12)
CUPB.location = BENCH.location + V(1.6, 0.6, 1.7)

# ----------------------------------------------------------------------------- rooms
WALLR = mat(hexc("#bcd7f2"), rough=0.86)
box("lr_floor", (14, 12, 0.2), RM + V(0, 0, 0.1), mat(hexc("#c79a6a"), rough=0.78), bevel=0)
box("lr_back", (14, 0.4, 8), RM + V(0, 6, 4), WALLR, bevel=0)
box("lr_left", (0.4, 12, 8), RM + V(-7, 0, 4), WALLR, bevel=0)
box("lr_right", (0.4, 12, 8), RM + V(7, 0, 4), WALLR, bevel=0)
box("lr_ceil", (14.4, 12.4, 0.3), RM + V(0, 0, 8.1), C["white"], bevel=0)
box("lr_bed", (4.2, 6.0, 1.2), RM + V(4.0, 2.6, 0.8), mat(hexc("#e8413c"), rough=0.61), bevel=0.15)
box("lr_pillow", (2.4, 1.2, 0.5), RM + V(4.0, 5.0, 1.6), C["white"], bevel=0.2)
box("lr_window", (3.4, 0.2, 2.6), RM + V(-2.2, 5.8, 4.8), emat("lr_win", hexc("#bfe6ff"), 1.6), bevel=0.05)
box("lr_desk", (3.6, 2.0, 0.25), RM + V(-4.6, 3.6, 2.5), C["wood"], bevel=0.05)
box("lr_poster", (2.2, 0.1, 3.0), RM + V(1.4, 5.78, 4.6), mat(hexc("#ffcc22"), rough=0.6), bevel=0.02)
text("lr_poster_t", "GAME\nON", RM + V(1.4, 5.7, 4.6), 0.65, C["red"], extrude=0.02)
RM_LIGHT, _ = point_light("lr_light", RM + V(0, 0, 7.0), 2600, (1.0, 0.95, 0.88), 2.0)
WALLP = mat(hexc("#e9dcc5"), rough=0.86)
box("po_floor", (16, 12, 0.2), PO + V(0, 0, 0.1), mat(hexc("#7a5a3a"), rough=0.78), bevel=0)
box("po_back", (16, 0.4, 8), PO + V(0, 6, 4), WALLP, bevel=0)
box("po_left", (0.4, 12, 8), PO + V(-8, 0, 4), WALLP, bevel=0)
box("po_right", (0.4, 12, 8), PO + V(8, 0, 4), WALLP, bevel=0)
box("po_ceil", (16.4, 12.4, 0.3), PO + V(0, 0, 8.1), C["white"], bevel=0)
box("po_front_l", (4.8, 0.4, 8), PO + V(-5.6, -6, 4), WALLP, bevel=0)
box("po_front_r", (4.8, 0.4, 8), PO + V(5.6, -6, 4), WALLP, bevel=0)
box("po_front_t", (6.4, 0.4, 2.4), PO + V(0, -6, 6.8), WALLP, bevel=0)
box("po_door", (2.8, 0.2, 5.4), PO + V(-4.6, -6.2, 2.7), C["darkwood"], bevel=0.05, rot=(0, 0, math.radians(-70)))
box("po_desk", (6.0, 2.6, 2.4), PO + V(0, 2.4, 1.2), C["darkwood"], bevel=0.1)
box("po_sign", (2.6, 0.5, 0.6), PO + V(0, 1.0, 2.7), C["gold"], bevel=0.05)
text("po_sign_t", "PRINCIPAL", PO + V(0, 0.74, 2.7), 0.36, C["black"], extrude=0.02)
box("po_board", (5.0, 0.1, 2.6), PO + V(0, 5.78, 4.8), mat(hexc("#2f5a3f"), rough=0.7), bevel=0.05)
text("po_board_t", "RULE #1:\nNO PHONES", PO + V(0, 5.7, 4.8), 0.55, C["white"], extrude=0.02)
PO_LIGHT, _ = point_light("po_light", PO + V(0, -1, 7.0), 2800, (1.0, 0.96, 0.9), 2.0)


# ----------------------------------------------------------------------------- per-shot state
def sc11(kind="day"):
    def deco(fn):
        def wrapped(f0, f1, used):
            exposure(f0, 0.0 if kind == "day" else 0.25)
            phones(f0)
            key(GLOW_D, "energy", f0, 0)
            hide(BAGS, f0, False)
            for a in (LEO,):
                key_scale(a.root, f0, 1.0)
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        SHOTS[fn.__name__] = wrapped
        return wrapped
    return deco


LEO_IN = RM + V(-1.0, 0.6, 0.2)


def leo_room(f0, used, face="shock", arm=(-75, 0, 10)):
    place(LEO, f0, LEO_IN, 0, face, used)
    LEO.arms_pose(f0, (0, 0, 0), arm, "CONSTANT")
    phones(f0, leo=True)
    glow(f0, LEO_IN + V(-1.4, -1.6, 4.0), 90)


# ----------------------------------------------------------------------------- shots
@sc11("room")
def g_hook_face(f0, f1, used):
    leo_room(f0, used, "shock")
    LEO.arms_pose(f0, (0, 0, 0), (-60, 0, 10), "CONSTANT")
    bigp(f0, "sent", used, LEO_IN + V(-0.4, -2.9, 3.3), (math.radians(-4), 0, math.radians(3)))
    key_scale(BIGP, f0, 0.42)
    shake(f0, f0 + 10, LEO_IN + V(-0.4, -5.2, 4.3), 0.06, LEO_IN + V(-0.4, 0, 3.9), 0.03)
    cam(f0 + 11, f1, LEO_IN + V(-0.4, -5.2, 4.3), LEO_IN + V(-0.4, 0, 3.9), LEO_IN + V(-0.4, -4.4, 4.3), LEO_IN + V(-0.4, 0, 4.0), lens=26)


@sc11("room")
def g_phone_msg(f0, f1, used):
    leo_room(f0, used, "shock")
    p = RM + V(0, -2.0, 4.0)
    bigp(f0, "sent", used, p)
    key_scale(BIGP, f0, 1.0)
    cam(f0, f1, p + V(0, -5.6, 0.2), p + V(0, 0, 0.2), p + V(0, -4.4, -0.2), p + V(0, 0, -0.4), lens=34)


@sc11("room")
def g_chat_members(f0, f1, used):
    leo_room(f0, used, "shock")
    p = RM + V(0, -2.0, 4.0)
    bigp(f0, "members", used, p)
    key_scale(BIGP, f0, 1.0)
    cam(f0, f1, p + V(0, -5.8, 0), p, p + V(0, -5.2, 0), p, lens=34)


@sc11("room")
def g_members_zoom(f0, f1, used):
    leo_room(f0, used, "shock")
    p = RM + V(0, -2.0, 4.0)
    bigp(f0, "members", used, p)
    key_scale(BIGP, f0, 1.0)
    row = p + V(0, 0, 4 * (0.5 - (300 + 35) / 1200))           # the "Mr. Brown - TEACHER" row
    cam(f0, f1, p + V(0, -6.0, 0.6), row, p + V(0.2, -2.8, 0.9), row, lens=34)


@sc11()
def g_brown_porch(f0, f1, used):
    sit(BROWN, f0, V(BROWN_HX + 2.2, 10.4, 1.7), 0, "smile", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-30, 0, 0), "CONSTANT")
    BROWN.arms_pose(f0 + 10, (0, 0, 0), (-80, 0, 10), "BEZIER")
    phones(f0 + 10, brown=True)
    BROWN.face(f0 + 16, "open")
    key_rot(BROWN.neck, f0 + 16, (math.radians(18), 0, 0), "BEZIER")
    cam(f0, f1, V(BROWN_HX + 1.4, 3.8, 3.8), V(BROWN_HX + 2.4, 10.4, 3.4), V(BROWN_HX + 1.6, 5.0, 3.8), V(BROWN_HX + 2.4, 10.4, 3.6), lens=28)


@sc11("room")
def g_delete(f0, f1, used):
    leo_room(f0, used, "shock")
    p = RM + V(0, -2.0, 4.0)
    bigp(f0, "online", used, p)
    bigp_screen(f0 + 6, "delete")
    key_scale(BIGP, f0, 1.0)
    shake(f0 + 18, f1, p + V(0, -6.6, 0), 0.12, p, 0.06)
    cam(f0, f0 + 17, p + V(0, -6.6, 0), p, p + V(0, -6.6, 0), p, lens=34)


@sc11("room")
def g_leo_shake(f0, f1, used):
    leo_room(f0, used, "open", (-165, 0, 10))
    p = RM + V(-2.0, 4.6, 0.2)
    place(LEO, f0, p, 180, "open", used)
    for k, f in enumerate(range(f0, f1, 4)):
        LEO.arms_pose(f, (0, 0, 0), (-165 + 18 * (k % 2), 0, 10 + 10 * (k % 2)), "BEZIER")
    bob(LEO, f0, f1, 0.25, 6)
    cam(f0, f1, RM + V(-2.4, 0.4, 4.4), p + V(0, 0, 4.4), RM + V(-2.2, 1.2, 4.6), p + V(0, 0, 4.8), lens=26)


@sc11()
def g_leo_door(f0, f1, used):
    run(LEO, f0, f1, V(LEO_HX, 13.2, 0.0), V(LEO_HX + 2.5, 6.4, 0.27), used, 8)
    LEO.face(f0, "shock")
    cam(f0, f1, V(LEO_HX + 6, -1.0, 3.6), V(LEO_HX, 11, 3.6), V(LEO_HX + 6.5, 0.0, 3.6), V(LEO_HX + 2, 7, 3.4), lens=26)


@sc11()
def g_run_street(f0, f1, used):
    x0, x1 = LEO_HX + 3, LEO_HX + 14
    run(LEO, f0, f1, V(x0, 6.3, 0.27), V(x1, 6.3, 0.27), used, 8)
    LEO.face(f0, "shock")
    cam(f0, f1, V(x0 + 7, 1.0, 3.4), V(x0, 6.3, 3.6), V(x1 + 7, 1.0, 3.4), V(x1, 6.3, 3.6), lens=26, interp="LINEAR")


@sc11()
def g_dog(f0, f1, used):
    x = -97.0
    run(LEO, f0, f1, V(x - 5, 5.8, 0.27), V(x + 5, 5.8, 0.27), used, 8)
    LEO.face(f0, "shock")
    used.add(DOG)
    key_loc(DOG, f0, V(x + 2.5, 8.6, 0.0))
    key_rot(DOG, f0, (0, 0, math.radians(-110)))
    for f in range(f0, f1, 4):
        key_rot(DOG_HEAD, f, (0, math.radians(-25), 0), "BEZIER")
        key_rot(DOG_HEAD, f + 2, (0, math.radians(5), 0), "BEZIER")
        key_loc(DOG, f, V(x + 2.5, 8.6, 0.0), "BEZIER")
        key_loc(DOG, f + 2, V(x + 2.5, 8.6, 0.4), "BEZIER")
    cam(f0, f1, V(x + 1, -2.0, 3.0), V(x + 1.5, 7.0, 2.4), V(x + 2, -1.6, 3.0), V(x + 2.5, 7.0, 2.4), lens=22)


@sc11()
def g_fence(f0, f1, used):
    x0, x1 = FENCE_X - 5, FENCE_X + 5
    used.add(LEO)
    LEO.place(f0, V(x0, 6.3, 0.27), 90, "shock")
    n = 8
    for k in range(n + 1):
        u = k / n
        key_loc(LEO.root, f0 + round((f1 - f0) * u), V(x0 + (x1 - x0) * u, 6.3, 0.27 + 2.4 * 4 * u * (1 - u)), "LINEAR")
    for h in LEO.hips.values():
        key_rot(h, f0 + 6, (math.radians(-70), 0, 0), "BEZIER")
        key_rot(h, f1 - 4, (0, 0, 0), "BEZIER")
    LEO.arms_pose(f0, (-160, 0, -20), (-160, 0, 20), "CONSTANT")
    cam(f0, f1, V(FENCE_X, -1.0, 2.6), V(FENCE_X, 6.3, 3.8), V(FENCE_X + 0.5, -0.6, 2.6), V(FENCE_X, 6.3, 4.4), lens=24)


@sc11()
def g_grandma(f0, f1, used):
    place(GRANNY, f0, GRANNY_AT, 0, "smile", used)
    GRANNY.face(f0 + 8, "shock")
    GRANNY.arms_pose(f0, (-10, 0, 0), (-10, 0, 0), "CONSTANT")
    GRANNY.arms_pose(f0 + 8, (-150, 0, -20), (-150, 0, 20), "BEZIER")
    c = GRANNY_AT
    pts = [c + V(-4, -0.6, 0), c + V(-1.2, -2.0, 0), c + V(1.4, -1.2, 0), c + V(1.8, 1.0, 0), c + V(4.5, 0.2, 0)]
    used.add(LEO)
    LEO.face(f0, "shock")
    for k in range(len(pts) - 1):
        a = f0 + round((f1 - f0) * k / (len(pts) - 1))
        b = f0 + round((f1 - f0) * (k + 1) / (len(pts) - 1))
        run(LEO, a, b, pts[k], pts[k + 1], used, 6)
    cam(f0, f1, c + V(1, -7.4, 4.4), c + V(0, 0, 3.0), c + V(0, -7.0, 4.6), c + V(0.5, 0, 3.0), lens=24)


@sc11()
def g_arrive(f0, f1, used):
    run(LEO, f0, f0 + 20, V(BROWN_HX - 7, 6.3, 0.27), V(BROWN_HX - 1.5, 7.6, 0.0), used, 8)
    LEO.place(f0 + 22, LEO_AT, LEO_FACE, "shock")
    LEO.arms_pose(f0 + 22, (-30, 0, 20), (-30, 0, -20), "CONSTANT")
    sit(BROWN, f0, BR_AT, BR_FACE, "neutral", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-80, 0, 10), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN.neck, f0, (math.radians(18), 0, 0))
    cam(f0, f1, V(BROWN_HX - 6, 1.5, 4.0), V(BROWN_HX - 1, 8.8, 3.4), V(BROWN_HX - 5, 2.5, 4.2), V(BROWN_HX, 9, 3.4), lens=24)


@sc11()
def g_pant(f0, f1, used):
    place(LEO, f0, LEO_AT, LEO_FACE, "open", used)
    LEO.arms_pose(f0, (-30, 0, 20), (-30, 0, -20), "CONSTANT")
    for f in range(f0, f1, 8):
        key_rot(LEO.torso, f, (math.radians(10), 0, 0), "BEZIER")
        key_rot(LEO.torso, f + 4, (0, 0, 0), "BEZIER")
        key_rot(LEO.neck, f, (math.radians(14), 0, 0), "BEZIER")
        key_rot(LEO.neck, f + 4, (math.radians(4), 0, 0), "BEZIER")
    key_rot(LEO.torso, f1, (0, 0, 0))
    fl = V(math.sin(math.radians(LEO_FACE)), -math.cos(math.radians(LEO_FACE)), 0)
    cam(f0, f1, LEO_AT + fl * 4.0 + V(0, 0, 4.8), LEO_AT + V(0, 0, 4.4), LEO_AT + fl * 3.4 + V(0, 0, 4.8), LEO_AT + V(0, 0, 4.5), lens=28)


@sc11()
def g_brown_phone(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "neutral", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-80, 0, 10), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN.neck, f0, (math.radians(18), 0, 0))
    place(LEO, f0, LEO_AT, LEO_FACE, "shock", used)
    cam(f0, f1, V(BROWN_HX - 2.6, 2.6, 4.6), V(BROWN_HX + 1.0, 9.6, 3.4), V(BROWN_HX - 2.2, 3.4, 4.6), V(BROWN_HX + 1.2, 9.6, 3.4), lens=26)


@sc11()
def g_brown_scroll(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "neutral", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-80, 0, 10), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN.neck, f0, (math.radians(18), 0, 0))
    fw = V(math.sin(math.radians(BR_FACE)), -math.cos(math.radians(BR_FACE)), 0)
    head = BR_AT + V(0, 0, -1.75 + 4.7)
    cam(f0, f1, head + fw * 3.6 + V(0, 0, -0.2), head, head + fw * 2.9 + V(0, 0, -0.2), head, lens=30)


@sc11()
def g_read(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "neutral", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-80, 0, 10), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN.neck, f0, (math.radians(18), 0, 0))
    BROWN.face(f0 + 12, "disgust")
    fw = V(math.sin(math.radians(BR_FACE)), -math.cos(math.radians(BR_FACE)), 0)
    head = BR_AT + V(0, 0, -1.75 + 4.7)
    cam(f0, f1, head + fw * 2.6 + V(0, 0, -0.1), head, head + fw * 2.2 + V(0, 0, -0.1), head, lens=30)


@sc11()
def g_leo_shrink(f0, f1, used):
    place(LEO, f0, LEO_AT, LEO_FACE, "sad", used)
    key_rot(LEO.neck, f0, (math.radians(16), 0, 0))
    key_scale(LEO.root, f0 + 6, 1.0, "BEZIER")
    key_scale(LEO.root, f1, 0.55, "CONSTANT")
    fw = V(math.sin(math.radians(LEO_FACE)), -math.cos(math.radians(LEO_FACE)), 0)
    p = LEO_AT
    cam(f0, f1, p + fw * 5.0 + V(0, 0, 4.4), p + V(0, 0, 3.6), p + fw * 5.6 + V(0, 0, 3.6), p + V(0, 0, 2.4), lens=28)


@sc11()
def g_turn(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "neutral", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-80, 0, 10), "CONSTANT")
    BROWN.arms_pose(f0 + 10, (0, 0, 0), (-90, 0, 10), "BEZIER")
    BROWN.arms_pose(f1, (0, 0, 0), (-95, 0, -20), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN_PH, f0 + 8, (0, 0, 0), "BEZIER")
    key_rot(BROWN_PH, f1, (0, 0, math.radians(180)), "CONSTANT")
    BROWN.face(f0 + 18, "smirk")
    place(LEO, f0, LEO_AT, LEO_FACE, "sad", used)
    key_scale(LEO.root, f0, 0.55)
    cam(f0, f1, V(BROWN_HX - 2.2, 6.0, 3.0), V(BROWN_HX + 2.2, 10.4, 3.4), V(BROWN_HX - 1.2, 6.8, 3.0), V(BROWN_HX + 2.0, 10.2, 3.4), lens=28)


@sc11()
def g_turn_close(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "smirk", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-95, 0, -20), "CONSTANT")
    phones(f0, brown=True)
    key_rot(BROWN_PH, f0, (0, 0, math.radians(180)))
    fw = V(math.sin(math.radians(BR_FACE)), -math.cos(math.radians(BR_FACE)), 0)
    head = BR_AT + V(0, 0, -1.75 + 4.7)
    cam(f0, f1, head + fw * 4.6 + V(0, 0, -1.0), head + V(0, 0, -0.9), head + fw * 3.4 + V(0, 0, -1.2), head + V(0, 0, -1.3), lens=30)


@sc11()
def g_brown_screen(f0, f1, used):
    p = V(BROWN_HX - 2.0, 2.0, 4.0)
    bigp(f0, "brown", used, p)
    key_scale(BIGP, f0, 1.0)
    shake(f0, f0 + 6, p + V(0, -5.6, 0), 0.1, p, 0.05)
    cam(f0 + 7, f1, p + V(0, -5.6, 0), p, p + V(0, -4.6, -0.2), p + V(0, 0, -0.3), lens=34)


@sc11()
def g_leo_shock(f0, f1, used):
    place(LEO, f0, LEO_AT, LEO_FACE, "shock", used)
    key_scale(LEO.root, f0, 0.55, "BEZIER")
    key_scale(LEO.root, f0 + 8, 1.05, "BEZIER")
    key_scale(LEO.root, f0 + 12, 1.0, "CONSTANT")
    fw = V(math.sin(math.radians(LEO_FACE)), -math.cos(math.radians(LEO_FACE)), 0)
    p = LEO_AT
    cam(f0, f1, p + fw * 3.4 + V(0, 0, 4.6), p + V(0, 0, 4.5), p + fw * 2.8 + V(0, 0, 4.6), p + V(0, 0, 4.6), lens=30)


@sc11()
def g_brown_grin(f0, f1, used):
    sit(BROWN, f0, BR_AT, BR_FACE, "grin", used)
    BROWN.arms_pose(f0, (0, 0, 0), (-160, 0, -30), "CONSTANT")        # rubbing the back of his head
    for f in range(f0, f1, 8):
        BROWN.arms_pose(f, (0, 0, 0), (-160, 0, -30), "BEZIER")
        BROWN.arms_pose(f + 4, (0, 0, 0), (-150, 0, -20), "BEZIER")
    fw = V(math.sin(math.radians(BR_FACE)), -math.cos(math.radians(BR_FACE)), 0)
    head = BR_AT + V(0, 0, -1.75 + 4.7)
    cam(f0, f1, head + fw * 4.0, head, head + fw * 3.4, head, lens=30)


@sc11()
def g_leo_laugh(f0, f1, used):
    place(LEO, f0, LEO_AT, LEO_FACE, "grin", used)
    for f in range(f0, f1, 6):
        key_rot(LEO.neck, f, (math.radians(-14), 0, 0), "BEZIER")
        key_rot(LEO.neck, f + 3, (math.radians(6), 0, 0), "BEZIER")
    LEO.arms_pose(f0, (-30, 0, 30), (-92, 0, 30), "CONSTANT")
    sit(BROWN, f0, BR_AT, BR_FACE, "grin", used)
    cam(f0, f1, V(BROWN_HX - 5.0, 3.0, 4.4), V(BROWN_HX + 0.4, 9.0, 3.6), V(BROWN_HX - 4.4, 3.8, 4.4), V(BROWN_HX + 0.4, 9.0, 3.6), lens=26)


@sc11("room")
def g_principal_door(f0, f1, used):
    walk_in = [(LEO, -1.6), (BROWN, 1.6)]
    for a, dx in walk_in:
        used.add(a)
        a.walk(f0, f1 - 6, PO + V(dx, -7.5, 0.2), PO + V(dx, -2.0, 0.2), 25, 14)
        a.face(f0, "sad")
        key_loc(a.root, f1 - 5, PO + V(dx, -2.0, 0.2))
    place(PRINC, f0, PO + V(0, 4.2, 0.2), 0, "disgust", used)
    PRINC.arms_pose(f0, (-40, 0, 30), (-40, 0, -30), "CONSTANT")
    cam(f0, f1, PO + V(5.4, 4.6, 7.4), PO + V(-0.6, -3, 2.8), PO + V(5.2, 4.4, 7.3), PO + V(-0.6, -2.4, 3.0), lens=24)


@sc11("room")
def g_principal(f0, f1, used):
    for a, dx in ((LEO, -1.6), (BROWN, 1.6)):
        place(a, f0, PO + V(dx, -2.0, 0.2), 180, "sad", used)
        key_rot(a.neck, f0, (math.radians(18), 0, 0))
    place(PRINC, f0, PO + V(0, 4.2, 0.2), 0, "disgust", used)
    PRINC.arms_pose(f0, (0, 0, 0), (-90, 0, 0), "CONSTANT")
    PRINC.arms_pose(f0 + 20, (0, 0, 0), (-100, 0, 20), "BEZIER")
    PRINC.talk(f0 + 4, f1 - 6, "disgust", "open", 4)
    cam(f0, f1, PO + V(-1.2, -5.4, 7.6), PO + V(0, 3.2, 4.4), PO + V(-1.0, -5.0, 7.5), PO + V(0, 3.4, 4.6), lens=22)


@sc11("room")
def g_end_look(f0, f1, used):
    for a, dx, fc in ((LEO, -1.6, 90), (BROWN, 1.6, -90)):
        place(a, f0, PO + V(dx, 0.2, 0.2), fc, "sad", used)
    LEO.face(f0 + 14, "grin")
    BROWN.face(f0 + 18, "grin")
    cam(f0, f1, PO + V(0, -5.6, 4.8), PO + V(0, 0.2, 4.4), PO + V(0, -5.0, 4.8), PO + V(0, 0.2, 4.4), lens=24)


@sc11("room")
def g_end(f0, f1, used):
    for a, dx in ((LEO, -1.6), (BROWN, 1.6)):
        place(a, f0, PO + V(dx, 0.2, 0.2), 0, "grin", used)
        a.arms_pose(f0, (0, 0, -40), (0, 0, 40), "CONSTANT")        # shrug
    LEO.wave(f0 + 10, f1 - 4, 12)
    cam(f0, f1, PO + V(0, -5.0, 4.6), PO + V(0, 0.2, 4.0), PO + V(0, -5.7, 4.8), PO + V(0, 0.2, 4.0), lens=22)


def EP_INIT():
    exposure(1, 0.0)
    phones(1)
    key(GLOW_D, "energy", 1, 0)
