"""Episode 3, "The Golden Button (Part 2)": Patryk presses the golden button.

Runs inside build_scene.py (story "shots_module"). It first loads the episode 2 module, so the
cast (Patryk, Max), props and helpers are shared, then adds the new props and shots.
"""
_p2 = os.path.join(HERE, "shots_ep2.py")
exec(compile(open(_p2).read(), _p2, "exec"))
R3 = random.Random(3033)

# ----------------------------------------------------------------------------- new props
DARK_DOME = mat(hexc("#141418"), rough=0.15, emit=0.0)
RED_RING = mat(hexc("#ff1a1a"), rough=0.3, emit=6.0)
make_button("bbutton")
_bp, _bred, _bgold = BTN["bbutton"]
B_DARK = prim("sphere", "bbutton_dark", (0, 0, 2.66), (0.46, 0.46, 0.3), DARK_DOME, _bp, sub=2, smooth=True)
prim("cyl", "bbutton_ring", (0, 0, 2.66), (0.56, 0.56, 0.06), RED_RING, _bp, seg=24)
_gl = bpy.data.lights.new("BlackGlow", "POINT")
_gl.energy = 70
_gl.color = (1.0, 0.12, 0.08)
_gl.shadow_soft_size = 0.6
_gl.use_shadow = False
_glo = link(bpy.data.objects.new("BlackGlow", _gl))
_glo.parent = _bp
_glo.location = (0, -0.6, 3.4)

p = prop("medal")
box("medal_ribbonL", (0.18, 0.05, 0.9), (-0.18, 0, 0.45), C["red"], p, 0.02, rot=(0, 0.35, 0))
box("medal_ribbonR", (0.18, 0.05, 0.9), (0.18, 0, 0.45), C["blue"], p, 0.02, rot=(0, -0.35, 0))
prim("cyl", "medal_disc", (0, -0.02, -0.12), (0.34, 0.34, 0.08), mat(hexc("#ffcc22"), rough=0.2, emit=0.8), p,
     rot=(math.radians(90), 0, 0), seg=24)
MEDAL = p

M_HOME = V(24, 8.0, 0.25)          # Max on his (small again) front lawn
B_SPOT = V(27.5, 9.6, 0.25)        # where the black button glows
EXPO0 = 0.15

EP_NIGHT = EP_NIGHT | {"p2_night_town", "p2_night_max", "p2_glow_reveal", "p2_black_button", "p2_black_close",
                       "p2_max_reach_black", "p2_town_night_wide", "p2_patryk_window", "p2_max_smirk"}
EP_FLIP = EP_FLIP | {"p2_crowd_turn", "p2_lift", "p2_lift_squeak", "p2_medal"}
_EP2_INIT = EP_INIT


def EP_INIT():
    _EP2_INIT()
    max_top(1, 90.0)
    key(SC.view_settings, "exposure", 1, EXPO0)
    key_scale(PROPS["streetcash"], 1, 1.0)
    key_scale(PROPS["moneymtn"], 1, 1.0)
    key_scale(MEDAL, 1, 1.0)
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", 1, True)
    key(gold, "hide_render", 1, False)
    key(_bred, "hide_render", 1, True)
    key(_bgold, "hide_render", 1, True)
    key(B_DARK, "hide_render", 1, False)


def gold_button(f):
    _, red, gold = BTN["pbutton"]
    key(red, "hide_render", f, True)
    key(gold, "hide_render", f, False)


def appear(a, f, k, pos, used, face="shock"):
    """Reverse poof: the actor pops back into existence at frame f (k < 0: no cloud)."""
    key_scale(a.root, f - 1, 0.01, "CONSTANT")
    key_scale(a.root, f, 0.01, "BEZIER")
    key_scale(a.root, f + 5, 1.15, "BEZIER")
    key_scale(a.root, f + 9, 1.0, "CONSTANT")
    a.face(f, face)
    if k >= 0:
        p_ = PROPS[f"poof{k}"]
        key_loc(p_, f, V(*pos))
        for b in POOFS[k]:
            key_scale(b, f - 1, 0.01, "CONSTANT")
            key_scale(b, f, 0.4, "BEZIER")
            key_scale(b, f + 5, 1.0 if "poofs" in b.name else 1.25, "BEZIER")
            key_scale(b, f + 13, 0.01, "CONSTANT")
        used.add(p_)


