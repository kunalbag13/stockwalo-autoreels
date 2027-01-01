"""Renders the gold / silver art used by the daily gold post (remotion/public/gold/*.png), transparent background.
Own 3D models, so no stock-photo licence is needed. Only rerun to change the art; the PNGs are committed.

    pip install bpy pillow
    python tools/gold_art.py <out_dir> [hero|bar|bangles|ring|silver ...] [--scale 0.4] [--samples 64]
"""
import argparse
import math
import os
import random

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("names", nargs="*")
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=64)
A = ap.parse_args()


def mat(name, col, rough=0.2, metal=1.0, bump=0.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Transmission Weight"].default_value = trans
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = A.samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.13, 0.10, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    global GOLD, GOLD2, INK, INKS, SILVER, RUBY, EMER, DIA
    GOLD = mat("gold", (1.0, 0.56, 0.10), 0.2, bump=0.03)
    GOLD2 = mat("gold2", (1.0, 0.47, 0.07), 0.16)
    SILVER = mat("silver", (0.80, 0.83, 0.88), 0.2, bump=0.03)
    INK = mat("ink", (0.36, 0.15, 0.01), 0.45, 0.6)  # engraving
    INKS = mat("inks", (0.16, 0.18, 0.22), 0.45, 0.6)
    RUBY = mat("ruby", (0.75, 0.0, 0.03), 0.06, 0.25)
    EMER = mat("emerald", (0.0, 0.38, 0.12), 0.06, 0.25)
    DIA = mat("diamond", (0.9, 0.96, 1.0), 0.03, 0.55)
    # softboxes: metals look like metal only when there is something bright to reflect
    for loc, size, power, col in [((-4, -3, 5), (3, 5), 480, (1, .95, .86)), ((5, -2, 4), (1.2, 6), 420, (1, .9, .75)),
                                  ((0, 5, 4), (7, 1.5), 380, (1, .97, .92)), ((0, -7, 1.6), (8, .7), 170, (1, .95, .9)),
                                  ((0, 0, 8), (3, 3), 230, (1, 1, 1))]:
        d = bpy.data.lights.new("a", "AREA")
        d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", size[0], size[1], power, col
        o = bpy.data.objects.new("a", d)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)


def obj(me, m, name="o", parent=None):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    o.parent = parent
    return o


def empty(loc, rot=(0, 0, 0), sc=1):
    e = bpy.data.objects.new("e", None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler, e.scale = loc, rot, (sc,) * 3
    return e


def smooth(o, bevel=0.0, seg=4):
    for p in o.data.polygons:
        p.use_smooth = True
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, seg, "ANGLE"
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o


def text(t, size, loc, m, parent, rot=(0, 0, 0)):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.bevel_depth, c.offset = t, size, "CENTER", "CENTER", 0.006, 0.0, 0.006
    o = obj(c, INKS if m is SILVER else INK, parent=parent)
    o.location, o.rotation_euler = loc, rot
    return o


def bar(loc, rot=(0, 0, 0), m=None, label=("FINE GOLD", "999.9"), sc=1):
    m = m or GOLD
    e = empty(loc, rot, sc)
    L, W, H, k = 1.0, 0.5, 0.36, 0.13
    v = [(-L, -W, 0), (L, -W, 0), (L, W, 0), (-L, W, 0), (-L + k, -W + k, H), (L - k, -W + k, H), (L - k, W - k, H), (-L + k, W - k, H)]
    me = bpy.data.meshes.new("bar")
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    smooth(obj(me, m, parent=e), 0.05, 5)
    text(label[0], 0.19, (0, 0.13, H), m, e)
    text(label[1], 0.23, (0, -0.11, H), m, e)
    a = math.atan2(H, k)
    text(label[1], 0.2, (0, -W + k / 2, H / 2), m, e, (a, 0, 0))
    return e


def lathe(pts, m, parent, n=96):
    """Surface of revolution from (r, z) points (closed profile)."""
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in pts]
    k = len(pts)
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k))
    me = bpy.data.meshes.new("l")
    me.from_pydata(v, [], f)
    me.update()
    return smooth(obj(me, m, parent=parent), 0.008, 2)


