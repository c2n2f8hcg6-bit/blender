"""Episode 7, "The Last Sahur" (Part 2 of "Don't Open the Door"), 16:9 for YouTube: Leo, half wood, learns
that Tung Tung Tung Sahur only wanted to wake the town for sahur. He opens the door, and Tung wakes everyone
with the biggest drum in town. Breakfast at sunrise... and the next night someone else knocks.

Runs inside build_scene.py. Loads the whole cast and sets of shots_ep6.py first, then adds its own.
"""
_p6 = os.path.join(HERE, "shots_ep6.py")
exec(compile(open(_p6).read(), _p6, "exec"))
EP6_INIT = EP_INIT
R7 = random.Random(707)

# ----------------------------------------------------------------------------- more brainrot townsfolk (the whole crowd can turn)
for k, a in enumerate(CROWD[12:]):
    face_objs = set(a.faces.values())
    HUMAN[a.name] = [c for c in a.neck.children if c not in face_objs]
    BRAIN[a.name] = {kind: mk(f"bh_{a.name}_{kind}", a.neck) for kind, mk in BRAIN_MAKERS.items()}
    TOWNFOLK.append(a)
KINDS = ["log", "cup", "banana"]

# Sam can be human again (brown hair, his own face)
SAM_HAIR = box("sam_hair", (1.42, 1.42, 0.45), (0, 0.06, 1.38), C["brown"], SAM.neck, 0.15)
SAM_FACES = face_plane("SamH", SAM.neck, ["shock", "disgust", "smile", "grin", "open"])
for o_ in SAM_FACES.values():
    o_.location = (0, -0.665, 0.68)


def sam_human(f, on, face="smile"):
    hide([SAM.head, SAM_HAIR], f, not on)
    hide(group_objs(SAM_CUP), f, on)
    for n, o_ in SAM_FACES.items():
        key(o_, "hide_render", f, not (on and n == face))
    for o_ in SAM_HIDE[1:]:
        key(o_, "hide_render", f, True)


# ----------------------------------------------------------------------------- props
SNEAK_R = mat(hexc("#ff2d3a"), rough=0.45)


def sneaker(name):
    p = prop(name)
    box(name + "_shoe", (0.7, 1.2, 0.5), (0, 0, 0.25), SNEAK_R, p, 0.16)
    box(name + "_sole", (0.74, 1.26, 0.16), (0, 0, 0.0), C["white"], p, 0.05)
    box(name + "_toe", (0.72, 0.4, 0.3), (0, -0.48, 0.12), C["white"], p, 0.1)
    for k in range(3):
        box(f"{name}_lace{k}", (0.5, 0.06, 0.06), (0, -0.1 + k * 0.22, 0.52), C["white"], p, 0.01)
    return p


SNK1, SNK2 = sneaker("sneaker1"), sneaker("sneaker2")


def fly(p, f0, f1, a, b, h, used, spin=3):
    """Throw prop p from a to b in an arc of height h."""
    used.add(p)
    n = 8
    for k in range(n + 1):
        u = k / n
        pos = V(*a).lerp(V(*b), u) + V(0, 0, h * 4 * u * (1 - u))
        key_loc(p, f0 + round((f1 - f0) * u), pos, "LINEAR" if k < n else "CONSTANT")
    key_rot(p, f0, (0, 0, 0), "LINEAR")
    key_rot(p, f1, (math.tau * spin, math.tau * spin * 0.5, 0), "CONSTANT")


def make_poof(name, cols=("#ff7ad9", "#b48cff", "#ffd1f2", "#8fe3ff")):
    p = prop(name)
    bits = [prim("sphere", f"{name}_b{j}", (math.cos(j / 10 * math.tau) * 1.1, math.sin(j / 10 * math.tau) * 1.1,
                                             (j % 3) * 0.9 + 0.6), (1.2, 1.2, 1.1),
                 mat(hexc(cols[j % len(cols)]), rough=0.9, emit=0.6), p, sub=2, smooth=True) for j in range(10)]
    stars = [box(f"{name}_s{j}", (0.3, 0.3, 0.3), (math.cos(j / 8 * math.tau) * 2.4, math.sin(j / 8 * math.tau) * 2.4,
                                                    1.4 + (j % 3) * 1.1), mat(hexc("#fff2a0"), emit=5.0), p, 0.02,
                 rot=(0.6, 0.6, 0)) for j in range(8)]
    return p, bits, stars


POOFS = [make_poof(f"poof7_{k}") for k in range(4)]


def poof7(k, f0, center, used, dur=16, scale=1.0):
    p, bits, stars = POOFS[k]
    used.add(p)
    key_loc(p, f0, center)
    key_scale(p, f0, scale)
    for b in bits:
        key_scale(b, f0, 0.05, "BEZIER")
        key_scale(b, f0 + 6, 1.25, "BEZIER")
        key_scale(b, f0 + dur, 0.01, "CONSTANT")
    for b in stars:
        key_scale(b, f0, 0.01, "BEZIER")
        key_scale(b, f0 + 8, 1.0, "BEZIER")
        key_scale(b, f0 + dur + 8, 0.01, "CONSTANT")


# Leo's front door can open (from outside)
LEO_DOOR = [bpy.data.objects["H1_-110_door"], bpy.data.objects["H1_-110_knob"], NOTE] + list(NOTE.children)
LEO_DARK = box("leo_doorway", (2.2, 0.3, 3.6), (-110, 12.98, 1.8), mat(hexc("#ffcf80"), emit=1.6), bevel=0.02)
LEO_IN_D, _ = point_light("LeoDoorLight", (-110, 11.8, 3.0), 0, (1.0, 0.78, 0.5), 0.8)

# Tung's extra faces: sad brows, open shouting mouth, a tear
TG_BROWS = [bpy.data.objects["tg_brow-1"], bpy.data.objects["tg_brow1"]]
TG_OPEN = prim("sphere", "tg_open", (0, -1.0, 4.95), (0.42, 0.12, 0.36), C["black"], TB, sub=2)
TG_TEAR = prim("sphere", "tg_tear", (-0.5, -1.12, 5.4), (0.12, 0.1, 0.18), mat(hexc("#7fd3ff"), emit=1.5), TB, sub=1)


def tung_face(f, mood="neutral"):
    """neutral / angry / sad / shout / happy"""
    ang = {"neutral": 14, "angry": 26, "sad": -22, "shout": 30, "happy": -6}[mood]
    for b, x in zip(TG_BROWS, (-1, 1)):
        key_rot(b, f, (0, math.radians(ang * x), 0))
    key(TG_OPEN, "hide_render", f, mood != "shout")
    tung_grin(f, mood == "happy")
    if mood == "shout":
        key(TG_MOUTH, "hide_render", f, True)


# drum on the town hall tower + the sound rings
HALL_SPIRE = bpy.data.objects["Hall_spire"]
DRUM_AT = V(101.2, -78, 29)
DRUM = empty("Drum", DRUM_AT)
prim("cyl", "dr_body", (0, 0, 2.3), (2.9, 2.9, 4.2), mat(hexc("#d9342b"), rough=0.5), DRUM, seg=24)
for z in (0.3, 4.3):
    torus(f"dr_rim{z}", (0, 0, z), 2.95, 0.22, C["gold"], DRUM, seg=28, rseg=6)
prim("cyl", "dr_skin", (0, 0, 4.42), (2.8, 2.8, 0.06), mat(hexc("#f5ead2"), rough=0.7), DRUM, seg=24)
for k in range(10):
    a = k / 10 * math.tau
    box(f"dr_cord{k}", (0.1, 0.1, 4.0), (math.cos(a) * 2.93, math.sin(a) * 2.93, 2.3), C["white"], DRUM, 0.02,
        rot=(math.sin(a) * 0.35, -math.cos(a) * 0.35, 0))
RING_M, RING_B = emit_mat("ring", hexc("#ffe066"), 6.0)
RINGS = [torus(f"wave{k}", PARK, 1.0, 0.08, RING_M, seg=48, rseg=6) for k in range(3)]


def ring(k, f0, center, r0, r1, dur, used=None):
    o = RINGS[k]
    key_loc(o, f0 - 1, PARK)
    key_loc(o, f0, center)
    key_scale(o, f0, (r0, r0, r0 * 0.4 + 1), "LINEAR")
    key_scale(o, f0 + dur, (r1, r1, r1 * 0.4 + 1), "CONSTANT")
    key_loc(o, f0 + dur + 1, PARK)


# town hall front: steps and a door
box("hall_step1", (16, 1.6, 0.5), (100, -70.6, 0.5), mat(hexc("#e9e2d0")), bevel=0.05)
box("hall_step2", (16, 1.2, 0.5), (100, -71.4, 1.0), mat(hexc("#e9e2d0")), bevel=0.05)
box("hall_door", (5.0, 0.3, 7.0), (100, -71.95, 4.6), C["darkwood"], bevel=0.1)

# breakfast tables in the square
TABLE_YS = (-50.0, -42.0)
PLATE_M, PANCAKE_M, SYRUP_M = C["white"], mat(hexc("#e8a64a"), rough=0.6), mat(hexc("#9a4a12"), rough=0.2)
BREAKFAST = []
for ty in TABLE_YS:
    g = empty(f"bf_{ty}", (100, ty, 0.3))
    BREAKFAST.append(g)
    box(f"bf_top{ty}", (34, 2.8, 0.3), (0, 0, 2.3), C["wood"], g, 0.06)
    for tx in (-15, -5, 5, 15):
        box(f"bf_leg{ty}{tx}", (0.4, 2.2, 2.2), (tx, 0, 1.1), C["darkwood"], g, 0.04)
    for sy in (-2.2, 2.2):
        box(f"bf_bench{ty}{sy}", (34, 1.0, 0.25), (0, sy, 1.25), C["wood"], g, 0.04)
    for k in range(10):
        x = -15 + k * 3.33
        prim("cyl", f"bf_plate{ty}{k}", (x, -0.6 + (k % 2) * 1.2, 2.5), (0.6, 0.6, 0.05), PLATE_M, g, seg=16)
        for j in range(3):
            prim("cyl", f"bf_pc{ty}{k}{j}", (x, -0.6 + (k % 2) * 1.2, 2.58 + j * 0.13), (0.48, 0.48, 0.12),
                 PANCAKE_M, g, seg=14)
        prim("cyl", f"bf_cup{ty}{k}", (x + 1.0, 0.2 - (k % 2) * 0.4, 2.75), (0.22, 0.22, 0.5), CUP_M, g, seg=10)