def hidden_from_start(a, f0):
    key_scale(a.root, f0, 0.01, "CONSTANT")


def flash(f, peak=3.2, rise=4, hold=0, fall=18):
    key(SC.view_settings, "exposure", f, EXPO0, "BEZIER")
    key(SC.view_settings, "exposure", f + rise, peak, "BEZIER")
    if hold:
        key(SC.view_settings, "exposure", f + rise + hold, peak, "BEZIER")
    key(SC.view_settings, "exposure", f + rise + hold + fall, EXPO0, "CONSTANT")


def black_button(f0, used):
    key_loc(_bp, f0, B_SPOT)
    key_rot(_bp, f0, (0, 0, math.radians(-30)))
    used.add(_bp)


def street_people(f0, used, n=10, face="smile"):
    out = []
    for k in range(n):
        a = CROWD[k]
        x = -18 + k * 4 + R3.uniform(-0.5, 0.5)
        pos = V(x, 6.2 if k % 2 else 4.4, 0.3)
        a.place(f0, pos, R3.uniform(-25, 25), face)
        used.add(a)
        out.append((a, pos))
    return out


# ----------------------------------------------------------------------------- shots
@shot
def p2_town_empty(f0, f1, used):
    street(f0, used)
    road_cash(f0, used)
    mtn(f0, used)
    PATRYK.place(f0, P_ROAD, -15, "sad")
    ear_flop(f0 + 6, f1, 14, 10)
    used.add(PATRYK)
    mid = f0 + int((f1 - f0) * 0.75)
    cam(f0, mid, V(-30, -55, 42), V(2, 2, 1), V(-3, -11, 4.8), V(2, 0.5, 3.4), lens=24, lens1=28)
    shake(mid, f1, V(-3, -11, 4.8), 0.1)


@shot
def p2_patryk_alone(f0, f1, used):
    street(f0, used)
    road_cash(f0, used)
    mtn(f0, used)
    PATRYK.place(f0, P_ROAD, -15, "sad")
    squeak_anim(f0, "sad")
    key_rot(PATRYK.neck, f0 + 18, (math.radians(10), 0, 0), "BEZIER")
    used.add(PATRYK)
    h = P_ROAD + V(0, 0, 4.6)
    cam(f0, f1, h + V(-1.0, -4.8, 0.2), h, h + V(-0.8, -3.9, 0.1), h, lens=32)


@shot
def p2_patryk_decide(f0, f1, used):
    mtn(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "neutral")
    gold_button(f0)
    PATRYK.face(f0 + 14, "smirk")
    PATRYK.nod(f0 + 14, f1, 10, 10)
    h = P_YARD + V(0, 0, 4.7)
    cam(f0, f1, h + V(1.2, -4.4, -0.3), h, h + V(0.8, -3.3, -0.2), h, lens=34)


@shot
def p2_squeak_gold(f0, f1, used):
    mtn(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "open")
    gold_button(f0)
    PATRYK.arms_pose(f0, (0, 0, 0), (-175, 0, 10), "CONSTANT")
    squeak_anim(f0, "grin")
    h = P_YARD + V(0, 0, 4.2)
    cam(f0, f1, h + V(1.8, -5.0, -2.2), h + V(0, 0, 0.6), h + V(1.6, -4.4, -2.1), h + V(0, 0, 0.6), lens=26)


