"""Episode 8, "The Kid With No Power": in this town everyone gets a superpower on their tenth birthday.
Mia gets fire, Jay gets speed, Leo gets nothing and the whole party calls him ZERO. A week later a meteor
falls on the town, and Leo's power wakes up: a shield over everyone. But someone sent that meteor...

Runs inside build_scene.py (story "shots_module"), so every helper there (key, cam, Actor, PROPS, shot,
set_day, ...) is in scope. Own random generator, so the shared town stays as in episode 1.
"""
from mathutils import Matrix
R8 = random.Random(808)
EP_NIGHT = set()           # shots that set their own sky (red / dusk) instead of the plain day
EP_FLIP = set()
PX = -66.0                 # Leo's house and the party, on the north side of the main street


# ----------------------------------------------------------------------------- small helpers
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
        m.use_backface_culling = False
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


def heading(p, q):
    return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    used.add(a)


def sit(a, f, pos, facing, face, used):
    place(a, f, V(pos[0], pos[1], pos[2] - 1.75), facing, face, used)
    for h in a.hips.values():
        key_rot(h, f, (math.radians(-90), 0, 0))


def bob(a, f0, f1, amt, period):
    base = V(*a.root.location)
    a.bob(f0, f1, amt, period)
    key_loc(a.root, f1, base, "CONSTANT")