PANCAKES = prop("pancakes")
prim("cyl", "pk_plate", (0, 0, 0), (1.6, 1.6, 0.1), PLATE_M, PANCAKES, seg=20)
for j in range(7):
    prim("cyl", f"pk_{j}", (0, 0, 0.18 + j * 0.3), (1.25, 1.25, 0.28), PANCAKE_M, PANCAKES, seg=18)
prim("cyl", "pk_butter", (0, 0, 2.3), (0.45, 0.45, 0.2), mat(hexc("#fff07a")), PANCAKES, seg=4)
prim("sphere", "pk_syrup", (0, 0, 2.12), (1.2, 1.2, 0.12), SYRUP_M, PANCAKES, sub=2)

# Tung's lonely sahur table (flashback)
LONE_T = V(-44, 7.6, 0.1)
box("lt_top", (5.0, 2.4, 0.22), LONE_T + V(0, 0, 2.3), C["wood"], bevel=0.05)
for tx in (-2.2, 2.2):
    box(f"lt_leg{tx}", (0.3, 2.0, 2.2), LONE_T + V(tx, 0, 1.1), C["darkwood"], bevel=0.04)
for k, tx in enumerate((-1.8, -0.6, 0.6, 1.8)):
    prim("cyl", f"lt_plate{k}", LONE_T + V(tx, -0.4 + 0.8 * (k % 2), 2.45), (0.5, 0.5, 0.05), PLATE_M, seg=14)
prim("cyl", "lt_candle", LONE_T + V(0, 0, 2.8), (0.12, 0.12, 0.8), C["cream"], seg=8)
prim("sphere", "lt_flame", LONE_T + V(0, 0, 3.32), (0.1, 0.1, 0.18), mat(hexc("#ffb020"), emit=8.0), sub=1)
CANDLE_D, _ = point_light("Candle", LONE_T + V(0, -0.4, 3.6), 0, (1.0, 0.7, 0.35), 0.3)

# the sun (rises behind the town at the end)
SUNBALL = prim("sphere", "SunBall", PARK, (16, 16, 16), mat(hexc("#ffb347"), emit=6.0), sub=3, smooth=True)

# Brr Brr Patapim: a forest trunk with leaves for hair, a huge nose and huge bare feet
PAT = prop("patapim")
PB = empty("PatBody", (0, 0, 0), PAT)
BARK2 = mat(hexc("#7d5a3a"), rough=0.8)
prim("cyl", "pt_trunk", (0, 0, 4.2), (1.15, 1.15, 4.4), BARK2, PB, seg=12)
for k in range(7):
    a = k / 7 * math.tau
    prim("sphere", f"pt_leaf{k}", (math.cos(a) * 0.9, math.sin(a) * 0.9, 6.8 + (k % 2) * 0.5), (0.95, 0.95, 0.8),
         C["leaf"] if k % 2 else C["leaf2"], PB, sub=1)
prim("sphere", "pt_leaftop", (0, 0, 7.5), (1.0, 1.0, 0.9), C["leaf2"], PB, sub=1)
for x in (-1, 1):
    prim("sphere", f"pt_eye{x}", (0.45 * x, -1.0, 5.4), (0.34, 0.2, 0.4), TUNG_EYE_M, PB, sub=2, smooth=True)
    prim("sphere", f"pt_pup{x}", (0.42 * x, -1.16, 5.35), (0.14, 0.07, 0.16), C["black"], PB, sub=1)
prim("cone", "pt_nose", (0, -1.9, 4.75), (0.42, 0.42, 1.9), mat(hexc("#ff8fa6"), rough=0.5), PB, seg=12,
     rot=(math.radians(-90), 0, 0))
box("pt_mouth", (0.6, 0.08, 0.12), (0, -1.12, 4.0), C["black"], PB, 0.03)
PT_ARMS = []
for side, x in (("L", 1.1), ("R", -1.1)):
    sh = empty(f"pt_sh{side}", (x, 0, 4.8), PB)
    prim("cyl", f"pt_arm{side}", (0, 0, -1.2), (0.14, 0.14, 2.4), BARK2, sh, seg=6)
    for j in (-1, 1):
        prim("cone", f"pt_twig{side}{j}", (0.2 * j, 0, -2.5), (0.07, 0.07, 0.6), BARK2, sh, seg=4,
             rot=(0, math.radians(30 * j), 0))
    PT_ARMS.append(sh)
PT_FEET = []
for side, x in (("L", 0.55), ("R", -0.55)):
    hp = empty(f"pt_hip{side}", (x, 0, 2.0), PAT)
    prim("cyl", f"pt_leg{side}", (0, 0, -0.9), (0.2, 0.2, 1.8), BARK2, hp, seg=6)
    box(f"pt_foot{side}", (1.2, 2.2, 0.5), (0, -0.6, -1.85), mat(hexc("#f2c39a"), rough=0.6), hp, 0.22)
    for t in range(4):
        prim("sphere", f"pt_toe{side}{t}", (-0.42 + t * 0.28, -1.72, -1.7), (0.15, 0.15, 0.15), mat(hexc("#f2c39a")),
             hp, sub=1)
    PT_FEET.append(hp)


def pat_place(f, pos, facing, used):
    used.add(PAT)
    key_loc(PAT, f, pos)
    key_rot(PAT, f, (0, 0, math.radians(facing)))
    key_rot(PB, f, (0, 0, 0))
    for e in PT_ARMS + PT_FEET:
        key_rot(e, f, (0, 0, 0))


def pat_dance(f0, f1, period=10):
    f, s = f0, 1
    while f <= f1:
        key_rot(PB, f, (0, math.radians(8 * s), 0), "BEZIER")
        key_rot(PT_FEET[0], f, (math.radians(25 * s), 0, 0), "BEZIER")
        key_rot(PT_FEET[1], f, (math.radians(-25 * s), 0, 0), "BEZIER")
        for e, sg in zip(PT_ARMS, (1, -1)):
            key_rot(e, f, (0, math.radians((60 + 30 * s) * sg), 0), "BEZIER")
        f += period // 2
        s = -s


# ----------------------------------------------------------------------------- lighting states
EXPO_DAY = 0.15


def day_state(f):
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 0.0)
    key(SC.view_settings, "exposure", f, EXPO_DAY)
    lamps(f, 0)
    key(PORCH_D, "energy", f, 0)
    key(SAMPORCH_D, "energy", f, 0)


def dawn_key(f, u, interp="LINEAR"):
    """u = 0 night .. 1 full morning (sky, sun, exposure); for the sunrise shot."""
    def mix(a, b):
        return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
    key(BGL.inputs["Color"], "default_value", f, (*mix(hexc("#2a3a70"), hexc("#ffc89a")), 1), interp)
    key(BG.inputs["Color"], "default_value", f, (*mix(hexc("#13204a"), hexc("#ffb07a")), 1), interp)
    key(sun_data, "energy", f, 0.35 + 2.6 * u, interp)
    key(sun_data, "color", f, mix((0.55, 0.65, 1.0), (1.0, 0.72, 0.45)), interp)
    key(night_lamp_data, "energy", f, 900 * (1 - u), interp)
    key(SC.view_settings, "exposure", f, EXPO + (0.25 - EXPO) * u, interp)
    key(GLASS_B.inputs["Emission Strength"], "default_value", f, 1.0 * (1 - u), interp)
    for d in LAMP_LIGHTS.values():
        key(d, "energy", f, 900 * (1 - u), interp)


def scene7(time="night", fill_e=1200, wood=0.0, square=False):
    def deco(fn):
        def wrapped(f0, f1, used):
            if time == "night":
                night_state(f0)
                lamps(f0, 900)
            elif time == "dawn":
                set_night(f0)
            else:
                day_state(f0)
            fill(f0, fill_e)
            for d in ALL_EXTRA_LIGHTS + [LEO_IN_D, CANDLE_D]:
                key(d, "energy", f0, 0)
            if time == "night":
                key(PORCH_D, "energy", f0, 220)
                key(SAMPORCH_D, "energy", f0, 160)
            key_loc(KEY_O, f0, PARK)
            key_loc(GLOW_O, f0, PARK)
            hide([MASK, MASK_RIM], f0, True)
            hide(SAM_DOOR, f0, False)
            key(SAM_DARK, "hide_render", f0, True)
            hide(LEO_DOOR, f0, False)
            key(LEO_DARK, "hide_render", f0, True)
            leo_phone(f0, False)
            leo_wood(f0, wood)
            clock(f0, True)
            key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 0.0)
            key_rot(RDOOR, f0, (0, 0, 0))
            key_loc(RDOOR, f0, ROOM + V(7.95, 0, 0.3))
            for a in TOWNFOLK:
                brain(a, f0, None)
            sam_human(f0, False)
            key_rot(SAM_CUP, f0, (0, 0, 0))
            tung_face(f0, "neutral")
            key(TG_TEAR, "hide_render", f0, True)
            key_loc(SUNBALL, f0, PARK)
            hide(BREAKFAST_OBJS, f0, not square)
            key_loc(BLANKET, f0, BED + V(0, -0.9, 2.2))
            key_scale(BLANKET, f0, 1.0)
            bp_texts(f0, "1 view")
            for o in RINGS:
                key_loc(o, f0, PARK)
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        if time != "day":
            EP_NIGHT.add(fn.__name__)
        return shot(wrapped)
    return deco


BREAKFAST_OBJS = [o for g in BREAKFAST for o in group_objs(g)]
BPV_VIEWS = bpy.data.objects["bpv_views"]
BPV_MILLION = text("bpv_million", "1,000,000 views", (0, -0.04, -1.85), 0.24, mat(hexc("#5cff7a"), emit=2.0), BP_VID,
                   extrude=0.005)
BP_WORDS = empty("bp_words", (0, -0.27, 0.9), BIGP)
box("bpw_bg", (2.9, 0.03, 3.1), (0, 0, 0), mat(hexc("#06060a"), emit=0.3), BP_WORDS, 0.05)
text("bpw_1", "WAKE UP", (0, -0.04, 0.45), 0.55, mat(hexc("#ffe14d"), emit=2.5), BP_WORDS, extrude=0.005)
text("bpw_2", "FOR SAHUR", (0, -0.04, -0.35), 0.48, mat(hexc("#ffffff"), emit=2.5), BP_WORDS, extrude=0.005)


