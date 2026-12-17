"""Episode 9, "The Number Above Your Head": in this town everyone has a number above their head, how many
people love them. Max has 900, Leo has 0. Leo helps everyone and nothing changes; then Max's number falls
to zero overnight, and Leo shares his umbrella with him in the rain: both numbers turn to ONE. Across the
street stands an old man whose number is MINUS one hundred.

Runs inside build_scene.py (story "shots_module"), so every helper there is in scope.
"""
R9 = random.Random(909)
EP_NIGHT = set()
EP_FLIP = set()
X9 = -100.0        # the bench (north sidewalk) and, across the street, the old man under the lamp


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


def walk(a, f0, f1, p0, p1, used, period=12):
    used.add(a)
    a.walk(f0, f1, p0, p1, 30, period)
    key_loc(a.root, f1 + 1, p1)


def word_f(shot_name, k):
    b = next(b for b in T["beats"] if shot_name in b["shots"])
    return frame(b["words"][k]["start"])


def exposure(f, v, interp="CONSTANT"):
    key(SC.view_settings, "exposure", f, v, interp)


FILL_D, FILL = point_light("CamFill9", (0, 0.6, 0), 0, (0.8, 0.86, 1.0), 1.5, CAM)
LAMP_D, LAMP_O = point_light("Lamp9", (X9, -7.0, 6.6), 0, (1.0, 0.78, 0.5), 0.6)
LAMP2_D, _ = point_light("Lamp9b", (X9 - 15, 7.0, 6.6), 0, (1.0, 0.78, 0.5), 0.6)
LAMP3_D, _ = point_light("Lamp9c", (X9 + 15, 7.0, 6.6), 0, (1.0, 0.78, 0.5), 0.6)


def night(f, fill=900, lamps=1100, expo=0.6):
    set_night(f)
    key(FILL_D, "energy", f, fill)
    for d in (LAMP_D, LAMP2_D, LAMP3_D):
        key(d, "energy", f, lamps)
    exposure(f, expo)


# ----------------------------------------------------------------------------- cast
LEO = Actor("Leo9", "red", "navy", hair="black", hair_style="spiky")
OLD = Actor("OldMan", "grey", "black", skin="skin2", hair="white", hat="top", extras=[mustache],
            faces=["neutral", "smile", "grin"])
LADY = Actor("Lady", "purple", "grey", skin="skin2", hair="white", hair_style="long", faces=["smile", "open", "grin"])
BIKEKID = CROWD[2]
LUNCHKID = CROWD[5]
TOWN = [a for k, a in enumerate(CROWD[:24]) if k not in (2, 5)]
FANS = CROWD[8:20]
CANE = prim("cyl", "old_cane", (0, -0.25, -1.4), (0.08, 0.08, 2.6), C["darkwood"], OLD.arms["R"], seg=8)

# ----------------------------------------------------------------------------- the numbers above every head
NUM_M = {"gold": emat("num_gold", hexc("#ffd84d"), 4.0), "white": emat("num_white", hexc("#ffffff"), 3.0),
         "grey": emat("num_grey", hexc("#9aa0a8"), 1.2), "pink": emat("num_pink", hexc("#ff6fc8"), 4.0),
         "red": emat("num_red", hexc("#ff2a2a"), 6.0)}
NUMS = {}          # actor name -> {(text, colour): object}
DEFAULT = {}       # actor name -> (text, colour) shown when a shot doesn't set one
SET_IN_SHOT = set()


def num_obj(a, txt, col, size=0.95):
    k = (txt, col)
    d = NUMS.setdefault(a.name, {})
    if k not in d:
        z = 7.7 if a is OLD else 6.5
        o = text(f"num_{a.name}_{txt}_{col}", txt, (0, 0, z), size, NUM_M[col], a.root, extrude=0.06)
        c_ = o.constraints.new("TRACK_TO")
        c_.target = CAM
        c_.track_axis = "TRACK_Z"
        c_.up_axis = "UP_Y"
        key(o, "hide_render", 1, True)
        d[k] = o
    return d[k]


def show_num(a, f, txt, col="white", size=0.95):
    o = num_obj(a, txt, col, size)
    for o2 in NUMS[a.name].values():
        key(o2, "hide_render", f, o2 is not o)
    SET_IN_SHOT.add(a.name)


def no_num(a, f):
    for o2 in NUMS.get(a.name, {}).values():
        key(o2, "hide_render", f, True)
    SET_IN_SHOT.add(a.name)