@shot
def p2_press_gold(f0, f1, used):
    mtn(f0, used)
    with_button(PATRYK, f0, P_YARD, 0, "pbutton", used, "grin")
    gold_button(f0)
    PATRYK.arms_pose(f0, (0, 0, 0), (-175, 0, 10), "CONSTANT")
    press(PATRYK, f0 + 8, "pbutton", f0 + 3)
    sp = PROPS["sparkle"]
    key_loc(sp, f0, P_YARD + STAND_OFF)
    used.add(sp)
    for j, s_ in enumerate(SPARKS):
        key_scale(s_, f0, 0.6, "CONSTANT")
        key_scale(s_, f0 + 8, 0.6, "BEZIER")
        key_scale(s_, f0 + 14, 2.2, "CONSTANT")
    flash(f0 + 9, 3.0, 6, max(0, f1 - f0 - 15), 0)
    d = P_YARD + STAND_OFF + V(0, 0, 2.7)
    cam(f0, f1, d + V(1.0, -2.6, 1.0), d, d + V(0.8, -2.0, 0.8), d, lens=30)


@shot
def p2_flash_aerial(f0, f1, used):
    street(f0, used)
    mtn(f0, used)
    key(SC.view_settings, "exposure", f0, 3.0, "BEZIER")
    key(SC.view_settings, "exposure", f0 + 22, EXPO0, "CONSTANT")
    sc_ = PROPS["streetcash"]
    key_scale(sc_, f0, 1.0, "CONSTANT")
    key_scale(sc_, f0 + 10, 1.0, "BEZIER")
    key_scale(sc_, f0 + 20, 0.01, "CONSTANT")
    PATRYK.place(f0, P_YARD, 0, "grin")
    used.add(PATRYK)
    cam(f0, f1, V(-20, -60, 52), V(10, 8, 0), V(-14, -50, 44), V(10, 8, 0), lens=26, interp="LINEAR")


@shot
def p2_return_street(f0, f1, used):
    mtn(f0, used)
    ppl = street_people(f0, used, 9, "shock")
    for k, (a, pos) in enumerate(ppl):
        hidden_from_start(a, f0)
        appear(a, f0 + 2 + k * 3, k % 6 if k < 6 else -1, pos, used, "shock")
        a.face(f0 + 12 + k * 3, "grin")
    PATRYK.place(f0, V(0, 0.5, 0.1), 180, "grin")
    used.add(PATRYK)
    cam(f0, f1, V(1.5, -8.5, 4.6), V(-2, 6, 3.0), V(0.5, -7.5, 4.4), V(-2, 6, 3.0), lens=24)


@shot
def p2_return_square(f0, f1, used):
    picks = list(range(10, 30))
    for k, i in enumerate(picks):
        a = CROWD[i]
        s_ = SQ_SPOTS[k + 6]
        pos = V(*s_)
        a.place(f0, pos, R3.uniform(-15, 15), "shock")
        used.add(a)
        hidden_from_start(a, f0)
        appear(a, f0 + 2 + (k % 10) * 2, k % 6 if k < 6 else -1, pos, used, "shock")
        a.face(f0 + 16 + k % 5, "grin")
        a.cheer(f0 + 18 + k % 4, f1, 8)
    cam(f0, f1, V(100, -60.5, 7.5), V(100, -44, 3.6), V(100, -59, 7.0), V(100, -44, 3.8), lens=24)


@shot
def p2_max_appear(f0, f1, used):
    mtn(f0, used)
    MAXB.place(f0, M_TOP, -10, "shock")
    used.add(MAXB)
    hidden_from_start(MAXB, f0)
    appear(MAXB, f0 + 4, 0, M_TOP, used, "shock")
    MAXB.face(f0 + 22, "grin")
    MAXB.cheer(f0 + 24, f1, 8)
    cam(f0, f1, V(21.5, 0.5, 2.4), V(27, 10.8, 7.0), V(22.5, 0.5, 2.8), V(27, 10.8, 6.8), lens=24)


