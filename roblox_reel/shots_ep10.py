"""Episode 10, "100 Words": in this town you only get one hundred words for your whole life, counted above
your head. Kids waste them on memes; Leo never speaks and everyone calls him weird. When his house catches
fire and his little sister Lily is trapped inside, Leo speaks for the first time and talks her out of the
smoke, word by word. Outside, his counter says ONE.

Runs inside build_scene.py. Loads shots_ep9.py first (its counters over every head, its helpers and its
street), then adds Lily, the fire, the room and its own shots.
"""
_p9 = os.path.join(HERE, "shots_ep9.py")
exec(compile(open(_p9).read(), _p9, "exec"))
EP9_INIT = EP_INIT
R10 = random.Random(1010)
HX = -110.0                     # Leo's house (north side); its door faces the street at y = 13
HOUSE_BODY = bpy.data.objects["H1_-110_body"]
HH = HOUSE_BODY.dimensions.z
RM = V(0.0, 160.0, 0.0)          # the burning bedroom, built in an empty field

# counters for this episode
for a_ in TOWN + [BIKEKID, LUNCHKID]:
    DEFAULT[a_.name] = (str(R10.choice([3, 5, 8, 12, 17, 21, 26, 34, 41])), "white")
DEFAULT[LEO.name] = ("100", "gold")
DEFAULT[MAX.name] = ("0", "grey")
KIDS10 = TOWN[:12]

# ----------------------------------------------------------------------------- Lily
LILY = Actor("Lily", "pink", "purple", hair="yellow", hair_style="long", faces=["shock", "sad", "smile", "open", "grin"])
DEFAULT[LILY.name] = ("100", "white")
for a_ in (LEO, LILY, MAX):
    num_obj(a_, *DEFAULT[a_.name])


def small(a, f, s=0.72):
    key_scale(a.root, f, s)


def talk(a, f0, f1, base="smile"):
    a.talk(f0, f1, base, "open", 3)


def countdown(a, f0, f1, v0, v1, col="gold", size=1.1):
    """Counter rolls from v0 to v1 between f0 and f1 (one value per step)."""
    n = max(1, v0 - v1)
    for k in range(n + 1):
        f = f0 + round((f1 - f0) * k / n)
        show_num(a, f, str(v0 - k), col if v0 - k > 1 else "red", size)


# ----------------------------------------------------------------------------- fire
FIRE10 = [emat("f10_o", hexc("#ff5a14"), 8.0), emat("f10_y", hexc("#ffb31f"), 10.0), emat("f10_c", hexc("#fff0a0"), 13.0)]
SMOKE_M = emat("smoke10", hexc("#2c2c31"), 0.0, 0.55, rough=1.0)
FLAMES = []                      # (object, base scale)


def flame(name, loc, s, parent):
    g = empty(name, loc, parent)
    for k, (m, sc, dz) in enumerate(((FIRE10[0], 1.0, 0.0), (FIRE10[1], 0.72, -0.1), (FIRE10[2], 0.42, -0.2))):
        prim("cone", f"{name}_{k}", (0, -0.1 * k, 0.55 * s + dz * s), (0.8 * s * sc, 0.8 * s * sc, 1.9 * s * sc), m, g, seg=10, r2=0.05)
        prim("sphere", f"{name}_b{k}", (0, -0.1 * k, dz * s), (0.8 * s * sc,) * 3, m, g, sub=1, smooth=True)
    FLAMES.append(g)
    return g


def smoke_group(name, parent, n, box_):
    g = empty(name, (0, 0, 0), parent)
    for k in range(n):
        prim("sphere", f"{name}{k}", (R10.uniform(-box_[0], box_[0]), R10.uniform(-box_[1], box_[1]), R10.uniform(0, box_[2])),
             (R10.uniform(0.8, 1.5),) * 3, SMOKE_M, g, sub=2, smooth=True)
    return g


# the house on fire (a prop that sits on Leo's house)
HFIRE = prop("house_fire")
for k, x in enumerate((-3.8, 3.8)):
    flame(f"hf_win{k}", (x, -5.3, HH * 0.55 + 0.4), 1.2, HFIRE)
for k, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
    flame(f"hf_roof{k}", (x, R10.uniform(-1.5, 1.5), HH * 1.45), 2.0, HFIRE)