def run(a, f0, f1, p0, p1, period=8, arms=True, swing=45):
    d = V(*p1) - V(*p0)
    key_rot(a.root, f0, (0, 0, math.atan2(d.x, -d.y)))
    ease_move(a.root, "location", f0, f1, p0, p1, "LINEAR")
    key_loc(a.root, f1 + 1, p1)
    f, s = f0, 1
    while f <= f1:
        g = math.radians(swing) * s
        key_rot(a.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(a.hips["R"], f, (-g, 0, 0), "BEZIER")
        if arms:
            a.arms_pose(f, (-swing * s, 0, 0), (swing * s, 0, 0))
        f += period // 2
        s = -s


def laugh(a, f0, f1, point=True, period=8, seed=0):
    """Bent over laughing, one arm pointing."""
    rr = random.Random(seed)
    f = f0 + rr.randint(0, 3)
    s = 1
    while f <= f1:
        key_rot(a.neck, f, (math.radians(-12 if s > 0 else 4), 0, 0), "BEZIER")
        key_rot(a.torso, f, (math.radians(6 if s > 0 else 0), 0, 0), "BEZIER")
        f += period // 2
        s = -s
    key_rot(a.torso, f1 + 1, (0, 0, 0))
    if point:
        a.arms_pose(f0, (-30, 0, 20), (-92, 0, 0), "CONSTANT")
    else:
        a.arms_pose(f0, (-20, 0, 30), (-20, 0, -30), "CONSTANT")


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


# ----------------------------------------------------------------------------- skies
SKY_DAY = ("#dfe8f5", "#7cc4ff", 3.6, (1.0, 0.96, 0.88))
SKY_RED = ("#ff8a5c", "#c2381e", 2.6, (1.0, 0.52, 0.34))
SKY_DUSK = ("#ff9a6a", "#3b2a63", 1.7, (1.0, 0.58, 0.42))
FILL_D, FILL = point_light("CamFill8", (0, 0.6, 0), 0, (1.0, 0.8, 0.7), 1.5, CAM)


def sky(f, s, interp="CONSTANT", fill=0):
    key_rot(SUN, f, SUN_ROT)
    key(BGL.inputs["Color"], "default_value", f, (*hexc(s[0]), 1), interp)
    key(BG.inputs["Color"], "default_value", f, (*hexc(s[1]), 1), interp)
    key(sun_data, "energy", f, s[2], interp)
    key(sun_data, "color", f, s[3], interp)
    key(night_lamp_data, "energy", f, 0.0)
    key(MOON, "hide_render", f, True)
    key(FILL_D, "energy", f, fill, interp)


# ----------------------------------------------------------------------------- cast
LEO = Actor("Leo8", "red", "navy", hair="black", hair_style="spiky")
MIA = Actor("Mia", "orange", "black", skin="skin2", hair="brown", hair_style="long")
JAY = Actor("Jay", "teal", "navy", hair="yellow", hair_style="spiky")
HOOD = Actor("Hood", "black", "black", skin="black", faces=["neutral"])
KIDS = CROWD[1:15]
FLYER = CROWD[0]

# Leo's power: glowing hands, glowing eyes, a cyan light
CYAN = hexc("#5ff2ff")
GLOW_M, GLOW_B = emat("leo_glow", CYAN, 6.0)
LEO_GLOW = []
for side in ("L", "R"):
    LEO_GLOW.append(box(f"leo_glowhand{side}", (1.02, 1.02, 0.62), (0, 0, -1.75), GLOW_M, LEO.arms[side], 0.14))
LEO_EYES = [box(f"leo_eye{x}", (0.3, 0.05, 0.2), (x, -0.7, 0.8), GLOW_M, LEO.neck, 0.03) for x in (-0.3, 0.3)]
LEO_LIGHT_D, _ = point_light("LeoLight", (0, -1.6, 3.6), 0, CYAN, 1.0, LEO.root)


def leo_power(f, hands, eyes, light=0, interp="CONSTANT"):
    hide(LEO_GLOW, f, not hands)
    hide(LEO_EYES, f, not eyes)
    key(LEO_LIGHT_D, "energy", f, light, interp)


# Mia's fire: a flame on each hand
FIRE = [emat("fire_o", hexc("#ff5a14"), 7.0)[0], emat("fire_y", hexc("#ffb31f"), 9.0)[0],
        emat("fire_c", hexc("#fff2a8"), 12.0)[0]]
MIA_FIRE = []
for side in ("L", "R"):
    g = empty(f"mia_fire{side}", (0, 0, -2.05), MIA.arms[side])
    prim("sphere", f"mia_f{side}0", (0, 0, 0.05), (0.5, 0.5, 0.58), FIRE[0], g, sub=2, smooth=True)
    prim("sphere", f"mia_f{side}1", (0, -0.1, 0.0), (0.36, 0.36, 0.42), FIRE[1], g, sub=2, smooth=True)
    prim("sphere", f"mia_f{side}2", (0, -0.2, -0.05), (0.26, 0.26, 0.3), FIRE[2], g, sub=2, smooth=True)
    point_light(f"mia_fl{side}", (0, -0.4, 0), 220, (1.0, 0.55, 0.25), 0.4, g)
    MIA_FIRE.append(g)


def mia_fire(f, on, f1=None, grow=0):
    """Flames on (scale 1, flickering until f1) or off."""
    for k, g in enumerate(MIA_FIRE):
        if not on:
            key_scale(g, f, 0.01)
            hide(group_objs(g), f, True)
            continue
        hide(group_objs(g), f, False)
        if grow:
            key_scale(g, f, 0.01, "BEZIER")
        ff = f + grow
        rr = random.Random(f * 7 + k)
        while f1 and ff < f1:
            key_scale(g, ff, rr.uniform(0.85, 1.15), "BEZIER")
            ff += rr.choice((3, 4, 5))
        key_scale(g, (f1 or ff), 1.0)


# Jay's speed: light streaks behind him
STREAK_M, _ = emat("streak", hexc("#9ff7ff"), 5.0)
JAY_STREAK = empty("jay_streak", (0, 0, 0), JAY.root)
for k, (x, z, L) in enumerate(((-0.7, 1.0, 6), (0.7, 1.4, 7), (-1.1, 3.0, 8), (1.1, 3.2, 6.5), (0, 4.6, 7.5), (0.4, 2.2, 9))):
    box(f"jay_st{k}", (0.12, L, 0.12), (x, 1.2 + L / 2, z), STREAK_M, JAY_STREAK, 0.03)


def jay_streak(f, on):
    hide(group_objs(JAY_STREAK), f, not on)


# the flying kid's cape
CAPE = box("flyer_cape", (1.9, 0.14, 3.3), (0, 0.6, -0.35), C["red"], FLYER.torso, 0.06)

# the hooded stranger: hood, cape, red eyes, a small meteor over his hand
DARK = mat(hexc("#2a2433"), rough=0.71)
box("hood_top", (1.74, 1.74, 0.3), (0, 0.05, 1.42), DARK, HOOD.neck, 0.1)
for x in (-0.8, 0.8):
    box(f"hood_side{x}", (0.18, 1.74, 1.6), (x, 0.05, 0.62), DARK, HOOD.neck, 0.06)
box("hood_back", (1.74, 0.2, 1.6), (0, 0.82, 0.62), DARK, HOOD.neck, 0.06)
box("hood_cape", (2.3, 0.16, 3.4), (0, 0.62, -0.3), DARK, HOOD.torso, 0.06)
RED_M, RED_B = emat("hood_eye", hexc("#ff2020"), 14.0)
HOOD_EYES = [box(f"hood_eye{x}", (0.32, 0.05, 0.12), (x, -0.7, 0.78), RED_M, HOOD.neck, 0.03) for x in (-0.28, 0.28)]
HOOD_LIGHT_D, _ = point_light("HoodLight", (0, -1.4, 4.6), 0, (1.0, 0.15, 0.1), 0.6, HOOD.root)
ORB = empty("hood_orb", (0, -0.2, -2.6), HOOD.arms["R"])
ORB_M, _ = emat("orb_lava", hexc("#ff4a10"), 10.0)
prim("sphere", "orb_core", (0, 0, 0), (0.42, 0.42, 0.42), mat(hexc("#2a1a14"), rough=0.92), ORB, sub=2)
for k in range(6):
    a_, b_ = R8.uniform(0, math.tau), R8.uniform(-1, 1)
    prim("sphere", f"orb_lava{k}", (0.4 * math.cos(a_) * math.sqrt(1 - b_ * b_), 0.4 * math.sin(a_) * math.sqrt(1 - b_ * b_), 0.4 * b_),
         (0.13, 0.13, 0.13), ORB_M, ORB, sub=1)
prim("sphere", "orb_glow", (0, 0, 0), (0.6, 0.6, 0.6), emat("orb_glow", hexc("#ff6a20"), 4.0, 0.35)[0], ORB, sub=2, smooth=True)
ORB_LIGHT_D, _ = point_light("OrbLight", (0, -0.4, 0), 0, (1.0, 0.35, 0.15), 0.4, ORB)


def hood_state(f, eyes=False, orb=0.0, light=0):
    hide(HOOD_EYES, f, not eyes)
    hide(group_objs(ORB), f, orb <= 0.01)
    key_scale(ORB, f, max(0.01, orb))
    key(HOOD_LIGHT_D, "energy", f, light)
    key(ORB_LIGHT_D, "energy", f, 120 * orb)


# ----------------------------------------------------------------------------- props
def party_prop():
    p = prop("party")
    # banner between two poles
    for x in (-5.4, 5.4):
        prim("cyl", f"pt_pole{x}", (x, 2.3, 3.6), (0.12, 0.12, 7.2), C["white"], p, seg=8)
    box("pt_banner", (11.2, 0.2, 1.8), (0, 2.3, 6.4), mat(hexc("#ff6fb5"), rough=0.52), p, 0.08)
    text("pt_text", "HAPPY 10TH BIRTHDAY!", (0, 2.15, 6.4), 0.95, C["white"], p, extrude=0.05)
    # table + cake with ten candles
    box("pt_table", (4.4, 2.4, 0.25), (0, 0, 2.5), C["white"], p, 0.05)
    box("pt_cloth", (4.5, 2.5, 0.9), (0, 0, 2.1), mat(hexc("#7fd3ff"), rough=0.6), p, 0.05)
    for tx in (-1.9, 1.9):
        for ty in (-0.9, 0.9):
            box(f"pt_leg{tx}{ty}", (0.22, 0.22, 2.5), (tx, ty, 1.25), C["white"], p, 0.04)
    prim("cyl", "pt_plate", (0, 0, 2.68), (1.35, 1.35, 0.1), C["white"], p, seg=24)
    prim("cyl", "pt_cake1", (0, 0, 3.1), (1.15, 1.15, 0.8), mat(hexc("#ff9ccc"), rough=0.5), p, seg=24)
    prim("cyl", "pt_cake2", (0, 0, 3.75), (0.8, 0.8, 0.55), C["white"], p, seg=24)
    for k in range(10):
        a = k / 10 * math.tau
        box(f"pt_drop{k}", (0.22, 0.22, 0.35), (math.cos(a) * 1.12, math.sin(a) * 1.12, 3.4), C["white"], p, 0.1)
    flames = empty("pt_flames", (0, 0, 0), p)
    fm = emat("candle_flame", hexc("#ffb31f"), 10.0)[0]
    cols = [C["yellow"], C["blue"], C["lime"], C["red"], C["purple"]]
    for k in range(10):
        a = k / 10 * math.tau
        x, y = math.cos(a) * 0.55, math.sin(a) * 0.55
        prim("cyl", f"pt_candle{k}", (x, y, 4.3), (0.06, 0.06, 0.55), cols[k % 5], p, seg=8)
        prim("sphere", f"pt_flame{k}", (x, y, 4.7), (0.09, 0.09, 0.16), fm, flames, sub=1)
    point_light("pt_candlelight", (0, -0.6, 5.0), 60, (1.0, 0.7, 0.4), 0.5, flames)
    # balloons
    bc = ["red", "blue", "yellow", "pink", "lime", "purple"]
    for k, (x, y, z) in enumerate(((-5.4, 2.3, 7.6), (-4.8, 2.0, 8.4), (-5.9, 2.5, 8.9), (5.4, 2.3, 7.6), (4.9, 2.1, 8.6), (5.9, 2.4, 9.0))):
        prim("sphere", f"pt_bal{k}", (x, y, z), (0.6, 0.6, 0.75), C[bc[k]], p, sub=2, smooth=True)
    # smoke from the candles (moves on its own)
    sm = empty("pt_smoke", (0, 0, 4.9), p)
    for k in range(5):
        prim("sphere", f"pt_smk{k}", (R8.uniform(-0.3, 0.3), R8.uniform(-0.2, 0.2), k * 0.3), (0.07 + k * 0.025,) * 3,
             mat(hexc("#c8c8c8"), rough=0.9), sm, sub=1)
    return p, flames, sm


PARTY, FLAMES, SMOKE = party_prop()
PARTY_AT = V(PX, 10.2, 0)        # table centre; the banner is 2.3 behind it (y 12.5), in front of the house
LEO_AT = V(PX, 11.7, 0)


def party(f, used, candles=True, smoke=False, f1=None):
    key_loc(PARTY, f, PARTY_AT)
    used.add(PARTY)
    hide(group_objs(FLAMES), f, not candles)
    hide(group_objs(SMOKE), f, not smoke)
    key_loc(SMOKE, f, (0, 0, 4.9))
    if smoke and f1:
        key_loc(SMOKE, f1, (0.3, -0.2, 6.6), "LINEAR")
        key_loc(SMOKE, f, (0, 0, 4.9), "LINEAR")


def meteor_prop():
    p = prop("meteor")
    rock = mat(hexc("#3a2a24"), rough=0.93)
    lava, _ = emat("met_lava", hexc("#ff5a10"), 12.0)
    prim("sphere", "met_core", (0, 0, 0), (1, 1, 1), rock, p, sub=2)
    for k in range(14):
        a_, b_ = R8.uniform(0, math.tau), R8.uniform(-1, 1)
        r_ = math.sqrt(1 - b_ * b_)
        prim("sphere", f"met_bump{k}", (0.9 * r_ * math.cos(a_), 0.9 * r_ * math.sin(a_), 0.9 * b_), (0.32,) * 3,
             lava if k % 2 else rock, p, sub=1)
    prim("sphere", "met_glow", (0, 0, 0), (1.25, 1.25, 1.25), emat("met_glow", hexc("#ff7a2a"), 5.0, 0.4)[0], p, sub=2, smooth=True)
    tail = [emat("met_t0", hexc("#ff6a14"), 9.0, 0.85)[0], emat("met_t1", hexc("#ffb03a"), 7.0, 0.6)[0],
            emat("met_t2", hexc("#ffe49a"), 5.0, 0.35)[0]]
    for k in range(3):
        prim("cone", f"met_tail{k}", (0, 0, 2.6 + k * 0.8), (1.15 - k * 0.15, 1.15 - k * 0.15, 5.0 + k * 1.6),
             tail[k], p, seg=16, r2=0.05)
    return p


METEOR = meteor_prop()


def meteor(f, pos, scale, came_from, used, interp="CONSTANT"):
    """Meteor at pos; its tail points back toward came_from."""
    used.add(METEOR)
    d = (V(*came_from) - V(*pos)).normalized()
    key_loc(METEOR, f, pos, interp)
    key_rot(METEOR, f, tuple(d.to_track_quat("Z", "Y").to_euler()), interp)
    key_scale(METEOR, f, scale, interp)


def meteor_move(f0, f1, p0, p1, s0, s1, came_from, used):
    meteor(f0, p0, s0, came_from, used, "LINEAR")
    meteor(f1, p1, s1, came_from, used, "CONSTANT")


def shield_prop():
    p = prop("shield")
    wm, wb = emat("shield_wire", CYAN, 5.0)
    fm, fb = emat("shield_fill", hexc("#7ff6ff"), 0.9, 0.13)
    w = prim("sphere", "shield_wire", (0, 0, 0), (1, 1, 1), wm, p, sub=3)
    mod = w.modifiers.new("wire", "WIREFRAME")
    mod.thickness = 0.008
    mod.use_even_offset = True
    prim("sphere", "shield_fill", (0, 0, 0), (0.995, 0.995, 0.995), fm, p, sub=3, smooth=True)
    return p, wb, fb


SHIELD, SHIELD_WB, SHIELD_FB = shield_prop()
SHIELD_R = 46.0


def shield(f, r, used, center=None, interp="CONSTANT", glow=1.0):
    used.add(SHIELD)
    key_loc(SHIELD, f, center or V(PX, 0, 0), interp)
    key_scale(SHIELD, f, max(0.01, r), interp)
    key(SHIELD_WB.inputs["Emission Strength"], "default_value", f, 5.0 * glow, interp)
    key(SHIELD_FB.inputs["Alpha"], "default_value", f, 0.13 * glow, interp)


def blast_prop():
    p = prop("blast")
    cols = [emat("bl_0", hexc("#ff4a10"), 9.0)[0], emat("bl_1", hexc("#ff9a1f"), 10.0)[0],
            emat("bl_2", hexc("#fff0b0"), 14.0)[0]]
    balls = []
    for k in range(16):
        a_, b_ = R8.uniform(0, math.tau), R8.uniform(-0.1, 1)
        r_ = math.sqrt(max(0, 1 - b_ * b_))
        o = prim("sphere", f"bl_ball{k}", (r_ * math.cos(a_) * 0.9, r_ * math.sin(a_) * 0.9, b_ * 0.7),
                 (R8.uniform(0.45, 0.8),) * 3, cols[k % 3], p, sub=2, smooth=True)
        balls.append(o)
    deb = []
    rock = mat(hexc("#3a2a24"), rough=0.94)
    for k in range(14):
        o = box(f"bl_deb{k}", (0.25, 0.22, 0.2), (0, 0, 0), rock, p, 0.05)
        deb.append((o, V(R8.uniform(-1, 1), R8.uniform(-1, 1), R8.uniform(0.2, 1.2)).normalized() * R8.uniform(1.6, 2.6)))
    d, _ = point_light("bl_light", (0, 0, 0), 0, (1.0, 0.6, 0.3), 2.0, p)
    return p, balls, deb, d


BLAST, BLAST_BALLS, BLAST_DEB, BLAST_D = blast_prop()


def blast(f0, center, size, used, dur=26):
    used.add(BLAST)
    key_loc(BLAST, f0 - 1, PARK)
    key_loc(BLAST, f0, center)
    key_scale(BLAST, f0, 0.05)
    key_scale(BLAST, f0 + 6, size * 0.8, "BEZIER")
    key_scale(BLAST, f0, 0.05, "BEZIER")
    key_scale(BLAST, f0 + dur, size * 1.25, "LINEAR")
    for k, o in enumerate(BLAST_BALLS):
        hide([o], f0, False)
        hide([o], f0 + dur - (k % 4) * 3, True)
    for o, v in BLAST_DEB:
        key_loc(o, f0, (0, 0, 0), "LINEAR")
        key_loc(o, f0 + dur, v, "CONSTANT")
        hide([o], f0, False)
        hide([o], f0 + dur - 4, True)
    key(BLAST_D, "energy", f0, 0)
    key(BLAST_D, "energy", f0 + 2, 6e5, "LINEAR")
    key(BLAST_D, "energy", f0 + dur, 0, "LINEAR")


def fireball_prop():
    p = prop("fireball")
    prim("sphere", "fb_o", (0, 0, 0), (0.7, 0.7, 0.7), FIRE[0], p, sub=2, smooth=True)
    prim("sphere", "fb_y", (0, -0.1, 0), (0.5, 0.5, 0.5), FIRE[1], p, sub=2, smooth=True)
    prim("sphere", "fb_c", (0, -0.15, 0), (0.28, 0.28, 0.28), FIRE[2], p, sub=2, smooth=True)
    prim("cone", "fb_tail", (0, 0, -1.2), (0.6, 0.6, 2.2), FIRE[0], p, seg=12, r2=0.02, rot=(math.pi, 0, 0))
    point_light("fb_light", (0, 0, 0), 600, (1.0, 0.55, 0.25), 0.5, p)
    return p


FIREBALL = fireball_prop()


def sparks_prop():
    p = prop("sparks")
    m, _ = emat("spark", hexc("#a8fbff"), 8.0)
    for k in range(40):
        box(f"spk{k}", (0.16, 0.16, 0.16), (R8.uniform(-12, 12), R8.uniform(-6, 8), R8.uniform(0, 12)), m, p, 0.02,
            rot=(R8.uniform(0, 3), R8.uniform(0, 3), R8.uniform(0, 3)))
    return p


SPARKS = sparks_prop()


def puff_prop(name, rgb):
    p = prop(name)
    m = mat(hexc(rgb), rough=0.95)
    for k in range(7):
        a_ = k / 7 * math.tau
        prim("sphere", f"{name}{k}", (math.cos(a_) * 0.7, math.sin(a_) * 0.7, R8.uniform(-0.2, 0.4)), (0.55,) * 3, m, p, sub=1)
    return p


PUFF = puff_prop("puff8", "#e9e9e9")


def puff(f0, center, used, size=1.0, dur=14):
    used.add(PUFF)
    key_loc(PUFF, f0 - 1, PARK)
    key_loc(PUFF, f0, center)
    key_scale(PUFF, f0, 0.1 * size, "BEZIER")
    key_scale(PUFF, f0 + 5, 1.0 * size, "BEZIER")
    key_scale(PUFF, f0 + dur, 0.01, "CONSTANT")
    key_loc(PUFF, f0 + dur + 1, PARK)


# ----------------------------------------------------------------------------- per-shot state
def sc8(kind="day", fill=0):
    """Register a shot; set its sky, reset every effect at its first frame."""
    def deco(fn):
        def wrapped(f0, f1, used):
            if kind != "day":
                EP_NIGHT.add(fn.__name__)
                sky(f0, SKY_RED if kind == "red" else SKY_DUSK, fill=fill)
            else:
                key(FILL_D, "energy", f0, fill)
            exposure(f0, 0.0)
            leo_power(f0, False, False)
            mia_fire(f0, False)
            jay_streak(f0, False)
            hood_state(f0)
            hide([CAPE], f0, True)
            for a in ACTORS.values():
                key_rot(a.torso, f0, (0, 0, 0))
            fn(f0, f1, used)
        wrapped.__name__ = fn.__name__
        SHOTS[fn.__name__] = wrapped
        if kind != "day":
            EP_NIGHT.add(fn.__name__)
        return wrapped
    return deco


def party_cast(f, used, leo_face="grin", mia=True, jay=True, kids=KIDS, kid_face="smile"):
    party(f, used)
    place(LEO, f, LEO_AT, 0, leo_face, used)
    if mia:
        place(MIA, f, V(PX - 4.2, 9.6, 0), -35, "grin", used)
    if jay:
        place(JAY, f, V(PX + 4.2, 9.4, 0), 35, "grin", used)
    spots = [(-7.5, 11.0), (-8.2, 8.2), (-5.6, 7.6), (-2.6, 7.2), (2.6, 7.2), (5.6, 7.6), (8.2, 8.2), (7.5, 11.0),
             (-10.5, 9.6), (10.5, 9.6), (-9.6, 5.6), (9.6, 5.6), (-12.4, 7.4), (12.4, 7.4)]
    for a, (dx, dy) in zip(kids, spots):
        p = V(PX + dx, dy, 0 if dy > 7.4 else 0.27)
        place(a, f, p, heading(p, PARTY_AT), kid_face, used)


# ----------------------------------------------------------------------------- shots
@sc8()
def e8_hook_fly(f0, f1, used):
    party_cast(f0, used, mia=False, jay=False, kids=KIDS[:10])
    for a in KIDS[:10]:
        a.face(f0, "open")
        a.arms_pose(f0, (-150, 0, 0), (-150, 0, 0), "CONSTANT")
    LEO.arms_pose(f0, (-160, 0, 0), (-160, 0, 0), "CONSTANT")
    # the flying kid swoops over the party, toward the camera side
    used.add(FLYER)
    hide([CAPE], f0, False)
    FLYER.face(f0, "grin")
    key_rot(FLYER.root, f0, tuple(Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()))   # head first, belly down
    ease_move(FLYER.root, "location", f0, f1, V(PX - 9, 2.6, 7.6), V(PX + 9, 1.2, 9.2), "LINEAR")
    FLYER.arms_pose(f0, (-175, 0, 0), (-175, 0, 0), "CONSTANT")
    for h in FLYER.hips.values():
        key_rot(h, f0, (0, 0, 0))
    key_rot(FLYER.neck, f0, (math.radians(20), 0, 0))
    cam(f0, f1, V(PX - 1.0, -5.5, 2.6), V(PX - 5.2, 2.6, 7.4), V(PX + 3.0, -5.0, 2.8), V(PX + 10.8, 1.2, 9.0), lens=24, interp="LINEAR")


@sc8()
def e8_party_wide(f0, f1, used):
    party_cast(f0, used)
    for k, a in enumerate(KIDS):
        a.cheer(f0 + k % 3, f1, 10 + k % 3)
    LEO.cheer(f0, f1, 12)
    bob(LEO, f0, f1, 0.18, 12)
    cam(f0, f1, V(PX + 1.5, -5.5, 8.4), V(PX, 10.0, 3.6), V(PX + 0.5, -3.0, 7.6), V(PX, 10.0, 3.9), lens=24)


@sc8()
def e8_mia_fire(f0, f1, used):
    party_cast(f0, used, jay=False, kids=[])
    for k, a in enumerate(KIDS[4:7]):
        p = V(PX - 1.0 + k * 2.2, 9.8 + k * 0.4, 0)
        place(a, f0, p, heading(p, V(PX - 4.2, 7.0, 0)), "open", used)
    place(MIA, f0, V(PX - 4.2, 7.0, 0.27), 10, "grin", used)
    MIA.arms_pose(f0, (-60, 0, -12), (-60, 0, 12), "CONSTANT")
    MIA.arms_pose(f0 + 4, (-100, 0, -38), (-100, 0, 38), "BEZIER")
    mia_fire(f0 + 4, True, f1, grow=6)
    for a in KIDS[4:8]:
        a.face(f0 + 8, "shock")
    key_rot(MIA.neck, f0, (math.radians(10), 0, 0))
    cam(f0, f1, V(PX - 5.0, -0.6, 5.2), V(PX - 4.1, 7.0, 4.4), V(PX - 4.8, 0.4, 5.1), V(PX - 4.1, 7.0, 4.5), lens=32)


@sc8()
def e8_jay_speed(f0, f1, used):
    party_cast(f0, used, mia=False, jay=False, kids=KIDS[4:12])
    used.add(JAY)
    stop = f0 + 13
    run(JAY, f0, stop, V(PX - 46, 2.2, 0.07), V(PX + 0.5, 2.2, 0.07), period=4)
    jay_streak(f0, True)
    jay_streak(stop + 2, False)
    JAY.place(stop + 1, V(PX + 0.5, 2.2, 0.07), 10, "grin")
    JAY.arms_pose(stop + 1, (0, 0, -35), (0, 0, 35), "CONSTANT")
    key_rot(JAY.root, stop + 1, (0, 0, math.radians(10)))
    puff(stop, V(PX + 1.2, 3.2, 0.5), used, 1.0)
    for a in KIDS[4:12]:
        a.face(stop + 2, "shock")
    cam(f0, stop, V(PX - 4, -6.0, 3.0), V(PX - 14, 2.2, 3.0), V(PX + 1.0, -5.6, 3.2), V(PX + 0.5, 2.2, 3.2), lens=28, interp="LINEAR")
    cam(stop + 1, f1, V(PX + 1.0, -5.6, 3.2), V(PX + 0.5, 2.2, 3.2), V(PX + 0.8, -4.4, 3.4), V(PX + 0.5, 2.2, 3.5), lens=28)


@sc8()
def e8_leo_candles(f0, f1, used):
    party_cast(f0, used, kids=KIDS[:8])
    blow = f0 + 15
    LEO.face(f0, "grin")
    LEO.face(blow - 6, "open")
    key_rot(LEO.neck, blow - 6, (math.radians(16), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0, (0, 0, 0), "BEZIER")
    party(blow, used, candles=False, smoke=True, f1=f1)
    LEO.face(blow + 6, "smile")
    key_rot(LEO.neck, blow + 6, (0, 0, 0))
    cam(f0, f1, V(PX + 0.6, 5.6, 5.0), V(PX, 11.2, 4.4), V(PX + 0.4, 6.4, 4.9), V(PX, 11.2, 4.5), lens=30)


@sc8()
def e8_leo_hands(f0, f1, used):
    party_cast(f0, used, kids=KIDS[:10], kid_face="open")
    party(f0, used, candles=False)
    LEO.face(f0, "open")
    LEO.arms_pose(f0, (-100, 0, -12), (-100, 0, 12), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(22), 0, 0))
    bob(LEO, f0 + 6, f1 - 6, 0.06, 6)                 # trying hard: shaking a little
    cam(f0, f1, V(PX + 0.4, 5.8, 6.4), V(PX, 11.4, 4.3), V(PX + 0.3, 6.8, 6.3), V(PX, 11.4, 4.4), lens=30)


@sc8()
def e8_leo_nothing(f0, f1, used):
    party_cast(f0, used, leo_face="neutral", kid_face="shock")
    party(f0, used, candles=False)
    LEO.arms_pose(f0, (-60, 0, -20), (-60, 0, 20), "CONSTANT")
    puff(f0 + 10, V(PX, 9.8, 3.4), used, 0.35, 12)    # a tiny "pff"... and nothing
    LEO.face(f0 + 18, "sad")
    LEO.arms_pose(f0 + 18, (0, 0, 0), (0, 0, 0))
    for a in (MIA, JAY):
        a.face(f0 + 20, "smirk")
    cam(f0, f1, V(PX, 0.5, 4.6), V(PX, 10.5, 3.8), V(PX, 1.4, 4.5), V(PX, 10.5, 3.8), lens=24)


@sc8()
def e8_crowd_laugh(f0, f1, used):
    # Leo's view: everyone laughing at him
    party(f0, used, candles=False)
    spots = [(-1.4, 4.4), (1.6, 4.2), (-4.2, 5.2), (4.4, 5.0), (-7.0, 6.4), (7.2, 6.2), (0.2, 2.4), (-2.8, 2.0),
             (3.0, 2.0), (-5.8, 2.8), (6.0, 3.0)]
    cast = [MIA, JAY] + KIDS[:9]
    for k, (a, (dx, dy)) in enumerate(zip(cast, spots)):
        p = V(PX + dx, dy, 0 if dy > 7.4 else 0.27)
        place(a, f0, p, heading(p, LEO_AT) + R8.uniform(-8, 8), "grin", used)
        laugh(a, f0, f1, point=k % 3 != 2, period=8 + k % 3, seed=k)
    cam(f0, f1, V(PX, 8.9, 4.9), V(PX, 2.0, 3.9), V(PX, 8.6, 4.8), V(PX, 2.0, 4.0), lens=26)


@sc8()
def e8_leo_sad(f0, f1, used):
    party_cast(f0, used, leo_face="sad", kids=KIDS[:8], kid_face="grin")
    party(f0, used, candles=False)
    key_rot(LEO.neck, f0, (math.radians(20), 0, 0))
    for k, a in enumerate([MIA, JAY] + KIDS[:8]):
        laugh(a, f0, f1, point=k % 2 == 0, seed=k + 20)
    cam(f0, f1, V(PX + 0.4, 7.6, 7.0), V(PX, 11.7, 4.5), V(PX + 0.2, 8.4, 6.8), V(PX, 11.7, 4.5), lens=32)


@sc8()
def e8_zero_chant(f0, f1, used):
    c = V(PX, 1.8, 0.07)
    place(LEO, f0, c, 0, "sad", used)
    key_rot(LEO.neck, f0, (math.radians(26), 0, 0))
    ring = [MIA, JAY] + KIDS[:7]
    bt = next(b for b in T["beats"] if "e8_zero_chant" in b["shots"])
    beats = [frame(bt["words"][k]["start"]) for k in range(3)]
    for k, a in enumerate(ring):
        ang = k / len(ring) * math.tau + 0.3
        p = c + V(math.cos(ang) * 6.2, math.sin(ang) * 4.4, 0.0)
        p.z = 0.27 if abs(p.y) > 4.9 else 0.07
        place(a, f0, p, heading(p, c), "grin", used)
        a.arms_pose(f0, (-20, 0, 25), (-92, 0, 0), "CONSTANT")
        for b in beats:
            key_loc(a.root, b, p + V(0, 0, 0.45), "BEZIER")
            key_loc(a.root, b - 3, p, "BEZIER")
            key_loc(a.root, b + 5, p, "BEZIER")
            a.face(b, "open")
            a.face(b + 6, "grin")
    cam(f0, f1, V(PX + 1.5, -9.5, 10.5), V(PX, 2.2, 2.0), V(PX + 1.0, -8.0, 9.0), V(PX, 2.2, 2.4), lens=26)


@sc8()
def e8_town_calm(f0, f1, used):
    sit(LEO, f0, V(PX + 2, 5.2, 0.3), 0, "sad", used)
    LEO.arms_pose(f0, (-30, 0, 0), (-30, 0, 0), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(14), 0, 0))
    # life goes on with powers: Jay zipping by far away, Mia juggling fire
    used.add(JAY)
    run(JAY, f0, f0 + 16, V(PX - 60, -2.5, 0.07), V(PX + 60, -2.5, 0.07), period=4)
    jay_streak(f0, True)
    JAY.park(f0 + 17)
    place(MIA, f0, V(PX - 9, 7.0, 0.27), 30, "grin", used)
    MIA.arms_pose(f0, (-120, 0, -15), (-120, 0, 15), "CONSTANT")
    mia_fire(f0, True, f1)
    cam(f0, f1, V(PX + 8.5, -4.0, 2.8), V(PX + 1, 5.6, 2.0), V(PX + 7.0, -3.2, 2.9), V(PX + 1, 5.6, 2.1), lens=26)