@shot
def p2_mountain_vanish(f0, f1, used):
    max_top(f0, 90.0)
    m_ = PROPS["moneymtn"]
    key_loc(m_, f0, MTN)
    used.add(m_)
    key_scale(m_, f0, 1.0, "CONSTANT")
    key_scale(m_, f0 + 4, 1.0, "BEZIER")
    key_scale(m_, f0 + 14, 0.01, "CONSTANT")
    MAXB.place(f0, M_TOP, -10, "grin")
    MAXB.face(f0 + 4, "shock")
    MAXB.arms_pose(f0 + 6, (-160, 0, -30), (-160, 0, 30))
    ground = V(MTN.x, MTN.y, 0.25)
    key_loc(MAXB.root, f0 + 6, M_TOP, "BEZIER")
    key_loc(MAXB.root, f0 + 8, M_TOP + V(0, 0, 0.6), "BEZIER")
    key_loc(MAXB.root, f0 + 18, ground, "CONSTANT")
    key_scale(MAXB.root, f0 + 18, (1.15, 1.15, 0.8), "BEZIER")
    key_scale(MAXB.root, f0 + 22, 1.0, "CONSTANT")
    dust_puff(f0 + 17, ground, 12)
    used.add(PROPS["dust"])
    used.add(MAXB)
    cam(f0, f1, V(20.5, -2.5, 4.6), V(27, 10.8, 3.6), V(21, -2.0, 4.2), V(27, 10.8, 2.6), lens=26)
    shake(f0 + 18, f0 + 26, V(21, -2.0, 4.2), 0.18)


@shot
def p2_mansion_shrink(f0, f1, used):
    pop_scale(MAX_STACK, f0 + 4, f1 - 6, 90.0, 9.0, lambda f, v, i: max_top(f, v, i))
    MAXB.place(f0, V(25, 6.5, 0.25), 180, "shock")
    used.add(MAXB)
    dust_puff(f0 + 6, (24, 18, 0), 16)
    used.add(PROPS["dust"])
    cam(f0, f1, V(16.5, -9, 3.0), V(24, 18, 40), V(16, -10, 3.4), V(24, 18, 6), lens=21)


@shot
def p2_broke_street(f0, f1, used):
    max_top(f0, 9.0)
    key_loc(PROPS["streetcash"], f0, PARK)
    ppl = street_people(f0, used, 10, "grin")
    for k, (a, _) in enumerate(ppl):
        (a.wave if k % 2 else a.bob)(f0 + k, f1)
    PATRYK.place(f0, V(2, 1.0, 0.1), 10, "grin")
    used.add(PATRYK)
    cam(f0, f1, V(-14, -9, 6), V(-8, 8, 2.5), V(4, -9, 6), V(10, 8, 2.5), lens=24, interp="LINEAR")


@shot
def p2_crowd_cheer(f0, f1, used):
    max_top(f0, 9.0)
    ppl = street_people(f0, used, 10, "grin")
    for k, (a, _) in enumerate(ppl):
        a.cheer(f0 + k % 4, f1, 8)
    cam(f0, f1, V(-3, -3.5, 4.2), V(-4, 6, 4.0), V(-1.5, -3.0, 4.2), V(-2, 6, 4.0), lens=26)


def lifted_crowd(f0, f1, used, raise_patryk=True):
    for k in range(26):
        a = CROWD[k]
        s_ = SQ_SPOTS[k]
        a.place(f0, V(*s_), 180, "grin")
        a.cheer(f0 + k % 5, f1, 8)
        used.add(a)
    pz = 3.6 if raise_patryk else 0.3
    PATRYK.place(f0, V(100, -45, pz), 180, "grin")
    PATRYK.cheer(f0 + 2, f1, 10)
    used.add(PATRYK)