HSMOKE = smoke_group("hf_smoke", HFIRE, 26, (6, 4, 18))
HSMOKE.location = (0, 0, HH * 1.5)
HFIRE_LIGHTS = [point_light(f"hf_light{k}", (x, -7.0, HH * 0.6), 0, (1.0, 0.5, 0.2), 1.5, HFIRE)[0] for k, x in enumerate((-4, 4))]
HFIRE_TOP_D, _ = point_light("hf_light_top", (0, 0, HH * 1.6 + 3), 0, (1.0, 0.45, 0.2), 3.0, HFIRE)

# the bedroom
WALL = mat(hexc("#e9d9c0"), rough=0.83)
box("rm_floor", (14, 12, 0.2), RM + V(0, 0, 0.1), mat(hexc("#9a6a3c"), rough=0.78), bevel=0)
box("rm_back", (14, 0.4, 8), RM + V(0, 6, 4), WALL, bevel=0)
box("rm_left", (0.4, 12, 8), RM + V(-7, 0, 4), WALL, bevel=0)
box("rm_right", (0.4, 12, 8), RM + V(7, 0, 4), WALL, bevel=0)
box("rm_ceil", (14.4, 12.4, 0.3), RM + V(0, 0, 8.1), WALL, bevel=0)
box("rm_front_l", (4.5, 0.4, 8), RM + V(-4.75, -6, 4), WALL, bevel=0)
box("rm_front_r", (4.5, 0.4, 8), RM + V(4.75, -6, 4), WALL, bevel=0)
box("rm_front_top", (5, 0.4, 2.6), RM + V(0, -6, 6.7), WALL, bevel=0)
box("rm_bed", (4.2, 6.0, 1.2), RM + V(3.6, 2.6, 0.8), mat(hexc("#4a6fd9"), rough=0.61), bevel=0.15)
box("rm_pillow", (2.4, 1.2, 0.5), RM + V(3.6, 5.0, 1.6), C["white"], bevel=0.2)
box("rm_window", (3, 0.2, 2.4), RM + V(-2.5, 5.8, 4.6), emat("rm_win", hexc("#ff8a3a"), 2.0), bevel=0.05)
box("rm_toybox", (1.6, 1.2, 1.2), RM + V(-1.6, 4.6, 0.8), C["red"], bevel=0.1)
for k, (x, y, s) in enumerate(((6.4, 3.0, 1.3), (6.4, -2.0, 1.1), (-6.4, -2.6, 1.2), (1.0, 5.6, 1.0), (5.0, 5.6, 1.4), (-6.4, 1.2, 0.9))):
    flame(f"rm_fl{k}", RM + V(x, y, 0.4), s, None)
RSMOKE = smoke_group("rm_smoke", None, 30, (6, 5, 0.6))
RSMOKE.location = RM + V(0, 0, 7.3)
RM_LIGHTS = [point_light(f"rm_light{k}", RM + V(x, y, 2.5), 0, (1.0, 0.5, 0.22), 1.2)[0]
             for k, (x, y) in enumerate(((5.5, 2.0), (-5.5, -1.5), (2.5, 5.0)))]
LILY_SPOT = RM + V(-5.4, 4.6, 0.2)


def fire_flicker(f0, f1, lights, base, groups=None):
    rr = random.Random(f0)
    f = f0
    while f <= f1:
        for d in lights:
            key(d, "energy", f, base * rr.uniform(0.6, 1.25), "LINEAR")
        for g in (groups if groups is not None else FLAMES):
            key_scale(g, f, rr.uniform(0.8, 1.2), "LINEAR")
        f += 3


def fire_off(f):
    for g in FLAMES:
        key_scale(g, f, 1.0)
    for d in HFIRE_LIGHTS + [HFIRE_TOP_D] + RM_LIGHTS:
        key(d, "energy", f, 0)


def house_fire(f0, f1, used, size=1.0, grow=0):
    used.add(HFIRE)
    key_loc(HFIRE, f0, V(HX, 18, 0))
    hf = [g for g in FLAMES if g.parent is HFIRE]
    if grow:
        for g in hf:
            key_scale(g, f0, 0.05, "LINEAR")
        fire_flicker(f0 + grow, f1, HFIRE_LIGHTS + [HFIRE_TOP_D], 9000 * size, hf)
        for d in HFIRE_LIGHTS + [HFIRE_TOP_D]:
            key(d, "energy", f0, 0, "LINEAR")
    else:
        fire_flicker(f0, f1, HFIRE_LIGHTS + [HFIRE_TOP_D], 9000 * size, hf)
    key_loc(HSMOKE, f0, (0, 0, HH * 1.5), "LINEAR")
    key_loc(HSMOKE, f1, (0, 0, HH * 1.5 + 3), "CONSTANT")


