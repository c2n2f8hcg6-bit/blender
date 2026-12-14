# Reel analysis: 3 reference "Roblox story" TikToks

| Ref | File | Premise (from captions) |
|---|---|---|
| A | f5d63815…mp4 | "In this town, every time someone says 'dollar'…" (money / mall / basketball) |
| B | 9edcd4b1…mp4 | "In this town your neck gets longer every time you…" (long-neck / shrinking machine) |
| C | 843e0c80…mp4 | "In town, a haystack of five million straws… one golden needle inside" |

## Verdict
All three use the same, well-built formula: a strange rule about a town spoken in the first 3 seconds,
one-word pop captions, a new shot every ~2 s, and bright, toy-like blocky 3D. The weak spots are the
**sound levels (true peak at 0 dBFS)**, **upload resolution (576×1024)** and **long (~2 min) runtimes with no mid-video re-hook**.

## What works
- **Hook = the rule, in the first 3 s, with caption from frame 0.** "In this town…" + an impossible rule makes viewers want to see how it ends.
- **Fast, steady cuts:** 51–63 cuts per video, average shot 1.7–2.2 s. Every caption word lands on a new or moving image.
- **One-word captions** (white/yellow with a thick black outline, bouncing in), placed at 52–73 % of frame height, inside the safe area.
- **Bright, saturated, high-key image** (mean luma 131–141 of 255): it reads well on a phone in daylight.
- **Story arc:** rule → hero and the problem → a scheme or machine → reversal → payoff that ends on a twist line.

## What to fix (by impact)
1. **Whole video: true peak 0.0 / +0.1 dBFS.** It will clip after TikTok re-encodes it. Limit to −1 dBFS and normalise to −14 LUFS (currently −19.6 / −17.9 / −19.6 LUFS, so it is also ~4–5 dB quiet).
2. **Resolution 576×1024.** These are re-downloads. Export the original at 1080×1920, 30 fps.
3. **Length 90–122 s with the longest static shot 4–6 s near the end** (A 80.7 s, B 101 s, C 109.9 s, right when viewers are leaving). Cut those shots to ≤2 s or add a camera move, and drop a re-hook line ("but then…") around 45–60 s.
4. **First frame (B, C):** the cover is a mid-action street/haystack with a tiny or no caption. Put a big title card or the hook word on frame 0 so the cover makes sense in the grid.
5. **Ending:** all three stop on a punchline, then the TikTok outro. Add one clear CTA ("Part 2?" / "Follow for the next town") or loop the last line back into "In this town…".

## Measured
| | A | B | C |
|---|---|---|---|
| Resolution / fps | 576×1024 / 30 | 576×1024 / 30 | 576×1024 / 30 |
| Duration | 90.4 s | 122.3 s | 119.8 s |
| Cuts / avg shot | 51 / 1.74 s | 54 / 2.22 s | 63 / 1.87 s |
| Longest shot | 4.1 s @80.7 s | 4.3 s @101.0 s | 5.9 s @109.9 s |
| Loudness | −19.6 LUFS | −17.9 LUFS | −19.6 LUFS |
| True peak | 0.0 dBFS | 0.0 dBFS | +0.1 dBFS |
| Mean luma | 135 | 141 | 131 |

Notes: the audio was measured, not listened to. The ~3 s TikTok outro at the end of each file is part of the
download, not the creator's edit. No view prediction is implied.

## Formula to copy for the new video
- 9:16, 30 fps, ~60–90 s, a cut every 1.5–2.2 s, no shot over 3 s
- Narrator voiceover (fast, energetic), one-word centred captions at ~60 % height, bounce-in, white text with a thick black outline, key words in yellow
- Open: aerial town fly-over + "In this town…" rule
- Middle: hero close-ups (big blocky heads), reaction shots, props with sparkle/coin effects, at least one wide crowd shot
- End: reversal + a twist line, then a CTA or a loop back to the opening