@shot
def p2_crowd_turn(f0, f1, used):
    for k in range(26):
        a = CROWD[k]
        s_ = SQ_SPOTS[k]
        a.place(f0, V(*s_), 0, "smile")
        key_rot(a.root, f0 + 6 + k % 6, (0, 0, 0), "BEZIER")
        key_rot(a.root, f0 + 16 + k % 6, (0, 0, math.radians(180)), "CONSTANT")
        a.face(f0 + 16 + k % 6, "grin")
        used.add(a)
    PATRYK.place(f0, V(103.2, -37.5, 0.3), 20, "shock")
    used.add(PATRYK)
    cam(f0, f1, V(100, -29, 6.4), V(100, -44, 3.6), V(100, -30.5, 6.2), V(100, -44, 3.8), lens=24)


@shot
def p2_lift(f0, f1, used):
    lifted_crowd(f0, f1, used)
    key_loc(PATRYK.root, f0, V(100, -45, 0.3), "BEZIER")
    key_loc(PATRYK.root, f0 + 14, V(100, -45, 3.6), "CONSTANT")
    cam(f0, f1, V(100, -34, 3.0), V(100, -45, 6.2), V(100, -35.5, 3.4), V(100, -45, 6.6), lens=24)


@shot
def p2_lift_squeak(f0, f1, used):
    lifted_crowd(f0, f1, used)
    squeak_anim(f0, "grin")
    h = V(100, -45, 3.6 + 4.6)
    cam(f0, f1, h + V(0.8, 4.4, -1.2), h, h + V(0.6, 3.6, -1.0), h, lens=30)


@shot
def p2_medal(f0, f1, used):
    for k in range(20):
        a = CROWD[k]
        a.place(f0, V(*SQ_SPOTS[k + 8]), 0, "grin")
        a.cheer(f0 + 12 + k % 4, f1, 8)
        used.add(a)
    MAYOR.place(f0, V(98.0, -64.5, 0.8), 160, "smile")
    MAYOR.talk(f0, f0 + 10, "smile")
    MAYOR.arms_pose(f0, (-80, 0, -10), (-80, 0, 10), "CONSTANT")
    used.add(MAYOR)
    PATRYK.place(f0, V(101.6, -64.5, 0.8), 200, "grin")
    used.add(PATRYK)
    # the medal hangs on Patryk's chest from f0+10 (he faces ~+y)
    mpos = V(101.6, -64.5, 0.8) + rotz(V(0, -0.58, 3.45), 200)
    key_loc(MEDAL, f0, mpos)
    key_rot(MEDAL, f0, (0, 0, math.radians(200)))
    key_scale(MEDAL, f0, 0.01, "CONSTANT")
    key_scale(MEDAL, f0 + 10, 0.01, "BEZIER")
    key_scale(MEDAL, f0 + 15, 1.3, "BEZIER")
    key_scale(MEDAL, f0 + 19, 1.0, "CONSTANT")
    used.add(MEDAL)
    sp = PROPS["sparkle"]
    key_loc(sp, f0, mpos + V(0, 0, -2.7))
    used.add(sp)
    for j, s_ in enumerate(SPARKS):
        key_scale(s_, f0 + 9, 0.01, "CONSTANT")
        key_scale(s_, f0 + 13 + j % 3, 0.9, "BEZIER")
        key_scale(s_, f1, 0.5, "CONSTANT")
    cam(f0, f1, V(100.6, -56, 5.0), V(100.4, -64.5, 4.2), V(100.6, -57.5, 5.0), V(100.6, -64.5, 4.4), lens=30)


def night_town_state(f0):
    set_night(f0)
    max_top(f0, 9.0)


