"""Make captions, music + sound effects, and mux the final reel.

python compose.py audio      -> build/captions.ass, build/music.wav, build/sfx.wav, build/mix.wav
python compose.py video      -> build/liars_house.mp4 (needs build/frames/f_####.png)
"""
import json, math, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, os.environ.get("REEL_BUILD", "build"))
STORY = json.load(open(os.path.join(HERE, os.environ.get("REEL_STORY", "story.json"))))
SR = 48000
T = json.load(open(os.path.join(BUILD, "timings.json")))
SHOTS = json.load(open(os.path.join(BUILD, "shots_frames.json")))
FPS = 30
DUR = (SHOTS[-1]["f1"]) / FPS
LAND = bool(STORY.get("landscape"))          # 16:9 (YouTube) instead of 9:16
W, H = (1920, 1080) if LAND else (1080, 1920)
CX = W // 2
Y_WORD, Y_LABEL, Y_END0, Y_END1 = (880, 120, 470, 600) if LAND else (1180, 430, 1100, 1250)
FS = 0.75 if LAND else 1.0


def at(name, offset_frames=0):
    s = next(x for x in SHOTS if x["name"] == name)
    return (s["f0"] - 1 + offset_frames) / FPS


# ----------------------------------------------------------------------------- captions
def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def captions():
    z = lambda v: int(round(v * FS))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Lilita One,{z(128)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,{z(10)},5,5,40,40,0,1
Style: Key,Lilita One,{z(150)},&H0033E1FF,&H0033E1FF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,{z(11)},5,5,40,40,0,1
Style: End,Lilita One,{z(118)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,{z(10)},5,5,40,40,0,1
Style: Label,Lilita One,{z(76)},&H00FFFFFF,&H00FFFFFF,&H00301C12,&H00000000,0,0,0,0,100,100,2,0,3,{z(18)},0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    words = [w for b in T["beats"] for w in b["words"]]
    words[0]["start"] = 0.0
    lines = []
    pop = rf"{{\pos({CX},{Y_WORD})\fscx65\fscy65\t(0,80,\fscx114\fscy114)\t(80,150,\fscx100\fscy100)}}"
    for i, w in enumerate(words):
        end = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.4
        end = min(end, w["end"] + 0.6)
        txt = w["word"] if w.get("keep_punct") else w["word"].strip(",.!?:;\"")
        if not txt:
            continue
        style = "Key" if w["key"] else "Word"
        lines.append(f"Dialogue: 0,{ass_time(w['start'])},{ass_time(end)},{style},,0,0,0,,{pop}{txt}")
    # top label cards ("DAY 3", "$1,000,000", ...) for beats that have one
    beats = T["beats"]
    for j, (b, sb) in enumerate(zip(beats, STORY["beats"])):
        if not sb.get("label"):
            continue
        t0 = b["start"] if j else 0.0
        t1 = beats[j + 1]["start"] if j + 1 < len(beats) else DUR
        col = r"\c&H33E1FF&" if sb["label"].startswith("$") else ""
        lines.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1 - 0.05)},Label,,0,0,0,,"
                     rf"{{\pos({CX},{Y_LABEL})\fscx50\fscy50\t(0,90,\fscx108\fscy108)\t(90,160,\fscx100\fscy100)\fad(0,120)" + col + "}" + sb["label"])
    # a big two-line hook title over the first seconds ("hook_title": {"lines": [...], "end": seconds})
    HT = STORY.get("hook_title")
    if HT:
        for k, ln in enumerate(HT["lines"]):
            t0 = 0.05 + k * 0.18
            y = Y_LABEL + z(40) + k * z(150)
            lines.append(f"Dialogue: 2,{ass_time(t0)},{ass_time(HT['end'])},{'End' if k == 0 else 'Key'},,0,0,0,,"
                         rf"{{\pos({CX},{y})\frz{-4 if k == 0 else 3}\fscx35\fscy35\t(0,110,\fscx118\fscy118)\t(110,200,\fscx100\fscy100)\fad(0,150)}}" + ln)
    END = STORY.get("end_card", ["FOLLOW FOR", "PART 2!"])
    t_end0 = words[-1]["end"] + 0.45
    lines.append(f"Dialogue: 0,{ass_time(t_end0)},{ass_time(DUR)},End,,0,0,0,,"
                 rf"{{\pos({CX},{Y_END0})\fscx40\fscy40\t(0,120,\fscx110\fscy110)\t(120,220,\fscx100\fscy100)}}" + END[0])
    lines.append(f"Dialogue: 0,{ass_time(t_end0 + 0.15)},{ass_time(DUR)},Key,,0,0,0,,"
                 rf"{{\pos({CX},{Y_END1})\fscx40\fscy40\t(0,120,\fscx110\fscy110)\t(120,220,\fscx100\fscy100)}}" + END[1])
    open(os.path.join(BUILD, "captions.ass"), "w").write(head + "\n".join(lines) + "\n")
    print("captions:", len(lines))