def room(f0, f1, smoke_z=7.3, expo=0.35):
    rf = [g for g in FLAMES if g.parent is None]
    fire_flicker(f0, f1, RM_LIGHTS, 1500, rf)
    key_loc(RSMOKE, f0, RM + V(0, 0, smoke_z), "LINEAR")
    key_loc(RSMOKE, f1, RM + V(0.5, 0, smoke_z - 0.4), "CONSTANT")
    exposure(f0, expo)


def sc10(kind="day", fill=0):
    def deco(fn):
        def body(f0, f1, used):
            fire_off(f0)
            small(LILY, f0)
            fn(f0, f1, used)
        body.__name__ = fn.__name__
        return sc9(kind, fill)(body)
    return deco


def point_at(a, f, target_r=True):
    a.arms_pose(f, (0, 0, 0), (-92, 0, 0), "CONSTANT")


def kid_laugh(a, f0, f1, seed=0):
    rr = random.Random(seed)
    f, s = f0 + rr.randint(0, 3), 1
    while f <= f1:
        key_rot(a.neck, f, (math.radians(-14 if s > 0 else 4), 0, 0), "BEZIER")
        f += 4
        s = -s
    key_rot(a.neck, f1 + 1, (0, 0, 0))


# ----------------------------------------------------------------------------- shots: the rule
@sc10()
def w_hook(f0, f1, used):
    street_walkers(f0, f1, used, TOWN[:14], X9 - 22, X9 + 22, 11)
    place(LEO, f0, V(X9, -1.2, 0.07), 0, "neutral", used)
    show_num(LEO, f0, "100", "gold", 1.3)
    cam(f0, f1, V(X9 + 2, -20, 13), V(X9, -1.2, 5.0), V(X9 + 0.3, -6.0, 6.6), V(X9, -1.2, 6.4), lens=28)


@sc10()
def w_first_word(f0, f1, used):
    a = KIDS10[0]
    place(a, f0, V(X9, -1.0, 0.07), 0, "smile", used)
    hi = f0 + 14
    show_num(a, f0, "100", "white", 1.3)
    show_num(a, hi, "99", "white", 1.3)
    a.face(hi, "open")
    a.face(hi + 6, "shock")
    a.wave(hi - 2, hi + 12)
    cam(f0, f1, V(X9 + 0.4, -6.8, 6.0), V(X9, -1.0, 5.6), V(X9 + 0.2, -5.6, 6.1), V(X9, -1.0, 5.8), lens=30)


@sc10()
def w_counters(f0, f1, used):
    pairs = [(KIDS10[1], KIDS10[2], -5.0), (KIDS10[3], KIDS10[4], 0.0), (KIDS10[5], KIDS10[6], 5.0)]
    for k, (a, b, dx) in enumerate(pairs):
        pa, pb = V(X9 + dx - 1.0, -1.5 + k * 0.4, 0.07), V(X9 + dx + 1.0, -1.5 + k * 0.4, 0.07)
        place(a, f0, pa, 70, "smile", used)
        place(b, f0, pb, -70, "smile", used)
        va, vb = 40 + k * 7, 23 + k * 5
        show_num(a, f0, str(va), "white", 0.95)
        t0 = f0 + 6 + k * 12
        talk(a, t0, t0 + 12)
        countdown(a, t0, t0 + 12, va, va - 3, "white", 0.95)
        talk(b, t0 + 14, t0 + 24)
        show_num(b, f0, str(vb), "white", 0.95)
        countdown(b, t0 + 14, t0 + 24, vb, vb - 2, "white", 0.95)
    cam(f0, f1, V(X9 + 4.0, -10.4, 7.0), V(X9, -1.0, 4.4), V(X9 + 3.4, -9.4, 6.6), V(X9, -1.0, 4.6), lens=24)