def coin(loc, rot=(0, 0, 0), m=None, sc=1, sym="₹"):
    m = m or GOLD
    e = empty(loc, rot, sc)
    R, T = 0.36, 0.035
    lathe([(0.001, -T), (R * .84, -T), (R * .88, -T - .014), (R * .97, -T - .014), (R, -T), (R, T), (R * .97, T + .014), (R * .88, T + .014),
           (R * .84, T), (0.001, T)], m, e, 72)
    if sym:
        text(sym, 0.42, (0, 0, T), m, e)
    return e


def ball(r, loc, m, parent, sc=(1, 1, 1)):
    global _S
    key = f"s{m.name}"
    me = bpy.data.meshes.get(key)
    if not me:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1)
        o = bpy.context.object
        me = o.data
        me.name = key
        me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new("s", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.scale = parent, loc, tuple(r * x for x in sc)
    return o


def bangle(loc, rot=(0, 0, 0), sc=1, style=0):
    e = empty(loc, rot, sc)
    R, w = 0.62, (0.17, 0.05, 0.05)[style]
    t = 0.045
    prof = [(R - t, -w), (R + t * .4, -w), (R + t, -w * .5), (R + t, w * .5), (R + t * .4, w), (R - t, w)]
    lathe(prof, GOLD2, e, 128)
    if style == 0:  # broad kada: beaded edges, flower-set stones
        n = 88
        for z in (-w, w):
            for i in range(n):
                a = 2 * math.pi * i / n
                ball(0.024, ((R + t * .6) * math.cos(a), (R + t * .6) * math.sin(a), z), GOLD, e)
        n = 16
        for i in range(n):
            a = 2 * math.pi * i / n
            c = Vector((math.cos(a), math.sin(a), 0))
            tan = Vector((-math.sin(a), math.cos(a), 0))
            ball(0.042, c * (R + t + .008), RUBY if i % 2 else EMER, e)
            for j in range(8):
                b = 2 * math.pi * j / 8
                ball(0.021, c * (R + t) + tan * (.068 * math.cos(b)) + Vector((0, 0, .068 * math.sin(b))), GOLD, e)
    elif style == 1:  # rope
        n = 70
        for i in range(n):
            a = 2 * math.pi * i / n
            o = ball(0.055, (R * math.cos(a), R * math.sin(a), 0), GOLD, e, (0.55, 1, 1.15))
            o.rotation_euler = (0.6, 0, a)
    else:  # beads
        n = 46
        for i in range(n):
            a = 2 * math.pi * i / n
            ball(0.05, ((R + .02) * math.cos(a), (R + .02) * math.sin(a), 0), GOLD, e)
    return e


def ring(loc, rot=(0, 0, 0), sc=1):
    e = empty(loc, rot, sc)
    R = 0.5
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.06, major_segments=96, minor_segments=20)
    o = bpy.context.object
    o.data.materials.append(GOLD2)
    o.scale, o.parent = (1, 1, 1.35), e
    smooth(o)
    me = bpy.data.meshes.new("gem")  # round brilliant, pointing out along +X
    pts = [(0.001, -.16), (.17, .0), (.17, .02), (.105, .085), (0.001, .085)]
    v, f, n = [], [], 16
    for i in range(n):
        a = 2 * math.pi * i / n
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in pts]
    for i in range(n):
        for j in range(4):
            f.append((i * 5 + j, ((i + 1) % n) * 5 + j, ((i + 1) % n) * 5 + j + 1, i * 5 + j + 1))
    me.from_pydata(v, [], f)
    g = obj(me, DIA, parent=e)
    g.location, g.rotation_euler, g.scale = (R + .2, 0, 0), (0, math.pi / 2, 0), (1.35,) * 3
    for i in range(6):
        a = 2 * math.pi * i / 6
        ball(.035, (R + .2, .215 * math.cos(a), .215 * math.sin(a)), GOLD, e, (3.2, 1, 1))
    for s in (-1, 1):
        for i in range(1, 7):
            a = s * (0.32 + i * .13)
            ball(.045, ((R + .055) * math.cos(a), (R + .055) * math.sin(a), 0), DIA, e)
    return e


