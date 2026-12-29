"""Builds the Western stirrup node group: a wide stirrup covered in sewn leather. Imported by the other scripts."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


SHAPE = [(0, 0), (.030, -.004), (.052, -.035), (.064, -.085), (.070, -.135), (.055, -.158), (0, -.162), (-.055, -.158), (-.070, -.135), (-.064, -.085), (-.052, -.035), (-.030, -.004)]   # (y, z), from the top, round


def path(n=97):   # evenly spaced round the loop: y, z, and the direction outwards
    m = len(SHAPE); P = []
    for k in range(960):
        t = k / 960 * m; i = int(t); f = t - i; a, b, c, d = (SHAPE[(i + j) % m] for j in (-1, 0, 1, 2)); P.append(tuple(q + .5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p))) for p, q, r, s in zip(a, b, c, d)))
    P.append(P[0]); L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    out = []; j = 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < 959 and L[j + 1] < s: j += 1
        a, b = P[j], P[j + 1]; f = (s - L[j]) / (L[j + 1] - L[j]); p0, p1 = P[(j - 3) % 960], P[(j + 4) % 960]; l = math.dist(p0, p1); out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -(p1[1] - p0[1]) / l, (p1[0] - p0[0]) / l))
    return out, L[-1]


def build():
    g, I, S = group('Western stirrup')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .14, .09, .22, 'DISTANCE', 'Across the widest part'); S(p, 'Height', 'Float', .162, .1, .25, 'DISTANCE'); S(p, 'Top width', 'Float', .052, .02, .12, 'DISTANCE', 'Front to back, where the strap goes'); S(p, 'Tread width', 'Float', .076, .03, .16, 'DISTANCE', 'Front to back, under the foot'); S(p, 'Thickness', 'Float', .015, .006, .04, 'DISTANCE')
    p = I.new_panel('Sewing'); S(p, 'Stitch', 'Float', .0062, .003, .03, 'DISTANCE', 'From one stitch to the next'); S(p, 'Stitch inset', 'Float', .006, .002, .02, 'DISTANCE', 'From the edge')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Edge wear', 'Float', .6, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    F, LEN = path(); sy, sz, T = div(gi['Width'], .14), div(gi['Height'], .162), mul(gi['Thickness'], .5); half = lambda f: mul(.5, q.sw(ease(curve(f, [-p[1] / .162 for p in F]), .25, .95), gi['Top width'], gi['Tread width']))
    def at(f, across, out): y, z, ny, nz = (curve(f, [p[k] for p in F]) for k in range(4)); return xyz(across, add(mul(y, sy), mul(ny, out)), add(mul(z, sz), mul(nz, out)))
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 300., 72., 20.), ci.inputs['Resolution']); pr = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 72., 20., 8.), pr.inputs['Resolution']); fac = q.N('GeometryNodeSplineParameter').outputs['Factor']; c1, C1 = q.keep(ci.outputs[0], dict(f=fac)); c2, C2 = q.keep(pr.outputs[0], dict(b=mul(add(fac, .5 / 8), math.tau))); cm = q.N('GeometryNodeCurveToMesh'); q.L(c1, cm.inputs[0]); q.L(c2, cm.inputs[1]); f, b = C1['f'], C2['b']
    c, s = cos(b), sin(b); e = q.pw(add(q.pw(q.ab(c), 5.), q.pw(q.ab(s), 5.)), -.2); w = half(f); across, out = mul(c, e, w), mul(s, e, T); edge = sub(w, q.ab(across)); press = mul(hero, q.gauss(div(sub(edge, gi['Stitch inset']), .0011)), q.gt(q.ab(out), mul(T, .8))); wrap = mul(gi['Creases'], close, add(mul(noise((mul(f, LEN), across, 0.), 30., 3., 5.), .0006), mul(noise((mul(f, LEN), across, 0.), (120., 14., 1.), 2., 7.), .00025)))
    geo = q.move(cm.outputs[0], at(f, across, add(out, mul(m('SIGN', out), sub(wrap, mul(press, .0005)))))); foot = q.gauss(div(sub(f, .5), .10)); uf = mul(f, LEN); p = (uf, across, m('SIGN', out))
    geo = dress(geo, 'Leather', uf, add(across, mul(q.lt(out, 0.), .4)), edge=mul(sub(1., ease(edge, .0005, .004)), .6), wear=mul(gi['Edge wear'], cl(add(mul(foot, .9), mul(sub(1., ease(edge, .001, .010)), .6)))), grime=mul(gi['Dirt'], cl(add(.2, mul(noise(p, 16., 4., 11.), .4), mul(foot, .5)))), cavity=mul(press, .5), tone=q.rnd(31)); geo = q.flip(geo) if FLIP else geo
    cb = q.N('GeometryNodeMeshCube'); cb.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 5., 2., 2.), cb.inputs[1]); q.L(pick(lvl, 4., 2., 2.), cb.inputs[2]); q.L(pick(lvl, 3., 2., 2.), cb.inputs[3]); rx = sub(1., mul(here[0], here[0], 3.)); one = q.move(cb.outputs[0], xyz(here[0], mul(here[1], add(.4, mul(rx, .6))), mul(here[2], add(.5, mul(rx, .5)), m('SQRT', mx(sub(1., mul(here[1], here[1], 2.6)), .1))))); rows = []
    for side in (-1., 1.):   # along both edges, on the outside
        ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Resolution'].default_value = 400; line, N_ = q.keep(ci.outputs[0], dict(f=fac)); f = N_['f']; line = q.move(line, at(f, mul(side, sub(half(f), gi['Stitch inset'])), add(T, .0001))); out = xyz(0., curve(f, [p[2] for p in F]), curve(f, [p[3] for p in F])); line, H_ = q.hold(line, N=out); cp = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(line, cp.inputs[0]); q.L(gi['Stitch'], cp.inputs['Length'])
        r = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(cp.outputs['Tangent'], r.inputs['Vector']); r2 = q.N('FunctionNodeAlignRotationToVector', axis='Z', pivot_axis='X'); q.L(r.outputs[0], r2.inputs['Rotation']); q.L(H_['N'], r2.inputs['Vector']); i = q.N('GeometryNodeInstanceOnPoints'); q.L(cp.outputs[0], i.inputs['Points']); q.L(one, i.inputs['Instance']); q.L(r2.outputs[0], i.inputs['Rotation']); q.L(xyz(mul(gi['Stitch'], .74), .0017, .0022), i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0]); rows.append(swap(q, close, None, dress(r.outputs[0], 'Thread', here[1], here[2], grime=mul(gi['Dirt'], .6))))
    q.finish(join(q, geo, *rows), q.gt(T, 0.), 1.1); menu.default_value = 'Hero'; return g


FLIP = True
