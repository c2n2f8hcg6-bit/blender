"""Episode 14, "He Forgot His Gym Shoes": an everyday embarrassing moment, frame one. Leo forgot his gym shoes
and has to play in socks, his little sister's pink unicorn socks. The class laughs. It is dodgeball day; in
socks the gym floor is like ice, so Leo slips under Brock's throw, slides past every ball and catches the last
one. Brock is out, the class chants "Unicorn!", and the next day everyone comes in socks, even the coach.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
R14 = random.Random(1414)
EP_NIGHT = set()
EP_FLIP = set()
GY = V(0.0, 160.0, 0.0)                   # the gym
BR = V(90.0, 160.0, 0.0)                  # Leo's bedroom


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


def point_light(name, loc, energy, color=(1.0, 0.96, 0.9), radius=3.0):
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


def fwd(facing):
    t = math.radians(facing)
    return V(math.sin(t), -math.cos(t), 0)


_orig_place = Actor.place


def _place(self, f, loc, facing=0.0, face="smile"):
    self._facing = facing
    self._loc = V(*loc)
    _orig_place(self, f, loc, facing, face)


Actor.place = _place


def place(a, f, pos, facing, face, used):
    a.place(f, pos, facing, face)
    used.add(a)


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


def word_f(shot, k):
    b = next(b for b in T["beats"] if shot in b["shots"])
    return frame(b["words"][k]["start"])


def look(a, f, target, interp="BEZIER"):
    want = heading(a._loc, target)
    d = (want - a._facing + 540) % 360 - 180
    d = max(-80, min(80, d))
    key_rot(a.neck, f, (0, 0, math.radians(d)), interp)


def laugh(a, f0, f1, point=False, step=3):
    a.talk(f0, f1, "grin", "open", step)
    f, s = f0, 1
    while f <= f1:
        key_rot(a.neck, f, (math.radians(-12 if s > 0 else 6), 0, a.neck.rotation_euler.z), "BEZIER")
        f += 5
        s = -s
    if point:
        a.arms_pose(f0, (-30, 0, 20), (-95, 0, 0), "CONSTANT")
    else:
        a.arms_pose(f0, (-30, 0, 20), (-30, 0, -20), "CONSTANT")


def head(a):
    return a._loc + V(0, 0, 4.7)


def front_cam(a, dist, dz=0.0, side=0.0):
    """A camera point in front of an actor's face (side > 0: to the actor's left)."""
    t = math.radians(a._facing)
    f_ = V(math.sin(t), -math.cos(t), 0)
    l_ = V(math.cos(t), math.sin(t), 0)
    return head(a) + f_ * dist + l_ * side + V(0, 0, dz)


# ----------------------------------------------------------------------------- the gym
WOOD = mat(hexc("#d9a35f"), rough=0.18)
LINE = mat(hexc("#ffffff"), rough=0.3)
RED_L = mat(hexc("#e8413c"), rough=0.3)
GWALL = mat(hexc("#e9e4d8"), rough=0.85)
GSTRIPE = mat(hexc("#2f6fd0"), rough=0.7)
box("gy_floor", (56, 36, 0.2), GY + V(0, 0, 0.1), WOOD, bevel=0)
for k in range(28):
    box(f"gy_plank{k}", (56, 0.04, 0.21), GY + V(0, -17.5 + k * 1.3, 0.1), mat(hexc("#c48f50"), rough=0.2), bevel=0)
box("gy_center", (0.25, 30, 0.22), GY + V(0, 0, 0.12), RED_L, bevel=0)
for k in range(36):
    a_ = k * math.tau / 36
    box(f"gy_circle{k}", (0.95, 0.25, 0.22), GY + V(math.cos(a_) * 5, math.sin(a_) * 5, 0.12), LINE, None, 0.0, rot=(0, 0, a_ + math.pi / 2))
for y in (-15, 15):
    box(f"gy_side{y}", (50, 0.25, 0.22), GY + V(0, y, 0.12), LINE, bevel=0)
for x in (-25, 25):
    box(f"gy_end{x}", (0.25, 30, 0.22), GY + V(x, 0, 0.12), LINE, bevel=0)
box("gy_back", (56, 0.4, 16), GY + V(0, 18, 8), GWALL, bevel=0)
box("gy_front", (56, 0.4, 16), GY + V(0, -18, 8), GWALL, bevel=0)
box("gy_left", (0.4, 36, 16), GY + V(-28, 0, 8), GWALL, bevel=0)
box("gy_right", (0.4, 36, 16), GY + V(28, 0, 8), GWALL, bevel=0)
for nm, loc, size in (("b", V(0, 17.7, 1.5), (56, 0.2, 3)), ("f", V(0, -17.7, 1.5), (56, 0.2, 3)),
                      ("l", V(-27.7, 0, 1.5), (0.2, 36, 3)), ("r", V(27.7, 0, 1.5), (0.2, 36, 3))):
    box(f"gy_stripe_{nm}", size, GY + loc, GSTRIPE, bevel=0)
box("gy_ceil", (56.4, 36.4, 0.3), GY + V(0, 0, 16.1), C["white"], bevel=0)
for k in range(6):
    for j in range(2):
        box(f"gy_lamp{k}{j}", (5, 1.4, 0.2), GY + V(-20 + k * 8, -6 + j * 12, 15.9), emat(f"gy_lamp_m{k}{j}", hexc("#fff8e6"), 2.0), None, 0.05)
text("gy_banner", "GO TIGERS!", GY + V(-8, 17.6, 11.5), 2.2, C["orange"], None, extrude=0.06)
for k in range(3):
    box(f"gy_bleach{k}", (24, 1.8, 1.2), GY + V(10, 16.6 - k * 1.8, 0.6 + k * 1.2), mat(hexc("#8a6a4a"), rough=0.6), None, 0.05)
for s in (-1, 1):
    hb = GY + V(s * 27.3, 0, 0)
    box(f"gy_backboard{s}", (0.3, 5.0, 3.4), hb + V(0, 0, 10.5), C["white"], None, 0.05)
    box(f"gy_bbox{s}", (0.32, 2.0, 1.4), hb + V(-s * 0.02, 0, 10.0), RED_L, None, 0.02)
    for k in range(14):
        a_ = k * math.tau / 14
        box(f"gy_rim{s}{k}", (0.42, 0.1, 0.1), hb + V(-s * 1.2 + math.cos(a_) * 0.95, math.sin(a_) * 0.95, 9.2), C["orange"], None, 0.0,
            rot=(0, 0, a_ + math.pi / 2))
box("gy_rack", (6, 1.6, 0.3), GY + V(-14, 16.2, 2.0), C["grey"], None, 0.05)
BALL_M = mat(hexc("#e83a3a"), rough=0.35)
for k in range(5):
    prim("sphere", f"gy_rackball{k}", GY + V(-16.4 + k * 1.2, 16.2, 2.75), (0.55, 0.55, 0.55), BALL_M, None, sub=2, smooth=True)
GY_L1, _ = point_light("gy_light1", GY + V(-10, -4, 14), 3200)
GY_L2, _ = point_light("gy_light2", GY + V(10, -4, 14), 3200)
GY_L3, _ = point_light("gy_light3", GY + V(0, 10, 13), 1600)

# ----------------------------------------------------------------------------- Leo's bedroom (this morning)
box("br_floor", (16, 12, 0.2), BR + V(0, 0, 0.1), mat(hexc("#c79a6a"), rough=0.78), bevel=0)
box("br_back", (16, 0.4, 10), BR + V(0, 6, 5), mat(hexc("#bcd7f2"), rough=0.86), bevel=0)
box("br_left", (0.4, 12, 10), BR + V(-8, 0, 5), mat(hexc("#bcd7f2"), rough=0.86), bevel=0)
box("br_right", (0.4, 12, 10), BR + V(8, 0, 5), mat(hexc("#bcd7f2"), rough=0.86), bevel=0)
box("br_ceil", (16.4, 12.4, 0.3), BR + V(0, 0, 10.1), C["white"], bevel=0)
box("br_bed", (4.2, 6.0, 1.2), BR + V(4.6, 2.4, 0.8), mat(hexc("#e8413c"), rough=0.61), bevel=0.15)
box("br_pillow", (2.4, 1.2, 0.5), BR + V(4.6, 4.9, 1.6), C["white"], bevel=0.2)
box("br_window", (3.4, 0.2, 2.6), BR + V(-1.5, 5.8, 5.6), emat("br_win", hexc("#ffd9a8"), 1.4), bevel=0.05)
box("br_dresser", (4.0, 2.2, 3.6), BR + V(-4.6, 4.6, 1.8), C["wood"], bevel=0.08)
DRAWER = box("br_drawer", (3.6, 2.0, 0.9), BR + V(-4.6, 2.8, 2.9), C["darkwood"], bevel=0.05)
for k, (x, c_) in enumerate(((-5.6, "white"), (-4.9, "grey"), (-3.9, "pink"))):
    box(f"br_dsock{k}", (0.5, 1.0, 0.25), BR + V(x, 2.8, 3.45), C[c_], None, 0.08)
BR_LIGHT, _ = point_light("br_light", BR + V(0, -2, 8.5), 1200, (1.0, 0.85, 0.7))


# ----------------------------------------------------------------------------- cast, socks and shoes
SOCK_PINK = mat(hexc("#ff7ac8"), rough=0.6)
SPARK_M = emat("sock_spark", hexc("#ffffff"), 4.0)
HORN_M = emat("sock_horn", hexc("#ffd84d"), 1.5)
SOCK_COLS = ["#3d6fd0", "#2fb34f", "#ffcc22", "#8a4fd6", "#22b5b0", "#ff8a1f", "#e8413c"]
SPARKS = []


def add_feet(a, sock_hex=None, unicorn=False, shoes=True):
    """Socks and sneakers on both legs; feet() shows one or the other."""
    for side in ("L", "R"):
        hp = a.hips[side]
        sg = empty(f"{a.name}_sock{side}", (0, 0, 0), hp)
        sm = SOCK_PINK if unicorn else mat(hexc(sock_hex or "#ffffff"), rough=0.6)
        box(f"{a.name}_sockb{side}", (1.04, 1.04, 0.75), (0, 0, -1.65), sm, sg, 0.12)
        box(f"{a.name}_socktoe{side}", (1.04, 0.35, 0.3), (0, -0.62, -1.88), sm, sg, 0.1)
        if unicorn:
            prim("cone", f"{a.name}_horn{side}", (0, -0.6, -1.35), (0.14, 0.14, 0.45), HORN_M, sg, rot=(math.radians(-60), 0, 0), seg=8)
            for k in range(4):
                SPARKS.append(prim("sphere", f"{a.name}_spark{side}{k}", (R14.uniform(-0.5, 0.5), -0.55, -1.4 - k * 0.15),
                                   (0.08, 0.08, 0.08), SPARK_M, sg, sub=1))
            box(f"{a.name}_sockstripe{side}", (1.06, 1.06, 0.12), (0, 0, -1.33), C["white"], sg, 0.04)
        else:
            box(f"{a.name}_sockstripe{side}", (1.06, 1.06, 0.12), (0, 0, -1.4), C["white"], sg, 0.04)
        sh = empty(f"{a.name}_shoe{side}", (0, 0, 0), hp)
        box(f"{a.name}_shoeb{side}", (1.1, 1.35, 0.5), (0, -0.15, -1.82), C["white"], sh, 0.15)
        box(f"{a.name}_shoes{side}", (1.12, 0.6, 0.18), (0, -0.55, -2.0), C["black"], sh, 0.05)
        a.__dict__.setdefault("sock_g", []).append(sg)
        a.__dict__.setdefault("shoe_g", []).append(sh)
    return a


def feet(a, f, socks):
    for g in a.sock_g:
        ghide(g, f, not socks)
    for g in a.shoe_g:
        ghide(g, f, socks)


LEO = add_feet(Actor("Leo14", "red", "navy", hair="black", hair_style="spiky"), unicorn=True)
BROCK = add_feet(Actor("Brock", "orange", "black", hair="brown", hair_style="short"), "#3d6fd0")


def coach_extras(a):
    box(a.name + "_cap", (1.46, 1.46, 0.36), (0, 0.04, 1.5), C["navy"], a.neck, 0.12)
    box(a.name + "_brim", (1.4, 0.9, 0.1), (0, -1.0, 1.36), C["navy"], a.neck, 0.04)
    prim("cyl", a.name + "_whistle", (0.3, -0.62, 3.4), (0.16, 0.16, 0.3), C["yellow"], a.root, rot=(math.radians(90), 0, 0), seg=10)


COACH = add_feet(Actor("Coach", "grey", "navy", hair=None, extras=[mustache, coach_extras]), unicorn=True)
KIDS = [add_feet(Actor(f"Kid14_{k}", sh, pa, skin=sk, hair=hr, hair_style=hs), SOCK_COLS[k]) for k, (sh, pa, sk, hr, hs) in enumerate((
    ("pink", "purple", "skin", "brown", "long"), ("blue", "black", "skin2", "black", "spiky"),
    ("green", "brown", "skin", "orange", "spiky"), ("purple", "navy", "skin3", "black", "short"),
    ("yellow", "navy", "skin2", "brown", "long"), ("teal", "black", "skin", "yellow", "short")))]
CLASS = [LEO, BROCK] + KIDS
BALLS = [prim("sphere", f"ball{k}", PARK, (0.7, 0.7, 0.7), BALL_M, None, sub=3, smooth=True) for k in range(7)]
HELD = empty("leo_held_ball", (0, -0.4, -2.05), LEO.arms["R"])
prim("sphere", "leo_held_b", (0, 0, 0), (0.7, 0.7, 0.7), BALL_M, HELD, sub=3, smooth=True)
BHELD = empty("brock_ball", (0, -0.4, -2.05), BROCK.arms["R"])
prim("sphere", "brock_held_b", (0, 0, 0), (0.7, 0.7, 0.7), BALL_M, BHELD, sub=3, smooth=True)
SOCKS_HAND = empty("leo_socks_hand", (0, -0.5, -2.0), LEO.arms["R"])
for k in range(2):
    box(f"leo_hsock{k}", (0.5, 0.25, 1.2), (k * 0.35 - 0.17, 0, -0.4), SOCK_PINK, SOCKS_HAND, 0.1)
TRAIL_M = emat("trail", hexc("#ffffff"), 1.5, 0.45)
TRAIL = empty("leo_trail", (0, 0, 0), LEO.root)
for k in range(5):
    box(f"trail{k}", (0.12, 3.5 + k * 0.6, 0.12), (-1.2 + k * 0.6, 2.6 + k * 0.3, 0.8 + k * 0.6), TRAIL_M, TRAIL, 0.0)
BLUSH = empty("leo_blush", (0, 0, 0), LEO.neck)
for x in (-0.4, 0.4):
    box(f"leo_blush{x}", (0.34, 0.03, 0.2), (x, -0.685, 0.5), emat(f"lblush_m{x}", hexc("#ff4a5a"), 0.8), BLUSH, 0.06)

# where everyone stands
LEO_SPOT = GY + V(-6, -2, 0.2)
COACH_SPOT = GY + V(-1, -9, 0.2)
LINEUP = [GY + V(-12 + k * 4.0, 6.5, 0.2) for k in range(7)]       # the class, watching Leo
TEAM_L = [GY + V(-12, -6, 0.2), GY + V(-14, 4, 0.2), GY + V(-9, 8, 0.2)]
TEAM_R = [GY + V(12, -3, 0.2), GY + V(14, 6, 0.2), GY + V(10, 9, 0.2)]
BROCK_SPOT = GY + V(9, -1, 0.2)


def sparkle(f0, f1):
    for k, o in enumerate(SPARKS):
        for g in range(f0 + k % 4, f1, 8):
            key_scale(o, g, 0.03, "BEZIER")
            key_scale(o, g + 4, 0.1, "BEZIER")


def lineup(f, used, face="smile", watch=None, skip=()):
    for a, p in zip([BROCK] + KIDS, LINEUP):
        if a in skip:
            continue
        place(a, f, p, 0 if watch is None else heading(p, watch), face, used)


def teams(f, used):
    for a, p in zip(KIDS[:3], TEAM_L):
        place(a, f, p, 90, "smile", used)
    for a, p in zip(KIDS[3:], TEAM_R):
        place(a, f, p, -90, "grin", used)


def throw_ball(o, f0, f1, a, b, arc=1.5, after=None):
    n = 8
    for j in range(n + 1):
        t = j / n
        key_loc(o, int(f0 + t * (f1 - f0)), a + (b - a) * t + V(0, 0, arc * 4 * t * (1 - t)), "LINEAR")
    if after is not None:
        key_loc(o, f1 + 12, after, "CONSTANT")


def slide_pose(a, f, lean=0.0, interp="BEZIER"):
    key_rot(a.hips["L"], f, (math.radians(-55), 0, 0), interp)
    key_rot(a.hips["R"], f, (math.radians(35), 0, 0), interp)
    a.arms_pose(f, (0, -85, 0), (0, 85, 0), interp)


def slide(a, f0, f1, p0, p1, used, lean=12):
    used.add(a)
    fc = heading(p0, p1)
    a._facing = fc
    key_rot(a.root, f0, (math.radians(-lean), 0, math.radians(fc)), "BEZIER")
    ease_move(a.root, "location", f0, f1, p0, p1, "BEZIER")
    slide_pose(a, f0)
    ghide(TRAIL, f0, False)
    ghide(TRAIL, f1, True)
    a._loc = V(*p1)


# ----------------------------------------------------------------------------- per-shot state
def sc14(fn):
    def wrapped(f0, f1, used):
        exposure(f0, 0.0)
        for a in CLASS + [COACH]:
            key_rot(a.neck, f0, (0, 0, 0))
            feet(a, f0, a is LEO)
        feet(COACH, f0, False)
        for g in (HELD, BHELD, SOCKS_HAND, TRAIL, BLUSH):
            ghide(g, f0, True)
        for o in BALLS:
            key_loc(o, f0, PARK)
        key_scale(BROCK.root, f0, 1.25)
        fn(f0, f1, used)
    wrapped.__name__ = fn.__name__
    SHOTS[fn.__name__] = wrapped
    return wrapped


@sc14
def g_hook(f0, f1, used):
    place(LEO, f0, LEO_SPOT, 0, "sad", used)
    ghide(BLUSH, f0, False)
    sparkle(f0, f1)
    place(COACH, f0, COACH_SPOT, heading(COACH_SPOT, LEO_SPOT), "open", used)
    COACH.talk(f0, f1 - 10, "neutral", "open", 4)
    COACH.arms_pose(f0, (0, 0, 0), (-95, 0, 0), "CONSTANT")
    lineup(f0, used, "shock", LEO_SPOT)
    feetp = LEO_SPOT + V(0, 0, 0.6)
    cam(f0, f0 + 30, feetp + V(1.2, -4.0, 0.6), feetp + V(0, 0, 0.1), feetp + V(1.0, -3.4, 0.6), feetp + V(0, 0, 0.1), lens=26)
    cam(f0 + 31, f1, feetp + V(1.0, -3.4, 0.6), feetp + V(0, 0, 0.1), head(LEO) + V(1.6, -6.5, 0.6), head(LEO) + V(0, 0, -1.8), lens=26)


@sc14
def g_laugh(f0, f1, used):
    place(LEO, f0, LEO_SPOT, 180, "sad", used)
    sparkle(f0, f1)
    lineup(f0, used, "grin", LEO_SPOT)
    for k, a in enumerate([BROCK] + KIDS):
        laugh(a, f0 + k, f1, point=k % 2 == 0)
    place(COACH, f0, COACH_SPOT, heading(COACH_SPOT, LEO_SPOT), "smirk", used)
    cam(f0, f1, LEO_SPOT + V(1.5, -5.5, 1.8), GY + V(-1, 6, 3.6), LEO_SPOT + V(2.5, -6.5, 3.0), GY + V(0, 6, 4.0), lens=22)


@sc14
def g_forgot(f0, f1, used):
    place(LEO, f0, LEO_SPOT, 0, "sad", used)
    ghide(BLUSH, f0, False)
    key_rot(LEO.neck, f0 + 6, (0, 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 20, (math.radians(-28), 0, 0), "CONSTANT")
    LEO.arms_pose(f0, (-20, 0, 10), (-20, 0, -10), "CONSTANT")
    cam(f0, f1, front_cam(LEO, 5.6, 0.2, -1.0), head(LEO) + V(0, 0, -0.4), front_cam(LEO, 4.4, 0.1, -0.8), head(LEO) + V(0, 0, -0.6), lens=28)


@sc14
def g_morning(f0, f1, used):
    me = BR + V(-4.6, -0.2, 0.2)
    place(LEO, f0, me, 180, "sleep", used)
    for g in LEO.sock_g + LEO.shoe_g:
        ghide(g, f0, True)
    LEO.arms_pose(f0, (0, 0, 0), (-60, 0, 0), "BEZIER")
    LEO.arms_pose(f0 + 30, (0, 0, 0), (-80, 0, 0), "BEZIER")
    ghide(SOCKS_HAND, f0 + 40, False)
    LEO.arms_pose(f0 + 46, (0, 0, 0), (-40, 0, 0), "CONSTANT")
    key_rot(LEO.root, f0 + 50, (0, 0, math.radians(180)), "BEZIER")
    key_rot(LEO.root, f0 + 62, (0, 0, math.radians(20)), "CONSTANT")
    for g in range(f0, f1, 14):
        key_rot(LEO.neck, g, (math.radians(-14), 0, 0), "BEZIER")
        key_rot(LEO.neck, g + 7, (math.radians(4), 0, 0), "BEZIER")
    exposure(f0, -0.2)
    cam(f0, f1, BR + V(1.5, -6.5, 5.6), BR + V(-4.2, 2.6, 3.4), BR + V(0.5, -5.0, 5.2), BR + V(-4.4, 1.5, 3.8), lens=24)


@sc14
def g_socks(f0, f1, used):
    place(LEO, f0, LEO_SPOT, 0, "sad", used)
    sparkle(f0, f1)
    fp = LEO_SPOT + V(0, 0, 0.55)
    cam(f0, f1, fp + V(-2.6, -2.6, 0.4), fp, fp + V(2.4, -2.8, 0.6), fp, lens=26)


@sc14
def g_balls(f0, f1, used):
    teams(f0, used)
    place(LEO, f0, LEO_SPOT, 90, "neutral", used)
    place(BROCK, f0, BROCK_SPOT, -90, "smirk", used)
    for k, o in enumerate(BALLS[:5]):
        key_loc(o, f0, GY + V(0, -8 + k * 4, 0.9))
    place(COACH, f0, GY + V(7, -11, 0.2), -30, "open", used)
    COACH.arms_pose(f0 + 6, (0, 0, 0), (-150, 0, 30), "CONSTANT")
    cam(f0, f1, GY + V(0, -16.5, 8), GY + V(0, 0, 2.5), GY + V(0, -15, 7), GY + V(0, 0, 2.5), lens=22)


@sc14
def g_brock(f0, f1, used):
    place(BROCK, f0, BROCK_SPOT, -90, "grin", used)
    ghide(BHELD, f0, False)
    BROCK.arms_pose(f0, (0, 0, 0), (-80, 0, 0), "CONSTANT")
    BROCK.talk(f0, f1, "grin", "open", 4)
    h = BROCK_SPOT + V(0, 0, 4.7 * 1.25)
    t = math.radians(-90)
    f_ = V(math.sin(t), -math.cos(t), 0)
    cam(f0, f1, h + f_ * 7.0 + V(0, -1.5, -0.6), h + V(0, 0, -0.8), h + f_ * 5.6 + V(0, -1.2, -0.8), h + V(0, 0, -0.8), lens=24)


@sc14
def g_throw(f0, f1, used):
    place(BROCK, f0, BROCK_SPOT, -90, "grin", used)
    place(LEO, f0, LEO_SPOT, 90, "shock", used)
    ghide(BHELD, f0, False)
    BROCK.arms_pose(f0, (0, 0, 0), (-80, 0, 0), "BEZIER")
    BROCK.arms_pose(f0 + 12, (0, 0, 0), (40, 0, 0), "BEZIER")
    ft = f0 + 18
    BROCK.arms_pose(ft, (0, 0, 0), (-120, 0, 0), "CONSTANT")
    ghide(BHELD, ft, True)
    src = BROCK_SPOT + V(-2.5, 0, 6.2)
    throw_ball(BALLS[0], ft, f1 + 10, src, LEO_SPOT + V(0, 0, 4.6), arc=0.8)
    cam(f0, f1, BROCK_SPOT + V(5, -6, 7.5), BROCK_SPOT + V(-3, 0, 4.0), BROCK_SPOT + V(2, -9, 6), (BROCK_SPOT + LEO_SPOT) / 2 + V(0, 0, 4), lens=24)


@sc14
def g_slip(f0, f1, used):
    place(LEO, f0, LEO_SPOT, -90, "shock", used)
    sparkle(f0, f1)
    f, s = f0, 1
    while f < f0 + 70:
        g = math.radians(60) * s
        key_rot(LEO.hips["L"], f, (g, 0, 0), "BEZIER")
        key_rot(LEO.hips["R"], f, (-g, 0, 0), "BEZIER")
        LEO.arms_pose(f, (-70 * s, 0, -30), (70 * s, 0, 30))
        f += 3
        s = -s
    key_loc(LEO.root, f0, LEO_SPOT, "BEZIER")
    key_loc(LEO.root, f0 + 70, LEO_SPOT + V(-0.6, 0, 0), "BEZIER")
    LEO.face(f0 + 40, "open")
    key_rot(LEO.root, f0 + 70, (0, 0, math.radians(-90)), "BEZIER")
    key_rot(LEO.root, f0 + 82, (math.radians(25), 0, math.radians(-90)), "BEZIER")
    slide_pose(LEO, f0 + 82)
    key_loc(LEO.root, f1, LEO_SPOT + V(-2.5, 0, 0), "CONSTANT")
    fp = LEO_SPOT + V(0, 0, 0.6)
    cam(f0, f0 + 40, fp + V(0.5, -4.2, 0.6), fp + V(0, 0, 0.1), fp + V(0.2, -3.6, 0.5), fp + V(0, 0, 0.1), lens=26)
    cam(f0 + 41, f1, head(LEO) + V(1.0, -9.0, -1.0), head(LEO) + V(-1, 0, -1.8), head(LEO) + V(0.0, -8.0, -1.0), head(LEO) + V(-2, 0, -2.0), lens=24)


@sc14
def g_miss(f0, f1, used):
    place(LEO, f0, LEO_SPOT + V(-2.5, 0, 0), 90, "shock", used)
    key_rot(LEO.root, f0, (math.radians(-10), 0, math.radians(90)), "BEZIER")
    key_rot(LEO.root, f0 + 30, (math.radians(-55), 0, math.radians(90)), "CONSTANT")
    LEO.arms_pose(f0, (0, -85, 0), (0, 85, 0), "CONSTANT")
    key_rot(LEO.hips["L"], f0, (math.radians(-60), 0, 0))
    key_rot(LEO.hips["R"], f0, (math.radians(10), 0, 0))
    ease_move(LEO.root, "location", f0, f1, LEO_SPOT + V(-2.5, 0, 0), LEO_SPOT + V(-4.0, 0, 0), "LINEAR")
    h = LEO_SPOT + V(-3.0, 0, 3.2)
    throw_ball(BALLS[0], f0 + 6, f1 - 10, h + V(12, 0, 2.0), h + V(-12, 0, 1.0), arc=0.2)
    cam(f0, f1, h + V(-1.5, -10.0, 0.6), h + V(-1.6, 0, 0.0), h + V(-2.0, -9.0, 0.6), h + V(-2.2, 0, 0.0), lens=26)


@sc14
def g_slide1(f0, f1, used):
    a, b = GY + V(-10, -6, 0.2), GY + V(-2, 2, 0.2)
    slide(LEO, f0, f1, a, b, used)
    LEO.face(f0, "grin")
    throw_ball(BALLS[1], f0, f1, GY + V(8, 4, 4.0), GY + V(-12, -6, 1.5), arc=0.5)
    m = (a + b) / 2
    cam(f0, f1, m + V(6, -12, 5), a + V(0, 0, 3), m + V(4, -11, 5), b + V(0, 0, 3), lens=24, interp="LINEAR")


@sc14
def g_slide2(f0, f1, used):
    a, b = GY + V(-2, 2, 0.2), GY + V(-12, 8, 0.2)
    slide(LEO, f0, f1, a, b, used)
    LEO.face(f0, "grin")
    throw_ball(BALLS[2], f0, f1, GY + V(10, 8, 4.0), GY + V(-16, 2, 1.2), arc=0.4)
    m = (a + b) / 2
    cam(f0, f1, m + V(2, -14, 6), a + V(0, 0, 3), m + V(0, -13, 6), b + V(0, 0, 3), lens=24, interp="LINEAR")


@sc14
def g_nohit(f0, f1, used):
    teams(f0, used)
    a, b, c = GY + V(-14, 8, 0.2), GY + V(-6, -2, 0.2), GY + V(-14, -8, 0.2)
    m = f0 + (f1 - f0) // 2
    slide(LEO, f0, m, a, b, used)
    slide(LEO, m + 1, f1, b, c, used)
    LEO.face(f0, "grin")
    for k, o in enumerate(BALLS[1:6]):
        st = f0 + k * 5
        throw_ball(o, st, st + 16, GY + V(10, -8 + k * 4, 4.0), GY + V(-20, -10 + k * 5, 1.0), arc=0.6)
    cam(f0, f1, GY + V(-2, -16.5, 11), GY + V(-7, 0, 2.5), GY + V(-4, -16, 10), GY + V(-8, -2, 2.5), lens=22)


@sc14
def g_catch(f0, f1, used):
    teams(f0, used)
    place(BROCK, f0, BROCK_SPOT, -90, "grin", used)
    a, b = GY + V(-16, -6, 0.2), GY + V(-2, -1, 0.2)
    fc = f0 + 52
    slide(LEO, f0, fc, a, b, used)
    LEO.face(f0, "open")
    src = BROCK_SPOT + V(-2.5, 0, 6.2)
    BROCK.arms_pose(f0 + 30, (0, 0, 0), (-120, 0, 0), "CONSTANT")
    throw_ball(BALLS[0], f0 + 30, fc, src, b + V(1.6, 0, 4.0), arc=0.3)
    key_loc(BALLS[0], fc + 1, PARK)
    ghide(HELD, fc + 1, False)
    LEO.arms_pose(fc, (-90, 0, 0), (-90, 0, 0), "CONSTANT")
    LEO.face(fc + 2, "grin")
    key_rot(LEO.root, fc + 2, (0, 0, math.radians(heading(b, BROCK_SPOT))))
    LEO._facing = heading(b, BROCK_SPOT)
    exposure(fc, 0.5)
    exposure(fc + 6, 0.0, "BEZIER")
    cam(f0, fc, a + V(4, -10, 5), a + V(0, 0, 3), b + V(-2, -10, 5), b + V(1, 0, 3.6), lens=24)
    cam(fc + 1, f1, b + V(-2, -10, 5), b + V(1, 0, 3.6), front_cam(LEO, 6.0, 0.5, 1.5), head(LEO) + V(0, 0, -1.0), lens=26)


@sc14
def g_out(f0, f1, used):
    place(BROCK, f0, BROCK_SPOT, -90, "shock", used)
    BROCK.arms_pose(f0, (-30, 0, -40), (-30, 0, 40), "CONSTANT")
    place(COACH, f0, GY + V(4, -10, 0.2), heading(GY + V(4, -10, 0), BROCK_SPOT), "open", used)
    COACH.arms_pose(f0 + 6, (0, 0, 0), (-95, 0, 0), "CONSTANT")
    h = BROCK_SPOT + V(0, 0, 4.7 * 1.25)
    t = math.radians(-90)
    f_ = V(math.sin(t), -math.cos(t), 0)
    cam(f0, f1, h + f_ * 6.5 + V(0, -1.5, -0.6), h + V(0, 0, -0.8), h + f_ * 5.0 + V(0, -1.2, -0.8), h + V(0, 0, -0.8), lens=24, interp="LINEAR")


@sc14
def g_chant(f0, f1, used):
    me = GY + V(-2, -1, 0.2)
    place(LEO, f0, me, 0, "grin", used)
    ghide(HELD, f0, False)
    LEO.arms_pose(f0, (0, 0, 0), (-170, 0, 0), "CONSTANT")
    sparkle(f0, f1)
    ring = [me + V(math.cos(a_) * 5.0, math.sin(a_) * 4.0 + 1.5, 0) for a_ in (0.3, 1.0, 1.8, 2.5, 2.9, 3.6)]
    for k, (a, p) in enumerate(zip(KIDS, ring)):
        place(a, f0, p, heading(p, me), "grin", used)
        a.cheer(f0 + k, f1, 10)
        for g in range(f0 + k, f1, 12):
            key_loc(a.root, g, p, "BEZIER")
            key_loc(a.root, g + 6, p + V(0, 0, 1.0), "BEZIER")
    place(BROCK, f0, GY + V(9, 4, 0.2), -110, "sad", used)
    cam(f0, f1, me + V(1.5, -12, 4.5), me + V(0, 0, 4.0), me + V(1.0, -9, 4.0), me + V(0, 0, 4.4), lens=24)


@sc14
def g_nextday(f0, f1, used):
    row = [GY + V(-12 + k * 4.0, 2, 0.2) for k in range(8)]
    for a, p in zip([LEO, BROCK] + KIDS, row):
        place(a, f0, p, 0, "grin", used)
        feet(a, f0, True)
    sparkle(f0, f1)
    cam(f0, f0 + 50, row[0] + V(-1, -4.5, 0.9), row[0] + V(0, 0, 0.6), row[-1] + V(1, -4.5, 0.9), row[-1] + V(0, 0, 0.6), lens=26, interp="LINEAR")
    cam(f0 + 51, f1, GY + V(0, -18, 6), GY + V(0, 2, 3.5), GY + V(0, -16, 5.5), GY + V(0, 2, 3.8), lens=24)


@sc14
def g_coach_socks(f0, f1, used):
    me = GY + V(0, -4, 0.2)
    place(COACH, f0, me, 0, "grin", used)
    feet(COACH, f0, True)
    COACH.arms_pose(f0, (0, -40, 0), (0, 40, 0), "CONSTANT")
    sparkle(f0, f1)
    fp = me + V(0, 0, 0.6)
    cam(f0, f0 + 14, fp + V(0.8, -3.6, 0.5), fp, fp + V(0.6, -3.2, 0.5), fp, lens=26)
    cam(f0 + 15, f1, front_cam(COACH, 7.0, -0.6, 0.5), head(COACH) + V(0, 0, -1.6), front_cam(COACH, 6.0, -0.6, 0.5), head(COACH) + V(0, 0, -1.6), lens=24)


@sc14
def g_end(f0, f1, used):
    row = [GY + V(-12 + k * 4.0, 4, 0.2) for k in range(7)]
    for a, p in zip([BROCK] + KIDS, row):
        place(a, f0, p, 0, "grin", used)
        feet(a, f0, True)
        a.cheer(f0, f1 - 30, 12)
    place(COACH, f0, GY + V(12, 2, 0.2), -20, "grin", used)
    feet(COACH, f0, True)
    a_, b_ = GY + V(-10, -4, 0.2), GY + V(6, -4, 0.2)
    slide(LEO, f0, f0 + 50, a_, b_, used)
    LEO.face(f0, "grin")
    key_rot(LEO.root, f0 + 52, (0, 0, 0))
    LEO.arms_pose(f0 + 52, (0, 0, 0), (0, 0, 0), "CONSTANT")
    LEO.wave(f0 + 52, f1, 10)
    sparkle(f0, f1)
    cam(f0, f1, GY + V(-4, -16.0, 6), GY + V(-2, 0, 3.5), GY + V(2, -15.5, 6), GY + V(2, 0, 3.5), lens=24)


def EP_INIT():
    for a in CLASS + [COACH]:
        feet(a, 1, a is LEO)
    for g in (HELD, BHELD, SOCKS_HAND, TRAIL, BLUSH):
        ghide(g, 1, True)