def shoot(name, w, h, target, cam, ortho=None, lens=60):
    s = bpy.context.scene
    c = bpy.data.cameras.new("c")
    c.lens = lens
    o = bpy.data.objects.new("c", c)
    o.location = cam
    o.rotation_euler = (Vector(target) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(o)
    s.camera = o
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = int(100 * A.scale)
    s.render.filepath = os.path.abspath(os.path.join(A.out, name + ".png"))
    bpy.ops.render.render(write_still=True)
    print("[ART]", name)


def hero():
    # gold pyramid left/centre, silver on the right, bangles and coins in front
    for x, y, r in [(-2.55, .35, .04), (-.45, .35, -.03), (-2.3, 1.45, .0), (-.3, 1.45, .02)]:
        bar((x, y, 0), (0, 0, r))
    bar((-1.5, .85, .37), (0, 0, .03))
    bar((-1.45, .75, .74), (0, 0, -.32))
    s = ("FINE SILVER", "999.0")
    bar((2.15, .45, 0), (0, 0, -.1), SILVER, s)
    bar((2.3, 1.5, 0), (0, 0, .05), SILVER, s)
    bar((2.2, .85, .37), (0, 0, .22), SILVER, s)
    tilt = math.radians(48)
    bangle((-2.95, -.95, .56), (tilt, 0, .5), 1.0, 0)
    bangle((-1.75, -1.2, .56), (tilt, 0, .15), .95, 0)
    bangle((-.72, -1.0, .54), (tilt, 0, -.35), .92, 0)
    random.seed(4)
    for x, y, n, m in [(.35, -.75, 5, GOLD), (1.0, -.45, 8, GOLD), (1.15, -1.15, 3, GOLD), (1.95, -.85, 6, SILVER), (2.7, -.6, 9, SILVER), (2.75, -1.3, 3, SILVER)]:
        for i in range(n):
            coin((x + random.uniform(-.02, .02), y + random.uniform(-.02, .02), .05 + i * .098), (0, 0, random.uniform(-.5, .5)), m, sym="₹" if i == n - 1 else None)
    coin((.45, -1.45, .33), (math.radians(72), 0, .12), GOLD)
    coin((1.95, -1.6, .33), (math.radians(74), 0, -.18), SILVER)
    shoot("hero", 1300, 640, (-.2, 0, .3), (-.2, -8.2, 4.1), lens=38.5)


def icon_bar():
    bar((0, .35, 0), (0, 0, .35)), bar((.05, -.55, 0), (0, 0, .28)), bar((0, -.05, .37), (0, 0, .5))
    shoot("bar", 400, 340, (0, -.05, .25), (0, -6, 4.6), lens=78)


def icon_bangles():
    t = math.radians(46)
    bangle((-.32, .1, .55), (t, 0, .3), 1, 0), bangle((.42, -.1, .55), (t, 0, -.25), 1, 0)
    shoot("bangles", 400, 340, (.04, 0, .5), (0, -6, 2.4), lens=92)


def icon_ring():
    ring((0, 0, .5), (math.radians(90), math.radians(-62), .5), 1)
    shoot("ring", 400, 340, (.02, 0, .62), (0, -6, 1.6), lens=122)


def icon_silver():
    s = ("FINE SILVER", "999.0")
    bar((0, .3, 0), (0, 0, .35), SILVER, s)
    bar((0, -.05, .37), (0, 0, .5), SILVER, s)
    coin((-.75, -.85, .33), (math.radians(68), 0, -.2), SILVER)
    coin((.75, -.75, .05), (0, 0, .1), SILVER), coin((.75, -.75, .15), (0, 0, -.1), SILVER)
    shoot("silver", 400, 340, (0, -.05, .25), (0, -6, 4.2), lens=76)


JOBS = {"hero": hero, "bar": icon_bar, "bangles": icon_bangles, "ring": icon_ring, "silver": icon_silver}
for n in A.names or JOBS:
    reset()
    JOBS[n]()