def bp_texts(f, views):
    key(BPV_VIEWS, "hide_render", f, views != "1 view")
    key(BPV_MILLION, "hide_render", f, views != "million")
    hide(group_objs(BP_WORDS), f, views != "words")


def EP_INIT():
    EP6_INIT()
    hide([HALL_SPIRE], 1, True)
    for n in ("Podium", "PodiumTop", "Mic", "MicHead", "Banner", "BannerText", "BannerSub"):
        key(bpy.data.objects[n], "hide_render", 1, True)
    for a in CROWD[12:]:
        brain(a, 1, None)
    for b in TG_BROWS:
        key_rot(b, 1, (0, 0, 0))


def face_to(p, q):
    """facing (deg) for something at p to look at q."""
    d = V(*q) - V(*p)
    return math.degrees(math.atan2(d.x, -d.y))


def crowd_in(f0, f1, used, spots, kinds=True, walk=True, idx0=0, faces=("smile", "open", "grin")):
    out = []
    for k, (p0, d) in enumerate(spots):
        a = TOWNFOLK[(idx0 + k) % len(TOWNFOLK)]
        place(a, f0, p0, 0, faces[k % len(faces)], used)
        if walk:
            zombie_walk(a, f0, f1, p0, p0 + d, period=R7.choice((14, 16, 18)))
        if kinds:
            brain(a, f0, KINDS[(idx0 + k) % 3])
        out.append(a)
    return out


def street_spots(n, x0, x1, seed):
    rr = random.Random(seed)
    return [(V(rr.uniform(x0, x1), rr.uniform(-5.5, 5.5), 0.1), V(rr.uniform(-2.5, 2.5), rr.uniform(-1, 1), 0))
            for _ in range(n)]


def talk_leo(f0, f1, base="open"):
    LEO.talk(f0, f1, base=base, open_="open" if base != "open" else "grin", step=4)


# ============================================================================= shots
# 0-2: recap
@scene7(fill_e=250)
def c7_recap_phone(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    used.add(BIGP)
    key_loc(BIGP, f0, BP_AT)
    key_rot(BIGP, f0, (0, 0, math.radians(4)))
    bigphone(f0, "video")
    key_scale(BP_BAR, f0, (0.2, 1, 1), "LINEAR")
    key_scale(BP_BAR, f1, (0.5, 1, 1), "CONSTANT")
    glow(f0, BP_AT + V(0, -2.0, 0), 80)
    cam(f0, f1, BP_AT + V(0.4, -6.4, 0.9), BP_AT + V(0, 0, 0.6), BP_AT + V(0.2, -5.2, 0.8), BP_AT + V(0, 0, 0.7), lens=30)


@scene7(fill_e=220)
def c7_recap_leo(f0, f1, used):
    leo_hiding(f0, used, "shock", ears=False)
    leo_phone(f0, True)
    LEO.arms_pose(f0, (-35, 0, 10), (-75, 0, 24), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(20), 0, 0))
    glow(f0, HIDE + V(0, -1.6, 2.0), 120)
    leo_wood(f0, 0.0)
    leo_wood(f1, 0.3, "LINEAR")
    cam(f0, f1, HIDE + V(2.4, -6.0, 3.4), HIDE + V(0, 0, 2.6), HIDE + V(1.8, -4.8, 3.3), HIDE + V(0, 0, 2.7), lens=30)


@scene7(fill_e=220, wood=0.3)
def c7_recap_hands(f0, f1, used):
    leo_hands_up(f0, used, "shock")
    leo_wood(f0, 0.3, "LINEAR")
    leo_wood(f0 + 34, 0.75, "CONSTANT")
    glow(f0, HIDE + V(0, -3.4, 2.4), 90)
    cam(f0, f1, HIDE + V(-0.6, -4.4, 4.0), HIDE + V(0, -1.1, 3.6), HIDE + V(-0.4, -3.6, 4.0), HIDE + V(0, -1.1, 3.6),
        lens=30)


@scene7()
def c7_sky_moon(f0, f1, used):
    cam(f0, f1, V(-96, -4, 14.0), V(-40, 200, 58), V(-96, -4, 15.0), V(-40, 200, 60), lens=40)


@scene7(wood=0.75)
def c7_leo_log_fear(f0, f1, used):
    p = V(-150.0, 6.4, 0.3)
    place(LEO, f0, p, 0, "sad", used)
    LEO.arms_pose(f0, (-70, 0, 20), (-70, 0, -20), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(25), 0, 0))
    LEO.nod(f0, f1, 4, 10)
    key_light(f0, p + V(2, -4, 6), 400)
    cam(f0, f1, p + V(1.6, -7.4, 4.4), p + V(0, 0, 3.6), p + V(1.0, -5.8, 4.2), p + V(0, 0, 3.8), lens=30)


# 3-7: home through the brainrot streets
@scene7(wood=0.75)
def c7_run_dark(f0, f1, used):
    p0, p1 = V(-150, 6.3, 0.3), V(-136, 6.3, 0.3)
    place(LEO, f0, p0, 90, "shock", used)
    run(LEO, f0, f1, p0, p1, period=8)
    cam(f0, f1, V(-152, -6.0, 3.2), p0 + V(1, 0, 3.0), V(-140, -6.0, 3.2), p1 + V(0, 0, 3.0), lens=26)


@scene7(fill_e=600)
def c7_empty_houses(f0, f1, used):
    cam(f0, f1, V(-150, -2.0, 4.0), V(-152, 18, 4.5), V(-120, -2.0, 4.0), V(-118, 18, 4.5), lens=28, interp="LINEAR")


@scene7()
def c7_brainrot_wide(f0, f1, used):
    crowd_in(f0, f1, used, street_spots(14, -132, -100, 4))
    cam(f0, f1, V(-98, -7, 10.0), V(-118, 1, 2.6), V(-100, -6, 8.0), V(-118, 1, 3.0), lens=24)


def head_close(f0, f1, used, k, kind, x):
    a = TOWNFOLK[k]
    p = V(x, -1.0, 0.1)
    place(a, f0, p, 0, "smile", used)
    brain(a, f0, kind)
    zombie_walk(a, f0, f1, p, p + V(0, -1.2, 0))
    key_light(f0, p + V(2.0, -4.0, 6.5), 250 if kind == "cup" else 450)
    cam(f0, f1, p + V(1.2, -6.4, 4.6), p + V(0, -0.6, 4.6), p + V(0.8, -5.0, 4.8), p + V(0, -1.0, 4.8), lens=34)


@scene7()
def c7_head_log(f0, f1, used):
    head_close(f0, f1, used, 0, "log", -120)


@scene7()
def c7_head_cup(f0, f1, used):
    head_close(f0, f1, used, 1, "cup", -100)


@scene7()
def c7_head_banana(f0, f1, used):
    head_close(f0, f1, used, 2, "banana", -80)


TREE_HIDE = V(-124.2, 9.2, 0.0)


@scene7(wood=0.75)
def c7_leo_corner(f0, f1, used):
    place(LEO, f0, TREE_HIDE + V(-1.2, 0.4, 0), 90, "shock", used)
    key_loc(LEO.root, f0 + 10, TREE_HIDE + V(-1.2, 0.4, 0), "BEZIER")
    key_loc(LEO.root, f0 + 24, TREE_HIDE + V(-0.4, 0.2, 0), "CONSTANT")
    key_rot(LEO.neck, f0, (0, 0, math.radians(-15)))
    tra_place(f0, V(-110, 2.0, 0.1), 0, used)
    tra_run(f0, f1, period=12)
    cam(f0, f1, TREE_HIDE + V(-6.0, -1.0, 4.4), V(-115, 6, 3.6), TREE_HIDE + V(-5.0, -0.6, 4.4), V(-114, 6, 3.6), lens=26)


# 8-13: Tralalero and the sneaker
@scene7()
def c7_tra_guard(f0, f1, used):
    p = V(-110, 2.0, 0.1)
    tra_place(f0, p, 0, used)
    tra_run(f0, f1, period=8)
    key_light(f0, p + V(3, -6, 8), 900)
    cam(f0, f1, p + V(3.0, -12.0, 3.0), p + V(0, 0, 4.0), p + V(1.6, -9.0, 3.2), p + V(0, 0, 4.0), lens=26)


@scene7()
def c7_tra_patrol(f0, f1, used):
    a, b = V(-115, 2.0, 0.1), V(-105, 2.0, 0.1)
    tra_place(f0, a, 90, used)
    fm = (f0 + f1) // 2
    ease_move(TRA, "location", f0, fm, a, b, "LINEAR")
    key_rot(TRA, fm, (0, 0, math.radians(90)), "BEZIER")
    key_rot(TRA, fm + 6, (0, 0, math.radians(-90)), "CONSTANT")
    ease_move(TRA, "location", fm, f1, b, a, "LINEAR")
    tra_run(f0, f1, period=10)
    key_light(f0, V(-110, -4, 8), 900)
    cam(f0, f1, V(-110, -10.0, 3.8), V(-110, 3, 3.6), V(-110, -9.0, 3.8), V(-110, 3, 3.6), lens=24)


