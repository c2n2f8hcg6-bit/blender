"""Patryk's call, "Paa-tryk!", shaped like a pet-name call: the first syllable glides up, the
second is lower and level. Built from a Kokoro voice: pitch-shift (formants kept), then a
time-varying resample per syllable for the glide.

Usage: python make_squeak.py <kokoro.onnx> <voices.bin> <out_dir>
Targets (measured from the reference call): syllable 1 ~0.40 s rising ~305 -> 435 Hz, a ~0.07 s
"t" break, syllable 2 ~0.30 s level ~365 Hz.
"""
import os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
MOODS = {  # name: (overall pitch factor, syl1 length, syl2 length, syl2 end bend)
    "happy": (1.00, 0.36, 0.25, 1.00),
    "scared": (1.12, 0.32, 0.24, 1.06),
    "sad": (0.86, 0.46, 0.40, 0.88),
}


def rb(a, chain):
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav")
        sf.write(i, a, SR)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", i, "-af", chain, "-ar", str(SR), "-ac", "1", o],
                       check=True)
        return sf.read(o, dtype="float32")[0]


def f0_track(a):
    hop, n = int(0.01 * SR), int(0.03 * SR)
    out = []
    for i in range(0, len(a) - n, hop):
        fr = a[i:i + n] * np.hanning(n)
        e = np.sqrt((fr ** 2).mean())
        ac = np.correlate(fr, fr, "full")[n - 1:]
        lo, hi = int(SR / 600), int(SR / 90)
        f = 0.0
        if ac[0] > 0:
            k = lo + np.argmax(ac[lo:hi])
            if ac[k] / ac[0] > 0.6 and e > 0.01:
                f = SR / k
        out.append(f)
    return np.array(out)


def voiced_runs(f):
    runs, s = [], None
    for i, v in enumerate(list(f) + [0]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s >= 5:
                runs.append((s, i))
            s = None
    return runs


def varispeed(a, r0, r1, out_len):
    """Resample with a rate ramping r0 -> r1 (pitch x rate), producing out_len samples."""
    rates = np.linspace(r0, r1, out_len)
    pos = np.cumsum(rates)
    pos *= (len(a) - 1) / pos[-1]
    return np.interp(pos, np.arange(len(a)), a).astype(np.float32)


def shape(seg, pitch, out_s, r0, r1):
    """Pitch-shift (formants kept) and stretch so that a glide r0->r1 lands at out_s seconds."""
    out_len = max(int(out_s * SR), 1)
    m = (r0 + r1) / 2
    tempo = len(seg) / (out_len * m)
    seg = rb(seg, f"rubberband=tempo={tempo:.4f}:pitch={pitch / m:.4f}:formant=preserved")
    return varispeed(seg, r0, r1, out_len)


def build(base, mood):
    fac, l1, l2, bend = MOODS[mood]
    a = base / (np.abs(base).max() + 1e-9) * 0.9
    f = f0_track(a)
    runs = voiced_runs(f)
    # the call has two voiced syllables; the last two runs are "Pa" and "tryk"
    (s1, e1), (s2, e2) = runs[-2], runs[-1]
    hop = int(0.01 * SR)
    lead = a[max(0, s1 * hop - int(0.04 * SR)):s1 * hop]
    syl1 = a[s1 * hop:e1 * hop]
    mid = a[e1 * hop:s2 * hop]
    syl2 = a[s2 * hop:min(len(a), e2 * hop + int(0.05 * SR))]
    p1 = np.median(f[s1:e1])
    p2 = np.median(f[s2:e2])
    # syllable 1: centre ~380 Hz, glide from ~305 up to ~435 Hz
    r0, r1 = 0.80, 1.14
    syl1 = shape(syl1, 380 * fac / p1, l1, r0, r1)
    # syllable 2: level at ~365 Hz, slight bend at the end per mood
    syl2 = shape(syl2, 410 * fac / p2, l2, 0.95, 1.12 * bend)   # lands ~365 Hz, level (undoes the voice's own fall)
    mid = shape(mid, 1.0, 0.07, 1.0, 1.0)
    out = np.concatenate([lead, syl1, mid, syl2]).astype(np.float32)
    fade = int(0.02 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = rb(out, "highpass=f=180,equalizer=f=3200:t=q:w=1:g=3")
    return out / (np.abs(out).max() + 1e-9) * 0.9


if __name__ == "__main__":
    model, voices, out_dir = sys.argv[1:4]
    k = Kokoro(model, voices)
    base, sr = k.create("Pa-tryk!", voice="af_bella", speed=0.8, lang="en-us")
    assert sr == SR
    for m in MOODS:
        sf.write(os.path.join(out_dir, f"squeak_{m}.wav"), build(base.astype(np.float32), m), SR)
        print("wrote", m)