for k_, a_ in enumerate(TOWN + [BIKEKID, LUNCHKID]):
    DEFAULT[a_.name] = (str(R9.choice([12, 18, 23, 31, 45, 47, 52, 64, 78, 86, 103, 120, 145, 230])), "white")
DEFAULT[LEO.name] = ("0", "grey")
DEFAULT[MAX.name] = ("900", "gold")
DEFAULT[LADY.name] = ("312", "white")
DEFAULT[OLD.name] = ("-100", "red")
for a_ in list(ACTORS.values()):
    if a_.name in DEFAULT:
        num_obj(a_, *DEFAULT[a_.name])

# ----------------------------------------------------------------------------- props
def bench_prop():
    p = prop("bench")
    for x in (-1.8, 1.8):
        box(f"bn_leg{x}", (0.25, 1.2, 1.6), (x, 0, 0.8), C["black"], p, 0.04)
    for k in range(3):
        box(f"bn_seat{k}", (4.4, 0.36, 0.14), (0, -0.4 + k * 0.4, 1.65), C["wood"], p, 0.04)
    for k in range(2):
        box(f"bn_back{k}", (4.4, 0.14, 0.36), (0, 0.62, 2.2 + k * 0.5), C["wood"], p, 0.04)
    return p


BENCH = bench_prop()
BENCH_AT = V(X9, 7.6, 0.27)        # seat top at z 0.27 + 1.72


def bench(f, used):
    key_loc(BENCH, f, BENCH_AT)
    key_rot(BENCH, f, (0, 0, 0))
    used.add(BENCH)


SEAT_Z = 0.27 + 1.72


def bag_prop():
    p = prop("groceries")
    box("bag_body", (1.1, 0.8, 1.3), (0, 0, 0), mat(hexc("#c79a5b"), rough=0.81), p, 0.05)
    prim("sphere", "bag_lettuce", (-0.2, 0, 0.75), (0.38, 0.38, 0.32), C["lime"], p, sub=1)
    prim("cyl", "bag_bread", (0.25, 0.1, 0.85), (0.15, 0.15, 1.1), mat(hexc("#e0a35a"), rough=0.6), p, rot=(0.2, 0.3, 0), seg=8)
    prim("sphere", "bag_apple", (0.1, -0.2, 0.7), (0.2, 0.2, 0.2), C["red"], p, sub=1)
    return p


BAG = bag_prop()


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
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, rot
    me.materials.append(material)
    if parent:
        o.parent = parent
    return o


def bike_prop():
    p = prop("bike")
    for x in (-1.3, 1.3):
        torus(f"bk_wheel{x}", (x, 0, 0.9), 0.85, 0.1, C["black"], p, rot=(math.radians(90), 0, 0))
        prim("cyl", f"bk_hub{x}", (x, 0, 0.9), (0.12, 0.12, 0.3), C["grey"], p, rot=(math.radians(90), 0, 0), seg=8)
    frame_m = mat(hexc("#2f7ef0"), rough=0.35)
    box("bk_top", (2.0, 0.14, 0.14), (0, 0, 1.75), frame_m, p, 0.03)
    box("bk_down", (1.9, 0.14, 0.14), (-0.1, 0, 1.3), frame_m, p, 0.03, rot=(0, 0.5, 0))
    box("bk_fork", (0.14, 0.14, 1.1), (1.2, 0, 1.4), frame_m, p, 0.03, rot=(0, -0.25, 0))
    box("bk_seat", (0.6, 0.3, 0.14), (-0.7, 0, 2.05), C["black"], p, 0.05)
    box("bk_bar", (0.14, 1.0, 0.14), (1.05, 0, 2.15), C["black"], p, 0.03)
    return p


BIKE = bike_prop()
WRENCH = prim("cyl", "wrench", (0, -0.3, -1.95), (0.07, 0.07, 0.9), C["grey"], LEO.arms["R"], rot=(math.radians(90), 0, 0), seg=8)


def lunch_prop():
    p = prop("lunch")
    box("lb_box", (1.0, 0.7, 0.55), (0, 0, 0), C["red"], p, 0.08)
    box("lb_sand", (0.7, 0.6, 0.18), (0, 0, 0.36), mat(hexc("#f2d08a"), rough=0.6), p, 0.05)
    box("lb_lettuce", (0.74, 0.64, 0.05), (0, 0, 0.3), C["lime"], p, 0.01)
    return p


LUNCH = lunch_prop()


