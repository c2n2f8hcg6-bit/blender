"""Build the whole reel as one animated Blender scene, driven by build/timings.json.

Run with Blender's Python module (bpy) or `blender -b -P build_scene.py`:
    python build_scene.py            -> writes build/reel.blend
Everything (town, characters, faces, props, cameras, per-shot animation) is procedural.
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, os.environ.get("REEL_BUILD", "build"))
STORY = json.load(open(os.path.join(HERE, os.environ.get("REEL_STORY", "story.json"))))
FONT = os.path.join(HERE, "assets", "LilitaOne-Regular.ttf")
T = json.load(open(os.path.join(BUILD, "timings.json")))
FPS = 30
TAIL = 1.4   # extra seconds on the last shot for the end card
RNG = random.Random(7)

# ----------------------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.render.fps = FPS
SC.frame_start = 1
SC.render.resolution_x, SC.render.resolution_y = 1080, 1920
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.view_settings.look = "None"
SC.view_settings.exposure = 0.15
PREF = bpy.context.preferences.edit


def frame(t):
    return int(round(t * FPS)) + 1


# ----------------------------------------------------------------------------- keying helpers
KEYLOG = []   # (id, full data path, frame, interpolation) -> applied in fix_interpolation()


def key(obj, path, f, value=None, interp="CONSTANT", index=-1):
    if value is not None:
        if index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f, index=index)
    KEYLOG.append((obj.id_data, obj.path_from_id(path), f, interp))


def fix_interpolation():
    """Blender ignores the new-key interpolation preference when run as a module,
    so set every key's interpolation explicitly (last write for a frame wins)."""
    from bpy_extras import anim_utils
    want = {}
    for idd, dp, f, interp in KEYLOG:          # by pointer: embedded node trees all share one name
        want[(idd.as_pointer(), dp, f)] = interp
    ids = {}
    for idd, dp, f, interp in KEYLOG:
        ids[idd.as_pointer()] = idd
    n = 0
    for ptr, idd in ids.items():
        ad = idd.animation_data
        if not ad or not ad.action:
            continue
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                it = want.get((ptr, fc.data_path, int(round(kp.co.x))))
                if it:
                    kp.interpolation = it
                    n += 1
            fc.update()
    print("interpolation set on", n, "keys")


def key_loc(obj, f, loc, interp="CONSTANT"):
    key(obj, "location", f, Vector(loc), interp)


def key_rot(obj, f, rot, interp="CONSTANT"):
    key(obj, "rotation_euler", f, Vector(rot), interp)


def key_scale(obj, f, s, interp="CONSTANT"):
    if not hasattr(s, "__len__"):
        s = (s, s, s)
    key(obj, "scale", f, Vector(s), interp)


def ease_move(obj, path, f0, f1, v0, v1, interp="BEZIER"):
    key(obj, path, f0, Vector(v0) if hasattr(v0, "__len__") else v0, interp)
    key(obj, path, f1, Vector(v1) if hasattr(v1, "__len__") else v1, "CONSTANT")


# ----------------------------------------------------------------------------- materials
_mats = {}


def mat(rgb, rough=0.55, emit=0.0, name=None):
    k = (tuple(round(c, 3) for c in rgb), rough, emit)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new(name or f"m{len(_mats)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    _mats[k] = m
    return m


def hexc(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# ----------------------------------------------------------------------------- geometry helpers
COL = bpy.data.collections.new("Reel")
SC.collection.children.link(COL)
_meshes = {}


def link(o):
    COL.objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.empty_display_size = 0.5
    o.location = loc
    if parent:
        o.parent = parent
    return o


def box_mesh(w, d, h, bevel):
    k = ("box", round(w, 3), round(d, 3), round(h, 3), bevel)
    if k in _meshes:
        return _meshes[k]
    me = bpy.data.meshes.new("box")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z *= h
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(w, d, h) * 0.45),
                        segments=2, affect="EDGES", profile=0.5)
    bm.to_mesh(me)
    bm.free()
    _meshes[k] = me
    return me


def box(name, size, loc, material, parent=None, bevel=0.08, rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, box_mesh(*size, bevel)))
    o.location = loc
    o.rotation_euler = rot
    if not o.data.materials:
        o.data.materials.append(material)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = material
    if parent:
        o.parent = parent
    return o


def prim(kind, name, loc, scale, material, parent=None, rot=(0, 0, 0), **kw):
    k = (kind, tuple(sorted(kw.items())))
    if k not in _meshes:
        bm = bmesh.new()
        if kind == "sphere":
            bmesh.ops.create_icosphere(bm, subdivisions=kw.get("sub", 2), radius=1.0)
        elif kind == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("seg", 20),
                                  radius1=1.0, radius2=1.0, depth=1.0)
        elif kind == "cone":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("seg", 4),
                                  radius1=1.0, radius2=kw.get("r2", 0.0), depth=1.0)
        me = bpy.data.meshes.new(kind)
        bm.to_mesh(me)
        bm.free()
        if kind == "sphere" and kw.get("smooth"):
            for p in me.polygons:
                p.use_smooth = True
        _meshes[k] = me
    o = link(bpy.data.objects.new(name, _meshes[k]))
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    o.data.materials.append(material) if not o.data.materials else None
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = material
    if parent:
        o.parent = parent
    return o


def prism_roof(name, w, d, h, loc, material, parent=None, overhang=0.6):
    """Gabled roof running along X."""
    W, D = w / 2 + overhang, d / 2 + overhang
    verts = [(-W, -D, 0), (W, -D, 0), (W, D, 0), (-W, D, 0), (-W, 0, h), (W, 0, h)]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new("roof")
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me))
    o.location = loc
    me.materials.append(material)
    if parent:
        o.parent = parent
    return o


def text(name, body, loc, size, material, parent=None, rot=(math.radians(90), 0, 0), extrude=0.08):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = FONT_DATA
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    o = link(bpy.data.objects.new(name, cu))
    o.location, o.rotation_euler = loc, rot
    cu.materials.append(material)
    if parent:
        o.parent = parent
    return o


FONT_DATA = bpy.data.fonts.load(FONT)

# ----------------------------------------------------------------------------- palette
C = {k: mat(hexc(v)) for k, v in dict(
    grass="#5cc94a", grass2="#49b33c", road="#4a4f5a", walk="#d9d9d9", dash="#ffffff",
    skin="#f5cd30", skin2="#e8b27a", skin3="#8d5a3b", white="#ffffff", black="#1d1d1f",
    wood="#9a6a3c", darkwood="#6b4425", glass="#9fd8ff", gold="#ffcc22", red="#e8413c",
    orange="#ff8a1f", blue="#2f7ef0", navy="#253a7a", green="#2fb34f", purple="#8a4fd6",
    pink="#ff6fb5", lime="#b4f22c", brown="#6b3f1e", grey="#9aa0a8", cream="#fff1d0",
    teal="#22b5b0", yellow="#ffe14d", trunk="#7a4b23", leaf="#3fae3a", leaf2="#2e9a3e",
    hill="#4fae4a", hill2="#3c9a44", cloud="#ffffff", mint="#b6f0d0", cake="#7d6b3a",
    frost="#9cb04a", broc="#3f9f2f", tooth="#ffffff", bristle="#59c3ff", lamp="#ffe9a8",
).items()}
C["cloud"] = mat((1, 1, 1), rough=1.0, emit=0.35)
C["glass"] = mat(hexc("#9fd8ff"), rough=0.15)
C["window_night"] = mat(hexc("#ffd36b"), emit=2.0)
C["coin"] = mat(hexc("#ffcc22"), rough=0.25, emit=0.2)
WALLS = ["#f7e3b5", "#bfe3ff", "#ffd0d0", "#d8f5c8", "#fff4a8", "#e5d4ff", "#ffffff", "#ffd8a8"]
ROOFS = ["#d94a3a", "#3a6fd9", "#3aa35a", "#8a4a2a", "#555b66", "#c9472f"]

# ----------------------------------------------------------------------------- face textures
FACES = ["smile", "smirk", "open", "shock", "sad", "disgust", "grin", "sleep", "neutral"]


