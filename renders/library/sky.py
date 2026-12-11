# Sky: Gate 3 '#cdeeff' world gradient, clouds, hills, sun, moon (with craters), stars, and keyable sky states.
#   build('world', state='day')                    -> sets up the world gradient; returns (horizon_rgb_node, zenith_rgb_node)
#   build('clouds'|'hills'|'sun'|'moon'|'stars', loc=..., size=1.0, col=None)
#   set_state(state, frame=None)  states: day | dusk | night | dawn | winter      (key with frame=...; blend with mix_states)
import math, random, bpy
from common import srgb, prim, outline, toon, group, parent_all, disp
VARIANTS = ('world', 'clouds', 'hills', 'sun', 'moon', 'stars')
STATES = {'day': ('#cdeeff', '#a9dcfb', 0.0), 'dusk': ('#ffb27a', '#7d6bb5', -0.3), 'night': ('#2c4272', '#18244a', -0.85),
          'dawn': ('#ffc9a0', '#8fb7e8', -0.2), 'winter': ('#dfe9f2', '#b8cde0', 0.0)}
_NODES = {}

def _world():
    sc = bpy.context.scene
    if sc.world is None: sc.world = bpy.data.worlds.new('W')
    w = sc.world; w.use_nodes = True; nt = w.node_tree; N = nt.nodes
    if 'SKY_H' in N: return N['SKY_H'], N['SKY_Z']
    bg = N.get('Background') or N.new('ShaderNodeBackground'); out = N.get('World Output') or N.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.6
    h = N.new('ShaderNodeRGB'); h.name = 'SKY_H'; z = N.new('ShaderNodeRGB'); z.name = 'SKY_Z'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs['Factor'])
    nt.links.new(h.outputs[0], mx.inputs[6]); nt.links.new(z.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    return h, z

def mix_states(a, b, k):
    A, B = STATES[a], STATES[b]
    lerp = lambda p, q: tuple(x + (y - x) * k for x, y in zip(srgb(p), srgb(q)))
    return lerp(A[0], B[0]), lerp(A[1], B[1]), A[2] + (B[2] - A[2]) * k

def set_state(state, frame=None, k=None, to=None):
    """set (and optionally key) the sky: set_state('day'), or a blend set_state('day', to='dusk', k=0.4, frame=f)"""
    h, z = _world(); sc = bpy.context.scene
    hc, zc, ex = mix_states(state, to, k) if to else (srgb(STATES[state][0]), srgb(STATES[state][1]), STATES[state][2])
    h.outputs[0].default_value = (*hc, 1); z.outputs[0].default_value = (*zc, 1); sc.view_settings.exposure = ex
    if frame is not None:
        h.outputs[0].keyframe_insert('default_value', frame=frame); z.outputs[0].keyframe_insert('default_value', frame=frame)
        sc.view_settings.keyframe_insert('exposure', frame=frame)

def build(variant='world', loc=(0, 14, 4.5), size=1.0, state='day', seed=0, n=60, col=None):
    rnd = random.Random(seed)
    if variant == 'world': set_state(state); return _world()
    g = group(variant, loc, col); parts = []
    if variant == 'clouds':
        CL = toon('cloud', '#ffffff', emit=True)
        for k in range(5):
            r = size * rnd.uniform(0.35, 0.55)
            c = prim('ico_sphere', 'cloud', ((k - 2) * 0.38 * size, 0, rnd.uniform(-0.1, 0.25) * size), (r, r * 0.6, r * 0.8), CL, subdivisions=3, col=col); outline(c, 0.02); parts.append(c)
    elif variant == 'hills':
        for (x, z, sx, sz, c) in [(-3.6, -0.4, 2.6, 1.5, '#a6d796'), (0.2, -0.5, 2.6, 1.8, '#98cd8a'), (3.8, -0.4, 2.4, 1.6, '#a6d796')]:
            parts.append(prim('uv_sphere', 'hill', (x * size, 0, z * size), (sx * 1.6 * size, 0.4 * size, sz * 2.3 * size), toon('hill' + c, c), segments=32, ring_count=16, col=col))
    elif variant == 'sun':
        s = prim('uv_sphere', 'sun_disc', (0, 0, 0), (2.6 * size,) * 3, toon('sun', '#ffd23f', emit=True), col=col); outline(s, 0.12 * size); parts.append(s)
    elif variant == 'moon':
        m = prim('uv_sphere', 'moon_disc', (0, 0, 0), (2.0 * size,) * 3, toon('moon', '#fff3cf', emit=True), col=col); outline(m, 0.1 * size); parts.append(m)
        for (dx, dz, r) in ((-0.6, 0.5, 0.45), (0.55, -0.3, 0.35), (-0.1, -0.8, 0.3)):
            parts.append(prim('uv_sphere', 'crater', (dx * size, -1.85 * size, dz * size), (r * size, 0.2 * size, r * size), toon('crater', '#e3d7ae', emit=True), segments=12, ring_count=8, col=col))
    elif variant == 'stars':
        for i in range(n):
            parts.append(prim('ico_sphere', 'star', (rnd.uniform(-30, 30) * size, 0, rnd.uniform(-15, 15) * size), (0.22 * size,) * 3, toon('star', '#fffbe6', emit=True), subdivisions=1, col=col))
    else: raise ValueError(variant)
    return parent_all(parts, g)

def skypos(az, el, R=58.0, base=(0.0, -2.0, 0.0)):
    """position on the sky dome (degrees azimuth from +y, elevation) for sun/moon/stars"""
    a, e = math.radians(az), math.radians(el)
    return (base[0] + R * math.sin(a) * math.cos(e), base[1] + R * math.cos(a) * math.cos(e), base[2] + R * math.sin(e))