MEME_KIDS = [KIDS10[7], KIDS10[8], KIDS10[9]]
MEME_AT = [V(X9 - 3.0, 0.6, 0.07), V(X9, -1.0, 0.07), V(X9 + 3.0, 0.6, 0.07)]


def meme_cast(f0, used, counts=(3, 2, 1)):
    for a, p, c in zip(MEME_KIDS, MEME_AT, counts):
        place(a, f0, p, heading(p, V(X9, 3, 0)) + 180, "grin", used)
        show_num(a, f0, str(c), "white" if c > 1 else "red", 1.0)


@sc10()
def w_memes_wide(f0, f1, used):
    meme_cast(f0, used, (5, 4, 3))
    for k, a in enumerate(MEME_KIDS):
        a.cheer(f0 + k * 2, f1, 10)
        talk(a, f0 + k * 3, f1 - 4, "grin")
        countdown(a, f0 + 4 + k * 3, f1 - 6, (5, 4, 3)[k], (5, 4, 3)[k] - 1, "white", 1.0)
    cam(f0, f1, V(X9 - 2.5, -8.4, 4.8), V(X9, 0, 4.4), V(X9 - 2.2, -7.4, 4.8), V(X9, 0, 4.6), lens=26)


def meme_shot(k, f0, f1, used, word):
    meme_cast(f0, used, (4, 3, 2))
    a, p = MEME_KIDS[k], MEME_AT[k]
    v = (4, 3, 2)[k]
    shout = f0 + 3
    a.face(shout, "open")
    a.arms_pose(shout, (-160, 0, -25), (-160, 0, 25), "CONSTANT")
    show_num(a, f0, str(v), "white", 1.2)
    show_num(a, shout + 4, str(v - 1), "white" if v - 1 > 1 else "red", 1.3)
    fw = V(math.sin(math.radians(heading(p, V(X9, 3, 0)) + 180)), -math.cos(math.radians(heading(p, V(X9, 3, 0)) + 180)), 0)
    eye = p + V(0, 0, 5.4)
    cam(f0, f1, eye + fw * 4.2 + V(0, 0, 0.6), eye + V(0, 0, 0.6), eye + fw * 3.4 + V(0, 0, 0.6), eye + V(0, 0, 0.7), lens=28)


@sc10()
def w_skibidi(f0, f1, used):
    meme_shot(0, f0, f1, used, "SKIBIDI")


@sc10()
def w_sigma(f0, f1, used):
    meme_shot(1, f0, f1, used, "SIGMA")


@sc10()
def w_bruh(f0, f1, used):
    meme_shot(2, f0, f1, used, "BRUH")


@sc10()
def w_max_zero(f0, f1, used):
    place(MAX, f0, V(X9, -1.0, 0.07), 0, "neutral", used)
    show_num(MAX, f0, "0", "grey", 1.3)
    MAX.face(f0 + 8, "open")
    MAX.arms_pose(f0 + 8, (-60, 0, -30), (-60, 0, 30), "BEZIER")
    MAX.face(f0 + 24, "neutral")
    key_rot(MAX.neck, f0 + 30, (math.radians(18), 0, 0), "BEZIER")
    key_rot(MAX.neck, f0 + 20, (0, 0, 0), "BEZIER")
    for k, a in enumerate(KIDS10[10:12]):
        p = V(X9 + (-2.6 if k else 2.6), 0.6, 0.07)
        place(a, f0, p, heading(p, V(X9, -1.0, 0)), "smile", used)
        talk(a, f0 + 4 + k * 6, f1 - 6)
    cam(f0, f1, V(X9 + 0.4, -8.0, 5.4), V(X9, -1.0, 5.0), V(X9 + 0.3, -6.8, 5.6), V(X9, -1.0, 5.4), lens=28)


@sc10()
def w_leo_silent(f0, f1, used):
    place(LEO, f0, V(X9 - 1.2, 6.4, 0.27), 30, "neutral", used)
    a = KIDS10[2]
    p = V(X9 + 1.4, 5.6, 0.27)
    place(a, f0, p, heading(p, V(X9 - 1.2, 6.4, 0)), "smile", used)
    talk(a, f0 + 2, f0 + 24)
    show_num(a, f0, "21", "white", 1.0)
    countdown(a, f0 + 2, f0 + 24, 21, 15, "white", 1.0)
    LEO.nod(f0 + 26, f1 - 4, 10, 10)
    show_num(LEO, f0, "100", "gold", 1.2)
    cam(f0, f1, V(X9 - 0.2, -1.6, 5.2), V(X9 - 0.2, 6.0, 5.2), V(X9 - 0.2, -0.6, 5.3), V(X9 - 0.2, 6.0, 5.4), lens=28)