def umbrella_prop():
    g = prop("umbrella")                      # origin at the hand holding it
    prim("cyl", "um_handle", (0, 0, 2.0), (0.07, 0.07, 4.6), C["black"], g, seg=8)
    prim("cone", "um_canopy", (0, 0, 4.6), (3.0, 3.0, 1.0), mat(hexc("#2f4fd0"), rough=0.5), g, seg=10, r2=0.05)
    return g


UMB = umbrella_prop()


def umbrella(f, on):
    pass


def umb_at(f, hand, tilt, used, interp="CONSTANT"):
    used.add(UMB)
    key_loc(UMB, f, hand, interp)
    key_rot(UMB, f, (0, tilt, 0), interp)


def seated_hand(a_x):
    """Hand of a seated Leo (bench, facing 0), left arm forward-down at -60."""
    return V(a_x + 1.5, BENCH_AT.y - 0.3 - 1.52, SEAT_Z - 1.75 + 3.85 - 0.875)


def rain_prop():
    p = prop("rain")
    m = emat("raindrop", hexc("#cfe6ff"), 0.6, 0.55)
    for layer in range(2):
        for k in range(170):
            box(f"rn{layer}_{k}", (0.035, 0.035, 0.75), (R9.uniform(-13, 13), R9.uniform(-9, 11), R9.uniform(0, 14) + layer * 14),
                m, p, 0.0)
    return p


RAIN = rain_prop()


def rain(f0, f1, center, used, cycle=10):
    """Two stacked layers of drops falling 14 units every `cycle` frames, then jumping back up."""
    used.add(RAIN)
    c = V(*center)
    f = f0
    while f <= f1:
        key_loc(RAIN, f, c, "LINEAR")
        key_loc(RAIN, f + cycle - 1, c - V(0, 0, 14 * (cycle - 1) / cycle), "CONSTANT")
        f += cycle


# ----------------------------------------------------------------------------- per-shot state
def sc9(kind="day", fill=0):
    def deco(fn):
        def wrapped(f0, f1, used):
            SET_IN_SHOT.clear()
            if kind == "night":
                night(f0, fill=fill or 900)
            else:
                key(FILL_D, "energy", f0, fill)
                for d in (LAMP_D, LAMP2_D, LAMP3_D):
                    key(d, "energy", f0, 0)
                exposure(f0, 0.0)
            umbrella(f0, False)
            hide([WRENCH], f0, True)
            fn(f0, f1, used)
            for u in used:
                if isinstance(u, Actor) and u.name not in SET_IN_SHOT and u.name in DEFAULT:
                    show_num(u, f0, *DEFAULT[u.name])
        wrapped.__name__ = fn.__name__
        SHOTS[fn.__name__] = wrapped
        if kind == "night":
            EP_NIGHT.add(fn.__name__)
        return wrapped
    return deco


def street_walkers(f0, f1, used, people, x0, x1, seed=1):
    rr = random.Random(seed)
    for k, a in enumerate(people):
        y = rr.choice((-6.3, 6.3, -2.5, 2.5))
        z = 0.27 if abs(y) > 5 else 0.07
        d = rr.choice((-1, 1))
        xs = rr.uniform(x0, x1)
        walk(a, f0, f1, V(xs, y, z), V(xs + d * rr.uniform(5, 8), y, z), used, 12 + k % 4)
        a.face(f0, rr.choice(("smile", "grin")))


# ----------------------------------------------------------------------------- shots
@sc9()
def n9_hook(f0, f1, used):
    street_walkers(f0, f1, used, TOWN[:16], X9 - 24, X9 + 24, 3)
    a = TOWN[16]
    place(a, f0, V(X9 + 1, -2.0, 0.07), 0, "grin", used)
    show_num(a, f0, "230", "white", 1.1)
    cam(f0, f1, V(X9 + 1.2, -6.5, 6.6), V(X9 + 1, -2.0, 6.4), V(X9 + 3.0, -22, 12), V(X9, 0, 4.5), lens=30)


@sc9()
def n9_numbers_close(f0, f1, used):
    a, b = TOWN[17], TOWN[18]
    place(a, f0, V(X9 - 1.0, -2.0, 0.07), 15, "smile", used)
    place(b, f0, V(X9 + 1.0, -2.0, 0.07), -15, "grin", used)
    show_num(a, f0, "47", "white", 1.1)
    show_num(b, f0, "120", "white", 1.1)
    street_walkers(f0, f1, used, TOWN[:8], X9 - 16, X9 + 16, 4)
    cam(f0, f1, V(X9, -8.0, 5.8), V(X9, -2, 5.9), V(X9, -7.2, 5.9), V(X9, -2, 6.0), lens=26)


