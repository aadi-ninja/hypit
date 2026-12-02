# Ground, cutaway soil slab and organic burrow cutters (beaver v3 film.py).
#   build('ground', x0,x1,y0,y1, top=0.18, color='#9fd16b')              -> grass slab
#   build('cutaway', x0,x1,y0,y1, top=0.18, bottom=-8.0, cutters=[...])   -> soil block, strata as z-bands on ONE object,
#        NO ink on cut faces (inked/stacked plates made stray lines); cutters are baked in with an EXACT boolean
#   build('tunnel', p0=(x,z), p1=(x,z), radius=0.15, face_y=-1.4, depth=0.5)    -> wobbly capsule prism cutter (hidden)
#   build('den',    cx=-1.65, floor=-0.76, rx=0.52, height=0.44, bowl=0.06, scale=1.0) -> domed oval cutter (hidden)
import math, bmesh, bpy
from mathutils import Vector, noise
from common import srgb, toon, toon_base, box
VARIANTS = ('ground', 'cutaway', 'tunnel', 'den')
STRATA = [(-8.0, '#9a6745'), (-3.2, '#a5734f'), (-2.9, '#b07a55'), (-1.95, '#a5734f'), (-1.82, '#c08b62'), (-1.30, '#d8ab7e'),
          (-1.22, '#c08b62'), (-0.66, '#d8ab7e'), (-0.60, '#c08b62'), (-0.16, '#a5734f'), (-0.08, '#c08b62')]
BUR = '#5e3a22'

def bands_mat(name, bands, z0, z1, warp=0.0):
    """strata by height; warp (m) bends the band edges with low-frequency noise so they aren't ruler-straight"""
    def mk(nt):
        N = nt.nodes; g = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1
        r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
        while len(cr.elements) < len(bands): cr.elements.new(0.5)
        for el, (z, c) in zip(cr.elements, bands): el.position = max(0.0, min(1.0, (z - z0) / (z1 - z0))); el.color = (*srgb(c), 1)
        nt.links.new(g.outputs['Position'], sx.inputs[0])
        zout = sx.outputs[2]
        if warp:
            nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.12; nz.inputs['Detail'].default_value = 1.0
            nt.links.new(g.outputs['Position'], nz.inputs['Vector'])
            mw = N.new('ShaderNodeMath'); mw.operation = 'MULTIPLY_ADD'; mw.inputs[1].default_value = 2 * warp; mw.inputs[2].default_value = -warp
            nt.links.new(nz.outputs['Fac'], mw.inputs[0]); ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'
            nt.links.new(sx.outputs[2], ad.inputs[0]); nt.links.new(mw.outputs[0], ad.inputs[1]); zout = ad.outputs[0]
        nt.links.new(zout, mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0])
        return r.outputs[0]
    return toon_base(name, mk)

def _nz(a, b, c=0.0): return noise.noise(Vector((a, b, c)))
def capsule(p0, p1, r, seed=0, roof=0.035, floor=0.008, n=40):
    (x0, z0), (x1, z1) = p0, p1; dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz); tx, tz = dx / L, dz / L; nx, nz_ = -tz, tx; pts = []
    def push(cx, cz, ax, az, s):
        amp = floor + (roof - floor) * max(0.0, az); rr = r * (1 + 0.08 * _nz(s * 3.1, seed)) + amp * _nz(s * 9.0, seed, 1.7); pts.append((cx + ax * rr, cz + az * rr))
    steps = max(4, int(L / 0.03))
    for i in range(steps + 1): k = i / steps; push(x0 + dx * k, z0 + dz * k, nx, nz_, k * L)
    for i in range(1, n): a = math.pi * i / n; push(x1, z1, nx * math.cos(a) + tx * math.sin(a), nz_ * math.cos(a) + tz * math.sin(a), L + i * 0.01)
    for i in range(steps + 1): k = 1 - i / steps; push(x0 + dx * k, z0 + dz * k, -nx, -nz_, k * L + 7.0)
    for i in range(1, n): a = math.pi * i / n; push(x0, z0, -nx * math.cos(a) - tx * math.sin(a), -nz_ * math.cos(a) - tz * math.sin(a), 20 + i * 0.01)
    return pts
def den_outline(cx, zf, rx, H, b, seed=0, s=1.0, n=120):
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n; c, sn = math.cos(th), math.sin(th); x = cx + rx * s * c * (1 + 0.04 * _nz(th * 2, seed))
        z = zf + H * s * (sn ** 0.75) * (1 + 0.06 * _nz(th * 3, seed, 2.0)) if sn >= 0 else zf + b * s * sn
        pts.append((x, z))
    return pts
def prism(name, poly, y0, y1, wob=0.05, seed=0, col=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    Fv = [bm.verts.new((x, y0, z)) for x, z in poly]; Bv = [bm.verts.new((x, y1 + wob * _nz(x * 3, z * 3, seed), z)) for x, z in poly]
    n = len(poly); f1 = bm.faces.new(Fv); f2 = bm.faces.new(list(reversed(Bv)))
    for i in range(n): bm.faces.new((Fv[i], Fv[(i + 1) % n], Bv[(i + 1) % n], Bv[i]))
    bmesh.ops.triangulate(bm, faces=[f1, f2], ngon_method='EAR_CLIP'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for _ in range(2): me.materials.append(toon('burrow', BUR))
    for p in me.polygons: p.material_index = 1
    o.hide_render = True; o.display_type = 'WIRE'; return o

def build(variant='cutaway', x0=-4.0, x1=-0.45, y0=-1.4, y1=4.0, top=0.18, bottom=-8.0, color='#9fd16b', cutters=None,
          p0=(-0.36, -0.58), p1=(-1.22, -0.58), radius=0.15, cx=-1.65, floor=-0.76, rx=0.52, height=0.44, bowl=0.06, scale=1.0, seed=3, face_y=-1.4, depth=0.5, col=None):
    if variant == 'ground':
        return box('ground', x0, x1, y0, y1, top - 0.1, top, [toon('grass', color)], col)
    if variant == 'tunnel':
        return prism('tunnel_cutter', capsule(p0, p1, radius, seed), face_y - 0.3, face_y + depth, seed=seed, col=col)
    if variant == 'den':
        return prism('den_cutter', den_outline(cx, floor, rx, height, bowl, seed, scale), face_y - 0.3, face_y + depth, seed=seed, col=col)
    if variant == 'cutaway':
        bands = STRATA + [(top - 0.045, color)]
        o = box('soil_cutaway', x0, x1, y0, y1, bottom, top, [bands_mat('soilbands_%.2f' % top, bands, bottom, top + 0.02), toon('burrow', BUR)], col)
        if cutters:
            c = bpy.data.collections.new('cut_tmp'); bpy.context.scene.collection.children.link(c)
            for k in cutters: c.objects.link(k)
            m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.operand_type = 'COLLECTION'; m.collection = c; m.solver = 'EXACT'; m.use_self = True
            try: m.material_mode = 'INDEX'
            except Exception: pass
            bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut')
            for k in cutters: c.objects.unlink(k)
            bpy.context.scene.collection.children.unlink(c); bpy.data.collections.remove(c)
        return o
    raise ValueError(variant)
