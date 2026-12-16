"""Render frames from build/reel.blend.

python render.py preview <scale%> <samples> <out_dir>      -> one frame from the middle of every shot
python render.py range <start> <end> <scale%> <samples>    -> build/frames/f_####.png (skips existing)
"""
import bpy, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, os.environ.get("REEL_BUILD", "build"))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(BUILD, "reel.blend"))
sc = bpy.context.scene
mode = args[0]
if mode == "preview":
    scale, samples, out = int(args[1]), int(args[2]), args[3]
    frames = [(s["name"], (s["f0"] + s["f1"]) // 2) for s in json.load(open(os.path.join(BUILD, "shots_frames.json")))]
    if len(args) > 4:
        only = set(args[4].split(","))
        frames = [x for x in frames if x[0] in only]
else:
    a, b, scale, samples = map(int, args[1:5])
    out = os.path.join(BUILD, "frames")
    frames = [(f"f_{f:04d}", f) for f in range(a, b + 1)]
os.makedirs(out, exist_ok=True)
LAND = sc.render.resolution_x > sc.render.resolution_y      # a 16:9 story (build_scene sets 1280x720)
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if LAND else (1080, 1920)
sc.render.resolution_percentage = scale  # 67 -> ~720x1280
if scale == 67:
    sc.render.resolution_x, sc.render.resolution_y = (1280, 720) if LAND else (720, 1280)
    sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = samples
t0 = time.time()
for i, (name, f) in enumerate(frames):
    path = os.path.join(out, f"{name}.png") if mode == "preview" else os.path.join(out, f"f_{f:04d}.png")
    if mode != "preview" and os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[{i + 1}/{len(frames)}] {name} frame {f} {time.time() - t0:.0f}s", flush=True)
