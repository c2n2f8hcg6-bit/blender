"""Join all episodes into one 16:9 YouTube video: a cold open, episodes 1-6 (vertical, framed on a blurred
copy of themselves with the episode title beside them) and the new 16:9 final episode.

python youtube_compilation.py <out.mp4> [--original] [--reuse]
  --original  the builds with the original calls
  --reuse     keep parts already encoded in <out dir>/yt_parts
Ends with an 18 s end screen (room for YouTube end-screen elements) and writes <out>.chapters.txt.
"""
import os, string, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
ORIG = "--original" in sys.argv
REUSE = "--reuse" in sys.argv
FONT = os.path.join(HERE, "assets", "LilitaOne-Regular.ttf").replace(":", "\\:")
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "yt_parts")
os.makedirs(TMP, exist_ok=True)
LUFS = -14.0


def pick(build, repo):
    b = os.path.join(HERE, build)
    return b if ORIG and os.path.exists(b) else os.path.join(HERE, repo)


EPISODES = [
    ("EPISODE 1", "THE LIAR'S HOUSE", pick("build/liars_house.mp4", "liars_house.mp4")),
    ("EPISODE 2", "THE MILLION DOLLAR BUTTON", pick("build_ep2/million_button_original_call.mp4", "million_button.mp4")),
    ("EPISODE 3", "THE GOLDEN BUTTON", pick("build_ep3/golden_button_part2_original_call.mp4", "golden_button_part2.mp4")),
    ("EPISODE 4", "LOCKED IN", pick("build_ep4/locked_in.mp4", "locked_in.mp4")),
    ("EPISODE 5", "VIEWS TOWN", pick("build_ep5/views_town.mp4", "views_town.mp4")),
    ("EPISODE 6", "DON'T OPEN THE DOOR", pick("build_ep6/dont_open_the_door.mp4", "dont_open_the_door.mp4")),
]
FINAL = ("FINAL EPISODE", "THE LAST SAHUR", os.path.join(HERE, "build_ep7", "the_last_sahur.mp4"))
INTRO = (os.path.join(HERE, "build_ep7", "the_last_sahur.mp4"), 77.2, 5.0)    # file, start, length
END_FRAME = os.path.join(HERE, "build_ep7", "frames", "f_5300.png")             # Patapim at the door, no captions
END_CALL = os.path.join(HERE, "assets", "voice", "ep7_patapim_call.wav")
END_LEN = 18.0


def run(cmd):
    out = cmd[-1]
    if REUSE and out.startswith(TMP) and os.path.exists(out):
        print("reuse", out, flush=True)
        return
    print("+", " ".join(cmd)[:160], flush=True)
    subprocess.run(cmd, check=True)


def nice(s):
    return string.capwords(s.lower())


def loudness(path, ss=None, t=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + \
          ["-i", path, "-af", "ebur128", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return float(r.stderr[r.stderr.rindex(" I:"):].split()[1])


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def esc(s):
    return s.replace("'", "’").replace(":", "\\:")


def title_fx(top, name, x, y, t0=0.3, t1=4.2, size=96, wrap=99):
    """Episode label (yellow) over its name (white, split in two lines when longer than `wrap` letters)."""
    a = f"if(lt(t,{t0}),0,if(lt(t,{t0 + 0.3}),(t-{t0})/0.3,if(lt(t,{t1 - 0.4}),1,max(0,({t1}-t)/0.4))))"
    lines = [name]
    if len(name) > wrap:
        w = name.split()
        cut = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
        lines = [" ".join(w[:cut]), " ".join(w[cut:])]
    fx = [f"drawtext=fontfile='{FONT}':text='{esc(top)}':fontsize={int(size * 0.6)}:fontcolor=0xFFE14D:"
          f"borderw=6:bordercolor=black:x={x}-text_w/2:y={y}-text_h:alpha='{a}'"]
    for k, ln in enumerate(lines):
        fx.append(f"drawtext=fontfile='{FONT}':text='{esc(ln)}':fontsize={size}:fontcolor=white:"
                  f"borderw=8:bordercolor=black:x={x}-text_w/2:y={y}+16+{int(k * size * 1.05)}:alpha='{a}'")
    return ",".join(fx)


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
parts, chapters, t = [], [], 0.0

# cold open: a few seconds of the final episode with the series title
src, ss, ln = INTRO
g = LUFS - loudness(src, ss, ln)
p = os.path.join(TMP, "p00_intro.mp4")
run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(ln), "-i", src, "-vf",
     title_fx("ALL EPISODES + A NEW ENDING", "IN THIS TOWN...", 960, 330, 0.2, ln - 0.1, 150) + ",fade=t=out:st=" +
     str(ln - 0.25) + ":d=0.25", "-af", f"volume={g:.2f}dB,afade=t=out:st={ln - 0.25}:d=0.25"] + ENC + [p])