@shot
def p2_night_town(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    cam(f0, f1, V(-26, -2.5, 6.5), V(20, 10, 3), V(-22, -2.5, 6.0), V(22, 10, 3), lens=24, interp="LINEAR")


@shot
def p2_night_max(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    MAXB.place(f0, M_HOME, -20, "sad")
    key_rot(MAXB.neck, f0, (math.radians(12), 0, 0))
    used.add(MAXB)
    h = M_HOME + V(0, 0, 4.6)
    cam(f0, f1, h + V(-1.6, -5.0, 0.2), h, h + V(-1.2, -4.2, 0.1), h, lens=32)


@shot
def p2_glow_reveal(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    MAXB.place(f0, M_HOME, -20, "sad")
    key_rot(MAXB.root, f0 + 8, (0, 0, math.radians(-20)), "BEZIER")
    key_rot(MAXB.root, f0 + 20, (0, 0, math.radians(-150)), "CONSTANT")
    MAXB.face(f0 + 20, "shock")
    used.add(MAXB)
    cam(f0, f1, V(30.5, 3.0, 2.2), V(25.5, 9.0, 3.2), V(30.0, 3.6, 2.4), V(26.2, 9.2, 2.9), lens=26)


@shot
def p2_black_button(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    d = B_SPOT + V(0, 0, 2.7)
    cam(f0, f1, d + V(-1.2, -4.4, 1.4), d, d + V(-0.8, -3.0, 0.9), d, lens=30)


@shot
def p2_black_close(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    d = B_SPOT + V(0, 0, 2.7)
    cam(f0, f1, d + V(0.6, -2.4, 0.8), d, d + V(0.4, -1.6, 0.5), d, lens=36, lens1=44)


@shot
def p2_max_reach_black(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    # Max stands so the button is under his right hand
    facing = -30
    pos = B_SPOT - rotz(STAND_OFF, facing)
    MAXB.place(f0, pos, facing, "neutral")
    MAXB.arms_pose(f0, (0, 0, 0), (-60, 0, 8), "CONSTANT")
    MAXB.arms_pose(f0 + 20, (0, 0, 0), (-78, 0, 8))
    MAXB.face(f0 + 16, "smirk")
    used.add(MAXB)
    h = pos + V(0, 0, 3.6)
    cam(f0, f1, h + rotz(V(-2.2, -4.0, 0.6), facing), h, h + rotz(V(-1.6, -3.2, 0.5), facing), h, lens=30)


@shot
def p2_town_night_wide(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    cam(f0, f1, V(-10, -70, 46), V(14, 12, 0), V(0, -62, 40), V(18, 12, 0), lens=30, interp="LINEAR")


@shot
def p2_patryk_window(f0, f1, used):
    night_town_state(f0)
    PATRYK.place(f0, P_YARD + V(1.0, -1.0, 0), 60, "shock")
    squeak_anim(f0, "shock")
    used.add(PATRYK)
    h = P_YARD + V(1.0, -1.0, 4.6)
    cam(f0, f1, h + V(2.6, -3.8, 0.2), h, h + V(2.0, -3.0, 0.1), h, lens=32)


@shot
def p2_max_smirk(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    facing = -30
    pos = B_SPOT - rotz(STAND_OFF, facing)
    MAXB.place(f0, pos, facing, "smirk")
    MAXB.arms_pose(f0, (0, 0, 0), (-78, 0, 8), "CONSTANT")
    used.add(MAXB)
    h = pos + V(0, 0, 4.7)
    cam(f0, f1, h + rotz(V(0.4, -4.4, -0.6), facing), h, h + rotz(V(0.3, -3.4, -0.5), facing), h, lens=34)


@shot
def p2_cash_close(f0, f1, used):
    street(f0, used)
    mtn(f0, used)
    cam(f0, f1, V(-44.5, 4.5, 2.6), V(-44, 10.5, 0.6), V(-41.5, 4.8, 2.4), V(-41, 10.5, 0.6), lens=26, interp="LINEAR")


@shot
def p2_black_orbit(f0, f1, used):
    night_town_state(f0)
    black_button(f0, used)
    d = B_SPOT + V(0, 0, 2.7)
    cam(f0, f1, d + V(-2.4, -2.0, 0.5), d, d + V(1.6, -2.6, 0.6), d, lens=34)