@scene7(wood=0.75)
def c7_leo_idea(f0, f1, used):
    p = TREE_HIDE + V(-0.4, 0.2, 0)
    place(LEO, f0, p, 90, "shock", used)
    LEO.face(f0 + 18, "grin")
    key_rot(LEO.neck, f0 + 16, (math.radians(-8), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 26, (0, 0, math.radians(-10)), "CONSTANT")
    key_light(f0, p + V(-2, -4, 6), 400)
    cam(f0, f1, p + V(4.2, -3.6, 4.6), p + V(0, 0, 4.4), p + V(3.4, -2.8, 4.6), p + V(0, 0, 4.5), lens=32)


@scene7(wood=0.75)
def c7_sneaker_close(f0, f1, used):
    p = TREE_HIDE + V(-0.4, 0.2, 0)
    place(LEO, f0, p, 90, "grin", used)
    LEO.arms_pose(f0, (0, 0, 0), (-95, 0, 0), "CONSTANT")
    used.add(SNK1)
    hand = p + V(1.8, -1.5, 3.9)
    key_loc(SNK1, f0, hand + V(0, 0, -1.6), "BEZIER")
    key_loc(SNK1, f0 + 14, hand, "CONSTANT")
    key_rot(SNK1, f0, (0, 0, math.radians(90)))
    key_light(f0, hand + V(2, -3, 3), 200)
    cam(f0, f1, hand + V(2.0, -3.4, 0.6), hand + V(-0.4, 0, 0.2), hand + V(1.6, -2.8, 0.5), hand + V(-0.4, 0, 0.3), lens=32)


@scene7(wood=0.75)
def c7_throw(f0, f1, used):
    p = TREE_HIDE + V(-0.4, 0.2, 0)
    place(LEO, f0, p, 110, "grin", used)
    LEO.arms_pose(f0, (0, 0, 0), (-170, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 8, (0, 0, 0), (-40, 0, 0), "CONSTANT")
    fly(SNK1, f0 + 8, f1, p + V(1.4, 0.6, 5.0), V(-94, -1.0, 0.3), 9, used)
    tra_place(f0, V(-110, 2.0, 0.1), -90, used)
    key_rot(TRA, f0 + 14, (0, 0, math.radians(-90)), "BEZIER")
    key_rot(TRA, f1, (0, 0, math.radians(60)), "CONSTANT")
    tra_run(f0, f1, period=10)
    cam(f0, f1, V(-124, -6, 6), V(-112, 5, 3.0), V(-123, -6.5, 6.5), V(-106, 3, 3.6), lens=22)


@scene7()
def c7_tra_love(f0, f1, used):
    p = V(-110, 2.0, 0.1)
    tra_place(f0, p, 90, used)
    tra_run(f0, f1, period=6)
    key_loc(TRA_BODY, f0 + 20, (0, 0, 4.6), "BEZIER")       # a happy jump
    used.add(SNK1)
    key_loc(SNK1, f0, V(-94, -1.0, 0.3))
    key_light(f0, p + V(3, -6, 8), 900)
    cam(f0, f1, p + V(4.0, -7.0, 4.0), p + V(0, 0, 4.2), p + V(2.8, -5.4, 4.2), p + V(0, 0, 4.4), lens=30)


@scene7()
def c7_tra_chase(f0, f1, used):
    a, b = V(-106, 1.0, 0.1), V(-82, -1.0, 0.1)
    tra_place(f0, a, 90, used)
    ease_move(TRA, "location", f0, f1, a, b, "LINEAR")
    tra_run(f0, f1, period=6)
    used.add(SNK1)
    key_loc(SNK1, f0, V(-94, -1.0, 0.3), "LINEAR")
    key_loc(SNK1, f0 + 20, V(-90, -1.0, 1.2), "LINEAR")
    key_loc(SNK1, f1, V(-76, -1.0, 0.3), "CONSTANT")
    key_loc(KEY_O, f0, a + V(0, -6, 8), "LINEAR")
    key_loc(KEY_O, f1, b + V(0, -6, 8), "CONSTANT")
    key(KEY_D, "energy", f0, 900)
    cam(f0, f1, V(-112, -10, 3.4), a + V(0, 0, 3.6), V(-104, -10, 3.4), b + V(0, 0, 3.6), lens=26)


# 14-24: home, the phone, the truth
@scene7(fill_e=150, wood=0.75)
def c7_leo_inside(f0, f1, used):
    room_on(f0)
    p0, p1 = ROOM + V(6.6, -1.0, 0.3), ROOM + V(6.6, 0.4, 0.3)
    place(LEO, f0, p0, 90, "shock", used)
    key_loc(LEO.root, f0, p0, "BEZIER")
    key_loc(LEO.root, f0 + 20, p1, "CONSTANT")
    LEO.arms_pose(f0 + 24, (0, 0, 0), (-80, 0, -20), "BEZIER")
    LEO.arms_pose(f0 + 34, (0, 0, 0), (-80, 0, -60), "BEZIER")
    LEO.arms_pose(f0 + 44, (0, 0, 0), (-80, 0, -20), "CONSTANT")
    cam(f0, f1, ROOM + V(1.0, -4.6, 5.0), ROOM + V(7.4, 0, 3.6), ROOM + V(2.2, -4.0, 4.8), ROOM + V(7.4, 0, 3.6), lens=22)


@scene7(fill_e=140, wood=0.75)
def c7_blanket(f0, f1, used):
    room_on(f0, 160, 260)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "shock", used)
    LEO.arms_pose(f0, (-20, 0, -10), (-20, 0, 10), "CONSTANT")
    key_loc(BLANKET, f0, BED + V(0, 0.9, 3.1))
    key_scale(BLANKET, f0, (1.05, 0.95, 3.2))
    f, s = f0, 1
    while f <= f1:
        key_rot(LEO.root, f, (0, 0, math.radians(2.5 * s)), "LINEAR")
        f += 2
        s = -s
    cam(f0, f1, BED + V(2.6, -6.6, 4.6), BED + V(0, 1.4, 3.6), BED + V(1.8, -5.2, 4.6), BED + V(0, 1.4, 3.8), lens=28)


@scene7(fill_e=200, wood=0.75)
def c7_arms_heavy(f0, f1, used):
    room_on(f0, 160, 260)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "sad", used)
    LEO.arms_pose(f0, (-80, 0, -20), (-80, 0, 20), "BEZIER")
    LEO.arms_pose(f1, (-30, 0, -10), (-30, 0, 10), "CONSTANT")       # too heavy to hold up
    key_rot(LEO.neck, f0, (math.radians(25), 0, 0))
    leo_wood(f0, 0.75, "LINEAR")
    leo_wood(f1, 0.9, "CONSTANT")
    cam(f0, f1, BED + V(1.2, -2.6, 4.4), BED + V(0, 0.4, 2.8), BED + V(0.8, -2.0, 4.2), BED + V(0, 0.4, 2.6), lens=30)


PHONE_ROOM = ROOM + V(-1.5, -1.0, 4.2)


def room_phone(f0, mode, views="1 view", rot=4):
    used_ = None
    key_loc(BIGP, f0, PHONE_ROOM)
    key_rot(BIGP, f0, (0, 0, math.radians(rot)))
    bigphone(f0, mode)
    bp_texts(f0, views)
    glow(f0, PHONE_ROOM + V(0, -2.0, 0), 80)


@scene7(fill_e=250)
def c7_phone_views(f0, f1, used):
    room_on(f0, 160, 260)
    used.add(BIGP)
    room_phone(f0, "video", "1 view")
    bp_texts(f0 + 64, "million")
    key_scale(BP_BAR, f0, (0.5, 1, 1), "LINEAR")
    key_scale(BP_BAR, f1, (0.7, 1, 1), "CONSTANT")
    cam(f0, f1, PHONE_ROOM + V(0.3, -4.6, 0.3), PHONE_ROOM + V(0, 0, 0.0), PHONE_ROOM + V(0.2, -3.2, -0.8),
        PHONE_ROOM + V(0, 0, -1.6), lens=28)


def view_poof(f0, f1, used, k, kind, x):
    a = TOWNFOLK[k]
    p = V(x, 6.2, 0.3)
    place(a, f0, p, 0, "grin", used)
    a.arms_pose(f0, (-35, 0, 10), (-70, 0, 22), "CONSTANT")
    key_rot(a.neck, f0, (math.radians(25), 0, 0))
    fp = f0 + 14
    poof7(0, fp, p, used)
    brain(a, fp + 4, kind)
    a.arms_pose(fp + 4, (-170, 0, -20), (-170, 0, 20), "CONSTANT")
    key_rot(a.neck, fp + 4, (0, 0, 0))
    key_light(f0, p + V(2, -5, 6), 500)
    cam(f0, f1, p + V(2.4, -8.0, 4.6), p + V(0, 0, 3.4), p + V(1.6, -6.4, 4.6), p + V(0, 0, 3.6), lens=28)


@scene7()
def c7_view_poof(f0, f1, used):
    view_poof(f0, f1, used, 13, "cup", -96)


@scene7()
def c7_view_poof2(f0, f1, used):
    view_poof(f0, f1, used, 14, "banana", -84)


@scene7(fill_e=250)
def c7_phone_zoom(f0, f1, used):
    room_on(f0, 160, 260)
    used.add(BIGP)
    room_phone(f0, "video", "million")
    key_scale(BP_BAR, f0, (0.75, 1, 1), "LINEAR")
    key_scale(BP_BAR, f1, (0.99, 1, 1), "CONSTANT")
    cam(f0, f1, PHONE_ROOM + V(0.2, -5.0, -0.6), PHONE_ROOM + V(0, 0, -0.9), PHONE_ROOM + V(0.1, -3.2, -0.8),
        PHONE_ROOM + V(0, 0, -1.0), lens=34)


@scene7(fill_e=250)
def c7_phone_words(f0, f1, used):
    room_on(f0, 160, 260)
    used.add(BIGP)
    room_phone(f0, "video", "words")
    cam(f0, f1, PHONE_ROOM + V(0.1, -3.0, 0.9), PHONE_ROOM + V(0, 0, 0.9), PHONE_ROOM + V(0.0, -4.4, 0.9),
        PHONE_ROOM + V(0, 0, 0.9), lens=34)