parts.append(p)
chapters.append((t, "Intro"))
t += dur(p)

for k, (top, name, src) in enumerate(EPISODES):
    g = LUFS - loudness(src)
    p = os.path.join(TMP, f"p{k + 1:02d}.mp4")
    fc = ("[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=28:6,eq=brightness=-0.16:saturation=1.25[bg];"
          "[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0," +
          title_fx(top, name, 328, 470, 0.3, 4.6, 72, wrap=14) + "," +
          f"drawtext=fontfile='{FONT}':text='{esc(top)}':fontsize=44:fontcolor=white@0.85:borderw=4:bordercolor=black:"
          f"x=1592-text_w/2:y=80[v]")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
         "-af", f"volume={g:.2f}dB"] + ENC + [p])
    parts.append(p)
    chapters.append((t, f"{nice(top)}: {nice(name)}"))
    t += dur(p)

top, name, src = FINAL
g = LUFS - loudness(src)
p = os.path.join(TMP, "p07_final.mp4")
run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", title_fx(top, name, 960, 330, 0.3, 4.2, 120),
     "-af", f"volume={g:.2f}dB"] + ENC + [p])
parts.append(p)
chapters.append((t, f"Final Episode: {nice(name)}"))
t += dur(p)

# end screen: Patapim knocking, a teaser for part 3; the dark band at the bottom leaves room for end-screen cards
p = os.path.join(TMP, "p08_end.mp4")
knock = "aevalsrc='(sin(2*PI*105*t)*exp(-22*t)+0.6*sin(2*PI*230*t)*exp(-30*t))*0.9':s=48000:d=0.4"
knocks = [0.6, 0.95, 1.3, 8.6, 8.95, 9.3]
head = esc("WHO'S KNOCKING NEXT?")
fc = (f"[0:v]scale=3840:2160,zoompan=z='1+0.0004*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
      f"d=1:s=1920x1080:fps=30,eq=brightness=-0.05,"
      f"drawbox=y=720:w=iw:h=360:color=black@0.55:t=fill,"
      f"drawtext=fontfile='{FONT}':text='{head}':fontsize=130:fontcolor=0xFFE14D:borderw=10:"
      f"bordercolor=black:x=(w-text_w)/2:y=70:alpha='min(1,max(0,(t-0.4)/0.3))',"
      f"drawtext=fontfile='{FONT}':text='PART 3 COMING SOON':fontsize=96:fontcolor=white:borderw=8:"
      f"bordercolor=black:x=(w-text_w)/2:y=770:alpha='min(1,max(0,(t-1.2)/0.4))',"
      f"drawtext=fontfile='{FONT}':text='SUBSCRIBE SO YOU DON’T MISS IT':fontsize=54:fontcolor=0xFFE14D:borderw=6:"
      f"bordercolor=black:x=(w-text_w)/2:y=900:alpha='min(1,max(0,(t-1.8)/0.4))',"
      f"fade=t=in:st=0:d=0.3,fade=t=out:st={END_LEN - 0.6}:d=0.6[v];"
      + "".join(f"{knock},adelay={int(k * 1000)}:all=1[k{i}];" for i, k in enumerate(knocks))
      + f"[1:a]aresample=48000,adelay=2200:all=1,volume=0.9[c];"
      + "".join(f"[k{i}]" for i in range(len(knocks)))
      + f"[c]amix=inputs={len(knocks) + 1}:normalize=0,apad,atrim=0:{END_LEN}[a]")
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(END_LEN), "-i", END_FRAME, "-i", END_CALL,
     "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(END_LEN)] + ENC + [p])
parts.append(p)
chapters.append((t, "What's Next?"))
t += dur(p)

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-preset", "medium",
     "-crf", "21", "-pix_fmt", "yuv420p", "-af", "alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])


def ts(x):
    x = int(x)
    return f"{x // 60}:{x % 60:02d}"


open(OUT + ".chapters.txt", "w").write("\n".join(f"{ts(a)} {b}" for a, b in chapters) + "\n")
print("wrote", OUT, round(t, 1), "s")
print(open(OUT + ".chapters.txt").read())