def make_face_images():
    from PIL import Image, ImageDraw
    out = {}
    for name in FACES:
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        K = (20, 20, 22, 255)
        # eyes
        if name == "sleep":
            for cx in (176, 336):
                d.arc((cx - 46, 170, cx + 46, 250), 20, 160, fill=K, width=16)
        elif name == "shock":
            for cx in (176, 336):
                d.ellipse((cx - 44, 150, cx + 44, 250), fill=(255, 255, 255, 255), outline=K, width=12)
                d.ellipse((cx - 18, 180, cx + 18, 225), fill=K)
        else:
            for cx in (176, 336):
                d.ellipse((cx - 26, 150, cx + 26, 240), fill=K)
                d.ellipse((cx - 12, 165, cx + 2, 185), fill=(255, 255, 255, 255))
        if name in ("sad",):
            d.line((130, 140, 210, 115), fill=K, width=14)
            d.line((302, 115, 382, 140), fill=K, width=14)
        if name in ("smirk", "disgust"):
            d.line((130, 125, 215, 140), fill=K, width=14)
            d.line((297, 140, 382, 115), fill=K, width=14)
        # mouth
        if name == "smile":
            d.arc((156, 250, 356, 390), 15, 165, fill=K, width=18)
        elif name == "neutral":
            d.line((196, 340, 316, 340), fill=K, width=16)
        elif name == "smirk":
            d.arc((210, 250, 380, 370), 10, 120, fill=K, width=18)
            d.line((180, 330, 260, 345), fill=K, width=16)
        elif name == "open":
            d.ellipse((196, 290, 316, 400), fill=K)
            d.ellipse((222, 350, 290, 395), fill=(230, 80, 90, 255))
        elif name == "shock":
            d.ellipse((216, 300, 296, 400), fill=K)
        elif name == "sad":
            d.arc((176, 320, 336, 430), 200, 340, fill=K, width=18)
        elif name == "disgust":
            d.line([(170, 350), (215, 330), (256, 355), (297, 330), (342, 350)], fill=K, width=16)
            d.ellipse((235, 345, 285, 410), fill=(120, 200, 90, 255))
        elif name == "grin":
            d.chord((150, 250, 362, 420), 0, 180, fill=K)
            d.rectangle((175, 336, 337, 365), fill=(255, 255, 255, 255))
        p = os.path.join(BUILD, "faces", f"{name}.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im.save(p)
        out[name] = p
    return out


FACE_PNG = make_face_images()
FACE_MATS = {}
for n, p in FACE_PNG.items():
    m = bpy.data.materials.new("face_" + n)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(p)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.6
    m.surface_render_method = "DITHERED"
    FACE_MATS[n] = m

_face_mesh = None


def face_plane(name, parent, faces):
    global _face_mesh
    if _face_mesh is None:
        _face_mesh = bpy.data.meshes.new("faceplane")
        s = 0.62
        _face_mesh.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
        uv = _face_mesh.uv_layers.new()
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = c
    planes = {}
    for f in faces:
        o = link(bpy.data.objects.new(f"{name}_face_{f}", _face_mesh))
        o.data.materials.append(FACE_MATS["smile"]) if not o.data.materials else None
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = FACE_MATS[f]
        o.parent = parent
        o.location = (0, -0.665, 0.02)
        o.hide_render = f != faces[0]
        planes[f] = o
    return planes


# ----------------------------------------------------------------------------- characters
ACTORS = {}
PARK = Vector((0, 0, -500))


class Actor:
    def __init__(self, name, shirt, pants, skin="skin", hair=None, hair_style="short",
                 faces=FACES, hat=None, extras=None):
        self.name = name
        r = self.root = empty(name)
        r.location = PARK
        self.torso = box(name + "_torso", (2.0, 1.0, 2.0), (0, 0, 3.0), C[shirt], r, 0.1)
        self.hips = {}
        self.arms = {}
        for side, x in (("L", 0.5), ("R", -0.5)):
            p = empty(f"{name}_hip{side}", (x, 0, 2.0), r)
            box(f"{name}_leg{side}", (0.98, 0.98, 2.0), (0, 0, -1.0), C[pants], p, 0.1)
            self.hips[side] = p
        for side, x in (("L", 1.5), ("R", -1.5)):
            p = empty(f"{name}_sh{side}", (x, 0, 3.85), r)
            box(f"{name}_arm{side}", (0.98, 0.98, 2.0), (0, 0, -0.85), C[shirt], p, 0.1)
            box(f"{name}_hand{side}", (0.9, 0.9, 0.5), (0, 0, -1.75), C[skin], p, 0.12)
            self.arms[side] = p
        self.neck = empty(name + "_neck", (0, 0, 4.0), r)
        self.head = box(name + "_head", (1.3, 1.3, 1.3), (0, 0, 0.68), C[skin], self.neck, 0.32)
        if hair:
            if hair_style == "short":
                box(name + "_hair", (1.42, 1.42, 0.45), (0, 0.06, 1.38), C[hair], self.neck, 0.15)
            elif hair_style == "spiky":
                box(name + "_hair", (1.42, 1.42, 0.4), (0, 0.06, 1.36), C[hair], self.neck, 0.15)
                for i, x in enumerate((-0.45, 0, 0.45)):
                    prim("cone", f"{name}_spike{i}", (x, 0.1, 1.72), (0.32, 0.32, 0.6), C[hair],
                         self.neck, rot=(0.3 * (i - 1), 0, 0.785), seg=4)
            elif hair_style == "long":
                box(name + "_hair", (1.46, 1.46, 0.45), (0, 0.06, 1.38), C[hair], self.neck, 0.15)
                box(name + "_hairback", (1.46, 0.5, 1.6), (0, 0.55, 0.65), C[hair], self.neck, 0.15)
        if hat == "top":
            prim("cyl", name + "_hatbrim", (0, 0, 1.38), (1.0, 1.0, 0.12), C["black"], self.neck)
            prim("cyl", name + "_hat", (0, 0, 2.0), (0.68, 0.68, 1.2), C["black"], self.neck)
            prim("cyl", name + "_hatband", (0, 0, 1.55), (0.7, 0.7, 0.18), C["red"], self.neck)
        if hat == "silly":
            prim("cone", name + "_hat", (0, 0, 2.2), (0.9, 0.9, 1.9), C["orange"], self.neck, seg=16)
            prim("sphere", name + "_pom", (0, 0, 3.2), (0.3, 0.3, 0.3), C["lime"], self.neck, sub=1)
        for fn in (extras or []):
            fn(self)
        self.faces = face_plane(name, self.neck, list(faces))
        self.face_list = list(faces)
        self.head.location.z = 0.68
        for f, o in self.faces.items():
            o.location = (0, -0.665, 0.68)
        ACTORS[name] = self

    # -- posing
    def face(self, f, name):
        if name not in self.faces:
            name = "smile" if "smile" in self.faces else self.face_list[0]
        for n, o in self.faces.items():
            key(o, "hide_render", f, n != name)

    def rest(self, f):
        for p in list(self.hips.values()) + list(self.arms.values()) + [self.neck]:
            key_rot(p, f, (0, 0, 0))

    def place(self, f, loc, facing=0.0, face="smile"):
        """facing: degrees; 0 = looking toward -Y (the street / camera)."""
        key_loc(self.root, f, loc)
        key_rot(self.root, f, (0, 0, math.radians(facing)))
        self.rest(f)
        self.face(f, face)

    def park(self, f):
        key_loc(self.root, f, PARK)

    def talk(self, f0, f1, base="smile", open_="open", step=4):
        f = f0
        i = 0
        while f < f1:
            self.face(f, open_ if i % 2 == 0 else base)
            f += step + (i % 3 == 2)
            i += 1
        self.face(f1, base)

    def walk(self, f0, f1, p0, p1, swing=35, period=10):
        d = Vector(p1) - Vector(p0)
        heading = math.degrees(math.atan2(d.x, -d.y))
        key_rot(self.root, f0, (0, 0, math.radians(heading)))
        ease_move(self.root, "location", f0, f1, p0, p1, "LINEAR")
        f, s = f0, 1
        while f <= f1:
            a = math.radians(swing) * s
            key_rot(self.hips["L"], f, (a, 0, 0), "BEZIER")
            key_rot(self.hips["R"], f, (-a, 0, 0), "BEZIER")
            key_rot(self.arms["L"], f, (-a, 0, 0), "BEZIER")
            key_rot(self.arms["R"], f, (a, 0, 0), "BEZIER")
            f += period // 2
            s = -s
        for p in list(self.hips.values()) + list(self.arms.values()):
            key_rot(p, f1 + 1, (0, 0, 0))

    def arms_pose(self, f, l=(0, 0, 0), r=(0, 0, 0), interp="BEZIER"):
        key_rot(self.arms["L"], f, tuple(math.radians(a) for a in l), interp)
        key_rot(self.arms["R"], f, tuple(math.radians(a) for a in r), interp)

    def hold(self, f):
        self.arms_pose(f, (-75, 0, -8), (-75, 0, 8), "CONSTANT")

    def cheer(self, f0, f1, period=10):
        f, s = f0, 1
        while f <= f1:
            self.arms_pose(f, (-165 + 15 * s, 0, 0), (-165 - 15 * s, 0, 0))
            f += period // 2
            s = -s

    def wave(self, f0, f1, period=10):
        f, s = f0, 1
        while f <= f1:
            self.arms_pose(f, (0, -150 + 18 * s, 0), (0, 0, 0))
            f += period // 2
            s = -s

    def bob(self, f0, f1, amt=0.12, period=16):
        loc = Vector(self.root.location)
        f, s = f0, 1
        while f <= f1:
            key_loc(self.root, f, loc + Vector((0, 0, amt * (s > 0))), "BEZIER")
            f += period // 2
            s = -s

    def nod(self, f0, f1, deg=8, period=12):
        f, s = f0, 1
        while f <= f1:
            key_rot(self.neck, f, (math.radians(deg * s), 0, 0), "BEZIER")
            f += period // 2
            s = -s


def glasses(a):
    for x in (-0.33, 0.33):
        box(a.name + f"_lens{x}", (0.5, 0.08, 0.36), (x, -0.7, 0.75), C["black"], a.neck, 0.04)
    box(a.name + "_bridge", (0.3, 0.06, 0.08), (0, -0.7, 0.82), C["black"], a.neck, 0.0)


def shades(a):
    box(a.name + "_shades", (1.25, 0.12, 0.38), (0, -0.72, 0.78), C["pink"], a.neck, 0.08)


def mustache(a):
    box(a.name + "_stache", (0.8, 0.12, 0.2), (0, -0.72, 0.42), C["brown"], a.neck, 0.08)


def sash(a):
    box(a.name + "_sash", (0.5, 1.08, 2.4), (0, 0, 3.0), C["red"], a.root, 0.05, rot=(0, 0.75, 0))


def star(a):
    prim("cyl", a.name + "_star", (0, -0.52, 3.2), (0.42, 0.06, 0.42), C["yellow"], a.root,
         rot=(math.radians(90), 0, 0), seg=5)


def vest(a):
    box(a.name + "_vest", (2.06, 1.06, 1.3), (0, 0, 3.3), C["green"], a.root, 0.08)


# ----------------------------------------------------------------------------- world, light
world = bpy.data.worlds.new("Sky")
SC.world = world
world.use_nodes = True
wnt = world.node_tree
BG = wnt.nodes["Background"]
BG.inputs["Color"].default_value = (*hexc("#7cc4ff"), 1)
BG.inputs["Strength"].default_value = 1.0
BGL = wnt.nodes.new("ShaderNodeBackground")
BGL.inputs["Color"].default_value = (*hexc("#dfe8f5"), 1)
BGL.inputs["Strength"].default_value = 0.85
LP = wnt.nodes.new("ShaderNodeLightPath")
MIX = wnt.nodes.new("ShaderNodeMixShader")
wnt.links.new(LP.outputs["Is Camera Ray"], MIX.inputs[0])
wnt.links.new(BGL.outputs[0], MIX.inputs[1])
wnt.links.new(BG.outputs[0], MIX.inputs[2])
wnt.links.new(MIX.outputs[0], wnt.nodes["World Output"].inputs["Surface"])

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.6
sun_data.angle = math.radians(6)
sun_data.color = (1.0, 0.96, 0.88)
SUN = link(bpy.data.objects.new("Sun", sun_data))
SUN.rotation_euler = (math.radians(48), math.radians(12), math.radians(-35))

night_lamp_data = bpy.data.lights.new("NightLamp", "POINT")
night_lamp_data.energy = 0
night_lamp_data.color = (1.0, 0.78, 0.45)
night_lamp_data.shadow_soft_size = 1.0
NIGHT_LAMP = link(bpy.data.objects.new("NightLamp", night_lamp_data))
NIGHT_LAMP.location = (-3, 8, 7)
MOON = prim("sphere", "Moon", (-40, 200, 60), (14, 14, 14), mat((1, 0.97, 0.85), emit=4), sub=3, smooth=True)
MOON.hide_render = True


SUN_ROT = (math.radians(48), math.radians(12), math.radians(-35))
SUN_ROT_FLIP = (math.radians(48), math.radians(12), math.radians(-35 + 180))


def set_day(f, flip=False):
    key_rot(SUN, f, SUN_ROT_FLIP if flip else SUN_ROT)
    key(BGL.inputs["Color"], "default_value", f, (*hexc("#dfe8f5"), 1))
    key(BG.inputs["Color"], "default_value", f, (*hexc("#7cc4ff"), 1))
    key(sun_data, "energy", f, 3.6)
    key(sun_data, "color", f, (1.0, 0.96, 0.88))
    key(night_lamp_data, "energy", f, 0.0)
    key(MOON, "hide_render", f, True)


def set_night(f):
    key_rot(SUN, f, SUN_ROT)
    key(BGL.inputs["Color"], "default_value", f, (*hexc("#2a3a70"), 1))
    key(BG.inputs["Color"], "default_value", f, (*hexc("#13204a"), 1))
    key(sun_data, "energy", f, 0.35)
    key(sun_data, "color", f, (0.55, 0.65, 1.0))
    key(night_lamp_data, "energy", f, 900.0)
    key(MOON, "hide_render", f, False)


# ----------------------------------------------------------------------------- town
ground = box("Ground", (900, 900, 1), (0, 0, -0.5), C["grass"], bevel=0)
box("Road", (420, 10, 0.1), (0, 0, 0.02), C["road"], bevel=0)
for y in (-6.2, 6.2):
    box(f"Walk{y}", (420, 2.4, 0.3), (0, y, 0.12), C["walk"], bevel=0.05)
for x in range(-200, 201, 8):
    box(f"Dash{x}", (3.5, 0.35, 0.02), (x, 0, 0.08), C["dash"], bevel=0)
# side street to the square
box("Road2", (10, 120, 0.1), (78, -66, 0.025), C["road"], bevel=0)


def house(name, x, y, w=12, d=10, h=8, wall=None, roof=None, facing=0, parent=None):
    root = empty(name, (x, y, 0), parent)
    root.rotation_euler.z = math.radians(facing)
    wall = wall or C["cream"]
    roof = roof or C["red"]
    box(name + "_body", (w, d, h), (0, 0, h / 2), wall, root, 0.12)
    prism_roof(name + "_roof", w, d, h * 0.55, (0, 0, h), roof, root)
    box(name + "_door", (2.2, 0.3, 3.6), (0, -d / 2 - 0.05, 1.8), C["darkwood"], root, 0.08)
    prim("sphere", name + "_knob", (0.7, -d / 2 - 0.25, 1.8), (0.15, 0.15, 0.15), C["gold"], root, sub=1)
    for wx in (-w / 2 + 2.2, w / 2 - 2.2):
        box(name + f"_win{wx}", (2.4, 0.25, 2.2), (wx, -d / 2 - 0.05, h * 0.55), C["glass"], root, 0.06)
        box(name + f"_sill{wx}", (2.8, 0.45, 0.25), (wx, -d / 2 - 0.12, h * 0.55 - 1.2), C["white"], root, 0.05)
    box(name + "_chim", (1.2, 1.2, 3), (w / 4, d / 5, h + 2.2), C["brown"], root, 0.08)
    return root


def tree(name, x, y, s=1.0):
    r = empty(name, (x, y, 0))
    prim("cyl", name + "_trunk", (0, 0, 1.6 * s), (0.45 * s, 0.45 * s, 3.2 * s), C["trunk"], r, seg=8)
    prim("sphere", name + "_leaf", (0, 0, 4.4 * s), (2.3 * s, 2.3 * s, 2.1 * s),
         C["leaf"] if RNG.random() > 0.4 else C["leaf2"], r, sub=1)
    return r


def lamp(name, x, y):
    prim("cyl", name + "_pole", (x, y, 3.5), (0.15, 0.15, 7), C["black"], seg=8)
    prim("sphere", name + "_bulb", (x, y, 7.2), (0.5, 0.5, 0.5), C["lamp"], sub=1)


SPECIAL = {0: "toby", 24: "max", -44: "demo"}
for side, y, face in ((1, 18, 0), (-1, -18, 180)):
    for x in range(-176, 177, 22):
        if side == 1 and x in (0, 22, 24, -44):
            continue
        if side == -1 and (x > 56 or -50 <= x <= 30):
            continue
        house(f"H{side}_{x}", x, y, wall=mat(hexc(RNG.choice(WALLS))), roof=mat(hexc(RNG.choice(ROOFS))),
              h=RNG.choice([7, 8, 9]), facing=face)
    for x in range(-187, 188, 22):
        if not (side == -1 and (x > 60 or -56 <= x <= 36)):
            tree(f"T{side}_{x}", x + RNG.uniform(-1, 1), y * 0.62 + RNG.uniform(-1, 1), RNG.uniform(0.8, 1.15))
for x in range(-180, 181, 30):
    if not (-58 < x + 5 < 34):
        lamp(f"Lamp{x}", x + 5, 7.6)
    if not (-58 < x - 10 < 40):
        lamp(f"LampS{x}", x - 10, -7.6)
# second row of houses behind
for side, y in ((1, 44), (-1, -44)):
    for x in range(-165, 166, 24):
        if side == -1 and x > 50:
            continue
        house(f"B{side}_{x}", x, y, wall=mat(hexc(RNG.choice(WALLS))), roof=mat(hexc(RNG.choice(ROOFS))),
              h=RNG.choice([7, 8, 10]), facing=0 if side == 1 else 180)
# hills
for i in range(18):
    a = i / 18 * math.tau + RNG.uniform(-0.1, 0.1)
    r = RNG.uniform(300, 360)
    hgt = RNG.uniform(70, 130)
    prim("cone", f"Hill{i}", (math.cos(a) * r, math.sin(a) * r, hgt / 2), (RNG.uniform(70, 110),) * 2 + (hgt,),
         C["hill"] if i % 2 else C["hill2"], seg=7, rot=(0, 0, RNG.uniform(0, 3)))

# demo house (intro rule)
DEMO = house("Demo", -44, 18, wall=mat(hexc("#bfe3ff")), roof=C["blue"] if False else mat(hexc("#3a6fd9")))

# Toby's house + the tower that lifts it
TOBY_HOUSE = house("TobyHouse", 0, 18, wall=mat(hexc("#ffd8a8")), roof=mat(hexc("#d94a3a")))
TOBY_TOWER = empty("TobyTower", (0, 18, 0))
FLOOR_H = 6.0
for i in range(32):
    z = -FLOOR_H * (i + 1)
    box(f"TT_floor{i}", (12, 10, FLOOR_H), (0, 0, z + FLOOR_H / 2), mat(hexc("#ffd8a8")), TOBY_TOWER, 0.1)
    for wx in (-3.6, 0, 3.6):
        box(f"TT_win{i}_{wx}", (2.2, 0.3, 2.6), (wx, -5.1, z + 3.2), C["glass"], TOBY_TOWER, 0.05)
    box(f"TT_band{i}", (12.4, 10.4, 0.5), (0, 0, z + 0.25), C["white"], TOBY_TOWER, 0.05)

# Max's mansion: a stack of floors that rises out of the ground
MAX_STACK = empty("MaxStack", (24, 18, 60))
for i in range(45):
    z = -FLOOR_H * (i + 1)
    box(f"MS_floor{i}", (16, 12, FLOOR_H), (0, 0, z + FLOOR_H / 2), mat(hexc("#f5f0ff")), MAX_STACK, 0.1)
    for wx in (-5.4, -1.8, 1.8, 5.4):
        box(f"MS_win{i}_{wx}", (2.4, 0.3, 3.0), (wx, -6.1, z + 3.0), C["glass"], MAX_STACK, 0.05)
    box(f"MS_band{i}", (16.6, 12.6, 0.6), (0, 0, z + 0.3), C["gold"], MAX_STACK, 0.05)
    for cx in (-7.6, 7.6):
        box(f"MS_col{i}_{cx}", (1.0, 1.0, FLOOR_H), (cx, -6.3, z + FLOOR_H / 2), C["white"], MAX_STACK, 0.08)
prism_roof("MS_roof", 16, 12, 6, (0, 0, 0), mat(hexc("#7a3fd0")), MAX_STACK)
prim("sphere", "MS_dome", (0, 0, 6.2), (2.2, 2.2, 2.2), C["gold"], MAX_STACK, sub=2, smooth=True)
box("MS_door", (3.0, 0.4, 4.4), (0, -6.15, 2.2), C["darkwood"], empty("MaxDoor", (24, 18, 0)), 0.1)
MAX_TOP0 = 60.0

# clouds
CLOUD_Z = 84
for i in range(70):
    cx = RNG.uniform(-90, 130)
    cy = RNG.uniform(-40, 110)
    g = empty(f"Cloud{i}", (cx, cy, CLOUD_Z + RNG.uniform(-4, 4)))
    for j in range(5):
        prim("sphere", f"Cloud{i}_{j}", (RNG.uniform(-6, 6), RNG.uniform(-3, 3), RNG.uniform(-1, 1.5)),
             (RNG.uniform(4, 7), RNG.uniform(3.5, 5.5), RNG.uniform(2.2, 3.5)), C["cloud"], g, sub=2, smooth=True)

# town square
SQ = Vector((100, -50, 0))
box("Plaza", (60, 60, 0.3), (100, -55, 0.15), mat(hexc("#e9e2d0")), bevel=0.1)
for i in range(-2, 3):
    for j in range(-2, 3):
        box(f"PlazaTile{i}{j}", (10.5, 10.5, 0.05), (100 + i * 12, -55 + j * 12, 0.32), mat(hexc("#d8cfb8")), bevel=0)
PODIUM = box("Podium", (3.6, 2.2, 3.4), (100, -62, 1.7), C["darkwood"], bevel=0.12)
box("PodiumTop", (4.0, 2.6, 0.3), (100, -62, 3.45), C["wood"], bevel=0.08)
prim("cyl", "Mic", (100, -61.6, 4.2), (0.08, 0.08, 1.3), C["black"], seg=8)
prim("sphere", "MicHead", (100, -61.6, 4.9), (0.22, 0.22, 0.28), C["grey"], sub=1)
stage = box("Stage", (24, 10, 0.8), (100, -64, 0.4), C["red"], bevel=0.1)
hall = empty("TownHall", (100, -78, 0))
box("Hall_body", (34, 12, 16), (0, 0, 8), mat(hexc("#fff6e0")), hall, 0.15)
prism_roof("Hall_roof", 34, 12, 6, (0, 0, 16), mat(hexc("#3a6fd9")), hall)
for cx in range(-14, 15, 4):
    prim("cyl", f"Hall_col{cx}", (cx, -6.5, 7), (0.7, 0.7, 14), C["white"], hall, seg=12)
box("Hall_tower", (8, 8, 14), (0, 0, 22), mat(hexc("#fff6e0")), hall, 0.15)
prim("cone", "Hall_spire", (0, 0, 32), (4.5, 4.5, 6), C["gold"], hall, seg=4, rot=(0, 0, 0.785))
banner = box("Banner", (22, 0.4, 5.2), (100, -71.5, 12.5), mat(hexc("#ffcc22")), bevel=0.15)
text("BannerText", "$1,000,000", (100, -71.2, 12.5), 3.6, C["red"], rot=(math.radians(90), 0, math.radians(180)), extrude=0.15)
text("BannerSub", "BIGGEST HOUSE WINS!", (100, -71.2, 9.2), 1.3, C["white"], rot=(math.radians(90), 0, math.radians(180)), extrude=0.08)
for bx in (-12, 12):
    for k in range(4):
        prim("sphere", f"Balloon{bx}{k}", (100 + bx + k * 0.8 - 1.2, -66 + k * 0.4, 8 + k * 1.3), (0.9, 0.9, 1.1),
             [C["red"], C["blue"], C["yellow"], C["pink"]][k], sub=2, smooth=True)
for i in range(12):
    a = i / 12 * math.tau
    tree(f"SqTree{i}", 100 + math.cos(a) * 31, -55 + math.sin(a) * 31, 1.1)

# ----------------------------------------------------------------------------- props (parkable)
PROPS = {}


def prop(name):
    p = empty("Prop_" + name)
    p.location = PARK
    PROPS[name] = p
    return p


p = prop("paper")
box("paper_sheet", (1.4, 0.06, 1.8), (0, 0, 0), C["white"], p, 0.02)
for i in range(5):
    box(f"paper_line{i}", (1.0, 0.07, 0.07), (0, -0.01, 0.6 - i * 0.3), C["blue"], p, 0)
text("paper_A", "A+", (0.25, -0.05, 0.55), 0.55, C["red"], p, extrude=0.02)

p = prop("broccoli")
prim("cyl", "plate", (0, 0, 0), (1.0, 1.0, 0.1), C["white"], p, seg=20)
for i in range(3):
    prim("cyl", f"broc_stem{i}", (i * 0.5 - 0.5, 0, 0.35), (0.12, 0.12, 0.6), C["lime"], p, seg=8)
    for j in range(4):
        prim("sphere", f"broc_head{i}{j}", (i * 0.5 - 0.5 + RNG.uniform(-0.2, 0.2), RNG.uniform(-0.2, 0.2), 0.75),
             (0.32, 0.32, 0.3), C["broc"], p, sub=1)

p = prop("toothbrush")
box("tb_handle", (0.25, 0.25, 2.0), (0, 0, 0), C["teal"], p, 0.08)
box("tb_head", (0.3, 0.3, 0.5), (0, 0, 1.2), C["white"], p, 0.05)
box("tb_bristle", (0.32, 0.3, 0.45), (0, -0.25, 1.2), C["bristle"], p, 0.03)

p = prop("cake")
box("table_top", (3.6, 2.4, 0.3), (0, 0, 2.6), C["wood"], p, 0.06)
for tx in (-1.5, 1.5):
    for ty in (-0.9, 0.9):
        box(f"table_leg{tx}{ty}", (0.25, 0.25, 2.6), (tx, ty, 1.3), C["darkwood"], p, 0.04)
prim("cyl", "cake_plate", (0, 0, 2.8), (1.3, 1.3, 0.1), C["white"], p, seg=24)
prim("cyl", "cake_body", (0, 0, 3.4), (1.0, 1.0, 1.1), C["cake"], p, seg=10, rot=(0.12, 0.05, 0))
prim("cyl", "cake_frost", (0.05, 0, 3.95), (1.05, 1.05, 0.25), C["frost"], p, seg=10, rot=(0.14, 0.05, 0))
for i in range(5):
    a = i / 5 * math.tau
    box(f"cake_drip{i}", (0.25, 0.25, 0.7), (math.cos(a) * 1.0, math.sin(a) * 1.0, 3.6), C["frost"], p, 0.1)
prim("cyl", "cake_candle", (0.2, 0, 4.4), (0.08, 0.08, 0.8), C["grey"], p, seg=8, rot=(0.5, 0, 0))
FLIES = empty("cake_flies", (0, 0, 4.6), p)
for i in range(4):
    a = i / 4 * math.tau
    prim("sphere", f"fly{i}", (math.cos(a) * 1.3, math.sin(a) * 1.3, 0.3 * (i % 2)), (0.1, 0.1, 0.1),
         C["black"], FLIES, sub=1)
for i in range(3):
    box(f"stink{i}", (0.1, 0.1, 1.2), (-0.6 + i * 0.6, 0, 5.0), C["lime"], p, 0.04, rot=(0, 0.3 * (i - 1), 0))

p = prop("check")
box("check_body", (6.4, 0.2, 2.8), (0, 0, 0), C["white"], p, 0.06)
box("check_edge", (6.6, 0.15, 3.0), (0, 0.06, 0), C["green"], p, 0.06)
text("check_amt", "$1,000,000", (0, -0.15, 0.2), 1.25, C["green"], p, extrude=0.03)
text("check_to", "PAY TO: TOBY", (0, -0.15, -0.9), 0.45, C["black"], p, extrude=0.02)

p = prop("zzz")
for i, s in enumerate((0.9, 1.2, 1.6)):
    text(f"zzz{i}", "Z", (i * 0.9, 0, i * 1.3), s, mat(hexc("#fff6b0"), emit=2.5), p, extrude=0.08)

p = prop("coins")
COINS = []
for i in range(16):
    c = prim("cyl", f"coin{i}", (RNG.uniform(-9, 9), RNG.uniform(-1.5, 1.5), RNG.uniform(14, 26)),
             (0.8, 0.8, 0.16), C["coin"], p, seg=20, rot=(math.radians(90), RNG.uniform(0, 3), 0))
    COINS.append(c)

p = prop("confetti")
CONFETTI = []
cmats = [C[k] for k in ("red", "yellow", "blue", "pink", "lime", "orange")]
for i in range(90):
    c = box(f"conf{i}", (0.35, 0.06, 0.25), (RNG.uniform(-12, 12), RNG.uniform(-8, 8), RNG.uniform(12, 24)),
            RNG.choice(cmats), p, 0)
    CONFETTI.append(c)

p = prop("bulb")
prim("sphere", "bulb_glass", (0, 0, 0), (0.55, 0.55, 0.65), mat(hexc("#fff27a"), emit=0.8), p, sub=2, smooth=True)
box("bulb_base", (0.5, 0.5, 0.4), (0, 0, -0.75), C["grey"], p, 0.05)

p = prop("dust")
DUST = []
for i in range(14):
    a = i / 14 * math.tau
    d_ = prim("sphere", f"dust{i}", (math.cos(a) * 7, math.sin(a) * 6, 0.8), (1.4, 1.4, 1.2),
              mat(hexc("#e8dcc4"), rough=1), p, sub=1)
    DUST.append(d_)

# ----------------------------------------------------------------------------- cast
TOBY = Actor("Toby", "orange", "navy", hair="brown", hair_style="spiky")
UGLY = Actor("TobyUgly", "pink", "lime", hair="brown", hair_style="spiky", hat="silly", extras=[shades],
             faces=["grin", "open", "smile"])
MAX = Actor("Max", "blue", "navy", hair="black", extras=[glasses, vest],
            faces=["smile", "open", "neutral", "disgust", "shock"])
MOM = Actor("Mom", "purple", "black", hair="brown", hair_style="long",
            faces=["neutral", "open", "smile", "sad", "shock"])
MAYOR = Actor("Mayor", "black", "black", hat="top", extras=[mustache, sash], faces=["smile", "open", "shock"])
CROWD = []
shirts = ["red", "blue", "green", "purple", "pink", "teal", "yellow", "orange", "lime", "navy", "white"]
pants = ["navy", "black", "brown", "grey", "blue"]
skins = ["skin", "skin", "skin2", "skin3"]
hairs = ["black", "brown", "yellow", "orange", None]
for i in range(30):
    CROWD.append(Actor(f"P{i:02d}", RNG.choice(shirts), RNG.choice(pants), skin=RNG.choice(skins),
                       hair=RNG.choice(hairs), hair_style=RNG.choice(["short", "short", "long", "spiky"]),
                       faces=["smile", "shock", "disgust", "open", "grin"]))

# crowd grid in the square (aisle at x=100)
SQ_SPOTS = []
for row, y in enumerate((-50, -46.5, -43, -39.5)):
    for x in (87, 90.5, 94, 97, 103, 106, 109.5, 113):
        SQ_SPOTS.append((x + RNG.uniform(-0.4, 0.4), y + RNG.uniform(-0.4, 0.4), 0.3))

# ----------------------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("Cam")
cam_data.clip_end = 3000
cam_data.sensor_fit = "AUTO"
CAM = link(bpy.data.objects.new("Cam", cam_data))
SC.camera = CAM
TGT = empty("CamTarget")
con = CAM.constraints.new("TRACK_TO")
con.target = TGT
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"


def cam(f0, f1, p0, t0, p1=None, t1=None, lens=32, lens1=None, interp="BEZIER"):
    p1 = p1 or p0
    t1 = t1 or t0
    ease_move(CAM, "location", f0, f1, p0, p1, interp)
    ease_move(TGT, "location", f0, f1, t0, t1, interp)
    key(cam_data, "lens", f0, lens, interp)
    key(cam_data, "lens", f1, lens1 or lens, "CONSTANT")


def shake(f0, f1, base, amp=0.35, tgt=None, tamp=0.2):
    f = f0
    while f <= f1:
        j = Vector((RNG.uniform(-amp, amp), RNG.uniform(-amp, amp), RNG.uniform(-amp, amp)))
        key_loc(CAM, f, Vector(base) + j, "LINEAR")
        if tgt:
            key_loc(TGT, f, Vector(tgt) + Vector((RNG.uniform(-tamp, tamp),) * 3), "LINEAR")
        f += 2


def V(*a):
    return Vector(a)


# ----------------------------------------------------------------------------- state animators
def toby_house(f, scale=None, rise=None, interp="CONSTANT"):
    if scale is not None:
        key_scale(TOBY_HOUSE, f, scale, interp)
    if rise is not None:
        key_loc(TOBY_HOUSE, f, (0, 18, rise), interp)
        key_loc(TOBY_TOWER, f, (0, 18, rise), interp)


def max_top(f, top, interp="CONSTANT"):
    key_loc(MAX_STACK, f, (24, 18, top), interp)


def pop_scale(obj, f0, f1, s0, s1, setter):
    """Squash-and-stretch style change: overshoot then settle."""
    mid = f0 + int((f1 - f0) * 0.7)
    setter(f0, s0, "BEZIER")
    over = s1 + (s1 - s0) * 0.12
    setter(mid, over, "BEZIER")
    setter(f1, s1, "CONSTANT")


def th_scale(f, s, interp):
    toby_house(f, scale=s, interp=interp)


def demo_scale(f, s, interp):
    key_scale(DEMO, f, s, interp)


def dust_puff(f0, center, dur=18):
    pr = PROPS["dust"]
    key_loc(pr, f0, center)
    for d_ in DUST:
        key_scale(d_, f0, 0.2, "BEZIER")
        key_scale(d_, f0 + dur, 1.3, "BEZIER")
        key_scale(d_, f0 + dur + 8, 0.01, "CONSTANT")


# ----------------------------------------------------------------------------- shots
SHOTS = {}


def shot(fn):
    SHOTS[fn.__name__] = fn
    return fn


TOBY_SPOT = V(0, 6.5, 0.25)
MOM_SPOT = V(3.0, 5.2, 0.25)
MAX_SPOT = V(24, 6.5, 0.25)
TABLE = V(12, 4.0, 0.25)


@shot
def town_aerial(f0, f1, used):
    cam(f0, f1, V(-150, -150, 95), V(-10, 10, 0), V(-95, -105, 62), V(0, 14, 4), lens=22, interp="LINEAR")
    for i, a in enumerate(CROWD[:14]):
        x = -60 + i * 9 + RNG.uniform(-2, 2)
        a.walk(f0, f1, V(x, -6.2 if i % 2 else 6.2, 0.3), V(x + 6, -6.2 if i % 2 else 6.2, 0.3))
        used.add(a)


@shot
def house_shrink_demo(f0, f1, used):
    a = CROWD[3]
    a.place(f0, V(-44, 7, 0.25), 0, "smirk" if "smirk" in a.faces else "grin")
    a.talk(f0, f0 + 14, "grin")
    a.face(f0 + 18, "shock")
    used.add(a)
    key_scale(DEMO, f0 - 1, 1.0)
    pop_scale(DEMO, f0 + 16, f1 - 4, 1.0, 0.55, demo_scale)
    cam(f0, f1, V(-44, -16, 6), V(-44, 14, 5), V(-44, -12, 5), V(-44, 14, 4.5), lens=30)


@shot
def house_grow_demo(f0, f1, used):
    a = CROWD[5]
    a.place(f0, V(-44, 7, 0.25), 0, "smile")
    a.talk(f0, f0 + 12, "smile")
    a.cheer(f0 + 14, f1)
    used.add(a)
    pop_scale(DEMO, f0 + 6, f1 - 3, 0.55, 1.35, demo_scale)
    cam(f0, f1, V(-36, -14, 3), V(-44, 14, 7), V(-38, -16, 4), V(-44, 14, 9), lens=26)


@shot
def street_crowd(f0, f1, used):
    for i, a in enumerate(CROWD[:12]):
        x = -10 + (i % 6) * 4 + RNG.uniform(-0.6, 0.6)
        y = -3.5 + (i // 6) * 6
        a.place(f0, V(x, y, 0.1), RNG.uniform(-25, 25), "grin" if i % 3 == 0 else "smile")
        a.wave(f0 + RNG.randint(0, 6), f1) if i % 2 else a.bob(f0, f1)
        used.add(a)
    cam(f0, f1, V(-6, -22, 4.5), V(2, 0, 4), V(4, -22, 4.5), V(6, 0, 4), lens=30)


@shot
def toby_intro(f0, f1, used):
    TOBY.place(f0, TOBY_SPOT, 0, "smirk")
    used.add(TOBY)
    for i, a in enumerate(CROWD[:4]):
        a.place(f0, V((-10, -6.5, 7, 10.5)[i], (6.2, 8.5, 8.5, 6.2)[i], 0.25), (-20, -10, 10, 20)[i], "smile")
        used.add(a)
    cam(f0, f1, V(0, -12, 5), V(0, 6, 4), V(0, -5, 5.2), V(0, 6.5, 4.8), lens=30, lens1=34)


@shot
def toby_smirk(f0, f1, used):
    TOBY.place(f0, TOBY_SPOT, 0, "smirk")
    TOBY.nod(f0, f1, 5, 16)
    used.add(TOBY)
    cam(f0, f1, V(1.2, 1.2, 4.6), V(0, 6.5, 4.9), V(0.6, 2.2, 4.9), V(0, 6.5, 4.9), lens=42)


def lie_shot(f0, f1, used, propname, prop_off, line_face="open"):
    TOBY.place(f0, TOBY_SPOT, 25, "smirk")
    MOM.place(f0, MOM_SPOT, -65, "neutral")
    used.update([TOBY, MOM])
    TOBY.talk(f0, f1 - 6, "smirk")
    TOBY.hold(f0)
    pr = PROPS[propname]
    key_loc(pr, f0, TOBY_SPOT + V(*prop_off))
    used.add(pr)
    MOM.face(f1 - 10, "sad")


@shot
def toby_homework(f0, f1, used):
    lie_shot(f0, f1, used, "paper", (0.85, -1.85, 3.3))
    cam(f0, f1, V(3.8, -6, 4.6), V(1.2, 6, 4.2), V(3.2, -4.6, 4.6), V(1.2, 6, 4.2), lens=30)


@shot
def toby_broccoli(f0, f1, used):
    lie_shot(f0, f1, used, "broccoli", (0.85, -1.9, 2.9))
    cam(f0, f1, V(-1.5, -5.5, 5), V(1.0, 6, 4.0), V(-1.0, -4.2, 4.8), V(1.0, 6, 4.0), lens=30)


@shot
def toby_teeth(f0, f1, used):
    TOBY.place(f0, TOBY_SPOT, 25, "grin")
    MOM.place(f0, MOM_SPOT, -65, "neutral")
    used.update([TOBY, MOM])
    TOBY.talk(f0, f1 - 6, "grin")
    TOBY.arms_pose(f0, (0, 0, 0), (-150, 0, -25), "CONSTANT")
    key_loc(PROPS["toothbrush"], f0, TOBY_SPOT + V(-0.75, -1.3, 4.9))
    used.add(PROPS["toothbrush"])
    MOM.face(f1 - 10, "sad")
    cam(f0, f1, V(2.5, -3.5, 5.2), V(0.6, 6, 4.6), V(2.0, -2.2, 5.0), V(0.4, 6, 4.8), lens=34)


def shrink_shot(f0, f1, used, s0, s1, campos, tgt):
    TOBY.place(f0, V(0, 4.5, 0.25), 180, "smirk")
    used.add(TOBY)
    toby_house(f0 - 1, scale=s0)
    pop_scale(TOBY_HOUSE, f0 + 3, f1 - 3, s0, s1, th_scale)
    cam(f0, f1, campos, tgt, campos + V(0, 3, -0.5), tgt, lens=26)


@shot
def toby_house_shrink1(f0, f1, used):
    shrink_shot(f0, f1, used, 1.0, 0.85, V(-2, -16, 5.5), V(0, 16, 4.5))


@shot
def toby_house_shrink2(f0, f1, used):
    shrink_shot(f0, f1, used, 0.85, 0.7, V(9, -13, 4.5), V(0, 16, 4))


@shot
def toby_house_shrink3(f0, f1, used):
    shrink_shot(f0, f1, used, 0.7, 0.55, V(-9, -13, 4.5), V(0, 16, 3.5))


@shot
def shoebox_reveal(f0, f1, used):
    toby_house(f0, scale=0.3)
    TOBY.place(f0, V(4.5, 13, 0.25), -15, "shock")
    used.add(TOBY)
    cam(f0, f1, V(2, -4, 2.5), V(1.5, 17, 2.5), V(2, 2, 2.4), V(1.5, 17, 2.6), lens=28)


def toby_sleeping(f0, used):
    # lying on his back inside the tiny house, legs out of the door
    key_loc(TOBY.root, f0, (0, 14.4, 0.6))
    key_rot(TOBY.root, f0, (math.radians(-90), 0, 0))
    TOBY.rest(f0)
    TOBY.face(f0, "sleep")
    used.add(TOBY)


@shot
def shoebox_night(f0, f1, used):
    set_night(f0)
    toby_house(f0, scale=0.3)
    toby_sleeping(f0, used)
    key_loc(PROPS["zzz"], f0, (1.2, 15.5, 3.5))
    key_scale(PROPS["zzz"], f0, 2.2)
    key_rot(PROPS["zzz"], f0, (math.radians(90), 0, 0))
    used.add(PROPS["zzz"])
    key_loc(NIGHT_LAMP, f0, (-4, 8, 6))
    cam(f0, f1, V(-9, -6, 6), V(0, 16, 2), V(-6, -3, 5), V(0, 16, 2), lens=30)


@shot
def shoebox_legs(f0, f1, used):
    set_night(f0)
    toby_house(f0, scale=0.3)
    toby_sleeping(f0, used)
    TOBY.nod(f0, f1, 0, 30)
    key_loc(PROPS["zzz"], f0, (1.6, 14.0, 1.8))
    ease_move(PROPS["zzz"], "location", f0, f1, (1.6, 14.0, 1.8), (2.0, 14.0, 2.6))
    key_rot(PROPS["zzz"], f0, (math.radians(90), 0, 0))
    key_scale(PROPS["zzz"], f0, 0.8)
    used.add(PROPS["zzz"])
    key_loc(NIGHT_LAMP, f0, (3, 12, 4))
    cam(f0, f1, V(5, 9.5, 2.0), V(0, 15.5, 1.0), V(4, 10.5, 1.8), V(0, 15.5, 1.0), lens=30)


@shot
def max_intro(f0, f1, used):
    set_day(f0)
    MAX.place(f0, MAX_SPOT, 0, "smile")
    MAX.bob(f0, f1)
    used.add(MAX)
    cam(f0, f1, V(20, -10, 4), V(24, 8, 6), V(22, -8, 4.5), V(24, 8, 5.5), lens=26)


@shot
def max_wave(f0, f1, used):
    MAX.place(f0, MAX_SPOT, 0, "smile")
    MAX.wave(f0, f1)
    MAX.talk(f0 + 6, f0 + 20, "smile")
    used.add(MAX)
    cam(f0, f1, V(24.8, -0.5, 4.8), V(24, 6.5, 4.6), V(24.5, 0.8, 4.8), V(24, 6.5, 4.8), lens=34)


@shot
def mansion_tilt(f0, f1, used):
    max_top(f0, MAX_TOP0)
    MAX.place(f0, MAX_SPOT, 0, "smile")
    used.add(MAX)
    cam(f0, f1, V(24, -26, 3), V(24, 14, 8), V(24, -28, 3), V(24, 18, 56), lens=20)


@shot
def toby_plan(f0, f1, used):
    toby_house(f0, scale=0.3)
    TOBY.place(f0, V(5, 7, 0.25), -15, "smirk")
    TOBY.arms_pose(f0, (-60, 0, -35), (-60, 0, 35), "CONSTANT")
    f = f0
    s = 1
    while f < f1:
        TOBY.arms_pose(f, (-60, 0, -35 + 8 * s), (-60, 0, 35 - 8 * s))
        f += 4
        s = -s
    used.add(TOBY)
    cam(f0, f1, V(2, -3, 3.5), V(6, 7, 4.5), V(3, -1, 3.8), V(6, 7, 4.8), lens=30)


@shot
def toby_plan_close(f0, f1, used):
    TOBY.place(f0, V(5, 7, 0.25), 15, "smirk")
    TOBY.arms_pose(f0, (-60, 0, -35), (-60, 0, 35), "CONSTANT")
    key_loc(PROPS["bulb"], f0, (5.3, 7, 7.0))
    ease_move(PROPS["bulb"], "scale", f0, f0 + 8, (0.1, 0.1, 0.1), (1, 1, 1))
    used.update([TOBY, PROPS["bulb"]])
    cam(f0, f1, V(6.2, 2.5, 5.0), V(5.1, 7, 5.3), V(5.9, 3.3, 5.2), V(5.1, 7, 5.6), lens=36)


@shot
def cake_reveal(f0, f1, used):
    key_loc(PROPS["cake"], f0, TABLE)
    ease_move(FLIES, "rotation_euler", f0, f1, (0, 0, 0), (0, 0, math.radians(720)), "LINEAR")
    used.add(PROPS["cake"])
    TOBY.place(f0, TABLE + V(-3.2, 0.5, 0), 90, "smirk")
    used.add(TOBY)
    cam(f0, f1, TABLE + V(1.5, -5.5, 4.2), TABLE + V(0, 0, 3.6), TABLE + V(0.8, -3.6, 4.0), TABLE + V(0, 0, 3.7), lens=30)


@shot
def cake_offer(f0, f1, used):
    key_loc(PROPS["cake"], f0, TABLE)
    ease_move(FLIES, "rotation_euler", f0, f1, (0, 0, 0), (0, 0, math.radians(600)), "LINEAR")
    used.add(PROPS["cake"])
    TOBY.place(f0, TABLE + V(-3.2, 0.5, 0), 90, "smirk")
    TOBY.arms_pose(f0, (-80, 0, 0), (-80, 0, 0), "CONSTANT")
    TOBY.talk(f0 + 4, f1 - 2, "smirk")
    MAX.place(f0, TABLE + V(3.2, 0.5, 0), -90, "neutral")
    used.update([TOBY, MAX])
    cam(f0, f1, TABLE + V(-1, -9, 4.5), TABLE + V(0, 0.5, 4), TABLE + V(-0.5, -7.5, 4.5), TABLE + V(0, 0.5, 4), lens=26)


@shot
def max_bite(f0, f1, used):
    key_loc(PROPS["cake"], f0, TABLE)
    used.add(PROPS["cake"])
    MAX.place(f0, TABLE + V(2.6, 0.5, 0), -75, "neutral")
    MAX.arms_pose(f0, (0, 0, 0), (-130, 0, 30), "CONSTANT")
    MAX.talk(f0 + 4, f1, "neutral", step=5)
    used.add(MAX)
    cam(f0, f1, TABLE + V(1.0, -3.2, 5.0), TABLE + V(2.6, 0.5, 4.7), TABLE + V(1.2, -2.6, 5.0), TABLE + V(2.6, 0.5, 4.8), lens=34)


@shot
def max_disgust(f0, f1, used):
    MAX.place(f0, TABLE + V(2.6, 0.5, 0), -60, "disgust")
    MAX.talk(f0 + 2, f1 - 4, "disgust")
    MAX.nod(f0, f1, 6, 10)
    used.add(MAX)
    key_loc(PROPS["cake"], f0, TABLE)
    used.add(PROPS["cake"])
    cam(f0, f1, TABLE + V(0.8, -2.5, 4.9), TABLE + V(2.6, 0.5, 4.8), TABLE + V(1.4, -2.0, 4.9), TABLE + V(2.6, 0.5, 4.8), lens=38)


@shot
def mansion_grow1(f0, f1, used):
    MAX.place(f0, MAX_SPOT + V(0, -2, 0), 0, "smile")
    MAX.cheer(f0, f1)
    used.add(MAX)
    max_top(f0 - 1, MAX_TOP0)
    pop_scale(MAX_STACK, f0 + 4, f1 - 4, MAX_TOP0, MAX_TOP0 + FLOOR_H, lambda f, v, i: max_top(f, v, i))
    cam(f0, f1, V(8, -32, 4), V(24, 18, 34), V(10, -32, 4), V(24, 18, 40), lens=21)


@shot
def outfit_reveal(f0, f1, used):
    UGLY.place(f0, TABLE + V(-2, 1.0, 0), 0, "grin")
    ease_move(UGLY.root, "rotation_euler", f0, f1 - 6, (0, 0, math.radians(-360)), (0, 0, 0))
    UGLY.arms_pose(f0, (0, -60, 0), (0, 60, 0), "CONSTANT")
    used.add(UGLY)
    cam(f0, f1, TABLE + V(-2, -10, 4), TABLE + V(-2, 1, 3.5), TABLE + V(-2, -8, 4), TABLE + V(-2, 1, 3.5), lens=28)


@shot
def outfit_pose(f0, f1, used):
    UGLY.place(f0, TABLE + V(-2, 1.0, 0), 20, "grin")
    UGLY.arms_pose(f0, (-160, 0, 0), (0, 0, 30), "CONSTANT")
    UGLY.talk(f0 + 3, f1 - 3, "grin")
    used.add(UGLY)
    cam(f0, f1, TABLE + V(-3.5, -8, 3.6), TABLE + V(-2, 1, 4.6), TABLE + V(-3.0, -7, 3.4), TABLE + V(-2, 1, 4.8), lens=28)


@shot
def max_honest(f0, f1, used):
    MAX.place(f0, TABLE + V(2.6, 0.5, 0), -70, "neutral")
    MAX.talk(f0 + 3, f1 - 3, "neutral")
    UGLY.place(f0, TABLE + V(-2, 1.0, 0), 70, "grin")
    UGLY.face(f1 - 12, "open")
    used.update([MAX, UGLY])
    cam(f0, f1, TABLE + V(-0.5, -4.5, 5.2), TABLE + V(2.6, 0.5, 4.7), TABLE + V(0.2, -3.6, 5.0), TABLE + V(2.6, 0.5, 4.7), lens=32)


@shot
def mansion_grow2(f0, f1, used):
    max_top(f0 - 1, MAX_TOP0 + FLOOR_H)
    pop_scale(MAX_STACK, f0 + 2, f1, MAX_TOP0 + FLOOR_H, 90, lambda f, v, i: max_top(f, v, i))
    cam(f0, f1, V(-14, -55, 16), V(24, 18, 50), V(-14, -60, 30), V(24, 18, 70), lens=24)


@shot
def mansion_clouds(f0, f1, used):
    max_top(f0 - 1, 90)
    pop_scale(MAX_STACK, f0 + 2, f1 - 8, 90, 112, lambda f, v, i: max_top(f, v, i))
    cam(f0, f1, V(-20, -60, 96), V(24, 18, 96), V(-14, -54, 100), V(24, 18, 104), lens=28)


@shot
def mayor_podium(f0, f1, used):
    MAYOR.place(f0, V(100, -64.5, 0.8), 180, "smile")
    MAYOR.talk(f0 + 2, f1 - 2, "smile")
    MAYOR.arms_pose(f0, (0, 0, 0), (-120, 0, 20), "CONSTANT")
    used.add(MAYOR)
    for a, s in zip(CROWD, SQ_SPOTS):
        a.place(f0, V(*s), 0, "smile")
        used.add(a)
    cam(f0, f1, V(103.5, -56, 6.5), V(100, -64.5, 5.6), V(102.5, -57.5, 6.3), V(100, -64.5, 5.6), lens=28)


@shot
def crowd_square(f0, f1, used):
    MAYOR.place(f0, V(100, -64.5, 0.8), 180, "smile")
    used.add(MAYOR)
    for i, (a, s) in enumerate(zip(CROWD, SQ_SPOTS)):
        a.place(f0, V(*s), RNG.uniform(-10, 10), "grin")
        a.cheer(f0 + RNG.randint(0, 6), f1)
        used.add(a)
    cam(f0, f1, V(107, -71, 13), V(99, -44, 2), V(106, -69, 11), V(99, -44, 3), lens=24)


@shot
def million_sign(f0, f1, used):
    key_loc(PROPS["coins"], f0, (100, -67.5, 0))
    for c in COINS:
        z0 = c.location.z
        key(c, "location", f0, Vector((c.location.x, c.location.y, z0)), "LINEAR")
        key(c, "location", f1, Vector((c.location.x, c.location.y, z0 - 18)), "CONSTANT")
        ease_move(c, "rotation_euler", f0, f1, c.rotation_euler, Vector(c.rotation_euler) + V(0, 0, 9), "LINEAR")
    used.add(PROPS["coins"])
    cam(f0, f1, V(100, -34, 12), V(100, -71.5, 11.5), V(100, -39, 12.5), V(100, -71.5, 11.8), lens=30)


@shot
def toby_sad_box(f0, f1, used):
    toby_house(f0, scale=0.3, rise=0)
    TOBY.place(f0, V(3.5, 12, 0.25), 35, "sad")
    key_rot(TOBY.neck, f0, (math.radians(12), 0, 0))
    used.add(TOBY)
    cam(f0, f1, V(7, 4, 4.8), V(2.5, 14, 2.8), V(6.5, 5.2, 4.6), V(2.5, 14, 2.8), lens=28)


@shot
def toby_walk(f0, f1, used):
    for a, s in zip(CROWD, SQ_SPOTS):
        a.place(f0, V(*s), 0, "smile")
        used.add(a)
    MAYOR.place(f0, V(104, -64.5, 0.8), 180, "smile")
    used.add(MAYOR)
    TOBY.face(f0, "neutral" if "neutral" in TOBY.faces else "smile")
    TOBY.walk(f0, f1, V(100, -34, 0.3), V(100, -54, 0.3), swing=30, period=12)
    key_rot(TOBY.neck, f0, (0, 0, 0))
    used.add(TOBY)
    cam(f0, f1, V(100, -59, 5.8), V(100, -36, 4.2), V(100, -58, 5.8), V(100, -52, 4.4), lens=30)


@shot
def toby_podium(f0, f1, used):
    TOBY.place(f0, V(100, -64.5, 0.8), 180, "neutral")
    MAYOR.place(f0, V(104.5, -64.5, 0.8), 210, "smile")
    used.update([TOBY, MAYOR])
    TOBY.talk(f0 + 8, f1, "neutral")
    cam(f0, f1, V(100, -52, 5.5), V(100, -64.5, 5), V(100, -55, 5.6), V(100, -64.5, 5.2), lens=32)


@shot
def crowd_gasp(f0, f1, used):
    for i, (a, s) in enumerate(zip(CROWD, SQ_SPOTS)):
        a.place(f0, V(*s), 0, "smile")
        a.face(f0 + 4 + (i % 5), "shock")
        used.add(a)
    cam(f0, f1, V(100, -60, 6.5), V(100, -44, 4.5), V(100, -59, 6.0), V(100, -44, 4.8), lens=26)


@shot
def toby_confess1(f0, f1, used):
    TOBY.place(f0, V(100, -64.5, 0.8), 180, "neutral")
    TOBY.talk(f0, f1, "neutral")
    used.add(TOBY)
    cam(f0, f1, V(100.8, -60.5, 6.2), V(100, -64.5, 5.6), V(100.6, -61.3, 6.0), V(100, -64.5, 5.6), lens=34)


@shot
def toby_confess2(f0, f1, used):
    TOBY.place(f0, V(100, -64.5, 0.8), 180, "sad")
    TOBY.talk(f0, f1, "sad")
    TOBY.arms_pose(f0, (-40, 0, -20), (-40, 0, 20), "CONSTANT")
    MAYOR.place(f0, V(104.5, -64.5, 0.8), 230, "shock")
    used.update([TOBY, MAYOR])
    cam(f0, f1, V(96.5, -58.5, 5.5), V(101, -64.5, 5.2), V(97.2, -59.3, 5.5), V(101, -64.5, 5.2), lens=30)


@shot
def crowd_ew(f0, f1, used):
    for i, (a, s) in enumerate(zip(CROWD, SQ_SPOTS)):
        a.place(f0, V(*s), RNG.uniform(-15, 15), "disgust")
        used.add(a)
        if i % 3 == 0:
            a.arms_pose(f0, (-150, 0, -40), (0, 0, 0), "CONSTANT")
    cam(f0, f1, V(97, -56, 5.5), V(94, -44, 4.5), V(98, -56, 5.6), V(95, -44, 4.6), lens=30)


@shot
def ground_shake(f0, f1, used):
    toby_house(f0, scale=0.3, rise=0)
    TOBY.place(f0, V(5, 8, 0.25), -8, "shock")
    TOBY.cheer(f0, f1, 6)
    used.add(TOBY)
    base, tgt = V(2, -14, 6), V(2, 15, 3)
    key_loc(TGT, f0, tgt)
    key(cam_data, "lens", f0, 26)
    shake(f0, f1, base, 0.5, tgt, 0.3)
    f = f0
    while f <= f1:
        key_loc(TOBY_HOUSE, f, (RNG.uniform(-0.25, 0.25), 18 + RNG.uniform(-0.2, 0.2), 0), "LINEAR")
        f += 2
    dust_puff(f0, (0, 18, 0))
    used.add(PROPS["dust"])


@shot
def house_rocket(f0, f1, used):
    toby_house(f0, scale=0.3, rise=0)
    toby_house(f0 + 1, rise=0, interp="BEZIER")
    toby_house(f1, rise=52, interp="CONSTANT")
    pop_scale(TOBY_HOUSE, f0 + 1, f0 + 14, 0.3, 1.0, lambda f, v, i: key_scale(TOBY_HOUSE, f, v, i))
    TOBY.place(f0, V(6, 4, 0.25), -157, "shock")
    key_rot(TOBY.neck, f0, (math.radians(-25), 0, 0))
    TOBY.cheer(f0, f1, 8)
    used.add(TOBY)
    dust_puff(f0, (0, 18, 0), 14)
    used.add(PROPS["dust"])
    cam(f0, f1, V(-3, -10, 2.2), V(0, 18, 8), V(-3, -11, 2.2), V(0, 18, 50), lens=20)


@shot
def house_clouds(f0, f1, used):
    key_scale(TOBY_HOUSE, f0, 1.0)
    toby_house(f0, rise=52, interp="LINEAR")
    toby_house(f1, rise=104, interp="CONSTANT")
    cam(f0, f1, V(-34, -46, 74), V(0, 18, 80), V(-34, -46, 88), V(0, 18, 96), lens=24, interp="LINEAR")


@shot
def house_past_max(f0, f1, used):
    key_scale(TOBY_HOUSE, f0, 1.0)
    toby_house(f0, rise=104, interp="BEZIER")
    toby_house(f1 - 4, rise=150, interp="CONSTANT")
    max_top(f0, 112)
    cam(f0, f1, V(-30, -70, 118), V(12, 18, 118), V(-30, -70, 134), V(12, 18, 140), lens=26)


@shot
def toby_wins(f0, f1, used):
    for i, (a, s) in enumerate(zip(CROWD, SQ_SPOTS)):
        a.place(f0, V(*s), 0, "grin")
        a.cheer(f0 + RNG.randint(0, 6), f1)
        used.add(a)
    TOBY.place(f0, V(100, -60, 0.8), 180, "grin")
    TOBY.hold(f0)
    key_loc(PROPS["check"], f0, (100, -58.0, 3.2))
    key_rot(PROPS["check"], f0, (0, 0, math.radians(180)))
    MAYOR.place(f0, V(104.5, -61, 0.8), 210, "smile")
    MAYOR.wave(f0, f1)
    used.update([TOBY, MAYOR, PROPS["check"], PROPS["confetti"]])
    key_loc(PROPS["confetti"], f0, (100, -56, 0))
    for c in CONFETTI:
        z0 = c.location.z
        key(c, "location", f0, Vector((c.location.x, c.location.y, z0)), "LINEAR")
        key(c, "location", f1, Vector((c.location.x, c.location.y, max(0.4, z0 - 14))), "CONSTANT")
        ease_move(c, "rotation_euler", f0, f1, (0, 0, 0), (RNG.uniform(4, 9), RNG.uniform(4, 9), 0), "LINEAR")
    cam(f0, f1, V(100, -48.5, 7.0), V(100, -59.5, 4.4), V(100, -50.5, 6.6), V(100, -59.5, 4.4), lens=28)


@shot
def mayor_ask(f0, f1, used):
    MAYOR.place(f0, V(104.5, -61, 0.8), 240, "smile")
    MAYOR.talk(f0 + 2, f1 - 2, "smile")
    TOBY.place(f0, V(100, -60, 0.8), 120, "grin")
    used.update([MAYOR, TOBY])
    cam(f0, f1, V(100.5, -56, 6.2), V(104.5, -61, 5.6), V(101.3, -56.8, 6.1), V(104.5, -61, 5.6), lens=32)


@shot
def toby_think(f0, f1, used):
    TOBY.place(f0, V(100, -60, 0.8), 180, "neutral")
    TOBY.arms_pose(f0, (0, 0, 0), (-145, 0, -30), "CONSTANT")
    key_rot(TOBY.neck, f0, (0, math.radians(10), 0))
    used.add(TOBY)
    cam(f0, f1, V(99, -55.5, 6.1), V(100, -60, 5.7), V(99.5, -56.3, 6.0), V(100, -60, 5.7), lens=34)


@shot
def toby_smile(f0, f1, used):
    TOBY.place(f0, V(100, -60, 0.8), 180, "smile")
    TOBY.face(f0 + 14, "grin")
    used.add(TOBY)
    cam(f0, f1, V(100.6, -56, 5.8), V(100, -60, 5.7), V(100.3, -56.9, 5.8), V(100, -60, 5.7), lens=36)


@shot
def toby_charity(f0, f1, used):
    TOBY.place(f0, V(100, -60, 0.8), 180, "grin")
    TOBY.talk(f0, f1 - 4, "grin")
    TOBY.arms_pose(f0, (0, -60, 0), (0, 60, 0), "CONSTANT")
    for i, (a, s) in enumerate(zip(CROWD, SQ_SPOTS)):
        a.place(f0, V(*s), 0, "smile")
        used.add(a)
    used.add(TOBY)
    cam(f0, f1, V(101.5, -53, 6.5), V(100, -60, 5.0), V(101, -54.5, 6.2), V(100, -60, 5.2), lens=30)


@shot
def final_shrink(f0, f1, used):
    toby_house(f0, rise=0)
    key_scale(TOBY_HOUSE, f0, 1.0)
    pop_scale(TOBY_HOUSE, f0 + 8, f1 - 2, 1.0, 0.3, th_scale)
    dust_puff(f0 + 8, (0, 18, 0), 14)
    used.add(PROPS["dust"])
    TOBY.place(f0, V(5, 6, 0.25), 20, "grin")
    TOBY.face(f0 + 12, "shock")
    used.add(TOBY)
    cam(f0, f1, V(-4, -22, 7), V(0, 16, 5), V(-3, -19, 6.5), V(0, 16, 4), lens=26)


@shot
def final_box(f0, f1, used):
    toby_house(f0, scale=0.3, rise=0)
    TOBY.place(f0, V(4, 12.5, 0.25), 10, "shock")
    TOBY.arms_pose(f0, (0, -40, 0), (0, 40, 0), "CONSTANT")
    used.add(TOBY)
    cam(f0, f1, V(6, 2, 4.5), V(2.5, 15, 3), V(4.5, 6, 4), V(2.5, 15, 3), lens=26)


# ----------------------------------------------------------------------------- episode extras
EP_NIGHT, EP_FLIP, EP_INIT = set(), set(), None
if STORY.get("shots_module"):
    _p = os.path.join(HERE, STORY["shots_module"])
    exec(compile(open(_p).read(), _p, "exec"))

# ----------------------------------------------------------------------------- run the shot list
FLIP_SUN = {"mayor_podium", "million_sign", "toby_podium", "toby_confess1", "toby_confess2", "toby_wins",
            "mayor_ask", "toby_think", "toby_smile", "toby_charity"}
FLIP_SUN |= EP_FLIP
ALL_PARKABLE = [a.root for a in ACTORS.values()] + list(PROPS.values())
shots = T["shots"]
shots[-1]["end"] = round(T["duration"] + TAIL, 3)
SC.frame_end = frame(shots[-1]["end"]) - 1

# starting state
set_day(1)
toby_house(1, scale=1.0, rise=0)
max_top(1, MAX_TOP0)
key_scale(DEMO, 1, 1.0)
for d_ in DUST:
    key_scale(d_, 1, 0.01)
if EP_INIT:
    EP_INIT()

for i, s in enumerate(shots):
    f0 = frame(s["start"])
    f1 = frame(s["end"]) - 1
    used = set()
    fn = SHOTS.get(s["name"])
    if fn is None:
        raise SystemExit(f"no shot function for {s['name']}")
    if s["name"] not in ("shoebox_night", "shoebox_legs") and s["name"] not in EP_NIGHT:
        set_day(f0, flip=s["name"] in FLIP_SUN)
    if EP_INIT:                               # actors can vanish (scale 0) in episode 2
        for a in ACTORS.values():
            key_scale(a.root, f0, 1.0)
    fn(f0, f1, used)
    roots_used = {u.root if isinstance(u, Actor) else u for u in used}
    for o in ALL_PARKABLE:
        if o not in roots_used:
            key_loc(o, f0, PARK)
    s["f0"], s["f1"] = f0, f1

fix_interpolation()
json.dump(shots, open(os.path.join(BUILD, "shots_frames.json"), "w"), indent=1)

# far south woods (only seen from the opening aerial shot; own RNG so nothing else changes)
_r2 = random.Random(99)
_saved_state = RNG.getstate()
for i in range(140):
    x, y = _r2.uniform(-230, 60), _r2.uniform(-170, -58)
    if x > -10 and y > -95:
        continue
    tree(f"Wood{i}", x, y, _r2.uniform(0.9, 1.5))
for i in range(10):
    x, y = -200 + i * 24 + _r2.uniform(-4, 4), -70 + _r2.uniform(-6, 6)
    house(f"Farm{i}", x, y, wall=mat(hexc(_r2.choice(WALLS))), roof=mat(hexc(_r2.choice(ROOFS))), facing=180)
RNG.setstate(_saved_state)

# ----------------------------------------------------------------------------- render settings
SC.eevee.taa_render_samples = 3
SC.eevee.shadow_step_count = 1
SC.eevee.shadow_resolution_scale = 0.5
sun_data.shadow_maximum_resolution = 0.05
night_lamp_data.use_shadow = False
SC.render.resolution_x, SC.render.resolution_y = (1280, 720) if STORY.get("landscape") else (720, 1280)
SC.render.resolution_percentage = 100
SC.render.image_settings.file_format = "PNG"
SC.render.image_settings.color_mode = "RGB"
SC.render.filepath = os.path.join(BUILD, "frames", "f_")
out = os.path.join(BUILD, "reel.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("saved", out, "frames", SC.frame_end, "objects", len(bpy.data.objects))
