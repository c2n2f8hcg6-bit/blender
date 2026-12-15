"""Build voice.wav + timings.json from a pre-made narration file (e.g. an ElevenLabs take) plus
character squeaks ("PATRYK!") for the beats marked "squeak".

Usage: python make_voice_ext.py <out_dir>
The story gives "narration_file" (one take of every narration line, in order) and "squeak_dir"
(squeak_<mood>.wav). Each beat with "narration" is cut out of the take by aligning the lines to the
pauses in the audio; long pauses inside a line are shortened. Shot cuts land on beat boundaries.
"""
import json, math, os, re, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
out_dir = sys.argv[1]
KEEP = "--keep-timings" in sys.argv[2:]   # frames already rendered: re-place audio, keep timings.json
os.makedirs(out_dir, exist_ok=True)
story = json.load(open(os.path.join(HERE, os.environ.get("REEL_STORY", "story.json"))))
SR = 24000
GAP = story.get("gap_ext", 0.16)
LEAD_IN = 0.1
MAX_INNER_PAUSE = 0.42


def load(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def silences(a, thr_db=-50, min_len=0.12):
    """(start, end) of quiet stretches, from a 10 ms RMS envelope."""
    hop = int(0.01 * SR)
    n = len(a) // hop
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    quiet = 20 * np.log10(rms + 1e-9) < thr_db
    out, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.01 >= min_len:
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def word_weights(words):
    w = []
    for word in words:
        core = re.sub(r"[^A-Za-z0-9']", "", word)
        weight = 0.6 + len(core) * 0.32
        if re.search(r"[.!?]\"?$", word):
            weight += 1.4
        elif re.search(r"[,;:]\"?$", word):
            weight += 0.7
        w.append(weight)
    return np.array(w)


def clean(line):
    return re.sub(r"\[[^\]]*\]", "", line).strip()


take = load(os.path.join(HERE, story["narration_file"]))
gaps = silences(take)
lines = [b["narration"] for b in story["beats"] if "narration" in b]
L = len(lines)
# speech span of the whole take
lead = gaps[0][1] if gaps and gaps[0][0] == 0 else 0.0
tail = gaps[-1][0] if gaps and gaps[-1][1] >= len(take) / SR - 0.02 else len(take) / SR
inner = [g for g in gaps if g[0] > lead and g[1] < tail]
exp = np.array([word_weights(clean(l).split()).sum() for l in lines])
# dynamic programming: choose L-1 of the inner pauses as line boundaries
G = len(inner)
cut_t = [lead] + [(g[0] + g[1]) / 2 for g in inner] + [tail]
k = (tail - lead) / exp.sum()
INF = 1e18
cost = np.full((L + 1, G + 2), INF)
back = np.zeros((L + 1, G + 2), dtype=int)
cost[0][0] = 0
for i in range(1, L + 1):
    for j in range(i, G + 2):
        if i == L and j != G + 1:
            continue
        for p in range(i - 1, j):
            if cost[i - 1][p] >= INF:
                continue
            d = cut_t[j] - cut_t[p]
            c = math.log(max(d, 0.05) / (k * exp[i - 1])) ** 2
            if j <= G:   # prefer cutting at the longer pauses (line breaks)
                c -= 0.35 * math.log(inner[j - 1][1] - inner[j - 1][0] + 1e-3)
            if cost[i - 1][p] + c < cost[i][j]:
                cost[i][j] = cost[i - 1][p] + c
                back[i][j] = p
cuts, j = [], G + 1
for i in range(L, 0, -1):
    cuts.append(j)
    j = back[i][j]
cuts = cuts[::-1]
segs, prev = [], 0
for i, c in enumerate(cuts):
    s = lead if prev == 0 else inner[prev - 1][1]
    e = tail if c == G + 1 else inner[c - 1][0]
    segs.append((max(0, s - 0.04), min(len(take) / SR, e + 0.1)))
    prev = c

# exact line cuts and word times when the take came with word timestamps ([word, start, end])
WORDS = None


def snap_to_silence(a, s, e, first_on, last_on, prev_end, thr_db=-46):
    """Word timestamps are coarse: a line can end on the first sound of the next word, or
    begin after its own first sound has started. Move each edge into the nearest real gap."""
    i0, i1 = int(last_on * SR), int(e * SR)
    gaps = [g for g in silences(a[i0:i1], thr_db, 0.05) if g[0] > 0.1]
    if gaps and gaps[-1][1] < (i1 - i0) / SR - 0.015:    # sound after the last gap = a leak
        e = last_on + min(gaps[-1][0] + 0.06, gaps[-1][1])
    w0 = max(prev_end + 0.01, first_on - 0.35, 0.0)
    gaps = silences(a[int(w0 * SR):int((first_on + 0.03) * SR)], thr_db, 0.04)
    if gaps:                                                 # start just before the first sound
        s = w0 + max(gaps[-1][0], gaps[-1][1] - 0.04)
    return s, e


if story.get("narration_words"):
    allw = json.load(open(os.path.join(HERE, story["narration_words"])))
    WORDS, segs, q = [], [], 0
    # lines of the take that were dropped from the story ("narration_skip": [{"after": beat index, ...}])
    skip_after = {}
    for sk in story.get("narration_skip", []):
        skip_after.setdefault(sk["after"], []).append(sk["narration"])
    seq = []
    for bi, b in enumerate(story["beats"]):
        if "narration" in b:
            seq.append((b["narration"], True))
        seq += [(x, False) for x in skip_after.get(bi, [])]
    prev_end = -1.0
    for l, keep in seq:
        n = len(clean(l).split())
        ws_ = allw[q:q + n]
        assert len(ws_) == n, (l, ws_)
        q += n
        if not keep:
            prev_end = ws_[-1][2] + 0.05
            continue
        nxt = allw[q][1] if q < len(allw) else len(take) / SR
        s = max(0.0, ws_[0][1] - 0.06)
        e = min(len(take) / SR, ws_[-1][2] + 0.12, nxt - 0.03)
        if prev_end > 0:                           # the earlier line's audio may run past its timestamp
            s = min(s, max(prev_end + 0.02, ws_[0][1] - 0.35))
        s, e = snap_to_silence(take, s, e, ws_[0][1], ws_[-1][1], prev_end)
        segs.append((s, e))
        prev_end = e
        WORDS.append([(w[1] - s, w[2] - s) for w in ws_])
    assert q == len(allw), "narration_words do not match the narration lines"


def tighten(a):
    """Shorten pauses inside a line (from '...') to MAX_INNER_PAUSE."""
    parts, last = [], 0
    for s, e in silences(a, -50, MAX_INNER_PAUSE + 0.05):
        if s <= 0.02 or e >= len(a) / SR - 0.02:
            continue
        cut0 = int((s + MAX_INNER_PAUSE / 2) * SR)
        cut1 = int((e - MAX_INNER_PAUSE / 2) * SR)
        parts.append(a[last:cut0])
        last = cut1
    parts.append(a[last:])
    return np.concatenate(parts)


squeaks = {m: load(os.path.join(HERE, story["squeak_dir"], f"squeak_{m}.wav")) for m in ("happy", "scared", "sad")}
if story.get("squeak_synth"):            # a committed stand-in for the call (used when there is no local file)
    _syn = load(os.path.join(HERE, story["squeak_synth"]))
    squeaks = {m: _syn for m in squeaks}
# an optional original call (not in git: assets/voice/local/) replaces every synthetic squeak
if story.get("squeak_file") and os.path.exists(os.path.join(HERE, story["squeak_file"])):
    orig = load(os.path.join(HERE, story["squeak_file"]))
    squeaks = {m: orig for m in squeaks}
    print("using the original call", story["squeak_file"])
# named calls per beat ("call": "patryk"): {"file": committed clip, "local": optional original, not in git}
calls = {}
for name_, c_ in story.get("calls", {}).items():
    loc_ = c_.get("local") and os.path.join(HERE, c_["local"])
    use_ = loc_ if loc_ and os.path.exists(loc_) else os.path.join(HERE, c_["file"])
    calls[name_] = load(use_)
    print("call", name_, os.path.relpath(use_, HERE))
narr_rms = np.sqrt((take ** 2).mean() / max(1e-9, (np.abs(take) > 0.02).mean()))
chunks = [np.zeros(int(LEAD_IN * SR), dtype=np.float32)]
t = LEAD_IN
beats_out = []
li = 0
old_t = json.load(open(os.path.join(out_dir, "timings.json"))) if KEEP else None
placed = []
for i, beat in enumerate(story["beats"]):
    if "squeak" in beat:
        a = calls[beat["call"]] if "call" in beat else squeaks[beat["squeak"]]
        a = a / (np.sqrt((a[np.abs(a) > 0.02] ** 2).mean()) + 1e-9) * narr_rms * 0.9
        kind = "squeak"
    else:
        s, e = segs[li]
        a = take[int(s * SR):int(e * SR)]
        a = a if WORDS else tighten(a)
        if WORDS:                                  # click-free edges
            nf = int(0.012 * SR)
            a = a.copy()
            a[:nf] *= np.linspace(0, 1, nf)
            a[-nf:] *= np.linspace(1, 0, nf)
        li += 1
        kind = "narration"
    dur = len(a) / SR
    raw = beat["text"].split()
    cw = story.get("calls", {}).get(beat.get("call"), {}).get("words") if kind == "squeak" else None
    if kind == "narration" and WORDS:
        assert len(WORDS[li - 1]) == len(raw), ("caption words must match the spoken line", beat["text"])
        starts = np.array([w[0] for w in WORDS[li - 1]])
        ends = np.array([w[1] for w in WORDS[li - 1]])
    elif cw:                                       # a call with known word times ([start, end] per caption word)
        assert len(cw) == len(raw), ("call words must match the caption", beat["text"])
        starts = np.array([w[0] for w in cw])
        ends = np.array([w[1] for w in cw])
    else:
        ws = word_weights([x.replace("*", "") for x in raw])
        ends = np.cumsum(ws) / ws.sum() * dur
        starts = np.concatenate([[0], ends[:-1]])
    words, inside = [], False
    for rw, s0, e0 in zip(raw, starts, ends):
        n = rw.count("*")
        keyw = inside or n > 0
        if n % 2:
            inside = not inside
        words.append({"word": rw.replace("*", "").strip('"'), "key": keyw, "start": round(t + s0, 3),
                      "end": round(t + e0, 3), **({"keep_punct": True} if kind == "squeak" else {})})
    beats_out.append({"index": i, "start": round(t, 3), "end": round(t + dur, 3), "shots": beat["shots"],
                      "words": words, "kind": kind})
    gap = GAP + beat.get("pause", 0.0)
    if KEEP:
        placed.append((old_t["beats"][i]["start"], a.astype(np.float32)))
        continue
    chunks += [a.astype(np.float32), np.zeros(int(gap * SR), dtype=np.float32)]
    print(f"beat {i:2d} {kind:9s} {dur:5.2f}s  {clean(beat.get('narration', beat['text']))[:60]}")
    t += dur + gap

chunks.append(np.zeros(int(0.5 * SR), dtype=np.float32))
full = np.concatenate(chunks)
if KEEP:
    n = int(round(old_t["duration"] * SR))
    full = np.zeros(n, dtype=np.float32)
    for t0, a in placed:
        i0 = int(round(t0 * SR))
        full[i0:i0 + len(a)] += a[: max(0, n - i0)]
    full = full / max(1.0, np.abs(full).max() / 0.97)
    sf.write(os.path.join(out_dir, "voice.wav"), full, SR)
    print("voice re-placed on the existing timings,", round(n / SR, 2), "s")
    sys.exit(0)
full = full / max(1.0, np.abs(full).max() / 0.97)
sf.write(os.path.join(out_dir, "voice.wav"), full, SR)
total = len(full) / SR
shots = []
for j, b in enumerate(beats_out):
    s0 = b["start"] if j else 0.0
    s1 = beats_out[j + 1]["start"] if j + 1 < len(beats_out) else total
    n = len(b["shots"])
    for q, name in enumerate(b["shots"]):
        shots.append({"name": name, "start": round(s0 + (s1 - s0) * q / n, 3),
                      "end": round(s0 + (s1 - s0) * (q + 1) / n, 3), "beat": j})
json.dump({"duration": round(total, 3), "fps": 30, "beats": beats_out, "shots": shots},
          open(os.path.join(out_dir, "timings.json"), "w"), indent=1)
print("total", round(total, 2), "s,", len(shots), "shots, avg", round(total / len(shots), 2), "s")
