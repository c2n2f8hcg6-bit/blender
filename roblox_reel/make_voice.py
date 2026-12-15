"""Generate the narration with Kokoro TTS (one clip per story beat) and write timings.json.

Usage: python make_voice.py <kokoro.onnx> <voices.bin> <out_dir> [--fit]
--fit keeps the beat timings already in <out_dir>/timings.json (frames may already be rendered):
each beat is time-stretched, pitch unchanged, to its old length and only voice.wav is rewritten.
The story may set "voice_fx", an ffmpeg filter chain applied to every beat (EQ, compression...).
Word timings are estimated by spreading each beat's speech time across its words by length
(plus small pauses at punctuation). Shot cuts land on beat boundaries, so they stay exact.
"""
import json, re, sys, os, subprocess, tempfile
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
model, voices, out_dir = sys.argv[1:4]
FIT = "--fit" in sys.argv[4:]
os.makedirs(out_dir, exist_ok=True)
kok = Kokoro(model, voices)

story = json.load(open(os.path.join(HERE, os.environ.get("REEL_STORY", "story.json"))))
GAP = story.get("gap", 0.22)   # silence between beats (s); a beat may add "pause"
LEAD_IN = 0.15      # silence at video start
SR = 24000


def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    s = max(0, idx[0] - int(0.02 * SR))
    e = min(len(a), idx[-1] + int(0.06 * SR))
    return a[s:e]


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


def ffmpeg_fx(a, chain):
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav")
        sf.write(i, a, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", chain, "-ar", str(SR), "-ac", "1", o], check=True)
        return sf.read(o, dtype="float32")[0]


if FIT:
    old = json.load(open(os.path.join(out_dir, "timings.json")))
    full = np.zeros(int(round(old["duration"] * SR)), dtype=np.float32)
    for beat, ob in zip(story["beats"], old["beats"]):
        spoken = beat["text"].replace("*", "")
        audio, sr = kok.create(spoken, voice=story["voice"], speed=beat.get("speed", story["speed"]), lang="en-us")
        audio = trim(audio.astype(np.float32))
        want = ob["end"] - ob["start"]
        tempo = len(audio) / SR / want
        chain = f"rubberband=tempo={tempo:.5f}"
        if story.get("voice_fx"):
            chain += "," + story["voice_fx"]
        out = ffmpeg_fx(audio, chain)[: int(want * SR)]
        i = int(round(ob["start"] * SR))
        full[i:i + len(out)] += out[: len(full) - i]
        print(f"beat {ob['index']:2d} tempo x{tempo:.2f}  {spoken[:60]}")
    sf.write(os.path.join(out_dir, "voice.wav"), full, SR)
    print("voice fitted to existing timings,", round(len(full) / SR, 2), "s")
    sys.exit(0)

chunks = [np.zeros(int(LEAD_IN * SR), dtype=np.float32)]
t = LEAD_IN
beats_out = []
for i, beat in enumerate(story["beats"]):
    spoken = beat["text"].replace("*", "")
    audio, sr = kok.create(spoken, voice=story["voice"], speed=beat.get("speed", story["speed"]), lang="en-us")
    assert sr == SR
    audio = trim(audio.astype(np.float32))
    dur = len(audio) / SR
    raw_words = beat["text"].split()
    ws = word_weights([x.replace("*", "") for x in raw_words])
    ends = np.cumsum(ws) / ws.sum() * dur
    starts = np.concatenate([[0], ends[:-1]])
    words = []
    inside = False                      # words between *...* are key words, also mid-span ones
    keyflags = []
    for rw in raw_words:
        n = rw.count("*")
        keyflags.append(inside or n > 0)
        if n % 2:
            inside = not inside
    for rw, s, e, kf in zip(raw_words, starts, ends, keyflags):
        words.append({
            "word": rw.replace("*", "").strip('"'),
            "key": kf,
            "start": round(t + s, 3),
            "end": round(t + e, 3),
        })
    beats_out.append({"index": i, "start": round(t, 3), "end": round(t + dur, 3),
                      "shots": beat["shots"], "words": words})
    print(f"beat {i:2d} {dur:5.2f}s  {spoken[:60]}")
    gap = GAP + beat.get("pause", 0.0)
    chunks += [audio, np.zeros(int(gap * SR), dtype=np.float32)]
    t += dur + gap

chunks.append(np.zeros(int(0.6 * SR), dtype=np.float32))
full = np.concatenate(chunks)
sf.write(os.path.join(out_dir, "voice.wav"), full, SR)
total = len(full) / SR

# shots: split each beat's span (start of beat -> start of next beat) evenly between its shots
shots = []
for j, b in enumerate(beats_out):
    s0 = b["start"] if j else 0.0
    s1 = beats_out[j + 1]["start"] if j + 1 < len(beats_out) else total
    n = len(b["shots"])
    for k, name in enumerate(b["shots"]):
        shots.append({"name": name, "start": round(s0 + (s1 - s0) * k / n, 3),
                      "end": round(s0 + (s1 - s0) * (k + 1) / n, 3), "beat": j})

json.dump({"duration": round(total, 3), "fps": 30, "beats": beats_out, "shots": shots},
          open(os.path.join(out_dir, "timings.json"), "w"), indent=1)
print("total", round(total, 2), "s,", len(shots), "shots, avg", round(total / len(shots), 2), "s")