@scene7(fill_e=160, wood=0.9)
def c7_leo_realize(f0, f1, used):
    room_on(f0, 160, 260)
    sit(LEO, f0, BED + V(0, 1.7, 2.1), 0, "shock", used)
    LEO.face(f0 + 10, "open")
    leo_phone(f0, True)
    LEO.arms_pose(f0, (-35, 0, 10), (-62, 0, 22), "CONSTANT")
    key_rot(LEO.neck, f0 + 8, (math.radians(-12), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 16, (math.radians(-12), 0, math.radians(10)), "CONSTANT")
    glow(f0, BED + V(0, -0.4, 4.0), 60)
    cam(f0, f1, BED + V(0.8, -3.6, 4.8), BED + V(0, 1.7, 4.4), BED + V(0.5, -2.8, 4.7), BED + V(0, 1.7, 4.5), lens=30)


# flashback: Tung alone, every night
@scene7(fill_e=300)
def c7_flash_table(f0, f1, used):
    p = LONE_T + V(0, 2.0, 0)
    tung_place(f0, p, 0, used)
    tung_face(f0, "sad")
    key_rot(TB, f0, (math.radians(6), 0, 0))
    key(CANDLE_D, "energy", f0, 260)
    tung_look(f0, 0, -0.06)
    cam(f0, f1, LONE_T + V(-3.6, -8.0, 3.6), LONE_T + V(0, 1.0, 4.0), LONE_T + V(-2.4, -6.6, 3.8), LONE_T + V(0, 1.0, 4.2),
        lens=28)


@scene7()
def c7_flash_knock(f0, f1, used):
    p = V(-66, 10.6, 0.25)
    tung_place(f0, p, 180, used)
    tung_raise(f0, False, "CONSTANT")
    for k, fk in enumerate((f0 + 8, f0 + 18, f0 + 28)):           # three polite knocks with the left hand
        key_rot(TG_ARMS["L"], fk - 4, (math.radians(-70), 0, 0), "BEZIER")
        key_rot(TG_ARMS["L"], fk, (math.radians(-95), 0, 0), "BEZIER")
        key_rot(TG_ARMS["L"], fk + 4, (math.radians(-70), 0, 0), "BEZIER")
    key_rot(TG_ARMS["L"], f0 + 34, (0, 0, 0), "CONSTANT")
    tung_face(f0, "neutral")
    cam(f0, f1, V(-61.0, 3.6, 4.0), V(-66, 11.5, 4.4), V(-62.0, 4.4, 4.2), V(-66, 11.5, 4.4), lens=28)


@scene7()
def c7_flash_doors(f0, f1, used):
    p = V(-88, 10.6, 0.25)
    tung_place(f0, p, 180, used)
    tung_face(f0, "neutral")
    tung_face(f0 + 30, "sad")
    key_rot(TB, f0 + 30, (0, 0, 0), "BEZIER")
    key_rot(TB, f0 + 44, (math.radians(8), 0, 0), "CONSTANT")
    cam(f0, f1, V(-80, -2.0, 4.0), V(-88, 12, 4.0), V(-81, -1.0, 4.0), V(-88, 12, 4.4), lens=26)


@scene7(fill_e=400)
def c7_flash_sad(f0, f1, used):
    p = V(-88, 5.6, -1.3)
    tung_place(f0, p, 0, used)
    for h in TG_HIPS.values():
        key_rot(h, f0, (math.radians(-90), 0, 0))
    tung_face(f0, "sad")
    tung_look(f0, 0, -0.08)
    key_rot(TB, f0, (math.radians(10), 0, 0))
    key(TG_TEAR, "hide_render", f0 + 20, False)
    key_loc(TG_TEAR, f0 + 20, (-0.5, -1.12, 5.4), "LINEAR")
    key_loc(TG_TEAR, f1, (-0.5, -1.16, 4.4), "CONSTANT")
    key_light(f0, p + V(1.5, -4.0, 8), 500)
    cam(f0, f1, p + V(1.4, -6.4, 5.6), p + V(0, 0, 5.4), p + V(0.8, -5.0, 5.6), p + V(0, 0, 5.5), lens=30)


def louder(f0, f1, used, dist, lens, amp):
    tung_place(f0, TUNG_SPOT, 0, used)
    tung_face(f0, "shout")
    tung_slam(f0 + 12)
    tung_slam(f0 + 28)
    key_light(f0, TUNG_SPOT + V(2.5, -6, 9), 600)
    base = TUNG_SPOT + V(0.2, -dist, 5.4)
    shake(f0, f1, base, amp=amp)
    key_loc(TGT, f0, TUNG_SPOT + V(0, 0, 5.4))
    key(cam_data, "lens", f0, lens)


@scene7()
def c7_louder1(f0, f1, used):
    louder(f0, f1, used, 9.0, 28, 0.05)


@scene7()
def c7_louder2(f0, f1, used):
    louder(f0, f1, used, 6.0, 30, 0.1)


@scene7()
def c7_louder3(f0, f1, used):
    louder(f0, f1, used, 3.6, 30, 0.18)


@scene7()
def c7_town_brainrot(f0, f1, used):
    crowd_in(f0, f1, used, street_spots(20, -150, -95, 7))
    place(SAM, f0, V(-122, 4.0, 0.1), 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=16)
    cam(f0, f1, V(-90, -22, 18), V(-124, 2, 2), V(-94, -18, 13), V(-124, 2, 2.5), lens=24)


# 25-33: he opens the door
@scene7(fill_e=150, wood=0.9)
def c7_leo_decide(f0, f1, used):
    room_on(f0, 160, 260)
    p = ROOM + V(-1.5, -0.2, 0.3)
    place(LEO, f0, p, 0, "sad", used)
    LEO.face(f0 + 18, "neutral")
    LEO.arms_pose(f0 + 18, (-20, 0, 0), (-20, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 28, (-60, 0, -10), (-60, 0, 10), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(20), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 20, (0, 0, 0), "CONSTANT")
    cam(f0, f1, p + V(0.8, -4.8, 3.8), p + V(0, 0, 4.4), p + V(0.4, -3.6, 4.2), p + V(0, 0, 4.6), lens=30)


@scene7(fill_e=120, wood=0.9)
def c7_hand_knob(f0, f1, used):
    room_on(f0)
    key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 2.0)
    p = ROOM + V(6.3, -1.4, 0.3)
    place(LEO, f0, p, 90, "neutral", used)
    LEO.arms_pose(f0, (0, 0, 0), (-30, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 50, (0, 0, 0), (-78, 0, -8), "CONSTANT")
    knob = ROOM + V(7.73, -0.95, 2.8)
    cam(f0, f1, ROOM + V(7.2, 3.6, 4.8), ROOM + V(6.8, -0.9, 3.4), ROOM + V(7.3, 3.0, 4.6), ROOM + V(7.2, -0.9, 3.2), lens=24)


@scene7(fill_e=600, wood=0.9)
def c7_door_opens(f0, f1, used):
    fo = f0 + 8
    hide(LEO_DOOR, fo, True)
    key(LEO_DARK, "hide_render", fo, False)
    key(LEO_IN_D, "energy", fo, 900)
    place(LEO, f0, V(-110, 14.2, 0.25), 0, "neutral", used)
    key_loc(LEO.root, fo, V(-110, 14.2, 0.25), "BEZIER")
    key_loc(LEO.root, f1, V(-110, 12.6, 0.25), "CONSTANT")
    tung_place(f0, V(-110, 8.6, 0.25), 180, used)
    tung_raise(f0, True, "CONSTANT")
    cam(f0, f1, V(-107.6, 1.6, 6.6), V(-110, 12.8, 3.2), V(-108.2, 2.6, 6.4), V(-110, 12.8, 3.2), lens=26)


def door_scene(f0, used, leo_face="neutral"):
    hide(LEO_DOOR, f0, True)
    key(LEO_DARK, "hide_render", f0, False)
    key(LEO_IN_D, "energy", f0, 900)
    place(LEO, f0, V(-110, 12.4, 0.25), 180 + 180, leo_face, used)
    key_rot(LEO.root, f0, (0, 0, 0))
    tung_place(f0, V(-110, 8.6, 0.25), 180, used)


@scene7(wood=0.9)
def c7_tung_tower(f0, f1, used):
    door_scene(f0, used)
    tung_face(f0, "angry")
    tung_raise(f0, False, "CONSTANT")
    for w in (1, 32, 59):
        tung_slam(f0 + w + 8)
    key_light(f0, V(-110, 11.4, 2.0), 700)
    cam(f0, f1, V(-108.2, 11.6, 2.2), V(-110, 8.6, 6.0), V(-108.3, 11.4, 2.2), V(-110, 8.6, 6.2), lens=18)


@scene7(wood=0.9)
def c7_tung_bat(f0, f1, used):
    door_scene(f0, used, "shock")
    tung_face(f0, "shout")
    f = f0 + 2
    while f < f0 + 52:
        tung_slam(f + 3)
        f += 9
    tung_raise(f0 + 58, True)
    key_light(f0, V(-104, 6, 9), 700)
    cam(f0, f1, V(-100.5, 9.6, 3.6), V(-110, 10.4, 4.6), V(-101.5, 9.8, 3.8), V(-110, 10.4, 4.8), lens=24)


@scene7(wood=0.9)
def c7_leo_up(f0, f1, used):
    door_scene(f0, used, "shock")
    tung_raise(f0, True, "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(-30), 0, 0))
    key_light(f0, V(-110, 10.6, 5.0), 400)
    cam(f0, f1, V(-110.4, 10.2, 7.4), V(-110, 12.4, 4.4), V(-110.3, 10.4, 7.2), V(-110, 12.4, 4.5), lens=28)


@scene7(wood=0.9)
def c7_leo_awake(f0, f1, used):
    door_scene(f0, used, "neutral")
    tung_raise(f0, True, "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(-28), 0, 0))
    LEO.talk(f0 + 9, f0 + 30, base="grin", open_="open", step=4)
    LEO.arms_pose(f0 + 9, (-150, 0, -20), (-20, 0, 10), "BEZIER")
    LEO.arms_pose(f0 + 30, (-30, 0, -10), (-20, 0, 10), "CONSTANT")
    key_light(f0, V(-110, 10.6, 5.0), 400)
    cam(f0, f1, V(-112.6, 9.8, 5.4), V(-110, 12.4, 4.6), V(-112.2, 10.2, 5.2), V(-110, 12.4, 4.6), lens=30)


@scene7(fill_e=300, wood=0.9)
def c7_tung_freeze(f0, f1, used):
    door_scene(f0, used)
    tung_raise(f0, True, "CONSTANT")
    tung_face(f0, "angry")
    tung_face(f0 + 16, "neutral")
    tung_look(f0 + 16, 0, -0.06)
    key_light(f0, V(-110, 11.4, 4.0), 700)
    cam(f0, f1, V(-108.2, 12.4, 6.3), V(-110, 8.6, 5.9), V(-108.4, 12.1, 6.3), V(-110, 8.6, 5.9), lens=30)


@scene7(fill_e=300, wood=0.9)
def c7_tung_eyes(f0, f1, used):
    door_scene(f0, used)
    tung_raise(f0, True, "CONSTANT")
    tung_face(f0, "sad")
    tung_look(f0, 0, -0.06)
    key(TG_TEAR, "hide_render", f0 + 24, False)
    key_loc(TG_TEAR, f0 + 24, (-0.5, -1.12, 5.4), "LINEAR")
    key_loc(TG_TEAR, f1, (-0.5, -1.18, 4.6), "CONSTANT")
    key_light(f0, V(-110, 11.4, 6.0), 150)
    cam(f0, f1, V(-110, 12.4, 6.5), V(-110, 8.6, 5.8), V(-110, 12.1, 6.4), V(-110, 8.6, 5.8), lens=26)


@scene7(fill_e=300, wood=0.9)
def c7_tung_smile(f0, f1, used):
    door_scene(f0, used, "smile")
    tung_raise(f0, True, "CONSTANT")
    tung_raise(f0 + 50, False)
    tung_face(f0, "sad")
    tung_face(f0 + 64, "happy")
    tung_look(f0, 0, -0.06)
    key_light(f0, V(-109, 11.0, 6.0), 280)
    cam(f0, f1, V(-108.6, 12.3, 5.6), V(-110, 8.6, 5.6), V(-108.9, 11.8, 5.8), V(-110, 8.6, 5.8), lens=30)


@scene7()
def c7_still_brainrot(f0, f1, used):
    crowd_in(f0, f1, used, street_spots(14, -104, -78, 11))
    tung_place(f0, V(-110, 6.2, 0.25), 90, used)
    place(LEO, f0, V(-112.5, 6.2, 0.25), 90, "shock", used)
    leo_wood(f0, 0.9)
    cam(f0, f1, V(-116, -6, 6), V(-96, 3, 3), V(-117, -5, 5.4), V(-94, 3, 3), lens=24)


# 34-41: Bombardiro and Sam
@scene7()
def c7_bomber_low(f0, f1, used):
    p0, p1 = V(-60, -8, 15), V(-126, 6, 14)
    bomber_fly(f0, f1, p0, p1, used, bank=-12)
    key_loc(KEY_O, f0, p0 + V(0, -5, -4), "LINEAR")
    key_loc(KEY_O, f1, p1 + V(0, -5, -4), "CONSTANT")
    key(KEY_D, "energy", f0, 1600)
    cam(f0, f1, V(-96, -12, 2.4), V(-84, 2, 13), V(-96, -12, 2.4), V(-112, 4, 13), lens=22)


@scene7()
def c7_roof_poofs(f0, f1, used):
    p0, p1 = V(-150, -6, 22), V(-80, 10, 23)
    bomber_fly(f0, f1, p0, p1, used)
    for k, (x, fz) in enumerate(((-132, 14), (-110, 30), (-88, 46))):
        poof7(k, f0 + fz, V(x, 18, 9), used, dur=18, scale=1.8)
    key_loc(KEY_O, f0, V(-110, 6, 16))
    key(KEY_D, "energy", f0, 1500)
    cam(f0, f1, V(-100, -9, 4), V(-112, 18, 9), V(-102, -8.5, 4.5), V(-104, 18, 10), lens=22)


SAM_ST = V(-100, 1.0, 0.1)


@scene7(fill_e=500)
def c7_sam_spin_street(f0, f1, used):
    place(SAM, f0, SAM_ST, 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=12)
    bob(SAM, f0, f1, 0.25, 12)
    key_light(f0, SAM_ST + V(2, -5, 7), 500)
    cam(f0, f1, SAM_ST + V(-3.0, -7.4, 3.6), SAM_ST + V(0, 0, 4.0), SAM_ST + V(-1.6, -6.0, 3.8), SAM_ST + V(0, 0, 4.2),
        lens=28)


@scene7(fill_e=500, wood=0.9)
def c7_sam_spin_wide(f0, f1, used):
    place(SAM, f0, SAM_ST, 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=12)
    tung_place(f0, SAM_ST + V(-7.5, -1.6, 0), 90, used)
    place(LEO, f0, SAM_ST + V(-5.6, -3.4, 0), 70, "shock", used)
    crowd_in(f0, f1, used, street_spots(6, -92, -80, 13))
    cam(f0, f1, SAM_ST + V(-2, -9.6, 6), SAM_ST + V(-3, 0, 3), SAM_ST + V(-1, -9.0, 5.5), SAM_ST + V(-3, 0, 3), lens=22)


@scene7(fill_e=500, wood=0.9)
def c7_leo_shout(f0, f1, used):
    lp = SAM_ST + V(-5.6, -3.4, 0)
    place(LEO, f0, lp, 60, "open", used)
    LEO.talk(f0 + 8, f0 + 80, base="shock", open_="open", step=5)
    LEO.arms_pose(f0, (-150, 0, -30), (-150, 0, 30), "CONSTANT")
    tung_place(f0, SAM_ST + V(-7.5, -1.6, 0), 70, used)
    place(SAM, f0, SAM_ST, 0, "smile", used)
    ballet(SAM, f0, f1, spin_per=14)
    key_light(f0, lp + V(3, -4, 6), 400)
    cam(f0, f1, lp + V(3.6, -4.6, 4.4), lp + V(0, 0, 4.4), lp + V(2.8, -3.6, 4.6), lp + V(0, 0, 4.6), lens=30)


@scene7(fill_e=120)
def c7_sam_mimi(f0, f1, used):
    place(SAM, f0, SAM_ST, 0, "smile", used)
    SAM.arms_pose(f0, (-172, 18, 0), (-172, -18, 0), "CONSTANT")
    for k, w in enumerate((37, 43, 50)):
        key_rot(SAM.neck, f0 + w, (0, math.radians(18 * (1 if k % 2 else -1)), 0), "BEZIER")
    key_rot(SAM.neck, f0 + 58, (0, 0, 0), "CONSTANT")
    key_rot(SAM.root, f0, (0, 0, math.radians(-10)), "BEZIER")
    key_rot(SAM.root, f1, (0, 0, math.radians(10)), "CONSTANT")
    key_light(f0, SAM_ST + V(1.5, -4, 7), 120)
    cam(f0, f1, SAM_ST + V(0.8, -4.6, 5.4), SAM_ST + V(0, 0, 5.0), SAM_ST + V(0.5, -3.8, 5.4), SAM_ST + V(0, 0, 5.0), lens=32)


DUO = SAM_ST + V(-6.6, -2.6, 0)


@scene7(wood=0.9)
def c7_bomb_falls(f0, f1, used):
    bomber_fly(f0, f1, DUO + V(-30, -10, 24), DUO + V(20, 8, 24), used)
    used.add(BOMB)
    key_loc(BOMB, f0, DUO + V(-6, -2, 22), "LINEAR")
    key_loc(BOMB, f1, DUO + V(0, 0, 9), "CONSTANT")
    key_rot(BOMB, f0, (0, math.radians(20), 0))
    key_loc(KEY_O, f0, DUO + V(0, -4, 6))
    key(KEY_D, "energy", f0, 900)
    cam(f0, f1, DUO + V(0.5, -3.0, 1.6), DUO + V(-3, -1, 20), DUO + V(0.5, -3.0, 1.6), DUO + V(-1, 0, 16), lens=20)


@scene7(wood=0.9)
def c7_look_up(f0, f1, used):
    tung_place(f0, DUO + V(-1.4, 0.6, 0), 0, used)
    place(LEO, f0, DUO + V(1.2, 0, 0), 0, "shock", used)
    key_rot(LEO.neck, f0, (math.radians(-35), 0, 0))
    LEO.arms_pose(f0, (-150, 0, -20), (-150, 0, 20), "CONSTANT")
    tung_look(f0, 0, 0.1)
    used.add(BOMB)
    key_loc(BOMB, f0, DUO + V(0, 0, 9), "LINEAR")
    key_loc(BOMB, f1, DUO + V(0, 0.2, 7.0), "CONSTANT")
    key_light(f0, DUO + V(0, -4, 8), 600)
    cam(f0, f1, DUO + V(0.4, -8.6, 3.0), DUO + V(0, 0, 4.6), DUO + V(0.2, -7.4, 2.6), DUO + V(0, 0, 5.2), lens=24)


@scene7(wood=0.9)
def c7_bat_swing(f0, f1, used):
    tp = DUO + V(-1.4, 0.6, 0)
    tung_place(f0, tp, 0, used)
    place(LEO, f0, DUO + V(1.2, 0, 0), 0, "shock", used)
    key_rot(LEO.neck, f0, (math.radians(-35), 0, 0))
    fh = f0 + 38
    tung_raise(f0, False, "CONSTANT")
    key_rot(TG_ARMS["R"], fh - 10, (math.radians(-60), 0, math.radians(-80)), "BEZIER")
    key_rot(TG_ARMS["R"], fh, (math.radians(-160), 0, math.radians(30)), "BEZIER")
    key_rot(TG_ARMS["R"], fh + 6, (math.radians(-175), 0, math.radians(60)), "CONSTANT")
    used.add(BOMB)
    hit = tp + V(-0.8, -1.2, 8.4)
    key_loc(BOMB, f0, DUO + V(0, 0.2, 7.0) + V(0, 0, 3), "LINEAR")
    key_loc(BOMB, fh, hit, "LINEAR")
    key_loc(BOMB, f1, hit + V(-4, 2, 12), "CONSTANT")
    poof7(1, fh, hit - V(0, 0, 1.5), used, dur=8, scale=0.5)
    key_light(f0, DUO + V(2, -5, 8), 600)
    cam(f0, f1, DUO + V(3.6, -9.4, 3.6), DUO + V(-0.6, 0, 5.4), DUO + V(3.0, -8.6, 3.8), DUO + V(-0.6, 0, 6.0), lens=24)


@scene7()
def c7_bomb_sky(f0, f1, used):
    start = DUO + V(-6, 2, 24)
    used.add(BOMB)
    key_loc(BOMB, f0, start, "LINEAR")
    key_loc(BOMB, f0 + 20, start + V(-6, 6, 18), "CONSTANT")
    key_loc(BOMB, f0 + 21, PARK)
    for k in range(3):
        poof7(k, f0 + 20 + k * 3, start + V(-6 + k * 3, 6, 18 + k * 2), used, dur=20, scale=3.5)
    cam(f0, f1, DUO + V(2, -10, 2), start + V(-3, 3, 10), DUO + V(2, -10, 2), start + V(-5, 5, 17), lens=42)


# 42-48: the square and the big drum
@scene7(wood=0.9)
def c7_run_square(f0, f1, used):
    p0, p1 = V(78, -12, 0.1), V(78, -30, 0.1)
    tung_place(f0, p0 + V(-1.6, 0, 0), 180, used)
    tung_walk(f0, f1, p0 + V(-1.6, 0, 0), p1 + V(-1.6, 0, 0), period=10, drag=False)
    tung_raise(f0, True, "CONSTANT")
    place(LEO, f0, p0 + V(1.6, 0, 0.0), 180, "shock", used)
    run(LEO, f0, f1, p0 + V(1.6, 0, 0), p1 + V(1.6, 0, 0), period=8)
    cam(f0, f1, V(78, -2, 3.4), V(78, -14, 3.6), V(78, -20, 3.4), V(78, -32, 3.8), lens=24)


SQ_SPOTS7 = [(V(x + R7.uniform(-1, 1), y + R7.uniform(-1, 1), 0.3), V(R7.uniform(-1, 1), R7.uniform(-1, 1), 0))
             for y in (-66, -60, -54, -48, -42, -36) for x in (80, 87, 94, 106, 113, 120)][:30]


@scene7()
def c7_square_crowd(f0, f1, used):
    crowd_in(f0, f1, used, SQ_SPOTS7)
    tra_place(f0, V(100, -70.6, 0.55), 0, used)
    tra_run(f0, f1, period=12)
    cam(f0, f1, V(100, -14, 22), V(100, -58, 2), V(100, -20, 16), V(100, -60, 3), lens=26)


@scene7(wood=0.9)
def c7_square_low(f0, f1, used):
    crowd_in(f0, f1, used, SQ_SPOTS7)
    place(LEO, f0, V(97, -28, 0.3), 180, "shock", used)
    tung_place(f0, V(103, -28, 0.3), 180, used)
    cam(f0, f1, V(105, -31, 3.8), V(100, -52, 4.0), V(104.5, -32, 3.6), V(100, -54, 4.0), lens=24)


@scene7(wood=0.9)
def c7_tra_stairs(f0, f1, used):
    tra_place(f0, V(100, -70.6, 0.55), 0, used)
    tra_run(f0, f1, period=10)
    place(LEO, f0, V(98.4, -62, 0.3), 180, "shock", used)
    tung_place(f0, V(102.4, -62, 0.3), 180, used)
    key_light(f0, V(100, -60, 9), 900)
    cam(f0, f1, V(106, -54, 4.4), V(100, -68, 4.0), V(105, -55.5, 4.4), V(100, -68, 4.0), lens=24)


@scene7(wood=0.9)
def c7_throw2(f0, f1, used):
    lp = V(98.4, -62, 0.3)
    place(LEO, f0, lp, 150, "grin", used)
    LEO.arms_pose(f0, (0, 0, 0), (-170, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 8, (0, 0, 0), (-40, 0, 0), "CONSTANT")
    tung_place(f0, V(102.4, -62, 0.3), 180, used)
    fly(SNK2, f0 + 8, f0 + 34, lp + V(0.8, 0.6, 5.0), V(126, -40, 0.3), 8, used)
    a = V(100, -70.6, 0.55)
    tra_place(f0, a, 0, used)
    key_rot(TRA, f0 + 16, (0, 0, math.radians(0)), "BEZIER")
    key_rot(TRA, f0 + 26, (0, 0, math.radians(125)), "CONSTANT")
    key_loc(TRA, f0 + 26, a, "LINEAR")
    key_loc(TRA, f1, V(118, -48, 0.3), "CONSTANT")
    tra_run(f0, f1, period=6)
    key_light(f0, V(100, -60, 9), 900)
    cam(f0, f1, V(92, -50, 5.0), V(104, -64, 3.6), V(93, -51, 5.0), V(110, -58, 3.6), lens=22)


@scene7(fill_e=900)
def c7_drum_reveal(f0, f1, used):
    key_light(f0, DRUM_AT + V(0, 10, 6), 4000)
    cam(f0, f1, V(100, -50, 3.0), V(100, -72, 8), V(100, -54, 6.0), DRUM_AT + V(0, 0, 2.4), lens=26)


@scene7(fill_e=900)
def c7_tung_climb(f0, f1, used):
    a, b = V(97.4, -72.9, 16.9), V(97.4, -72.9, 26.5)
    tung_place(f0, a, 0, used)
    ease_move(TUNG, "location", f0, f1, a, b, "LINEAR")
    f, s = f0, 1
    while f <= f1:
        key_rot(TG_ARMS["L"], f, (math.radians(-170 + 20 * s), 0, 0), "BEZIER")
        key_rot(TG_ARMS["R"], f, (math.radians(-170 - 20 * s), 0, 0), "BEZIER")
        key_rot(TG_HIPS["L"], f, (math.radians(-30 * s), 0, 0), "BEZIER")
        key_rot(TG_HIPS["R"], f, (math.radians(30 * s), 0, 0), "BEZIER")
        f += 6
        s = -s
    key_light(f0, V(97, -64, 24), 2500)
    cam(f0, f1, V(103, -56, 12), V(97.4, -72.9, 20), V(103, -57, 18), V(97.4, -72.9, 29), lens=26)


TUNG_TOP = V(97.1, -77.0, 29.05)


@scene7(fill_e=900)
def c7_drum_hit(f0, f1, used):
    tung_place(f0, TUNG_TOP, 90, used)
    tung_face(f0, "shout")
    tung_raise(f0, False, "CONSTANT")
    tung_raise(f0 + 30, True)
    tung_slam(f0 + 52)
    key_light(f0, DRUM_AT + V(-4, 10, 8), 3000)
    cam(f0, f1, TUNG_TOP + V(1.6, 14, -2), TUNG_TOP + V(2.4, 0, 3.6), TUNG_TOP + V(1.8, 11, -0.5), TUNG_TOP + V(2.4, 0, 4.0),
        lens=28)


@scene7(fill_e=900)
def c7_drum_boom(f0, f1, used):
    tung_place(f0, TUNG_TOP, 90, used)
    tung_face(f0, "shout")
    for k, w in enumerate((1, 32, 59)):
        fh = f0 + max(9, w + 2)
        tung_slam(fh)
        ring(k, fh, DRUM_AT + V(0, 0, 4.5), 3, 26, 20)
        key_scale(DRUM, fh, 1.0, "BEZIER")
        key_scale(DRUM, fh + 2, (1.06, 1.06, 0.94), "BEZIER")
        key_scale(DRUM, fh + 6, 1.0, "CONSTANT")
    key_light(f0, DRUM_AT + V(-4, 10, 8), 3000)
    shake(f0 + 10, f1, TUNG_TOP + V(3, 12, 2.0), amp=0.15)
    key_loc(TGT, f0, DRUM_AT + V(-1.5, 0, 3.0))
    key(cam_data, "lens", f0, 26)


@scene7(fill_e=600)
def c7_shock_town(f0, f1, used):
    for k, d in enumerate((0, 8, 16)):
        ring(k, f0 + d, DRUM_AT + V(0, 0, 3), 10, 220, 50)
    cam(f0, f1, V(150, 40, 60), V(90, -50, 0), V(140, 30, 70), V(80, -50, 0), lens=24)


@scene7()
def c7_shock_houses(f0, f1, used):
    crowd_in(f0, f1, used, street_spots(16, -120, -84, 17))
    for k, d in enumerate((0, 10, 20)):
        ring(k, f0 + d, V(-60, 0, 4), 40, 90, 40)
    cam(f0, f1, V(-95, -16, 9), V(-106, 2, 3), V(-97, -14, 8), V(-108, 2, 3), lens=24)


# 49-53: everyone wakes up
@scene7()
def c7_wave_street(f0, f1, used):
    folk = crowd_in(f0, f1, used, street_spots(16, -120, -84, 19), walk=False)
    for k, a in enumerate(folk):
        key_rot(a.neck, f0 + 20 + k * 2, (0, math.radians(20), 0), "BEZIER")
        key_rot(a.neck, f0 + 26 + k * 2, (0, math.radians(-20), 0), "BEZIER")
        key_rot(a.neck, f0 + 32 + k * 2, (0, 0, 0), "CONSTANT")
    ring(0, f0, V(-60, 0, 3), 30, 70, 50)
    cam(f0, f1, V(-82, -14, 5.0), V(-104, 2, 3), V(-84, -12, 5.0), V(-106, 2, 3), lens=24)


@scene7()
def c7_wake_crowd(f0, f1, used):
    folk = crowd_in(f0, f1, used, street_spots(12, -116, -96, 23), walk=False)
    for k, a in enumerate(folk):
        fk = f0 + 10 + k * 5
        if k < 4:
            poof7(k, fk, V(*a.root.location), used, dur=10, scale=0.8)
        brain(a, fk + 3, None)
        a.face(fk + 3, "shock")
        a.face(fk + 16, "smile")
    cam(f0, f1, V(-101, -8.5, 5.6), V(-106, 1, 3), V(-102, -8.0, 5.4), V(-106, 1, 3.2), lens=24)


def unturn(f0, f1, used, k, kind, x):
    a = TOWNFOLK[k]
    p = V(x, -1.0, 0.1)
    place(a, f0, p, 0, "smile", used)
    brain(a, f0, kind)
    fp = f0 + 12
    poof7(0, fp, p, used, dur=12, scale=0.9)
    brain(a, fp + 4, None)
    a.face(fp + 4, "shock")
    a.face(fp + 20, "grin")
    a.arms_pose(fp + 20, (-160, 0, -20), (-160, 0, 20), "BEZIER")
    key_light(f0, p + V(2.0, -4.0, 6.5), 500)
    cam(f0, f1, p + V(1.2, -6.4, 4.6), p + V(0, 0, 4.4), p + V(0.8, -5.4, 4.6), p + V(0, 0, 4.5), lens=32)


@scene7()
def c7_unlog(f0, f1, used):
    unturn(f0, f1, used, 0, "log", -120)


@scene7()
def c7_uncup(f0, f1, used):
    unturn(f0, f1, used, 1, "cup", -100)


@scene7()
def c7_unbanana(f0, f1, used):
    unturn(f0, f1, used, 2, "banana", -80)


@scene7(wood=1.0)
def c7_leo_hands_back(f0, f1, used):
    p = V(97, -60, 0.3)
    sit(LEO, f0, p + V(0, 0, 1.75), 0, "shock", used)
    for h in LEO.hips.values():
        key_rot(h, f0, (0, 0, 0))
    LEO.arms_pose(f0, (-140, 0, -45), (-140, 0, 45), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(8), 0, 0))
    leo_wood(f0 + 6, 1.0, "LINEAR")
    leo_wood(f0 + 34, 0.0, "CONSTANT")
    LEO.face(f0 + 34, "grin")
    poof7(0, f0 + 4, p + V(0, -1, 2), used, dur=10, scale=0.6)
    key_light(f0, p + V(1.5, -5, 7), 600)
    cam(f0, f1, p + V(0.6, -5.2, 5.0), p + V(0, -1.1, 5.0), p + V(0.4, -4.4, 5.0), p + V(0, -1.1, 5.0), lens=30)


@scene7(fill_e=500)
def c7_sam_tutu(f0, f1, used):
    p = V(103, -60, 0.3)
    place(SAM, f0, p, 0, "smile", used)
    sam_human(f0, True, "shock")
    key_rot(SAM.neck, f0 + 20, (math.radians(30), 0, 0), "BEZIER")
    key_rot(SAM.neck, f0 + 46, (math.radians(-5), 0, 0), "CONSTANT")
    sam_human(f0 + 46, True, "disgust")
    for k, fk in enumerate(range(f0 + 50, f0 + 86, 4)):
        sam_human(fk, True, "open" if k % 2 == 0 else "disgust")
    SAM.arms_pose(f0 + 46, (-60, 0, -40), (-60, 0, 40), "BEZIER")
    poof7(1, f0 + 2, p, used, dur=10, scale=0.8)
    key_light(f0, p + V(1.5, -5, 7), 500)
    cam(f0, f1, p + V(1.0, -7.4, 4.0), p + V(0, 0, 3.6), p + V(0.6, -6.0, 4.2), p + V(0, 0, 3.8), lens=30)


# 54-59: sunrise and breakfast
@scene7(time="dawn", fill_e=300)
def c7_sunrise(f0, f1, used):
    dawn_key(f0, 0.0)
    dawn_key(f1, 1.0, "CONSTANT")
    key_loc(SUNBALL, f0, V(260, -40, -14), "LINEAR")
    key_loc(SUNBALL, f1, V(260, -40, 22), "CONSTANT")
    key(MOON, "hide_render", f0, True)
    cam(f0, f1, V(0, 30, 34), V(200, -40, 10), V(0, 30, 34), V(200, -40, 14), lens=26)


def breakfast_cast(f0, used, folk_n=22):
    rr = random.Random(5)
    out = []
    seats = [(x, ty + sy, 0 if sy > 0 else 180) for ty in TABLE_YS for sy in (-2.2, 2.2)
             for x in (86, 90, 94, 98, 102, 106, 110, 114)]
    rr.shuffle(seats)
    for k in range(folk_n):
        x, y, fac = seats[k]
        a = CROWD[k % len(CROWD)]
        sit(a, f0, V(x, y, 1.55 + 0.3), fac, rr.choice(("smile", "grin", "open")), used)
        a.arms_pose(f0, (-70, 0, 10), (-70, 0, -10), "CONSTANT")
        out.append(a)
    return out


@scene7(time="day", fill_e=300, square=True)
def c7_breakfast_wide(f0, f1, used):
    breakfast_cast(f0, used)
    tung_place(f0, V(100, -54.4, 0.3), 180, used, grin=True)
    tung_face(f0, "happy")
    tra_place(f0, V(122, -46, 0.3), -90, used)
    tra_run(f0, f1, period=12)
    used.add(BOMBER)
    key_loc(BOMBER, f0, V(124, -64, 2.0))
    key_rot(BOMBER, f0, (0, 0, math.radians(-120)))
    cam(f0, f1, V(140, -10, 18), V(100, -48, 2), V(134, -14, 14), V(100, -48, 2.4), lens=26)


@scene7(time="day", fill_e=300, square=True)
def c7_breakfast_close(f0, f1, used):
    breakfast_cast(f0, used, 12)
    p = V(100, -50 + 2.2, 1.85)
    sit(LEO, f0, p, 0, "grin", used)
    LEO.arms_pose(f0, (-70, 0, 10), (-70, 0, -10), "CONSTANT")
    LEO.talk(f0 + 6, f1, base="grin", open_="open", step=6)
    sit(SAM, f0, p + V(3.4, 0, 0), 0, "smile", used)
    sam_human(f0, True, "grin")
    tung_place(f0, V(96.4, -46.6, 0.3), 0, used, grin=True)
    tung_face(f0, "happy")
    cam(f0, f1, V(99, -59, 4.6), V(99, -48, 3.6), V(99.4, -57.6, 4.4), V(99, -48, 3.8), lens=28)


@scene7(time="day", fill_e=300, square=True)
def c7_tra_sneaker(f0, f1, used):
    p = V(116, -58, 0.3)
    tra_place(f0, p, 0, used)
    tra_run(f0, f1, period=8)
    for s_, off in ((SNK1, V(-0.4, -2.3, 3.4)), (SNK2, V(0.5, -2.3, 3.4))):
        used.add(s_)
        key_loc(s_, f0, p + off)
        key_rot(s_, f0, (0, math.radians(90), 0))
    cam(f0, f1, p + V(3.6, -10, 4.2), p + V(0, 0, 3.8), p + V(2.4, -8.0, 4.2), p + V(0, 0, 4.0), lens=26)


@scene7(time="day", fill_e=300, square=True)
def c7_bomber_pancakes(f0, f1, used):
    used.add(BOMBER)
    bp = V(122, -66, 2.0)
    key_loc(BOMBER, f0, bp + V(14, 10, 14), "BEZIER")
    key_loc(BOMBER, f0 + 26, bp, "CONSTANT")
    key_rot(BOMBER, f0, (0, math.radians(-8), math.radians(-120)), "BEZIER")
    key_rot(BOMBER, f0 + 26, (0, 0, math.radians(-120)), "CONSTANT")
    for pr in BD_PROPS:
        key_rot(pr, f0, (0, 0, 0), "LINEAR")
        key_rot(pr, f1, (0, math.radians((f1 - f0) * 30), 0), "CONSTANT")
    used.add(PANCAKES)
    wing = bp + V(3.0, 2.0, 0.5)
    key_loc(PANCAKES, f0, wing + V(14, 10, 14), "BEZIER")
    key_loc(PANCAKES, f0 + 26, wing, "CONSTANT")
    breakfast_cast(f0, used, 10)
    cam(f0, f1, V(106, -40, 6), V(120, -64, 3), V(108, -44, 5), V(121, -64, 3), lens=26)


@scene7(time="day", fill_e=300, square=True)
def c7_tung_friends(f0, f1, used):
    tp = V(100, -54.4, 0.3)
    tung_place(f0, tp, 180, used, grin=True)
    tung_face(f0, "happy")
    p = V(100, -50 - 2.2, 1.85)
    sit(LEO, f0, p + V(-2.0, 0, 0), 180, "grin", used)
    LEO.arms_pose(f0, (-150, 0, -20), (-60, 0, 10), "CONSTANT")
    sit(SAM, f0, p + V(2.0, 0, 0), 180, "smile", used)
    sam_human(f0, True, "grin")
    SAM.cheer(f0 + 10, f1, 12)
    breakfast_cast(f0, used, 10)
    cam(f0, f1, V(103.4, -39.0, 6.6), V(100, -52, 4.4), V(102.4, -40.4, 6.2), V(100, -52, 4.6), lens=28)


@scene7(time="day", fill_e=300, square=True)
def c7_tung_happy(f0, f1, used):
    tp = V(100, -54.4, 0.3)
    tung_place(f0, tp, 180, used, grin=True)
    tung_face(f0, "happy")
    tung_look(f0, 0, 0.04)
    cam(f0, f1, tp + V(0.6, 4.8, 6.0), tp + V(0, 0, 5.8), tp + V(0.4, 4.0, 6.0), tp + V(0, 0, 5.8), lens=30)


@scene7(time="day", fill_e=300, square=True)
def c7_town_morning(f0, f1, used):
    breakfast_cast(f0, used, 16)
    tung_place(f0, V(100, -54.4, 0.3), 180, used, grin=True)
    cam(f0, f1, V(60, 10, 30), V(100, -48, 0), V(70, 0, 40), V(100, -48, 0), lens=24)


# 60-62: the next night... Brr Brr Patapim
@scene7()
def c7_night_door(f0, f1, used):
    for k in range(3):
        fk = f0 + 59 + k * 8
        key_light(fk, V(-110, 11.4, 4.0), 900)
        key(KEY_D, "energy", fk + 3, 120)
    key_light(f0, V(-110, 11.4, 4.0), 120)
    cam(f0, f1, V(-104.6, -2.0, 4.8), V(-110, 12.8, 2.9), V(-108.6, 6.6, 3.6), V(-110, 12.8, 2.9), lens=26)


@scene7()
def c7_patapim_reveal(f0, f1, used):
    p = V(-110, 9.6, 0.25)
    pat_place(f0, p, 0, used)
    pat_dance(f0, f1, 10)
    key_light(f0, p + V(2, -5, 8), 900)
    cam(f0, f1, p + V(2.6, -11.0, 3.0), p + V(0, 0, 4.4), p + V(1.4, -8.4, 3.6), p + V(0, 0, 4.8), lens=26)


@scene7(fill_e=0)
def c7_peep_patapim(f0, f1, used):
    pat_place(f0, V(-110, 7.4, 0.25), 180, used)
    key_loc(PAT, f0, V(-110, 7.4, 0.25), "BEZIER")
    key_loc(PAT, f1, V(-110, 8.0, 0.25), "CONSTANT")
    hide([MASK, MASK_RIM], f0, False)
    key_light(f0, V(-110, 11.6, 6.0), 300)
    cam(f0, f1, V(-110, 12.55, 5.0), V(-110, 9.0, 5.1), V(-110, 12.55, 5.0), V(-110, 9.0, 5.2), lens=11)


@scene7(fill_e=150)
def c7_end(f0, f1, used):
    room_on(f0)
    key(DOOR_GAP_B.inputs["Emission Strength"], "default_value", f0, 2.0)
    p = ROOM + V(5.0, -0.6, 0.3)
    place(LEO, f0, p, -90, "shock", used)
    LEO.arms_pose(f0, (-150, 0, -30), (-150, 0, 30), "CONSTANT")
    door_shake(f0 + 4)
    door_shake(f0 + 14)
    door_shake(f0 + 24)
    cam(f0, f1, ROOM + V(-1.5, -4.8, 4.4), ROOM + V(5.4, 0, 3.8), ROOM + V(-0.5, -4.2, 4.4), ROOM + V(5.6, 0, 3.9), lens=24)