# ----------------------------------------------------------------------------- synthesis
def env_adsr(n, a=0.005, d=0.15, s=0.0, r=0.05):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    e *= np.where(t > a, s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)), 1)
    tail = int(r * SR)
    if tail and n > tail:
        e[-tail:] *= np.linspace(1, 0, tail)
    return e


def tone(freq, dur, kind="sine", **env):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t
    if kind == "sine":
        w = np.sin(ph)
    elif kind == "square":
        w = np.sign(np.sin(ph)) * 0.5 + 0.5 * np.sin(ph)
    elif kind == "tri":
        w = 2 / np.pi * np.arcsin(np.sin(ph))
    elif kind == "pluck":
        w = sum(np.sin(ph * k) / k * (0.75 ** k) for k in range(1, 7))
    return w * env_adsr(n, **env)


def lowpass(x, cutoff):
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def add(buf, sig, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def music(total):
    cfg = STORY.get("music", {})
    if cfg is False:                   # "music": false -> voice and sound effects only
        return np.zeros(int(total * SR))
    bpm = cfg.get("bpm", 124)
    beat = 60 / bpm
    buf = np.zeros(int(total * SR) + SR)
    prog = [(60, [60, 64, 67]), (55, [55, 59, 62, 67]), (57, [57, 60, 64]), (53, [53, 57, 60, 65])]
    if cfg.get("mode") == "minor":     # Am - F - C - G, a little mysterious
        prog = [(57, [57, 60, 64]), (53, [53, 57, 60, 65]), (60, [60, 64, 67]), (55, [55, 59, 62, 67])]
    rng = np.random.default_rng(3)
    hat = rng.standard_normal(int(0.04 * SR)) * env_adsr(int(0.04 * SR), 0.001, 0.012)
    hat = hat - lowpass(hat, 6000)
    kick_n = int(0.18 * SR)
    tk = np.arange(kick_n) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 18)
    melody = [72, 74, 76, 79, 76, 74, 72, 67, 69, 72, 74, 72, 69, 67, 65, 67]
    if cfg.get("mode") == "minor":
        melody = [69, 72, 76, 74, 72, 71, 69, 64, 65, 69, 72, 71, 69, 67, 64, 67]
    t = 0.0
    bar = 0
    while t < total:
        root, chord = prog[bar % 4]
        for b in range(4):
            tb = t + b * beat
            add(buf, kick, tb, 0.55)
            add(buf, hat, tb + beat / 2, 0.18)
            add(buf, tone(midi(root - 12), beat * 0.9, "tri", d=0.25, s=0.3), tb, 0.30)
            for k, n in enumerate(chord):
                add(buf, tone(midi(n), beat * 0.45, "pluck", d=0.12), tb + beat / 2 + k * 0.012, 0.07)
        if bar % 2 == 1:
            for k in range(8):
                m = melody[(bar * 4 + k) % len(melody)]
                add(buf, tone(midi(m), beat * 0.4, "square", d=0.09), t + k * beat / 2, 0.035)
        t += 4 * beat
        bar += 1
    buf = buf[: int(total * SR)]
    for a_, b_, g in STORY.get("duck_music", []):          # dramatic dips, e.g. after the twist
        i0, i1 = int(at(a_) * SR), int(at(b_) * SR)
        r = int(0.12 * SR)
        env = np.ones(len(buf))
        env[i0:i1] = g
        env[max(0, i0 - r):i0] = np.linspace(1, g, i0 - max(0, i0 - r))
        env[i1:i1 + r] = np.linspace(g, 1, len(env[i1:i1 + r]))
        buf *= env
    fade = int(1.2 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    return buf


def sweep(f0, f1, dur, kind="sine", gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if kind == "sine" else np.sign(np.sin(ph)) * 0.6
    return w * env_adsr(n, 0.01, dur * 0.8, 0.4, 0.05) * gain


def noise_swell(dur, cutoff=1500, rise=0.6):
    n = int(dur * SR)
    x = np.random.default_rng(1).standard_normal(n)
    x = lowpass(x, cutoff)
    e = np.minimum(1, np.arange(n) / (rise * n)) * np.linspace(1, 0.2, n)
    return x / (np.abs(x).max() + 1e-9) * e


def sfx_kit():
    rng = np.random.default_rng(11)
    k = {}
    n = int(0.05 * SR)
    click = rng.standard_normal(n) * env_adsr(n, 0.0005, 0.008)
    k["click"] = (click - lowpass(click, 2500)) * 0.9 + tone(1800, 0.05, "sine", d=0.01) * 0.4
    clicks = np.zeros(int(1.2 * SR))
    for i in range(8):
        add(clicks, k["click"], i * 4 / FPS, 0.9)
    k["clicks"] = clicks
    ding = tone(midi(88), 0.6, "sine", d=0.3) * 0.35
    ding[: int(0.5 * SR)] += tone(midi(95), 0.5, "sine", d=0.25) * 0.2
    k["ding"] = ding
    cash = np.zeros(int(0.8 * SR))
    rn = int(0.25 * SR)
    rattle = rng.standard_normal(rn) * env_adsr(rn, 0.002, 0.08)
    add(cash, rattle - lowpass(rattle, 3000), 0, 0.5)
    add(cash, tone(midi(91), 0.5, "sine", d=0.22), 0.08, 0.3)
    add(cash, tone(midi(96), 0.45, "sine", d=0.2), 0.14, 0.22)
    k["cash"] = cash
    pn = int(0.45 * SR)
    puff = lowpass(rng.standard_normal(pn), 1800) * env_adsr(pn, 0.004, 0.12)
    puff = puff / np.abs(puff).max() * 0.8
    add(puff, sweep(500, 1400, 0.12, gain=0.35), 0)
    k["poof"] = puff
    bn = int(1.0 * SR)
    tb = np.arange(bn) / SR
    k["boom"] = np.sin(2 * np.pi * (38 + 70 * np.exp(-tb * 12)) * tb) * np.exp(-tb * 4) * 0.9
    k["whoosh"] = noise_swell(1.1, 2500)
    k["grow"] = sweep(200, 1000, 0.5, "square", 0.22) + sweep(160, 800, 0.5, gain=0.3)
    shine = np.zeros(int(1.2 * SR))
    for i, m in enumerate((84, 88, 91, 96, 100)):
        add(shine, tone(midi(m), 0.6, "sine", d=0.3), i * 0.06, 0.25)
    k["shine"] = shine
    k["shrink"] = sweep(900, 180, 0.42, "square", 0.25) + sweep(700, 140, 0.42, gain=0.3)
    dn = int(2.6 * SR)
    td = np.arange(dn) / SR
    k["drone"] = (np.sin(2 * np.pi * 55 * td) + 0.7 * np.sin(2 * np.pi * 58.3 * td) + 0.3 * np.sin(2 * np.pi * 110 * td)) \
        * np.minimum(1, td / 0.8) * np.linspace(1, 0, dn) * 0.5
    cn = int(1.8 * SR)
    crowd = lowpass(rng.standard_normal(cn), 2200) - lowpass(rng.standard_normal(cn), 300)
    k["cheer"] = crowd / (np.abs(crowd).max() + 1e-9) * env_adsr(cn, 0.25, 1.2, 0.5, 0.4) * (1 + 0.3 * np.sin(2 * np.pi * 3.1 * np.arange(cn) / SR))
    # a hard knock on a wooden door: low body + hollow mid + a short click of the hit
    kn = int(0.35 * SR)
    tk = np.arange(kn) / SR
    knock = (np.sin(2 * np.pi * 105 * tk) * np.exp(-tk * 22) + 0.6 * np.sin(2 * np.pi * 230 * tk) * np.exp(-tk * 30)
             + 0.3 * np.sin(2 * np.pi * 470 * tk) * np.exp(-tk * 45))
    hit = lowpass(rng.standard_normal(kn), 2500) * np.exp(-tk * 160) * 0.8
    knock = knock + hit
    k["knock"] = knock / np.abs(knock).max() * 0.95
    # a phone on vibrate: two short buzzes
    bz = np.zeros(int(0.7 * SR))
    for s0 in (0.0, 0.36):
        n_ = int(0.24 * SR)
        tb_ = np.arange(n_) / SR
        add(bz, (np.sign(np.sin(2 * np.pi * 160 * tb_)) * 0.4 + np.sin(2 * np.pi * 320 * tb_) * 0.3)
            * env_adsr(n_, 0.01, 0.2, 0.8, 0.03), s0)
    k["buzz"] = lowpass(bz, 1200)
    # episode 8 (own generator, so the cues above stay as they were)
    r8 = np.random.default_rng(808)
    fn_ = int(0.9 * SR)                       # fire lighting up: a soft thump of flame + crackles
    tf = np.arange(fn_) / SR
    flame = lowpass(r8.standard_normal(fn_), 900) * env_adsr(fn_, 0.03, 0.5, 0.35, 0.3)
    for c0 in r8.uniform(0.05, 0.8, 14):
        cn_ = int(0.012 * SR)
        add(flame, r8.standard_normal(cn_) * np.exp(-np.arange(cn_) / (0.002 * SR)) * 0.5, c0)
    k["crackle"] = flame / (np.abs(flame).max() + 1e-9) * 0.85 + np.sin(2 * np.pi * 70 * tf) * np.exp(-tf * 9) * 0.5
    k["zap"] = sweep(260, 2200, 0.22, "square", 0.22) + sweep(520, 3400, 0.22, gain=0.18)   # super speed
    rn_ = int(3.0 * SR)                       # the meteor: a deep rumble that grows (no high hiss)
    tr = np.arange(rn_) / SR
    rum = lowpass(r8.standard_normal(rn_), 90)
    rum = rum / (np.abs(rum).max() + 1e-9) + 0.5 * np.sin(2 * np.pi * 41 * tr) + 0.3 * np.sin(2 * np.pi * 43.5 * tr)
    k["rumble"] = rum * np.minimum(1, tr / 2.2) * np.minimum(1, (3.0 - tr) / 0.3) * 0.6
    sh = np.zeros(int(1.8 * SR))              # the shield: a rising bright chord with a hum under it
    for i, m in enumerate((72, 76, 79, 84, 88, 91)):
        add(sh, tone(midi(m), 1.3 - i * 0.1, "sine", d=0.5) * 0.22, i * 0.05)
    add(sh, sweep(120, 480, 0.6, gain=0.35), 0)
    k["shield"] = sh
    xn = int(1.6 * SR)                        # the meteor hitting the shield
    tx = np.arange(xn) / SR
    blast = lowpass(r8.standard_normal(xn), 700) * np.exp(-tx * 2.6)
    k["blast"] = (blast / (np.abs(blast).max() + 1e-9) * 0.7
                  + np.sin(2 * np.pi * (30 + 60 * np.exp(-tx * 8)) * tx) * np.exp(-tx * 2.2) * 0.9)
    # episode 9: rain as single drops tapping (no hiss), 2 s
    r9 = np.random.default_rng(909)
    rain = np.zeros(int(2.0 * SR))
    dn_ = int(0.03 * SR)
    td_ = np.arange(dn_) / SR
    for t0 in r9.uniform(0, 1.95, 160):
        fq = r9.uniform(900, 2600)
        add(rain, np.sin(2 * np.pi * fq * td_ * (1 + td_ * 8)) * np.exp(-td_ * 180) * r9.uniform(0.1, 0.35), t0)
    k["rain"] = lowpass(rain, 3500)
    # a heartbeat: lub-dub, low and close
    hb = np.zeros(int(0.7 * SR))
    for s0, g in ((0.0, 1.0), (0.2, 0.7)):
        n_ = int(0.16 * SR)
        th = np.arange(n_) / SR
        add(hb, np.sin(2 * np.pi * (48 + 30 * np.exp(-th * 30)) * th) * np.exp(-th * 22) * g, s0)
    k["heart"] = hb / np.abs(hb).max() * 0.95
    return k


def sfx(total):
    buf = np.zeros(int(total * SR) + SR)
    if "sfx" in STORY:                         # data-driven cue list: [kind, shot, frame offset, gain]
        kit = sfx_kit()
        for nm, c_ in STORY.get("sfx_files", {}).items():     # recorded cues: committed clip, or a local original
            loc_ = c_.get("local") and os.path.join(HERE, c_["local"])
            x, sr_ = sf.read(loc_ if loc_ and os.path.exists(loc_) else os.path.join(HERE, c_["file"]))
            x = x.mean(1) if x.ndim > 1 else x
            if sr_ != SR:
                x = np.interp(np.arange(int(len(x) * SR / sr_)) * sr_ / SR, np.arange(len(x)), x)
            kit[nm] = x / (np.abs(x).max() + 1e-9) * 0.9
        for kind, name, off, gain in STORY["sfx"]:
            add(buf, kit[kind], at(name, off), gain)
        pop = sweep(300, 1200, 0.08, gain=0.4)
        for s in SHOTS[1:]:
            add(buf, pop * 0.12, (s["f0"] - 1) / FPS)
        return buf[: int(total * SR)]
    shrink = sweep(900, 180, 0.42, "square", 0.25) + sweep(700, 140, 0.42, gain=0.3)
    grow = sweep(200, 1000, 0.5, "square", 0.22) + sweep(160, 800, 0.5, gain=0.3)
    ding = tone(midi(88), 0.6, "sine", d=0.3) * 0.35
    ding[: int(0.5 * SR)] += tone(midi(95), 0.5, "sine", d=0.25) * 0.2
    rumble_n = int(1.4 * SR)
    rumble = lowpass(np.random.default_rng(5).standard_normal(rumble_n), 120)
    rumble = rumble / np.abs(rumble).max() * env_adsr(rumble_n, 0.1, 1.0, 0.6, 0.3)
    whoosh = noise_swell(1.1, 2500)
    pop = sweep(300, 1200, 0.08, gain=0.4)

    add(buf, shrink, at("house_shrink_demo", 16))
    add(buf, grow, at("house_grow_demo", 6))
    for n in ("toby_house_shrink1", "toby_house_shrink2", "toby_house_shrink3"):
        add(buf, shrink, at(n, 3))
    add(buf, shrink * 0.8, at("shoebox_reveal"), 0.6)
    add(buf, pop, at("toby_plan_close"))
    add(buf, ding, at("toby_plan_close", 2), 0.8)
    add(buf, grow, at("mansion_grow1", 4))
    add(buf, grow, at("mansion_grow2", 2))
    add(buf, whoosh, at("mansion_clouds"), 0.5)
    for k in range(5):
        add(buf, ding, at("million_sign", k * 7), 0.5)
    add(buf, rumble, at("ground_shake"), 0.9)
    add(buf, whoosh, at("house_rocket"), 0.9)
    add(buf, grow, at("house_rocket"), 0.8)
    add(buf, whoosh, at("house_clouds"), 0.7)
    add(buf, whoosh, at("house_past_max"), 0.7)
    for k in range(4):
        add(buf, ding, at("toby_wins", k * 6), 0.5)
    add(buf, shrink, at("final_shrink", 8))
    add(buf, pop, at("final_box"))
    for s in SHOTS[1:]:                       # very soft tick on every cut
        add(buf, pop * 0.12, (s["f0"] - 1) / FPS)
    return buf[: int(total * SR)]


def run(cmd):
    print("+", " ".join(cmd)[:200])
    subprocess.run(cmd, check=True)


def audio():
    captions()
    total = DUR
    m = music(total)
    s = sfx(total)
    sf.write(os.path.join(BUILD, "music.wav"), (m / max(1e-9, np.abs(m).max()) * 0.5).astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "sfx.wav"), (s / max(1, np.abs(s).max()) * 0.6).astype(np.float32), SR)
    # voice + sfx + music (ducked under the voice), then loudness-normalise the whole mix
    run(["ffmpeg", "-v", "error", "-y",
         "-i", os.path.join(BUILD, "voice.wav"), "-i", os.path.join(BUILD, "music.wav"),
         "-i", os.path.join(BUILD, "sfx.wav"),
         "-filter_complex",
         "[0]aresample=48000,apad,asplit=2[v][vk];"
         "[1]volume=0.55[m];[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300[md];"
         "[2]volume=0.9[s];[v][md][s]amix=inputs=3:normalize=0:duration=shortest,"
         f"atrim=0:{total:.3f}[out]",
         "-map", "[out]", "-ar", "48000", os.path.join(BUILD, "premix.wav")])
    # two-pass loudnorm (default -14 LUFS, true peak -1.5 dBFS; the story may ask for louder)
    LUFS, TP = STORY.get("loudness", -14), STORY.get("true_peak", -1.5)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(BUILD, "premix.wav"), "-af",
                        f"loudnorm=I={LUFS}:TP={TP}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    if "loudness" in STORY:
        # loud TikTok-style master: gain to target, then a brickwall limiter holds the true peak
        gain = LUFS - float(js["input_i"])
        lim = 10 ** ((TP - 0.5) / 20)
        for _ in range(4):                      # the limiter eats some loudness: iterate the gain
            run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "premix.wav"), "-af",
                 f"volume={gain:.2f}dB,alimiter=limit={lim:.4f}:attack=2:release=40:level=disabled:asc=1,"
                 f"aresample=192000,alimiter=limit={lim:.4f}:attack=1:release=30:level=disabled,aresample=48000",
                 "-ar", "48000", os.path.join(BUILD, "mix.wav")])
            r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(BUILD, "mix.wav"), "-af",
                                "ebur128", "-f", "null", "-"], capture_output=True, text=True)
            got = float(r.stderr[r.stderr.rindex(" I:"):].split()[1])
            print(f"master gain {gain:+.2f} dB -> {got} LUFS")
            if abs(got - LUFS) < 0.3:
                break
            gain += LUFS - got
        return
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "premix.wav"), "-af",
         f"loudnorm=I={LUFS}:TP={TP}:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
         f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true",
         "-ar", "48000", os.path.join(BUILD, "mix.wav")])


def video():
    out = os.path.join(BUILD, STORY.get("out", "liars_house.mp4"))
    ass = os.path.join(BUILD, "captions.ass").replace(":", "\\:")
    fonts = os.path.join(HERE, "assets")
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(BUILD, "frames", "f_%04d.png"),
         "-i", os.path.join(BUILD, "mix.wav"),
         "-vf", f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,subtitles='{ass}':fontsdir='{fonts}',format=yuv420p",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", "30",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print("wrote", out)


if __name__ == "__main__":
    {"audio": audio, "video": video, "captions": captions}[sys.argv[1]]()