@sc8("red", fill=200)
def e8_sky_red(f0, f1, used):
    sky(f0, SKY_DAY, "LINEAR")
    sky(f0 + 22, SKY_RED, "CONSTANT", fill=200)
    key(FILL_D, "energy", f0, 0, "LINEAR")
    sit(LEO, f0, V(PX + 2, 5.2, 0.3), 0, "sad", used)
    key_rot(LEO.neck, f0, (math.radians(10), 0, 0))
    key_rot(LEO.neck, f0 + 14, (math.radians(-28), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 8, (math.radians(10), 0, 0), "BEZIER")
    LEO.face(f0 + 14, "shock")
    for k, a in enumerate(KIDS[:5]):
        p = V(PX - 12 + k * 5, -6.4 if k % 2 else 6.4, 0.27)
        place(a, f0, p, 0, "smile", used)
        key_rot(a.neck, f0 + 14, (math.radians(-30), 0, 0), "BEZIER")
        a.face(f0 + 16, "shock")
    cam(f0, f1, V(PX - 6.0, 11.5, 1.5), V(PX + 8, -30, 22), V(PX - 5.5, 11.0, 1.4), V(PX + 8, -30, 26), lens=20)
    meteor_move(f0, f1, V(PX + 30, -260, 170), V(PX + 22, -230, 150), 6, 9, V(PX + 120, -420, 300), used)


@sc8("red", fill=200)
def e8_meteor_reveal(f0, f1, used):
    cam(f0, f1, V(PX + 4, 30, 26), V(PX, -80, 40), V(PX + 4, 28, 24), V(PX, -80, 46), lens=22)
    meteor_move(f0, f1, V(PX - 30, -230, 140), V(PX - 22, -190, 112), 22, 26, V(PX - 120, -420, 320), used)
    for k, a in enumerate(KIDS):
        p = V(PX - 20 + k * 3.1 + R8.uniform(-0.5, 0.5), R8.uniform(-4, 4), 0.07)
        place(a, f0, p, 180 + R8.uniform(-20, 20), "shock", used)
        key_rot(a.neck, f0, (math.radians(-30), 0, 0))


@sc8("red", fill=260)
def e8_crowd_run(f0, f1, used):
    cast = [MIA, JAY] + KIDS
    for k, a in enumerate(cast):
        y = R8.uniform(-4.2, 4.2)
        x0 = PX - 26 + R8.uniform(-8, 6)
        d = R8.uniform(16, 24)
        used.add(a)
        run(a, f0, f1, V(x0, y, 0.07), V(x0 + d, y + R8.uniform(-1, 1), 0.07), period=8)
        a.face(f0, "shock")
        a.arms_pose(f0, (-160, 0, -20), (-160, 0, 20), "CONSTANT") if k % 3 == 0 else None
    cam(f0, f1, V(PX + 10, -1.0, 3.2), V(PX - 12, -2.5, 6.5), V(PX + 9, -1.0, 3.0), V(PX - 12, -2.5, 7.5), lens=24)
    meteor_move(f0, f1, V(PX - 110, -38, 60), V(PX - 100, -34, 54), 14, 16, V(PX - 260, -90, 200), used)


@sc8("red", fill=260)
def e8_mia_blast(f0, f1, used):
    m = V(PX - 2, -1.0, 0.07)
    place(MIA, f0, m, 0, "angry" if "angry" in MIA.faces else "open", used)
    MIA.arms_pose(f0, (-120, 0, -10), (-120, 0, 10), "CONSTANT")
    mia_fire(f0, True, f0 + 6)
    throw = f0 + 7
    MIA.arms_pose(throw, (-170, 0, -5), (-170, 0, 5), "BEZIER")
    mia_fire(throw + 1, False)
    used.add(FIREBALL)
    key_loc(FIREBALL, throw - 1, PARK)
    src, dst = m + V(0, -0.6, 6.2), V(PX - 6, -95, 70)
    key_loc(FIREBALL, throw, src, "LINEAR")
    key_loc(FIREBALL, throw + 20, dst, "CONSTANT")
    key_rot(FIREBALL, throw, tuple((dst - src).normalized().to_track_quat("Z", "Y").to_euler()))
    key_scale(FIREBALL, throw, 1.0, "LINEAR")
    key_scale(FIREBALL, throw + 20, 1.6, "CONSTANT")
    key_loc(FIREBALL, throw + 21, PARK)
    puff(throw + 21, dst, used, 1.5, 10)              # ...a tiny puff against the meteor
    MIA.face(throw + 26, "shock")
    MIA.arms_pose(throw + 26, (-40, 0, -20), (-40, 0, 20))
    cam(f0, f1, V(PX - 0.2, 5.0, 2.1), V(PX - 3, -30, 22), V(PX + 0.2, 6.5, 1.8), V(PX - 3.5, -30, 26), lens=22)
    meteor_move(f0, f1, V(PX - 8, -130, 95), V(PX - 7, -118, 86), 18, 20, V(PX - 60, -320, 260), used)


@sc8("red", fill=260)
def e8_jay_run(f0, f1, used):
    used.add(JAY)
    run(JAY, f0, f1, V(PX - 34, 1.0, 0.07), V(PX + 34, 1.0, 0.07), period=4)
    jay_streak(f0, True)
    JAY.face(f0, "shock")
    key_rot(JAY.neck, f0, (0, 0, math.radians(-50)))          # looking back over his shoulder
    cam(f0, f1, V(PX - 36, -8.5, 3.0), V(PX - 32, 1.0, 3.6), V(PX + 32, -8.5, 3.0), V(PX + 36, 1.0, 3.6), lens=26, interp="LINEAR")
    meteor_move(f0, f1, V(PX - 40, 150, 72), V(PX + 44, 120, 56), 18, 26, V(PX - 200, 300, 220), used)


@sc8("red", fill=300)
def e8_leo_stand(f0, f1, used):
    place(LEO, f0, V(PX, 0.0, 0.07), 0, "neutral", used)
    key_rot(LEO.neck, f0, (math.radians(-14), 0, 0))
    cast = KIDS[:10]
    for k, a in enumerate(cast):
        x = PX + (-1 if k % 2 else 1) * R8.uniform(3.0, 6.0)
        used.add(a)
        y0 = -34 + R8.uniform(0, 12)
        run(a, f0, f1, V(x, y0, 0.07), V(x + R8.uniform(-1, 1), y0 + 26, 0.07), period=8)
        a.face(f0, "shock")
    cam(f0, f1, V(PX + 1.2, 8.5, 2.0), V(PX, -30, 16), V(PX + 0.8, 6.0, 2.4), V(PX, -30, 18), lens=24)
    meteor_move(f0, f1, V(PX - 8, -120, 78), V(PX - 6, -100, 66), 28, 32, V(PX - 50, -300, 240), used)


@sc8("red", fill=360)
def e8_leo_eyes(f0, f1, used):
    place(LEO, f0, V(PX, 0.0, 0.07), 0, "neutral", used)
    LEO.face(f0 + 16, "sleep")
    leo_power(f0 + 30, True, False, 0)
    key(LEO_LIGHT_D, "energy", f0 + 30, 0, "LINEAR")
    key(LEO_LIGHT_D, "energy", f1, 400, "CONSTANT")
    shake(f0 + 30, f1, V(PX + 0.1, -3.2, 4.75), 0.05, V(PX, 0.0, 4.7), 0.03)
    cam(f0, f0 + 29, V(PX + 0.3, -4.6, 4.8), V(PX, 0.0, 4.7), V(PX + 0.1, -3.2, 4.75), V(PX, 0.0, 4.7), lens=34)


@sc8("red", fill=200)
def e8_shield_burst(f0, f1, used):
    place(LEO, f0, V(PX, 0.0, 0.07), 0, "shock", used)
    LEO.arms_pose(f0, (-100, 0, -50), (-100, 0, 50), "CONSTANT")
    LEO.arms_pose(f0 + 4, (-160, 0, -40), (-160, 0, 40), "BEZIER")
    leo_power(f0, True, True, 900)
    shield(f0, 1.0, used, interp="BEZIER", glow=2.0)
    shield(f0 + 24, SHIELD_R, used, interp="CONSTANT")
    exposure(f0, 1.2, "LINEAR")
    exposure(f0 + 8, 0.0, "CONSTANT")
    cam(f0, f1, V(PX + 9.0, -4.5, 2.6), V(PX, 0, 5.5), V(PX + 22, -5.0, 4.5), V(PX, 0, 11), lens=22)
    meteor_move(f0, f1, V(PX - 30, -170, 150), V(PX - 22, -120, 115), 18, 20, V(PX - 90, -340, 330), used)
    for k, a in enumerate(KIDS[:8]):
        p = V(PX - 16 + k * 4.5, 6.4, 0.27)
        place(a, f0, p, heading(p, V(PX, 0, 0)), "shock", used)


@sc8("red", fill=200)
def e8_meteor_hit(f0, f1, used):
    hit = f0 + 9
    shield(f0, SHIELD_R, used)
    meteor_move(f0, hit, V(PX - 34, -88, 120), V(PX - 14, -20, 46), 14, 14, V(PX - 90, -300, 330), used)
    key_loc(METEOR, hit + 1, PARK)
    blast(hit, V(PX - 14, -20, 46), 18, used, 26)
    exposure(hit, 2.4, "LINEAR")
    exposure(hit + 7, 0.0, "CONSTANT")
    shake(hit, hit + 14, V(PX + 72, -118, 30), 0.8, V(PX, 0, 26), 0.5)
    cam(f0, hit - 1, V(PX + 74, -120, 30), V(PX, 0, 26), V(PX + 72, -118, 30), V(PX, 0, 26), lens=24)
    cam(hit + 15, f1, V(PX + 72, -118, 30), V(PX, 0, 26), V(PX + 68, -112, 28), V(PX, 0, 24), lens=24)
    # the sky clears; the shield fades
    sky(hit + 14, SKY_RED, "LINEAR", fill=200)
    sky(f1 - 2, SKY_DAY, "CONSTANT", fill=0)
    shield(hit + 14, SHIELD_R, used, interp="LINEAR")
    shield(f1, SHIELD_R, used, glow=0.35)
    place(LEO, f0, V(PX, 0.0, 0.07), 0, "shock", used)
    LEO.arms_pose(f0, (-160, 0, -40), (-160, 0, 40), "CONSTANT")
    leo_power(f0, True, True, 900)


@sc8(fill=0)
def e8_crowd_cheer(f0, f1, used):
    cast = [MIA, JAY] + KIDS
    for k, a in enumerate(cast):
        row, col = divmod(k, 6)
        p = V(PX - 7.5 + col * 3.0 + R8.uniform(-0.4, 0.4), 1.0 - row * 2.4, 0.07)
        place(a, f0, p, R8.uniform(-12, 12), "shock" if k < 2 else "grin", used)
        if k >= 2:
            a.cheer(f0 + k % 4, f1, 10 + k % 3)
    MIA.face(f0 + 22, "smile")
    JAY.face(f0 + 22, "smile")
    used.add(SPARKS)
    key_loc(SPARKS, f0, V(PX, -4, 8), "LINEAR")
    key_loc(SPARKS, f1, V(PX, -4, 2), "CONSTANT")
    cam(f0, f1, V(PX + 1.0, -11.0, 5.2), V(PX, -2.5, 3.8), V(PX + 0.5, -9.5, 4.8), V(PX, -2.5, 3.8), lens=24)


@sc8(fill=0)
def e8_leo_glow(f0, f1, used):
    place(LEO, f0, V(PX, 0.0, 0.07), 0, "shock", used)
    LEO.arms_pose(f0, (-72, 0, -18), (-72, 0, 18), "CONSTANT")
    key_rot(LEO.neck, f0, (math.radians(24), 0, 0))
    leo_power(f0, True, False, 500)
    LEO.face(f0 + 16, "grin")
    key_rot(LEO.neck, f0 + 22, (math.radians(4), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 12, (math.radians(24), 0, 0), "BEZIER")
    cam(f0, f1, V(PX + 1.2, -4.2, 4.0), V(PX, 0, 3.9), V(PX + 0.9, -3.4, 4.3), V(PX, 0, 4.2), lens=30)
    for k, a in enumerate(KIDS[:6]):
        p = V(PX - 6 + k * 2.4, 4.6 + (k % 2) * 1.2, 0.27)
        place(a, f0, p, heading(p, V(PX, 0, 0)), "grin", used)
        a.cheer(f0 + k % 3, f1, 11)


ROOF_X, ROOF_Y = -44.0, 18.0        # the stranger stands on the ridge of the light-blue house
ROOF_Z = 8.0 * 1.55
HOOD_AT = V(ROOF_X, ROOF_Y, ROOF_Z)
HOOD_FACE = heading(HOOD_AT, V(PX, 0, 0))


@sc8("dusk", fill=150)
def e8_villain_roof(f0, f1, used):
    place(HOOD, f0, HOOD_AT, HOOD_FACE, "neutral", used)
    hide(list(HOOD.faces.values()), f0, True)
    for k, a in enumerate(KIDS[:8]):
        p = V(PX - 6 + k * 1.8, -1.0 - (k % 2) * 1.5, 0.07)
        place(a, f0, p, 0, "grin", used)
        a.cheer(f0 + k % 3, f1, 11)
    place(LEO, f0, V(PX, 1.2, 0.07), 0, "grin", used)
    LEO.cheer(f0, f1, 12)
    fw = V(math.sin(math.radians(HOOD_FACE)), -math.cos(math.radians(HOOD_FACE)), 0)
    back = HOOD_AT - fw * 7.5 + V(2.0, 0, 8.0)
    back2 = HOOD_AT - fw * 5.5 + V(1.5, 0, 7.0)
    cam(f0, f1, back, V(PX + 4, 0, 0.0), back2, V(PX + 2, 0, 1.0), lens=24)


@sc8("dusk", fill=60)
def e8_villain_eyes(f0, f1, used):
    place(HOOD, f0, HOOD_AT, HOOD_FACE, "neutral", used)
    hide(list(HOOD.faces.values()), f0, True)
    hood_state(f0)
    hood_state(f0 + 8, eyes=True, light=0)
    key(HOOD_LIGHT_D, "energy", f0 + 8, 0, "LINEAR")
    key(HOOD_LIGHT_D, "energy", f0 + 12, 260, "CONSTANT")
    HOOD.arms_pose(f0 + 14, (0, 0, 0), (-95, 0, 18), "BEZIER")
    HOOD.arms_pose(f0, (0, 0, 0), (0, 0, 0), "BEZIER")
    hood_state(f0 + 18, eyes=True, orb=0.05, light=260)
    key_scale(ORB, f0 + 18, 0.05, "BEZIER")
    key_scale(ORB, f1, 1.0, "CONSTANT")
    key(ORB_LIGHT_D, "energy", f0 + 18, 10, "LINEAR")
    key(ORB_LIGHT_D, "energy", f1, 160, "CONSTANT")
    fw = V(math.sin(math.radians(HOOD_FACE)), -math.cos(math.radians(HOOD_FACE)), 0)
    head = HOOD_AT + V(0, 0, 4.6)
    cam(f0, f1, head + fw * 4.4 + V(0.3, 0, -0.5), head + V(0, 0, -0.2), head + fw * 3.6 + V(0.2, 0, -0.4), head + V(0, 0, -0.3), lens=30)


@sc8("dusk", fill=60)
def e8_end(f0, f1, used):
    place(HOOD, f0, HOOD_AT, HOOD_FACE, "neutral", used)
    hide(list(HOOD.faces.values()), f0, True)
    HOOD.arms_pose(f0, (0, 0, 0), (-95, 0, 18), "CONSTANT")
    hood_state(f0, eyes=True, orb=1.0, light=260)
    rr = random.Random(5)
    for f in range(f0, f1, 4):
        key_scale(ORB, f, rr.uniform(0.95, 1.12), "BEZIER")
    fw = V(math.sin(math.radians(HOOD_FACE)), -math.cos(math.radians(HOOD_FACE)), 0)
    head = HOOD_AT + V(0, 0, 4.6)
    cam(f0, f1, head + fw * 3.6 + V(0.2, 0, -0.4), head + V(0, 0, -0.6), head + fw * 7.5 + V(1.5, 0, -1.5), head + V(0, 0, -1.2), lens=30)


# ----------------------------------------------------------------------------- start state
def EP_INIT():
    sky(1, SKY_DAY)
    exposure(1, 0.0)
    leo_power(1, False, False)
    mia_fire(1, False)
    jay_streak(1, False)
    hood_state(1)
    hide([CAPE], 1, True)
    hide(list(HOOD.faces.values()), 1, True)
    hide(group_objs(SMOKE), 1, True)
    shield(1, 0.01, set())
    key_loc(SHIELD, 1, PARK)