@sc9()
def n9_love(f0, f1, used):
    a, b = TOWN[17], TOWN[18]
    hug = f0 + 12
    place(a, f0, V(X9 - 1.6, -2.0, 0.07), 60, "smile", used)
    place(b, f0, V(X9 + 0.9, -2.0, 0.07), -60, "grin", used)
    ease_move(a.root, "location", f0 + 2, hug, V(X9 - 1.6, -2.0, 0.07), V(X9 - 0.6, -2.0, 0.07))
    a.arms_pose(f0 + 2, (0, 0, 0), (0, 0, 0))
    a.arms_pose(hug, (-80, 0, -35), (-80, 0, 35))
    b.arms_pose(f0 + 2, (0, 0, 0), (0, 0, 0))
    b.arms_pose(hug, (-80, 0, -35), (-80, 0, 35))
    show_num(a, f0, "47", "white", 1.1)
    show_num(a, hug, "48", "pink", 1.25)
    show_num(b, f0, "120", "white", 1.1)
    show_num(b, hug, "121", "pink", 1.25)
    for x in (a, b):
        x.face(hug, "grin")
    cam(f0, f1, V(X9 + 0.5, -8.0, 5.8), V(X9, -2, 5.9), V(X9 + 0.3, -7.2, 5.9), V(X9, -2, 6.0), lens=26)


@sc9()
def n9_max(f0, f1, used):
    place(MAX, f0, V(X9, -1.0, 0.07), 0, "smile", used)
    MAX.wave(f0, f1, 10)
    show_num(MAX, f0, "900", "gold", 1.4)
    for k, a in enumerate(FANS):
        ang = math.radians(200 + k * 140 / len(FANS))
        p = V(X9 + math.cos(ang) * 5.0, -1.0 - math.sin(ang) * 3.4 + 0.4, 0.07)
        place(a, f0, p, heading(p, V(X9, -1.0, 0)), "grin", used)
        a.cheer(f0 + k % 3, f1, 10 + k % 3)
        no_num(a, f0)
    cam(f0, f1, V(X9 + 0.6, -8.0, 4.6), V(X9, -1.0, 5.2), V(X9 + 0.3, -7.0, 4.4), V(X9, -1.0, 5.6), lens=26)