@sc10()
def w_weird(f0, f1, used):
    place(LEO, f0, V(X9, 6.4, 0.27), 0, "sad", used)
    key_rot(LEO.neck, f0, (math.radians(18), 0, 0))
    for k, a in enumerate(KIDS10[3:9]):
        ang = math.radians(20 + k * 28)
        y = 6.4 + math.sin(ang) * 4.0
        p = V(X9 + math.cos(ang) * 4.6, y, 0.27 if 5.0 < y < 7.4 else (0.0 if y >= 7.4 else 0.07))
        place(a, f0, p, heading(p, V(X9, 6.4, 0)), "grin", used)
        point_at(a, f0)
        kid_laugh(a, f0, f1, k)
    cam(f0, f1, V(X9 + 0.5, -5.0, 8.4), V(X9, 6.0, 3.6), V(X9 + 0.3, -3.6, 8.0), V(X9, 6.0, 3.8), lens=26)


@sc10()
def w_leo_lily(f0, f1, used):
    place(LEO, f0, V(HX - 1.2, 9.0, 0.0), 30, "smile", used)
    place(LILY, f0, V(HX + 1.0, 8.6, 0.0), -40, "grin", used)
    small(LILY, f0)
    LILY.cheer(f0 + 4, f1, 10)
    bob(LILY, f0 + 4, f1, 0.25, 10)
    cam(f0, f1, V(HX + 0.5, 1.5, 4.2), V(HX, 8.8, 3.4), V(HX + 0.3, 2.6, 4.0), V(HX, 8.8, 3.4), lens=28)


def bob(a, f0, f1, amt, period):
    base = V(*a.root.location)
    a.bob(f0, f1, amt, period)
    key_loc(a.root, f1, base, "CONSTANT")


@sc10()
def w_leo_counter(f0, f1, used):
    place(LEO, f0, V(HX - 1.2, 9.0, 0.0), 0, "smile", used)
    key_rot(LEO.neck, f0, (math.radians(-22), 0, 0))
    show_num(LEO, f0, "100", "gold", 1.4)
    cam(f0, f1, V(HX - 1.0, 5.4, 3.6), V(HX - 1.2, 9.0, 6.4), V(HX - 1.0, 5.9, 3.8), V(HX - 1.2, 9.0, 6.6), lens=26)


# ----------------------------------------------------------------------------- the fire
@sc10("night", 600)
def w_night_house(f0, f1, used):
    house_fire(f0, f1, used, 0.6, grow=f1 - f0 - 12)
    cam(f0, f1, V(HX + 4, -12, 4.0), V(HX, 18, 6.0), V(HX + 3, -10, 4.2), V(HX, 18, 6.4), lens=24)


@sc10("night", 400)
def w_fire_wide(f0, f1, used):
    house_fire(f0, f1, used, 1.0)
    for k, a in enumerate(KIDS10[:8] + [MAX]):
        p = V(HX - 8 + k * 2.0, -6.4 + (k % 2) * 1.2, 0.27)
        place(a, f0, p, 180, "shock", used)
    shake(f0, f0 + 8, V(HX, -10.5, 7.5), 0.3, V(HX, 16, 9.0), 0.15)
    cam(f0 + 9, f1, V(HX, -10.5, 7.5), V(HX, 16, 9.0), V(HX + 0.5, -9.5, 7.3), V(HX, 16, 9.4), lens=22)


@sc10("night", 400)
def w_lily_window(f0, f1, used):
    house_fire(f0, f1, used, 1.0)
    place(LEO, f0, V(HX + 0.8, 2.0, 0.07), 180, "shock", used)
    key_rot(LEO.neck, f0, (math.radians(-12), 0, 0))
    for k, a in enumerate(KIDS10[:5]):
        p = V(HX - 5 + k * 2.4, -1.5, 0.07)
        place(a, f0, p, 180, "shock", used)
    cam(f0, f1, V(HX + 1.6, -3.6, 4.6), V(HX - 1, 13, 5.6), V(HX + 1.4, -2.6, 4.6), V(HX - 1, 13, 5.8), lens=26)


