"""Episode 12, "Never Do This": the everyday-disaster format. Frame one is the payoff: Leo throws water on a
burning pan and a fireball hits the ceiling. Ten minutes earlier he was making fries for his mom's birthday,
left the oil on high and went to the couch. Then a cutaway shows why water makes it worse (it sinks, flashes
to steam, steam takes up about 1,600 times the space and throws the burning oil up), and the right way: heat
off, slide a lid on.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
R12 = random.Random(1212)
EP_NIGHT = set()
EP_FLIP = set()
KT = V(0.0, 160.0, 0.0)                   # the kitchen (and living room), built in an empty field
XL = V(90.0, 160.0, 0.0)                  # the cutaway of the pan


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


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


def word_f(shot, k):
    b = next(b for b in T["beats"] if shot in b["shots"])
    return frame(b["words"][k]["start"])


def pop(o, f, s1=1.0):
    ghide(o, f, False)
    key_scale(o, f, 0.1, "BEZIER")
    key_scale(o, f + 5, s1 * 1.2, "BEZIER")
    key_scale(o, f + 9, s1, "CONSTANT")


# ----------------------------------------------------------------------------- fire
FIREM = [emat("f12_o", hexc("#ff5a14"), 4.0), emat("f12_y", hexc("#ff9a1f"), 4.5), emat("f12_c", hexc("#ffd66a"), 5.5)]
FBM = [emat("fb12_r", hexc("#ff3a10"), 2.6), emat("fb12_o", hexc("#ff7a14"), 3.0), emat("fb12_y", hexc("#ffb02a"), 3.4)]
SMOKE_M = emat("smoke12", hexc("#3a3a40"), 0.0, 0.6, rough=1.0)
WISP_M = emat("wisp12", hexc("#c9c9cf"), 0.3, 0.45, rough=1.0)


def flame(name, loc, s, parent):
    g = empty(name, loc, parent)
    for k, (m, sc, dz) in enumerate(((FIREM[0], 1.0, 0.0), (FIREM[1], 0.72, -0.1), (FIREM[2], 0.42, -0.2))):
        prim("cone", f"{name}_{k}", (0, -0.1 * k, 0.55 * s + dz * s), (0.8 * s * sc, 0.8 * s * sc, 1.9 * s * sc), m, g, seg=10, r2=0.05)
        prim("sphere", f"{name}_b{k}", (0, -0.1 * k, dz * s), (0.8 * s * sc,) * 3, m, g, sub=1, smooth=True)
    return g


def flicker(f0, f1, groups, lights=(), base=0.0, amp=(0.8, 1.2), s=1.0):
    rr = random.Random(f0 * 7 + len(groups))
    f = f0
    while f <= f1:
        for g in groups:
            key_scale(g, f, s * rr.uniform(*amp), "LINEAR")
        for d in lights:
            key(d, "energy", f, base * rr.uniform(0.7, 1.25), "LINEAR")
        f += 3


# ----------------------------------------------------------------------------- the kitchen
WALLK = mat(hexc("#f3e6c8"), rough=0.86)
TILE = mat(hexc("#e9f1f4"), rough=0.5)
CAB_M = mat(hexc("#6fa8dc"), rough=0.6)
TOP_M = mat(hexc("#f5f5f2"), rough=0.35)
STEEL = mat(hexc("#b8bec6"), rough=0.25)
DARKM = mat(hexc("#26282d"), rough=0.5)
box("kt_floor", (34, 15, 0.2), KT + V(0, 0, 0.1), mat(hexc("#c79a6a"), rough=0.78), bevel=0)
box("kt_back", (34, 0.4, 12), KT + V(0, 7.2, 6), WALLK, bevel=0)
box("kt_tiles", (20, 0.2, 3.6), KT + V(-1, 6.95, 4.9), TILE, bevel=0)
box("kt_right", (0.4, 15, 12), KT + V(17, 0, 6), WALLK, bevel=0)
box("kt_left_a", (0.4, 9.5, 12), KT + V(-17, 2.75, 6), WALLK, bevel=0)
box("kt_left_b", (0.4, 2.0, 12), KT + V(-17, -6.5, 6), WALLK, bevel=0)
box("kt_left_t", (0.4, 3.5, 3.6), KT + V(-17, -3.75, 10.2), WALLK, bevel=0)
DOOR = empty("kt_door_hinge", KT + V(-17, -5.5, 0))
box("kt_door", (0.2, 3.4, 8.4), (0, 1.7, 4.2), C["darkwood"], DOOR, 0.05)
box("kt_ceil", (34.4, 15.4, 0.3), KT + V(0, 0, 12.1), C["white"], bevel=0)
box("kt_counter", (18, 2.8, 2.8), KT + V(-1, 5.6, 1.4), CAB_M, bevel=0.08)
box("kt_top", (18.4, 3.0, 0.25), KT + V(-1, 5.6, 2.9), TOP_M, bevel=0.04)
for k, x in enumerate(range(-9, 8, 3)):
    box(f"kt_cabline{k}", (0.08, 0.06, 2.4), KT + V(x + 0.5, 4.18, 1.4), mat(hexc("#4d84b8"), rough=0.6), bevel=0)
box("kt_upper", (18, 1.6, 2.8), KT + V(-1, 6.3, 8.6), CAB_M, bevel=0.08)
box("kt_hood", (3.6, 2.4, 1.2), KT + V(-2, 5.9, 7.0), STEEL, bevel=0.1)
box("kt_fridge", (3.2, 2.8, 8.4), KT + V(10.6, 5.6, 4.2), mat(hexc("#f0f2f4"), rough=0.3), bevel=0.25)
box("kt_fridge_h", (0.2, 0.3, 2.4), KT + V(9.4, 4.1, 5.4), STEEL, bevel=0.05)
box("kt_window", (4.6, 0.2, 3.2), KT + V(4, 7.0, 5.4), emat("kt_win", hexc("#bfe6ff"), 1.6), bevel=0.05)
box("kt_sink", (2.6, 1.8, 0.3), KT + V(4, 5.5, 2.95), DARKM, bevel=0.1)
FAUCET = KT + V(4, 6.5, 3.0)
prim("cyl", "kt_faucet_s", FAUCET + V(0, 0, 0.8), (0.14, 0.14, 1.6), STEEL, None, seg=12)
box("kt_faucet_a", (0.25, 1.1, 0.25), FAUCET + V(0, -0.45, 1.6), STEEL, None, 0.08)
STREAM = prim("cyl", "kt_stream", FAUCET + V(0, -0.95, 0.85), (0.08, 0.08, 1.3), emat("kt_stream_m", hexc("#7fc3ff"), 1.0, 0.75), None, seg=8)
# the stove
STOVE = KT + V(-2, 5.5, 3.02)
box("kt_stovetop", (3.6, 2.6, 0.08), STOVE + V(0, 0, 0.02), DARKM, None, 0.02)
for k, (x, y) in enumerate(((-0.9, -0.55), (0.9, -0.55), (-0.9, 0.6), (0.9, 0.6))):
    prim("cyl", f"kt_burner{k}", STOVE + V(x, y, 0.08), (0.55, 0.55, 0.05), mat(hexc("#111214"), rough=0.4), None, seg=20)
PAN = STOVE + V(-0.9, -0.55, 0.1)
BURN_GLOW = prim("cyl", "kt_burn_glow", PAN + V(0, 0, 0.01), (0.6, 0.6, 0.04), emat("burn_glow_m", hexc("#ff3a1a"), 6.0), None, seg=20)
prim("cyl", "kt_pan", PAN + V(0, 0, 0.22), (1.25, 1.25, 0.4), mat(hexc("#2c2e33"), rough=0.35), None, seg=32)
OILD = prim("cyl", "kt_oil", PAN + V(0, 0, 0.4), (1.12, 1.12, 0.06), mat(hexc("#e0a526"), rough=0.1), None, seg=32)
box("kt_handle", (0.24, 2.0, 0.16), PAN + V(0, -2.2, 0.3), C["black"], None, 0.06)
KNOB_AT = KT + V(-2.9, 4.15, 2.2)
KNOB = empty("kt_knob", KNOB_AT)
prim("cyl", "kt_knob_b", (0, 0, 0), (0.42, 0.42, 0.25), C["black"], KNOB, rot=(math.radians(90), 0, 0), seg=20)
box("kt_knob_p", (0.08, 0.1, 0.32), (0, -0.14, 0.2), C["white"], KNOB, 0.0)
text("kt_knob_off", "OFF", KNOB_AT + V(0, -0.05, 0.75), 0.24, C["black"], None, extrude=0.01)
text("kt_knob_hi", "HIGH", KNOB_AT + V(0.72, -0.05, -0.3), 0.24, C["red"], None, extrude=0.01)
box("kt_knob_plate", (1.9, 0.05, 1.7), KNOB_AT + V(0.2, 0.06, 0.1), C["white"], None, 0.05)
# birthday prep
box("kt_board", (2.4, 1.6, 0.15), KT + V(-6.5, 5.4, 3.1), C["wood"], None, 0.05)
for k in range(9):
    box(f"kt_fry{k}", (0.16, 1.1, 0.16), KT + V(-7.3 + k * 0.2, 5.4 + R12.uniform(-0.2, 0.2), 3.25), C["yellow"], None, 0.03,
        rot=(0, 0, R12.uniform(-0.3, 0.3)))
for k, (x, c_) in enumerate(((-5.0, "brown"), (-4.4, "brown"))):
    prim("sphere", f"kt_potato{k}", KT + V(x, 5.8, 3.35), (0.4, 0.3, 0.3), C[c_], None, sub=2, smooth=True)
text("kt_banner", "HAPPY BIRTHDAY MOM!", KT + V(-1, 6.9, 10.8), 1.05, C["red"], None, extrude=0.05)
for k in range(9):
    prim("cone", f"kt_flag{k}", KT + V(-8.5 + k * 1.9, 6.9, 11.6), (0.45, 0.1, 0.5), C[("yellow", "blue", "pink")[k % 3]], None,
         rot=(math.radians(180), 0, 0), seg=3)
# living room side
box("kt_couch", (6.4, 2.8, 1.6), KT + V(-11, -1.0, 0.9), mat(hexc("#7a4fd6"), rough=0.75), None, 0.3)
box("kt_couch_back", (6.4, 0.9, 2.6), KT + V(-11, 0.6, 2.2), mat(hexc("#6a42c2"), rough=0.75), None, 0.3)
for x in (-14.0, -8.0):
    box(f"kt_couch_arm{x}", (0.8, 2.8, 2.2), KT + V(x, -1.0, 1.2), mat(hexc("#6a42c2"), rough=0.75), None, 0.25)
box("kt_rug", (9, 6, 0.06), KT + V(-11, -3.0, 0.23), mat(hexc("#e8b86b"), rough=0.9), None, 0.0)
KT_LIGHT, _ = point_light("kt_light", KT + V(-2, -2, 10.5), 1200, (1.0, 0.95, 0.88), 3.0)
FIRE_D, FIRE_O = point_light("kt_fire_light", PAN + V(0, -1.2, 1.5), 0, (1.0, 0.5, 0.2), 1.0)
SCORCH = prim("cyl", "kt_scorch", KT + V(-2.6, 4.8, 11.92), (5.0, 3.8, 0.05), mat(hexc("#1a1715"), rough=1.0), None, seg=24)
SCORCH2 = box("kt_scorch_c", (5.0, 0.1, 2.0), KT + V(-2.4, 5.45, 9.2), mat(hexc("#24201d"), rough=1.0), None, 0.3)

# fire on the pan, the fireball, smoke
PAN_FIRE = empty("pan_fire", PAN + V(0, 0, 0.45))
PF = [flame(f"pf{k}", (x, y, 0), s, PAN_FIRE) for k, (x, y, s) in enumerate(((0, 0, 0.9), (-0.55, 0.3, 0.6), (0.55, 0.2, 0.65), (0.2, -0.5, 0.55), (-0.4, -0.4, 0.5)))]
FIREBALL = empty("fireball", PAN + V(0, 0, 0.4))
FBS = []
for k in range(34):
    t = k / 33
    z = t * 7.8
    r = 0.9 + 2.6 * t ** 2
    a_ = R12.uniform(0, math.tau)
    rad = R12.uniform(0, r)
    FBS.append(prim("sphere", f"fb{k}", (math.cos(a_) * rad, math.sin(a_) * rad * 0.7, z), (R12.uniform(1.0, 1.9) * (0.7 + t),) * 3,
                    FBM[k % 3], FIREBALL, sub=2, smooth=True))
for k in range(14):
    a_ = k * math.tau / 14
    FBS.append(prim("sphere", f"fbc{k}", (math.cos(a_) * 4.4, math.sin(a_) * 3.0, 8.2), (1.8, 1.8, 1.1), FBM[k % 2], FIREBALL, sub=2, smooth=True))
FB_SMOKE = empty("fb_smoke", PAN + V(0, 0, 0))
for k in range(18):
    prim("sphere", f"fbs{k}", (R12.uniform(-5, 4), R12.uniform(-3, 1.5), R12.uniform(8.6, 10.8)), (R12.uniform(1.2, 2.2),) * 3, SMOKE_M, FB_SMOKE, sub=2, smooth=True)
WISPS = empty("pan_wisps", PAN + V(0, 0, 0.5))
WISP_L = [prim("sphere", f"wisp{k}", (R12.uniform(-0.6, 0.6), R12.uniform(-0.4, 0.4), 0), (0.45,) * 3, WISP_M, WISPS, sub=2, smooth=True) for k in range(10)]
WATER_M = emat("water12", hexc("#5fb7ff"), 1.2, 0.85)
DROPS = [prim("sphere", f"drop{k}", PARK, (0.28, 0.28, 0.28), WATER_M, None, sub=2, smooth=True) for k in range(9)]


def wisps(f0, f1, dense=1.0):
    ghide(WISPS, f0, False)
    for k, o in enumerate(WISP_L):
        per = 30
        st = f0 - (k * per // len(WISP_L))
        x, y = R12.uniform(-0.6, 0.6), R12.uniform(-0.4, 0.4)
        f = st
        while f < f1:
            key_loc(o, max(f, f0), V(x, y, 0.2 + 5.0 * (max(f, f0) - f) / per), "LINEAR")
            key_scale(o, max(f, f0), 0.3 * dense + 0.9 * dense * (max(f, f0) - f) / per, "LINEAR")
            key_loc(o, f + per - 1, V(x + 0.6, y, 5.2), "CONSTANT")
            key_scale(o, f + per - 1, 1.2 * dense, "CONSTANT")
            f += per


def fireball(f0, f1, fb):
    ghide(FIREBALL, fb, False)
    key_scale(FIREBALL, fb, 0.05, "BEZIER")
    key_scale(FIREBALL, fb + 7, 1.1, "BEZIER")
    key_scale(FIREBALL, fb + 12, 1.0, "LINEAR")
    flicker(fb + 13, f1, [FIREBALL], [FIRE_D], 6000, (0.92, 1.05), 1.0)
    key(FIRE_D, "energy", fb, 12000)
    ghide(FB_SMOKE, fb + 14, False)
    key_scale(FB_SMOKE, fb + 14, 0.3, "BEZIER")
    key_scale(FB_SMOKE, f1, 1.1, "CONSTANT")
    hide([SCORCH, SCORCH2], fb + 10, False)
    exposure(fb, 0.9)
    exposure(fb + 8, -0.2, "BEZIER")


def water_throw(f0, f1, src, dst, arc=1.4):
    for k, o in enumerate(DROPS):
        d = k * 0.6
        a = src + V(R12.uniform(-0.2, 0.2), R12.uniform(-0.2, 0.2), R12.uniform(-0.1, 0.2))
        b = dst + V(R12.uniform(-0.5, 0.5), R12.uniform(-0.4, 0.4), 0.3)
        n = 6
        for j in range(n + 1):
            t = j / n
            p = a + (b - a) * t + V(0, 0, arc * 4 * t * (1 - t))
            key_loc(o, int(f0 + d + t * (f1 - f0)), p, "LINEAR")
        key_loc(o, int(f1 + d) + 1, PARK)


# ----------------------------------------------------------------------------- props in hands and on the counter
LEO = Actor("Leo12", "red", "navy", hair="black", hair_style="spiky")
box("leo12_apron", (1.7, 0.08, 2.5), (0, -0.54, 2.8), C["pink"], LEO.root, 0.06)
MOM = Actor("Mom12", "purple", "navy", hair="brown", hair_style="long")
BAG = empty("mom_bag", (0, -0.3, -1.9), MOM.arms["L"])
box("mom_bag_b", (1.0, 0.7, 1.2), (0, 0, -0.5), mat(hexc("#c9a46b"), rough=0.8), BAG, 0.05)
prim("sphere", "mom_bag_g", (0.2, 0, 0.2), (0.3, 0.3, 0.3), C["green"], BAG, sub=1)
SOOT = empty("leo_soot", (0, 0, 0), LEO.neck)
SOOT_M = emat("soot_m", hexc("#151515"), 0.0, 0.75, rough=1.0)
for k, (x, z, w, h) in enumerate(((-0.35, 0.95, 0.5, 0.3), (0.38, 0.55, 0.42, 0.34), (0.05, 0.25, 0.6, 0.22), (-0.5, 0.45, 0.25, 0.3))):
    box(f"soot{k}", (w, 0.04, h), (x, -0.69, z), SOOT_M, SOOT, 0.08)
box("soot_top", (1.46, 1.46, 0.2), (0, 0.06, 1.62), mat(hexc("#2a2a2a"), rough=1.0), SOOT, 0.08)
HAIRSMOKE = [prim("sphere", f"hairsmk{k}", (R12.uniform(-0.4, 0.4), 0, 2.0 + k * 0.5), (0.3 + k * 0.08,) * 3, WISP_M, SOOT, sub=2, smooth=True) for k in range(4)]
GLASS = empty("leo_glass", (0, -0.55, -1.95), LEO.arms["R"])
GLASS.rotation_euler = (math.radians(75), 0, 0)
prim("cyl", "glass_b", (0, 0, 0), (0.32, 0.32, 0.8), emat("glass_m", hexc("#dff3ff"), 0.4, 0.45, rough=0.05), GLASS, seg=16)
GLASS_W = prim("cyl", "glass_w", (0, 0, -0.08), (0.27, 0.27, 0.55), WATER_M, GLASS, seg=16)
PHONE_H = empty("leo_phone12", (0, -0.55, -1.95), LEO.arms["R"])
box("leo_phone12_b", (0.6, 0.12, 1.05), (0, 0, 0), mat(hexc("#18191d"), rough=0.31), PHONE_H, 0.06)
box("leo_phone12_s", (0.5, 0.03, 0.9), (0, -0.07, 0), emat("ph12_glow", hexc("#bfe6ff"), 3.0), PHONE_H, 0.02)
PHONE_C = prop("phone_counter")
box("phc_b", (0.62, 1.1, 0.1), (0, 0, 0), mat(hexc("#18191d"), rough=0.31), PHONE_C, 0.05)
PHC_S = box("phc_s", (0.52, 0.95, 0.03), (0, 0, 0.06), emat("phc_glow", hexc("#bfe6ff"), 3.5), PHONE_C, 0.02)
PHC_T = text("phc_t", "1 NEW\nMESSAGE", (0, 0.05, 0.09), 0.13, C["black"], PHONE_C, rot=(0, 0, 0), extrude=0.005)
BOTTLE = prop("oil_bottle")
prim("cyl", "bottle_b", (0, 0, 0), (0.42, 0.42, 1.6), emat("bottle_m", hexc("#f2c230"), 0.6, 0.7, rough=0.1), BOTTLE, seg=16)
prim("cyl", "bottle_n", (0, 0, 1.0), (0.16, 0.16, 0.5), emat("bottle_m2", hexc("#f2c230"), 0.6, 0.7, rough=0.1), BOTTLE, seg=12)
box("bottle_l", (0.6, 0.05, 0.6), (0, -0.42, 0.1), C["white"], BOTTLE, 0.02)
OIL_STREAM = prim("cyl", "oil_stream", PARK, (0.07, 0.07, 1.0), emat("oilst_m", hexc("#f2b230"), 1.2, 0.85), None, seg=8)
LID = prop("lid")
prim("cyl", "lid_b", (0, 0, 0), (1.35, 1.35, 0.12), STEEL, LID, seg=32)
prim("cyl", "lid_dome", (0, 0, 0.12), (1.15, 1.15, 0.14), STEEL, LID, seg=32)
prim("sphere", "lid_k", (0, 0, 0.34), (0.22, 0.22, 0.16), C["black"], LID, sub=2, smooth=True)
LID_ON = PAN + V(0, 0, 0.5)


# ----------------------------------------------------------------------------- the cutaway
LABM = empty("lab12", XL)
box("lab_back", (70, 1, 70), (0, 6, 20), mat(hexc("#14213d"), rough=0.8), LABM, 0.0)
box("lab_floor", (70, 30, 1), (0, -8, 2.0), mat(hexc("#0f1830"), rough=0.8), LABM, 0.0)
PANM = mat(hexc("#3a3d44"), rough=0.4)
box("lab_pan_b", (26, 2.4, 1.2), (0, 0, 8.6), PANM, LABM, 0.1)
for s in (-1, 1):
    box(f"lab_pan_w{s}", (1.2, 2.4, 6.6), (s * 13.6, 0, 11.3), PANM, LABM, 0.1)
box("lab_grate", (30, 3, 0.6), (0, 0, 6.6), DARKM, LABM, 0.05)
for k in range(9):
    prim("cone", f"lab_gas{k}", (-10 + k * 2.5, 0, 7.4), (0.5, 0.5, 1.0), emat(f"lab_gas_m{k}", hexc("#4fa3ff"), 6.0), LABM, seg=8, r2=0.05)
OIL_M = emat("lab_oil", hexc("#f0a020"), 1.4, 0.82, rough=0.1)
box("lab_oil", (26, 2.2, 5.0), (0, 0, 11.7), OIL_M, LABM, 0.0)
LAB_FL = [flame(f"lab_fl{k}", (-10 + k * 4, -0.2, 14.3), 1.4, LABM) for k in range(6)]
TOIL = text("lab_t_oil", "HOT OIL", (-6.5, -1.4, 11.6), 1.6, C["white"], LABM, extrude=0.08)
DROP = prim("sphere", "lab_drop", (0, -0.2, 30), (1.3, 1.3, 1.5), emat("lab_drop_m", hexc("#3fa0ff"), 2.0), LABM, sub=3, smooth=True)
TWATER = text("lab_t_water", "WATER", (0, -1.6, 0), 1.6, emat("lab_tw", hexc("#7fd0ff"), 2.5), LABM, extrude=0.08)
STEAM_G = empty("lab_steam", (4, -0.2, 9.6), LABM)
STEAMS = [prim("sphere", f"lab_stm{k}", (R12.uniform(-2.5, 2.5), R12.uniform(-0.3, 0.3), R12.uniform(0, 1.6)), (R12.uniform(0.8, 1.4),) * 3,
               emat(f"lab_stm_m{k}", hexc("#ffffff"), 1.5, 0.9), STEAM_G, sub=2, smooth=True) for k in range(16)]
TSTEAM = text("lab_t_steam", "STEAM", (4, -2.4, 17.5), 2.2, emat("lab_ts", hexc("#ffffff"), 3.0), LABM, extrude=0.1)
OILDROPS = [prim("sphere", f"lab_od{k}", (0, 0, 0), (R12.uniform(0.5, 1.0),) * 3, FIREM[k % 3], LABM, sub=2, smooth=True) for k in range(20)]
LAB_LIGHT, _ = point_light("lab_light", XL + V(0, -20, 26), 6000, (1.0, 1.0, 1.0), 4.0)
LAB_FIRE_D, _ = point_light("lab_fire", XL + V(0, -6, 18), 0, (1.0, 0.5, 0.2), 3.0)
OD_HOME = [V(R12.uniform(-3, 7), -0.2, R12.uniform(12, 14)) for _ in OILDROPS]

# ----------------------------------------------------------------------------- the town's fire station (closed for good)
ST = V(-10.0, -24.0, 0.0)
BRICK = mat(hexc("#b8432f"), rough=0.85)
box("st_body", (16, 10, 10), ST + V(0, 0, 5), BRICK, bevel=0.2)
box("st_roof", (17, 11, 0.8), ST + V(0, 0, 10.3), mat(hexc("#5a5f6a"), rough=0.7), bevel=0.1)
box("st_tower", (4, 4, 6), ST + V(5.5, 1, 13), BRICK, bevel=0.15)
box("st_tower_r", (4.6, 4.6, 0.6), ST + V(5.5, 1, 16.2), mat(hexc("#5a5f6a"), rough=0.7), bevel=0.1)
for k, x in enumerate((-3.6, 3.6)):
    box(f"st_garage{k}", (6.0, 0.3, 6.4), ST + V(x, 5.05, 3.3), mat(hexc("#8d939b"), rough=0.5), bevel=0.05)
    for j in range(6):
        box(f"st_gline{k}{j}", (6.0, 0.35, 0.06), ST + V(x, 5.08, 0.8 + j), mat(hexc("#6f757d"), rough=0.5), bevel=0)
    for a_ in (28, -28):
        box(f"st_plank{k}{a_}", (6.8, 0.25, 0.6), ST + V(x, 5.35, 3.3), C["wood"], None, 0.05, rot=(0, math.radians(a_), 0))
box("st_sign", (10, 0.3, 1.5), ST + V(0, 5.1, 8.2), C["white"], None, 0.1)
text("st_sign_t", "FIRE STATION", ST + V(0, 5.32, 8.2), 1.0, C["red"], None, rot=(math.radians(90), 0, math.pi), extrude=0.04)
box("st_closed", (5.2, 0.3, 1.8), ST + V(0, 5.6, 4.8), C["yellow"], None, 0.08)
text("st_closed_t", "CLOSED", ST + V(0, 5.82, 4.8), 1.1, C["black"], None, rot=(math.radians(90), 0, math.pi), extrude=0.04)
prim("cyl", "st_bell", ST + V(5.5, 3.1, 12.5), (0.8, 0.8, 1.0), C["gold"], None, seg=16)
box("st_drive", (14, 6, 0.1), ST + V(0, 8, 0.06), C["road"], None, 0.0)
for k in range(5):
    prim("sphere", f"st_web{k}", ST + V(-6.5 + k * 0.3, 5.3, 6.4 - k * 0.2), (0.25, 0.05, 0.25), mat(hexc("#e9e9e9"), rough=1.0), None, sub=1)


# ----------------------------------------------------------------------------- per-shot state
def sc12(fn):
    def wrapped(f0, f1, used):
        exposure(f0, 0.0)
        for g in (PAN_FIRE, FIREBALL, FB_SMOKE, WISPS, SOOT, GLASS, PHONE_H):
            ghide(g, f0, True)
        hide([SCORCH, SCORCH2, BURN_GLOW, STREAM, OIL_STREAM], f0, True)
        key(FIRE_D, "energy", f0, 0)
        key_rot(KNOB, f0, (0, 0, 0))
        key_rot(DOOR, f0, (0, 0, 0))
        hide([TSTEAM], f0, True)
        ghide(STEAM_G, f0, True)
        key_loc(DROP, f0, (0, -0.2, 30))
        key_scale(DROP, f0, 1.0)
        key_loc(TWATER, f0, (0, -1.6, 40))
        for o, h in zip(OILDROPS, OD_HOME):
            key_loc(o, f0, h + V(0, 0, -6))
        for o in DROPS:
            key_loc(o, f0, PARK)
        key_loc(OIL_STREAM, f0, PARK)
        key(LAB_FIRE_D, "energy", f0, 0)
        for g in LAB_FL:
            key_scale(g, f0, 1.0)
        fn(f0, f1, used)
    wrapped.__name__ = fn.__name__
    SHOTS[fn.__name__] = wrapped
    return wrapped


def pan_fire(f0, f1, s=1.0, grow=0):
    ghide(PAN_FIRE, f0, False)
    hide([BURN_GLOW], f0, False)
    if grow:
        key_scale(PAN_FIRE, f0, 0.2, "BEZIER")
        key_scale(PAN_FIRE, f0 + grow, s, "LINEAR")
        flicker(f0 + grow + 1, f1, PF, [FIRE_D], 2500 * s)
        key(FIRE_D, "energy", f0, 500)
    else:
        key_scale(PAN_FIRE, f0, s)
        flicker(f0, f1, PF, [FIRE_D], 2500 * s)


LEO_STOVE = KT + V(-3.0, 2.0, 0.2)     # standing at the stove, the pan in front-right
LEO_SIDE = KT + V(-6.2, 3.5, 0.2)      # standing beside the stove, side-on for the throw


def leo_side(f, used, face="shock"):
    place(LEO, f, LEO_SIDE, heading(LEO_SIDE, PAN), face, used)


def hand_world(a_pos, facing_deg, arm_x_deg, side="R"):
    """Rough world point of a hand for a straight arm raised arm_x_deg (negative = forward)."""
    th = math.radians(facing_deg)
    sx = -1.5 if side == "R" else 1.5
    fwd = V(math.sin(th), -math.cos(th), 0)
    rgt = V(math.cos(th), math.sin(th), 0)
    a = math.radians(-arm_x_deg)
    return a_pos + rgt * sx + V(0, 0, 3.85) + fwd * (2.2 * math.sin(a)) - V(0, 0, 2.2 * math.cos(a))


# ----------------------------------------------------------------------------- shots
@sc12
def k_hook(f0, f1, used):
    leo_side(f0, used, "open")
    fc = heading(LEO_SIDE, PAN)
    pan_fire(f0, f1, 1.0)
    ghide(GLASS, f0, False)
    LEO.arms_pose(f0, (-30, 0, 0), (-40, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 6, (-30, 0, 0), (-20, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 12, (-30, 0, 0), (-115, 0, 0), "CONSTANT")
    water_throw(f0 + 10, f0 + 16, hand_world(LEO_SIDE, fc, -110), PAN + V(0, 0, 0.5))
    fb = f0 + 16
    fireball(f0, f1, fb)
    ghide(PAN_FIRE, fb + 2, True)
    LEO.face(fb, "shock")
    ease_move(LEO.root, "location", fb, fb + 8, LEO_SIDE, LEO_SIDE + V(-2.0, -1.4, 0), "BEZIER")
    key_rot(LEO.root, fb, (0, 0, math.radians(fc)))
    key_rot(LEO.root, fb + 6, (math.radians(14), math.radians(-10), math.radians(fc)), "CONSTANT")
    LEO.arms_pose(fb + 2, (-160, 0, -30), (-160, 0, 30), "BEZIER")
    ghide(GLASS, fb + 4, True)
    ghide(SOOT, fb + 6, False)
    camp, tgt = KT + V(3.0, -6.0, 5.2), KT + V(-3.6, 4.0, 5.0)
    cam(f0, fb - 1, camp, tgt, camp + V(-0.6, 0.8, 0), tgt, lens=22)
    shake(fb, fb + 16, camp + V(-0.6, 0.8, 0), 0.35, tgt + V(0, 0, 1.0), 0.25)
    cam(fb + 17, f1, camp + V(-0.6, 0.8, 0), tgt + V(0, 0, 1.0), camp + V(0, 0, 0.4), tgt + V(0, 0, 1.4), lens=22)


@sc12
def t_station(f0, f1, used):
    tgt = ST + V(0, 5, 5)
    cam(f0, f1, ST + V(-6, 40, 9), tgt + V(0, 0, 1), ST + V(-1, 20, 6.5), ST + V(0, 5.4, 4.9), lens=26)


@sc12
def k_rewind(f0, f1, used):
    exposure(f0, 0.8)
    exposure(f0 + 8, 0.0, "BEZIER")
    run(LEO, f0, f0 + 26, KT + V(-12, -4, 0.2), LEO_STOVE + V(-1, -1, 0), used, 10)
    LEO.face(f0, "grin")
    key_rot(LEO.root, f0 + 28, (0, 0, math.radians(20)))
    LEO.arms_pose(f0 + 28, (0, 0, 0), (0, 0, 0), "CONSTANT")
    cam(f0, f1, KT + V(-2, -14, 7.5), KT + V(-4, 2, 4.5), KT + V(-2.5, -10, 6.5), KT + V(-3.5, 2, 4.2), lens=22)


@sc12
def k_birthday(f0, f1, used):
    me = LEO_STOVE + V(-2.5, -0.6, 0)
    place(LEO, f0, me, 20, "grin", used)
    LEO.arms_pose(f0 + 4, (0, 0, 0), (-165, 0, 0), "CONSTANT")
    for g in range(f0 + 8, f1, 12):
        key_loc(LEO.root, g, me, "BEZIER")
        key_loc(LEO.root, g + 6, me + V(0, 0, 0.5), "BEZIER")
    cam(f0, f1, KT + V(-2, -9, 10.2), KT + V(-1, 6.9, 10.4), KT + V(-3.5, -9, 6.4), KT + V(-3.5, 3, 5.6), lens=24)


@sc12
def k_oil(f0, f1, used):
    side = KT + V(-5.6, 2.6, 0.2)
    place(LEO, f0, side, heading(side, PAN), "smile", used)
    LEO.arms_pose(f0, (-80, 0, 0), (0, 0, 0), "CONSTANT")
    used.add(BOTTLE)
    bp = PAN + V(0.6, -1.2, 2.6)
    key_loc(BOTTLE, f0, bp)
    key_rot(BOTTLE, f0, (math.radians(-60), 0, math.radians(-20)), "BEZIER")
    key_rot(BOTTLE, f0 + 8, (math.radians(-120), 0, math.radians(-20)), "CONSTANT")
    hide([OIL_STREAM], f0 + 9, False)
    key_loc(OIL_STREAM, f0 + 9, PAN + V(0.35, -0.45, 1.25))
    key_scale(OIL_STREAM, f0 + 9, (0.07, 0.07, 1.6))
    cam(f0, f1, PAN + V(2.0, -3.4, 5.6), PAN + V(0, 0, 0.8), PAN + V(1.6, -2.8, 5.0), PAN + V(0, 0, 0.6), lens=28)


@sc12
def k_knob(f0, f1, used):
    place(LEO, f0, KT + V(-5.6, 2.6, 0.2), 150, "smirk", used)
    key_rot(KNOB, f0 + 4, (0, 0, 0), "BEZIER")
    key_rot(KNOB, f0 + 14, (0, math.radians(-120), 0), "CONSTANT")
    hide([BURN_GLOW], f0 + 14, False)
    cam(f0, f1, KNOB_AT + V(1.4, -3.4, 0.7), KNOB_AT + V(0.2, 0, 0), KNOB_AT + V(1.0, -2.6, 0.5), KNOB_AT + V(0.2, 0, 0), lens=30)


@sc12
def k_buzz(f0, f1, used):
    hide([BURN_GLOW], f0, False)
    used.add(PHONE_C)
    pp = KT + V(1.6, 5.0, 3.08)
    for g in range(f0, f1, 2):
        key_loc(PHONE_C, g, pp + V(R12.uniform(-0.05, 0.05), R12.uniform(-0.05, 0.05), 0), "LINEAR")
        key_rot(PHONE_C, g, (0, 0, R12.uniform(-0.08, 0.08)), "LINEAR")
    place(LEO, f0, LEO_STOVE + V(2.2, 0.4, 0), 160, "grin", used)
    cam(f0, f1, pp + V(0.3, -3.2, 2.6), pp, pp + V(0.2, -2.4, 2.0), pp, lens=30)


@sc12
def k_couch(f0, f1, used):
    hide([BURN_GLOW], f0, False)
    seat = KT + V(-11, -1.0, 1.7 + 0.1)
    sit(LEO, f0, seat, 0, "grin", used)
    LEO.arms_pose(f0, (0, 0, 0), (-75, 0, 10), "CONSTANT")
    ghide(PHONE_H, f0, False)
    LEO.talk(f0, f1, "grin", "open", 5)
    wisps(f0, f1, 1.3)
    cam(f0, f1, KT + V(-6, -12, 5.5), KT + V(-7.5, 1, 4.0), KT + V(-6.5, -10, 5.2), KT + V(-7.5, 1, 4.0), lens=24)


@sc12
def k_smell(f0, f1, used):
    hide([BURN_GLOW], f0, False)
    seat = KT + V(-11, -1.0, 1.8)
    sit(LEO, f0, seat, 0, "neutral", used)
    LEO.arms_pose(f0, (0, 0, 0), (-75, 0, 10), "CONSTANT")
    ghide(PHONE_H, f0, False)
    for g in range(f0, f0 + 16, 4):
        key_rot(LEO.neck, g, (math.radians(-10), 0, 0), "BEZIER")
        key_rot(LEO.neck, g + 2, (math.radians(4), 0, 0), "BEZIER")
    fs = f0 + 18
    LEO.face(fs, "shock")
    key_rot(LEO.neck, fs, (0, 0, 0), "BEZIER")
    key_rot(LEO.neck, fs + 6, (0, 0, math.radians(-60)), "CONSTANT")
    wisps(f0, f1, 1.8)
    h = seat + V(0, 0, 4.0 - 1.75)
    cam(f0, f1, h + V(1.2, -5.5, 0.9), h + V(0, 0, 0.6), h + V(1.0, -4.6, 0.8), h + V(0, 0, 0.6), lens=28)


@sc12
def k_fire(f0, f1, used):
    pan_fire(f0, f1, 1.3, grow=10)
    wisps(f0, f1, 1.5)
    exposure(f0, 0.2)
    cam(f0, f1, PAN + V(2.4, -6.5, 3.0), PAN + V(0, 0, 1.4), PAN + V(1.6, -4.8, 2.4), PAN + V(0, 0, 1.6), lens=26)


@sc12
def k_panic(f0, f1, used):
    pan_fire(f0, f1, 1.3)
    LEO.face(f0, "shock")
    run(LEO, f0, f0 + 30, KT + V(-11, -3, 0.2), KT + V(4, 2.6, 0.2), used, 7)
    LEO.face(f0, "shock")
    key_rot(LEO.root, f0 + 32, (0, 0, math.radians(180)))
    LEO.arms_pose(f0 + 32, (-150, 0, -20), (-150, 0, 20), "CONSTANT")
    cam(f0, f1, KT + V(-8, -14, 6), KT + V(-6, 0, 3.5), KT + V(4, -12, 6), KT + V(2, 3, 3.5), lens=24)


@sc12
def k_glass(f0, f1, used):
    pan_fire(f0, f1, 1.3)
    me = KT + V(4, 2.6, 0.2)
    place(LEO, f0, me, 180, "shock", used)
    ghide(GLASS, f0, False)
    LEO.arms_pose(f0, (0, 0, 0), (-75, 0, 0), "CONSTANT")
    hide([STREAM], f0, False)
    key_scale(GLASS_W, f0, (0.27, 0.27, 0.1), "LINEAR")
    key_loc(GLASS_W, f0, (0, 0, -0.3), "LINEAR")
    key_scale(GLASS_W, f0 + 30, (0.27, 0.27, 0.55))
    key_loc(GLASS_W, f0 + 30, (0, 0, -0.08))
    hide([STREAM], f0 + 31, True)
    key_rot(LEO.root, f0 + 34, (0, 0, math.radians(180)), "BEZIER")
    key_rot(LEO.root, f0 + 40, (0, 0, math.radians(250)), "CONSTANT")
    cam(f0, f1, me + V(3.5, -6.5, 5.6), me + V(-1.5, 2.5, 3.4), me + V(2.5, -6.0, 5.2), me + V(-3.5, 2.5, 3.6), lens=24)


@sc12
def k_throw(f0, f1, used):
    pan_fire(f0, f1, 1.3)
    leo_side(f0, used, "open")
    fc = heading(LEO_SIDE, PAN)
    ghide(GLASS, f0, False)
    LEO.arms_pose(f0, (-30, 0, 0), (-70, 0, 0), "LINEAR")
    LEO.arms_pose(f1, (-30, 0, 0), (-108, 0, 0), "CONSTANT")
    water_throw(f0 + 2, f1 + 30, hand_world(LEO_SIDE, fc, -100), PAN + V(0, 0, 0.5), arc=1.0)
    mid = (LEO_SIDE + PAN) / 2 + V(0, 0, 3.4)
    cam(f0, f1, mid + V(4.2, -10.0, 1.0), mid, mid + V(3.4, -8.6, 0.8), mid + V(0.6, 0, 0), lens=26)


LCAM = XL + V(0, -31, 13)
LTGT = XL + V(0, 0, 13)


@sc12
def x_sink(f0, f1, used):
    flicker(f0, f1, LAB_FL, [LAB_FIRE_D], 8000)
    ease_move(DROP, "location", f0, f0 + 24, (0, -0.2, 28), (0, -0.2, 15), "BEZIER")
    ease_move(DROP, "location", f0 + 24, f1 - 6, (0, -0.2, 15), (0, -0.2, 10.4), "BEZIER")
    key_loc(TWATER, f0, (0, -1.6, 31.5), "BEZIER")
    key_loc(TWATER, f0 + 24, (0, -1.6, 18.5), "BEZIER")
    key_loc(TWATER, f1 - 6, (0, -2.4, 6.2), "CONSTANT")
    cam(f0, f1, LCAM + V(0, 4, 6), LTGT + V(0, 0, 4), LCAM + V(0, 10, -2), LTGT + V(0, 0, -2), lens=28)


@sc12
def x_steam(f0, f1, used):
    flicker(f0, f1, LAB_FL, [LAB_FIRE_D], 9000)
    key_loc(DROP, f0, (0, -0.2, 10.4))
    key_loc(TWATER, f0, (0, -2.4, 6.2))
    fs = word_f("x_steam", 8)
    key_scale(DROP, fs - 2, 1.0, "BEZIER")
    key_scale(DROP, fs + 3, 0.01, "CONSTANT")
    key_loc(TWATER, fs + 3, (0, -1.6, 40))
    ghide(STEAM_G, fs, False)
    key_loc(STEAM_G, fs, (0, -0.2, 9.8))
    key_scale(STEAM_G, fs, 0.1, "BEZIER")
    key_scale(STEAM_G, fs + 10, 1.0, "BEZIER")
    key_scale(STEAM_G, f1, 1.6, "CONSTANT")
    hide([TSTEAM], fs + 4, False)
    exposure(fs, 0.8)
    exposure(fs + 6, 0.0, "BEZIER")
    shake(fs, fs + 12, LCAM + V(0, 17, -3.5), 0.3, LTGT + V(0, 0, -3.5), 0.15)
    cam(f0, fs - 1, LCAM + V(0, 10, -2), LTGT + V(0, 0, -2), LCAM + V(0, 17, -3.5), LTGT + V(0, 0, -3.5), lens=28)
    cam(fs + 13, f1, LCAM + V(0, 17, -3.5), LTGT + V(0, 0, -3.5), LCAM + V(0, 4, 0), LTGT, lens=28)


@sc12
def x_blast(f0, f1, used):
    hide([TSTEAM], f0, False)
    ghide(STEAM_G, f0, False)
    key_loc(STEAM_G, f0, (0, -0.2, 9.8), "BEZIER")
    key_scale(STEAM_G, f0, 1.6, "BEZIER")
    fb = f0 + 10
    key_loc(STEAM_G, fb + 12, (0, -0.2, 22), "LINEAR")
    key_scale(STEAM_G, fb + 12, 3.2, "LINEAR")
    key_loc(STEAM_G, f1, (0, -0.2, 32), "CONSTANT")
    key_loc(TSTEAM, f0, (4, -2.4, 17.5), "BEZIER")
    key_loc(TSTEAM, fb + 12, (4, -2.4, 30), "CONSTANT")
    for o, h in zip(OILDROPS, OD_HOME):
        key_loc(o, fb, h, "LINEAR")
        key_loc(o, f1, h + V(R12.uniform(-16, 16), R12.uniform(-6, 0), R12.uniform(16, 30)), "CONSTANT")
    for g in LAB_FL:
        key_scale(g, fb, 1.0, "BEZIER")
        key_scale(g, fb + 8, 2.6, "LINEAR")
    flicker(fb + 9, f1, LAB_FL, [LAB_FIRE_D], 9000, (0.9, 1.1), 2.6)
    exposure(fb, 1.0)
    exposure(fb + 8, 0.3, "BEZIER")
    shake(fb, fb + 20, LCAM + V(0, -8, 6), 0.6, LTGT + V(0, 0, 6), 0.4)
    cam(f0, fb - 1, LCAM, LTGT, LCAM + V(0, -4, 3), LTGT + V(0, 0, 3), lens=28)
    cam(fb + 21, f1, LCAM + V(0, -8, 6), LTGT + V(0, 0, 6), LCAM + V(0, -10, 8), LTGT + V(0, 0, 8), lens=28)


@sc12
def k_fireball(f0, f1, used):
    leo_side(f0, used, "shock")
    fc = heading(LEO_SIDE, PAN)
    pan_fire(f0, f0 + 4, 1.3)
    ghide(PAN_FIRE, f0 + 6, True)
    fb = f0 + 4
    fireball(f0, f1, fb)
    ease_move(LEO.root, "location", fb, fb + 8, LEO_SIDE, LEO_SIDE + V(-2.0, -1.4, 0), "BEZIER")
    key_rot(LEO.root, fb + 6, (math.radians(14), math.radians(-10), math.radians(fc)), "CONSTANT")
    LEO.arms_pose(fb + 2, (-160, 0, -30), (-160, 0, 30), "BEZIER")
    ghide(SOOT, fb + 6, False)
    camp, tgt = KT + V(-1, -16, 6.5), KT + V(-3, 3, 6.5)
    shake(fb, fb + 18, camp, 0.45, tgt, 0.3)
    cam(fb + 19, f1, camp, tgt, camp + V(0, 2, 0.5), tgt + V(0, 0, 0.5), lens=22)
    cam(f0, fb - 1, camp, tgt, lens=22)


@sc12
def k_off(f0, f1, used):
    ghide(SOOT, f0, False)
    hide([SCORCH, SCORCH2], f0, False)
    pan_fire(f0, f1, 0.9)
    place(LEO, f0, KT + V(-5.6, 2.6, 0.2), 150, "neutral", used)
    LEO.arms_pose(f0, (0, 0, 0), (-60, 0, 0), "CONSTANT")
    key_rot(KNOB, f0, (0, math.radians(-120), 0), "BEZIER")
    key_rot(KNOB, f0 + 12, (0, 0, 0), "CONSTANT")
    hide([BURN_GLOW], f0 + 12, True)
    exposure(f0, -0.3)
    cam(f0, f1, KNOB_AT + V(2.2, -5.0, 2.0), KNOB_AT + V(0, 0, 0.8), KNOB_AT + V(1.4, -3.6, 1.2), KNOB_AT + V(0.2, 0, 0.3), lens=26)


@sc12
def k_lid(f0, f1, used):
    ghide(SOOT, f0, False)
    hide([SCORCH, SCORCH2], f0, False)
    pan_fire(f0, f1, 0.9)
    hide([BURN_GLOW], f0, True)
    me = KT + V(-5.6, 2.6, 0.2)
    place(LEO, f0, me, heading(me, PAN), "neutral", used)
    used.add(LID)
    a = PAN + V(-2.4, -1.4, 0.9)
    key_loc(LID, f0, a, "BEZIER")
    key_rot(LID, f0, (math.radians(-20), 0, 0), "BEZIER")
    key_loc(LID, f0 + 16, LID_ON + V(-0.6, 0, 0.1), "BEZIER")
    key_loc(LID, f0 + 22, LID_ON, "CONSTANT")
    key_rot(LID, f0 + 22, (0, 0, 0), "CONSTANT")
    LEO.arms_pose(f0, (-70, 0, -10), (0, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 22, (-80, 0, 10), (0, 0, 0), "CONSTANT")
    key_scale(PAN_FIRE, f0 + 18, 0.9, "BEZIER")
    key_scale(PAN_FIRE, f0 + 24, 0.05, "CONSTANT")
    ghide(PAN_FIRE, f0 + 25, True)
    key(FIRE_D, "energy", f0 + 24, 0)
    cam(f0, f1, PAN + V(2.6, -5.0, 3.6), PAN + V(-0.8, 0, 0.8), PAN + V(2.0, -4.2, 3.0), PAN + V(-0.4, 0, 0.6), lens=26)


@sc12
def k_out(f0, f1, used):
    ghide(SOOT, f0, False)
    hide([SCORCH, SCORCH2], f0, False)
    used.add(LID)
    key_loc(LID, f0, LID_ON)
    key_rot(LID, f0, (0, 0, 0))
    wisps(f0, f1, 0.6)
    me = KT + V(-5.6, 2.6, 0.2)
    place(LEO, f0, me, -20, "smile", used)
    fo = f0 + 12
    LEO.face(fo, "grin")
    LEO.arms_pose(fo, (0, 0, 0), (0, 150, 0), "CONSTANT")
    cam(f0, fo, PAN + V(1.8, -3.0, 2.2), PAN + V(0, 0, 0.5), PAN + V(1.6, -2.7, 2.0), PAN + V(0, 0, 0.5), lens=30)
    cam(fo + 1, f1, me + V(3.5, -6.5, 5.2), me + V(0, 0, 4.0), me + V(3.0, -5.5, 5.0), me + V(0, 0, 4.0), lens=28)


@sc12
def k_soot(f0, f1, used):
    hide([SCORCH, SCORCH2], f0, False)
    me = KT + V(-5.5, -0.5, 0.2)
    place(LEO, f0, me, 0, "grin", used)
    ghide(SOOT, f0, False)
    for k, o in enumerate(HAIRSMOKE):
        for g in range(f0, f1, 16):
            key_loc(o, g, (0.2 * math.sin(g + k), 0, 2.0 + k * 0.5), "LINEAR")
            key_loc(o, g + 15, (0.2 * math.sin(g + k + 1), 0, 2.6 + k * 0.5), "LINEAR")
    LEO.arms_pose(f0, (0, 0, 0), (0, 40, 0), "CONSTANT")
    fm = f0 + 30
    key_rot(DOOR, f0, (0, 0, 0))
    key_rot(DOOR, fm, (0, 0, math.radians(-95)), "BEZIER")
    walk_from, walk_to = KT + V(-19, -3.6, 0.2), KT + V(-12.5, -2.2, 0.2)
    used.add(MOM)
    MOM.place(f0, walk_from, heading(walk_from, walk_to), "smile")
    MOM.walk(fm - 6, fm + 12, walk_from, walk_to, 30, 12)
    MOM.face(fm + 14, "shock")
    key_rot(MOM.root, fm + 14, (0, 0, math.radians(heading(walk_to, me))))
    MOM.arms_pose(fm + 14, (-20, 0, 0), (-150, 0, 20), "CONSTANT")
    LEO.face(fm + 16, "smirk")
    key_rot(LEO.root, fm + 16, (0, 0, math.radians(heading(me, walk_to) * 0.4)))
    cam(f0, fm, me + V(0.8, -6.5, 4.8), me + V(0, 0, 4.6), me + V(1.0, -6.0, 4.8), me + V(0, 0, 4.6), lens=28)
    cam(fm + 1, f1, KT + V(-6, -18, 6.5), KT + V(-9, 0, 4.2), KT + V(-6.5, -16, 6.2), KT + V(-9, 0, 4.2), lens=24)


@sc12
def k_end(f0, f1, used):
    hide([SCORCH, SCORCH2], f0, False)
    me = KT + V(-5.5, -0.5, 0.2)
    mp = KT + V(-9.2, -1.4, 0.2)
    place(LEO, f0, me, -25, "grin", used)
    ghide(SOOT, f0, False)
    place(MOM, f0, mp, 30, "grin", used)
    MOM.talk(f0, f0 + 30, "grin", "open", 4)
    LEO.cheer(f0 + 10, f1, 12)
    cam(f0, f1, KT + V(-6.8, -13, 5.5), KT + V(-7.2, 0, 4.2), KT + V(-7.0, -11, 5.2), KT + V(-7.2, 0, 4.4), lens=26)


def EP_INIT():
    for g in (PAN_FIRE, FIREBALL, FB_SMOKE, WISPS, SOOT, GLASS, PHONE_H, STEAM_G):
        ghide(g, 1, True)
    hide([SCORCH, SCORCH2, BURN_GLOW, STREAM, OIL_STREAM, TSTEAM], 1, True)