@sc9()
def n9_leo_zero(f0, f1, used):
    place(LEO, f0, V(X9 + 2, 6.4, 0.27), 0, "neutral", used)
    show_num(LEO, f0, "0", "grey", 1.2)
    key_rot(LEO.neck, f0, (math.radians(-10), 0, 0))
    LEO.face(f0 + 18, "sad")
    key_rot(LEO.neck, f0 + 18, (math.radians(16), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 10, (math.radians(-10), 0, 0), "BEZIER")
    cam(f0, f1, V(X9 + 2.2, -0.5, 5.2), V(X9 + 2, 6.4, 5.4), V(X9 + 2.1, 1.4, 5.6), V(X9 + 2, 6.4, 5.7), lens=32)


@sc9()
def n9_bench_alone(f0, f1, used):
    bench(f0, used)
    sit(LEO, f0, V(X9 - 0.8, BENCH_AT.y - 0.3, SEAT_Z), 0, "sad", used)
    LEO.arms_pose(f0, (-30, 0, 0), (-30, 0, 0), "CONSTANT")
    a, b = TOWN[3], TOWN[4]                        # they come to sit... see Leo... and walk off
    walk(a, f0, f0 + 16, V(X9 + 7, 6.3, 0.27), V(X9 + 2.6, 6.3, 0.27), used, 12)
    walk(b, f0, f0 + 16, V(X9 + 9, 6.0, 0.27), V(X9 + 4.4, 6.0, 0.27), used, 12)
    for x, q in ((a, V(X9 + 8, 6.3, 0.27)), (b, V(X9 + 10, 6.0, 0.27))):
        x.face(f0 + 18, "disgust")
        walk(x, f0 + 22, f1, V(*x.root.location), q, used, 12)
    cam(f0, f1, V(X9 + 0.6, -1.5, 4.0), V(X9 + 0.6, 7.2, 3.6), V(X9 + 0.4, -0.5, 3.9), V(X9 + 0.6, 7.2, 3.6), lens=26)


@sc9()
def n9_wave(f0, f1, used):
    place(LEO, f0, V(X9 - 1.5, 6.4, 0.27), 30, "smile", used)
    LEO.wave(f0 + 4, f1 - 6)
    a = TOWN[6]
    walk(a, f0, f1, V(X9 + 6, 2.6, 0.07), V(X9 - 6, 2.6, 0.07), used, 12)
    a.face(f0, "disgust")
    LEO.face(f1 - 10, "sad")
    cam(f0, f1, V(X9 - 0.5, -3.0, 7.4), V(X9 - 0.5, 5.0, 3.6), V(X9 - 0.5, -2.2, 7.2), V(X9 - 0.5, 5.0, 3.6), lens=26)


@sc9()
def n9_help_walk(f0, f1, used):
    walk(LEO, f0, f1, V(X9 - 9, 6.3, 0.27), V(X9 + 3, 6.3, 0.27), used, 10)
    LEO.face(f0, "grin")
    street_walkers(f0, f1, used, TOWN[8:14], X9 - 20, X9 + 20, 7)
    cam(f0, f1, V(X9 - 5, -2.0, 3.2), V(X9 - 6, 6.3, 3.6), V(X9 + 4, -2.0, 3.2), V(X9 + 3, 6.3, 3.6), lens=26, interp="LINEAR")


@sc9()
def n9_groceries(f0, f1, used):
    walk(LEO, f0, f1, V(X9 - 4, 6.0, 0.27), V(X9 + 3, 6.0, 0.27), used, 12)
    for f in range(f0, f1 + 2, 5):
        LEO.hold(f)
    LEO.face(f0, "grin")
    used.add(BAG)
    key_loc(BAG, f0, V(X9 - 2.3, 6.0, 2.4), "LINEAR")
    key_loc(BAG, f1, V(X9 + 4.7, 6.0, 2.4), "CONSTANT")
    key_rot(BAG, f0, (0, 0, math.radians(90)))
    walk(LADY, f0, f1, V(X9 - 6.8, 6.8, 0.27), V(X9 + 0.2, 6.8, 0.27), used, 14)
    LADY.face(f0 + 10, "grin")
    cam(f0, f1, V(X9 - 4.0, -3.0, 4.4), V(X9 - 3.0, 6.0, 3.4), V(X9 + 3.0, -3.0, 4.4), V(X9 + 4.0, 6.0, 3.4), lens=24, interp="LINEAR")


@sc9()
def n9_bike(f0, f1, used):
    used.add(BIKE)
    key_loc(BIKE, f0, V(X9 + 1.0, 6.0, 0.27))
    key_rot(BIKE, f0, (0, 0, 0))
    # Leo kneels by the back wheel with a wrench
    place(LEO, f0, V(X9 + 0.4, 7.7, 0.27 - 0.7), 0, "neutral", used)
    for h in LEO.hips.values():
        key_rot(h, f0, (math.radians(-55), 0, 0))
    hide([WRENCH], f0, False)
    for k in range(f0, f1 - 10, 6):
        LEO.arms_pose(k, (-40, 0, 0), (-75, 0, 0))
        LEO.arms_pose(k + 3, (-40, 0, 0), (-45, 0, 0))
    LEO.face(f1 - 10, "grin")
    place(BIKEKID, f0, V(X9 + 3.2, 7.2, 0.0), -40, "shock", used)
    BIKEKID.face(f1 - 8, "grin")
    BIKEKID.cheer(f1 - 8, f1, 8)
    cam(f0, f1, V(X9 + 1.6, -3.2, 3.8), V(X9 + 1.8, 6.0, 2.8), V(X9 + 1.4, -2.2, 3.7), V(X9 + 1.8, 6.0, 2.9), lens=26)


@sc9()
def n9_lunch(f0, f1, used):
    place(LEO, f0, V(X9 - 1.4, 5.4, 0.27), 90, "smile", used)
    place(LUNCHKID, f0, V(X9 + 1.4, 5.4, 0.27), -90, "shock", used)
    give = f0 + 10
    LEO.arms_pose(f0, (-30, 0, 0), (-30, 0, 0), "BEZIER")
    LEO.arms_pose(give, (-85, 0, -10), (-85, 0, 10), "BEZIER")
    used.add(LUNCH)
    key_loc(LUNCH, f0, V(X9 - 0.5, 5.4, 1.9), "BEZIER")
    key_loc(LUNCH, give, V(X9 + 0.2, 5.4, 3.05), "CONSTANT")
    LUNCHKID.face(give + 4, "grin")
    LUNCHKID.arms_pose(give + 2, (-80, 0, -10), (-80, 0, 10))
    cam(f0, f1, V(X9, -1.8, 4.4), V(X9, 5.4, 3.8), V(X9, -0.8, 4.4), V(X9, 5.4, 3.9), lens=28)


@sc9()
def n9_still_zero(f0, f1, used):
    place(LEO, f0, V(X9, 6.4, 0.27), 0, "sad", used)
    show_num(LEO, f0, "0", "grey", 1.2)
    key_rot(LEO.neck, f0, (math.radians(-24), 0, 0))       # looking up at it
    cam(f0, f1, V(X9 + 0.5, 3.2, 3.4), V(X9, 6.4, 6.2), V(X9 + 0.4, 3.6, 3.6), V(X9, 6.4, 6.4), lens=26)


# night, rain
@sc9("night", 700)
def n9_night_max(f0, f1, used):
    walk(MAX, f0, f1, V(X9 - 8, 6.2, 0.27), V(X9 - 2, 6.2, 0.27), used, 12)
    MAX.face(f0, "smile")
    show_num(MAX, f0, "900", "gold", 1.3)
    show_num(MAX, f0 + 26, "850", "gold", 1.3)
    show_num(MAX, f0 + 34, "760", "gold", 1.3)
    cam(f0, f1, V(X9 - 3, -2.0, 4.0), V(X9 - 6, 6.2, 4.6), V(X9 + 1, -2.0, 4.0), V(X9 - 2, 6.2, 4.6), lens=28, interp="LINEAR")


@sc9("night", 700)
def n9_max_look(f0, f1, used):
    place(MAX, f0, V(X9 - 2, 6.2, 0.27), 0, "neutral", used)
    key_rot(MAX.neck, f0, (math.radians(-26), 0, 0))
    vals = ["760", "690", "610", "540"]
    for k, v in enumerate(vals):
        show_num(MAX, f0 + k * (f1 - f0) // len(vals), v, "gold", 1.3)
    MAX.face(f0 + 10, "shock")
    cam(f0, f1, V(X9 - 1.4, 2.0, 3.2), V(X9 - 2, 6.2, 6.2), V(X9 - 1.5, 2.6, 3.4), V(X9 - 2, 6.2, 6.4), lens=26)


@sc9("night", 700)
def n9_count(f0, f1, used):
    place(MAX, f0, V(X9 - 2, 6.2, 0.27), 0, "shock", used)
    MAX.arms_pose(f0, (0, 0, -40), (0, 0, 40), "CONSTANT")
    w = [word_f("n9_count", k) for k in (0, 2, 4)]
    show_num(MAX, f0, "900", "gold", 1.4)
    show_num(MAX, w[1], "400", "white", 1.4)
    show_num(MAX, w[2], "12", "grey", 1.4)
    rain(f0, f1, V(X9 - 2, 4, 0), used)
    shake(w[2], w[2] + 8, V(X9 - 2, 1.4, 5.6), 0.12, V(X9 - 2, 6.2, 5.8), 0.06)
    cam(f0, w[2] - 1, V(X9 - 2, 0.6, 5.6), V(X9 - 2, 6.2, 5.8), V(X9 - 2, 1.4, 5.6), V(X9 - 2, 6.2, 5.8), lens=30)
    cam(w[2] + 9, f1, V(X9 - 2, 1.4, 5.6), V(X9 - 2, 6.2, 5.8), V(X9 - 2, 1.6, 5.6), V(X9 - 2, 6.2, 5.8), lens=30)


@sc9("night", 700)
def n9_crowd_leave(f0, f1, used):
    place(MAX, f0, V(X9 - 2, 6.2, 0.27), 0, "neutral", used)
    show_num(MAX, f0, "12", "grey", 1.3)
    show_num(MAX, (f0 + f1) // 2, "3", "grey", 1.3)
    for k, a in enumerate(FANS[:8]):
        p = V(X9 - 7 + k * 1.8, 2.4 - (k % 2) * 1.5, 0.07)
        q = p + V((-1 if k < 4 else 1) * 9, -4, 0)
        place(a, f0, p, 180, "disgust", used)
        walk(a, f0 + 8 + k * 2, f1, p, q, used, 12)
    rain(f0, f1, V(X9 - 2, 2, 0), used)
    cam(f0, f1, V(X9 - 5, 12.2, 6.0), V(X9 - 2, 0, 2.6), V(X9 - 5, 11.6, 5.6), V(X9 - 2, 0, 2.6), lens=24)


@sc9("night", 600)
def n9_rain(f0, f1, used):
    bench(f0, used)
    sit(MAX, f0, V(X9 + 1.7, BENCH_AT.y - 0.3, SEAT_Z), 0, "neutral", used)
    MAX.arms_pose(f0, (-35, 0, 0), (-35, 0, 0), "CONSTANT")
    key_rot(MAX.neck, f0, (math.radians(22), 0, 0))
    show_num(MAX, f0, "0", "grey", 1.2)
    rain(f0, f1, V(X9, 5, 0), used)
    cam(f0, f1, V(X9 + 0.5, -3.0, 3.0), V(X9 + 0.5, 7.4, 3.2), V(X9 + 0.6, -1.6, 3.0), V(X9 + 0.6, 7.4, 3.3), lens=28)


@sc9("night", 600)
def n9_leo_comes(f0, f1, used):
    bench(f0, used)
    sit(MAX, f0, V(X9 + 1.7, BENCH_AT.y - 0.3, SEAT_Z), 0, "neutral", used)
    MAX.arms_pose(f0, (-35, 0, 0), (-35, 0, 0), "CONSTANT")
    key_rot(MAX.neck, f0, (math.radians(22), 0, 0))
    show_num(MAX, f0, "0", "grey", 1.2)
    walk(LEO, f0, f1 - 6, V(X9 - 8, 6.0, 0.27), V(X9 - 1.4, 6.0, 0.27), used, 12)
    for f in range(f0, f1 + 2, 5):
        LEO.arms_pose(f, (-60, 0, 0), (0, 0, 0), "CONSTANT")
    LEO.face(f0, "smile")
    umb_at(f0, V(X9 - 8 + 1.52, 6.0 + 1.5, 3.25), 0.0, used, "LINEAR")
    umb_at(f1 - 6, V(X9 - 1.4 + 1.52, 6.0 + 1.5, 3.25), 0.0, used)
    rain(f0, f1, V(X9 - 2, 5, 0), used)
    cam(f0, f1, V(X9 - 3.0, -5.0, 4.4), V(X9 - 3.0, 6.6, 4.4), V(X9 - 1.5, -4.0, 4.4), V(X9 - 1.0, 6.6, 4.4), lens=24)


@sc9("night", 600)
def n9_umbrella(f0, f1, used):
    bench(f0, used)
    sit(MAX, f0, V(X9 + 1.7, BENCH_AT.y - 0.3, SEAT_Z), 0, "neutral", used)
    MAX.arms_pose(f0, (-35, 0, 0), (-35, 0, 0), "CONSTANT")
    key_rot(MAX.neck, f0, (math.radians(22), 0, 0))
    key_rot(MAX.neck, f0 + 16, (0, 0, math.radians(-25)), "BEZIER")
    key_rot(MAX.neck, f0 + 8, (math.radians(22), 0, 0), "BEZIER")
    show_num(MAX, f0, "0", "grey", 1.2)
    sit(LEO, f0, V(X9 - 0.9, BENCH_AT.y - 0.3, SEAT_Z), 0, "smile", used)
    LEO.arms_pose(f0, (-60, 0, 0), (-30, 0, 0), "CONSTANT")
    umb_at(f0, seated_hand(X9 - 0.9), 0.0, used)
    show_num(LEO, f0, "0", "grey", 1.2)
    MAX.face(f0 + 18, "open")
    rain(f0, f1, V(X9, 5, 0), used)
    cam(f0, f1, V(X9 + 0.3, -2.4, 3.8), V(X9, 7.4, 3.8), V(X9 + 0.2, -1.2, 3.8), V(X9, 7.4, 3.9), lens=28)


def bench_pair(f0, used, face_leo="smile", face_max="smile"):
    bench(f0, used)
    sit(MAX, f0, V(X9 + 1.7, BENCH_AT.y - 0.3, SEAT_Z), 0, face_max, used)
    MAX.arms_pose(f0, (-35, 0, 0), (-35, 0, 0), "CONSTANT")
    sit(LEO, f0, V(X9 - 0.9, BENCH_AT.y - 0.3, SEAT_Z), 0, face_leo, used)
    LEO.arms_pose(f0, (-60, 0, 0), (-30, 0, 0), "CONSTANT")
    umb_at(f0, seated_hand(X9 - 0.9), 0.0, used)


@sc9("night", 600)
def n9_both_one(f0, f1, used):
    bench_pair(f0, used, "smile", "neutral")
    one = word_f("n9_both_one", 9)
    for a in (LEO, MAX):
        show_num(a, f0, "0", "grey", 1.2)
        show_num(a, one, "1", "gold", 1.5)
        a.face(one + 2, "grin" if a is LEO else "smile")
    rain(f0, f1, V(X9, 5, 0), used)
    cam(f0, f1, V(X9, -3.2, 5.6), V(X9, 7.4, 5.4), V(X9, -2.0, 5.9), V(X9, 7.4, 5.8), lens=26)


@sc9("night", 500)
def n9_one_close(f0, f1, used):
    bench_pair(f0, used, "grin", "smile")
    for a in (LEO, MAX):
        show_num(a, f0, "1", "gold", 1.5)
    rain(f0, f1, V(X9, 5, 0), used)
    cam(f0, f1, V(X9, 2.4, 5.5), V(X9, 7.4, 5.9), V(X9, 3.0, 5.5), V(X9, 7.4, 6.0), lens=28)


OLD_AT = V(X9 + 0.5, -6.4, 0.27)


@sc9("night", 500)
def n9_leo_sees(f0, f1, used):
    bench_pair(f0, used, "smile", "smile")
    for a in (LEO, MAX):
        show_num(a, f0, "1", "gold", 1.4)
    LEO.face(f0 + 14, "shock")
    key_rot(LEO.neck, f0 + 14, (0, 0, math.radians(10)), "BEZIER")
    rain(f0, f1, V(X9, 5, 0), used)
    cam(f0, f1, V(X9 - 0.5, 1.2, 5.2), V(X9 - 0.9, 7.6, 4.6), V(X9 - 0.6, 2.0, 5.0), V(X9 - 0.9, 7.6, 4.6), lens=30)
    place(OLD, f0, OLD_AT, 180, "neutral", used)
    no_num(OLD, f0)


@sc9("night", 500)
def n9_old_wide(f0, f1, used):
    place(OLD, f0, OLD_AT, 180, "neutral", used)
    OLD.arms_pose(f0, (0, 0, 0), (-20, 0, 0), "CONSTANT")
    no_num(OLD, f0)
    bench_pair(f0, used, "shock", "shock")
    for a in (LEO, MAX):
        show_num(a, f0, "1", "gold", 1.4)
    key(LAMP_D, "energy", f0, 2200)
    cam(f0, f1, V(X9 - 5.5, 10.4, 5.0), V(X9 + 0.5, -6.4, 3.8), V(X9 - 5.2, 9.8, 4.9), V(X9 + 0.5, -6.4, 4.0), lens=30)


@sc9("night", 400)
def n9_minus(f0, f1, used):
    place(OLD, f0, OLD_AT, 180, "neutral", used)
    OLD.arms_pose(f0, (0, 0, 0), (-20, 0, 0), "CONSTANT")
    w = word_f("n9_minus", 3)
    no_num(OLD, f0)
    show_num(OLD, w, "-100", "red", 1.4)
    key(LAMP_D, "energy", f0, 2200)
    exposure(w, 1.0, "LINEAR")
    exposure(w + 6, 0.6, "CONSTANT")
    cam(f0, f1, V(X9 + 0.5, 1.0, 5.8), V(X9 + 0.5, -6.4, 6.0), V(X9 + 0.5, -0.8, 6.0), V(X9 + 0.5, -6.4, 6.2), lens=30)


@sc9("night", 400)
def n9_end(f0, f1, used):
    place(OLD, f0, OLD_AT, 180, "neutral", used)
    OLD.arms_pose(f0, (0, 0, 0), (-20, 0, 0), "CONSTANT")
    show_num(OLD, f0, "-100", "red", 1.4)
    OLD.face(f0 + 14, "grin")
    key(LAMP_D, "energy", f0, 2200)
    cam(f0, f1, V(X9 + 0.5, -1.4, 6.2), V(X9 + 0.5, -6.4, 6.1), V(X9 + 0.5, -2.2, 6.1), V(X9 + 0.5, -6.4, 6.0), lens=30)


def EP_INIT():
    key(FILL_D, "energy", 1, 0)
    exposure(1, 0.0)
    umbrella(1, False)
    hide([WRENCH], 1, True)
    hide([CANE], 1, False)