@sc10("night", 400)
def w_leo_runs_in(f0, f1, used):
    house_fire(f0, f1, used, 1.0)
    walk(LEO, f0, f1, V(HX + 0.5, 2.0, 0.07), V(HX, 12.4, 0.0), used, 6)
    LEO.face(f0, "shock")
    LEO.park(f1)
    cam(f0, f1, V(HX + 3.0, -4.0, 3.4), V(HX + 0.5, 6.0, 3.0), V(HX + 2.4, -2.0, 3.6), V(HX, 12.0, 3.4), lens=26)


@sc10("night", 150)
def w_lily_corner(f0, f1, used):
    room(f0, f1)
    sit(LILY, f0, LILY_SPOT, 140, "shock", used)
    small(LILY, f0)
    LILY.arms_pose(f0, (-60, 0, 20), (-60, 0, -20), "CONSTANT")
    key_rot(LILY.neck, f0, (math.radians(14), 0, 0))
    bob(LILY, f0, f1, 0.05, 4)                       # trembling
    no_num(LILY, f0)
    cam(f0, f1, RM + V(1.0, -5.0, 4.2), LILY_SPOT + V(0, 0, 1.6), RM + V(0.2, -3.6, 3.8), LILY_SPOT + V(0, 0, 1.6), lens=26)


LEO_IN = RM + V(-0.5, -3.6, 0.2)


@sc10("night", 150)
def w_leo_breath(f0, f1, used):
    room(f0, f1)
    place(LEO, f0, LEO_IN, heading(LEO_IN, LILY_SPOT), "neutral", used)
    show_num(LEO, f0, "100", "gold", 1.2)
    key_rot(LEO.neck, f0 + 20, (math.radians(-10), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0, (0, 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 40, (0, 0, 0), "BEZIER")
    fw = V(math.sin(math.radians(heading(LEO_IN, LILY_SPOT))), -math.cos(math.radians(heading(LEO_IN, LILY_SPOT))), 0)
    eye = LEO_IN + V(0, 0, 5.0)
    cam(f0, f1, eye + fw * 4.2 + V(0, 0, 0.6), eye + V(0, 0, 0.6), eye + fw * 3.2 + V(0, 0, 0.6), eye + V(0, 0, 0.8), lens=28)


@sc10("night", 150)
def w_leo_speaks(f0, f1, used):
    room(f0, f1)
    place(LEO, f0, LEO_IN, heading(LEO_IN, LILY_SPOT), "neutral", used)
    LEO.arms_pose(f0 + 6, (0, 0, 0), (-90, 0, 0), "BEZIER")
    b = next(b for b in T["beats"] if "w_leo_speaks" in b["shots"])
    for k, w in enumerate(b["words"]):
        f = frame(w["start"])
        show_num(LEO, f, str(99 - k), "gold", 1.2)
        LEO.face(f, "open")
        LEO.face(frame(w["end"]), "neutral")
    show_num(LEO, f0, "100", "gold", 1.2)
    sit(LILY, f0, LILY_SPOT, 140, "shock", used)
    small(LILY, f0)
    LILY.arms_pose(f0, (-60, 0, 20), (-60, 0, -20), "CONSTANT")
    no_num(LILY, f0)
    LILY.face(f1 - 18, "sad")
    key_rot(LILY.neck, f1 - 18, (math.radians(-10), 0, 0), "BEZIER")
    cam(f0, f1, RM + V(-4.4, 3.4, 3.2), LEO_IN + V(0, 0, 4.6), RM + V(-4.0, 2.8, 3.3), LEO_IN + V(0, 0, 4.7), lens=26)


def hand_in_hand(f0, f1, p0, p1, used, v0, v1):
    walk(LEO, f0, f1, p0, p1, used, 14)
    d = (V(*p1) - V(*p0)).normalized()
    side = V(d.y, -d.x, 0) * 1.6
    walk(LILY, f0, f1, V(*p0) - d * 1.2 + side, V(*p1) - d * 1.2 + side, used, 12)
    small(LILY, f0)
    no_num(LILY, f0)
    for f in range(f0, f1 + 2, 5):
        LEO.arms_pose(f, (0, 0, 0), (-25, 0, -30), "CONSTANT")
        LILY.arms_pose(f, (-25, 0, 30), (0, 0, 0), "CONSTANT")
    LEO.talk(f0, f1, "neutral", "open", 3)
    LILY.face(f0, "sad")
    countdown(LEO, f0, f1, v0, v1)


@sc10("night", 150)
def w_count_down(f0, f1, used):
    room(f0, f1, 7.1, 0.4)
    hand_in_hand(f0, f1, RM + V(-3.6, 3.0, 0.2), RM + V(-1.0, -3.0, 0.2), used, 92, 45)
    cam(f0, f1, RM + V(3.4, -5.4, 5.4), RM + V(-2.5, 1.5, 3.4), RM + V(3.0, -5.6, 5.2), RM + V(-1.5, -1.0, 3.4), lens=22)


@sc10("night", 150)
def w_lead_out(f0, f1, used):
    room(f0, f1, 7.0, 0.4)
    hand_in_hand(f0, f1, RM + V(-1.0, -2.0, 0.2), RM + V(0.0, -7.5, 0.2), used, 44, 1)
    cam(f0, f1, RM + V(-1.5, -12.0, 4.4), RM + V(-0.5, -3, 4.2), RM + V(-1.0, -13.0, 4.4), RM + V(0, -6, 4.2), lens=26)


@sc10("night", 300)
def w_out(f0, f1, used):
    house_fire(f0, f1, used, 0.8)
    hand_in_hand(f0, f1 - 8, V(HX, 12.4, 0.0), V(HX + 0.5, 8.0, 0.0), used, 1, 1)
    LEO.face(f1 - 8, "smile")
    LILY.face(f1 - 8, "grin")
    for k, a in enumerate(KIDS10[:8]):
        x = HX + (-1 if k % 2 else 1) * (4.5 + (k // 2) * 1.8)
        p = V(x, 6.4 - (k // 2) * 0.8, 0.27)
        place(a, f0, p, heading(p, V(HX, 10, 0)), "grin", used)
        a.cheer(f0 + k % 3, f1, 10)
    cam(f0, f1, V(HX + 2.5, -6.0, 4.2), V(HX, 9, 4.0), V(HX + 2.0, -4.6, 4.2), V(HX, 9, 4.0), lens=24)


@sc10("night", 400)
def w_counter_one(f0, f1, used):
    house_fire(f0, f1, used, 0.5)
    place(LEO, f0, V(HX + 0.5, 7.6, 0.0), 0, "neutral", used)
    show_num(LEO, f0, "1", "red", 2.0)
    key_rot(LEO.neck, f0 + 16, (math.radians(-26), 0, 0), "BEZIER")
    key_rot(LEO.neck, f0 + 4, (0, 0, 0), "BEZIER")
    LEO.face(f0 + 20, "shock")
    cam(f0, f1, V(HX + 0.6, 3.6, 4.0), V(HX + 0.5, 7.6, 6.8), V(HX + 0.6, 4.2, 4.2), V(HX + 0.5, 7.6, 7.0), lens=26)


@sc10("night", 500)
def w_leo_look(f0, f1, used):
    house_fire(f0, f1, used, 0.4)
    place(LEO, f0, V(HX + 0.5, 7.6, 0.0), 0, "neutral", used)
    show_num(LEO, f0, "1", "red", 1.4)
    LEO.face(f0 + 26, "smile")
    cam(f0, f1, V(HX + 0.5, 1.6, 5.6), V(HX + 0.5, 7.6, 5.6), V(HX + 0.5, 2.6, 5.6), V(HX + 0.5, 7.6, 5.7), lens=30)


@sc10("night", 500)
def w_end(f0, f1, used):
    house_fire(f0, f1, used, 0.4)
    place(LEO, f0, V(HX + 0.5, 7.6, 0.0), 0, "smile", used)
    show_num(LEO, f0, "1", "red", 1.4)
    place(LILY, f0, V(HX + 2.4, 7.0, 0.0), -30, "smile", used)
    small(LILY, f0)
    no_num(LILY, f0)
    cam(f0, f1, V(HX + 0.6, 2.6, 5.6), V(HX + 0.8, 7.6, 5.4), V(HX + 0.8, -2.0, 6.6), V(HX + 0.8, 7.6, 5.0), lens=30)


def EP_INIT():
    EP9_INIT()
    fire_off(1)
    key_loc(HFIRE, 1, PARK)
