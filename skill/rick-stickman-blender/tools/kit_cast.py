"""The film's cast as the kit's own characters (skill/rick-stickman-3d), placed in Blender as card groups.

1. python3 kit_cast.py list <film>/shots.json <out_dir>   -> out_dir/cast.json (props for the kit's CastDump composition) + index.json
2. in the kit:  VIDEO=25_toaster npx remotion render src/index.ts CastDump /tmp/x.mp4 --frames=0-<N-1> --props=<out_dir>/cast.json --log=verbose > dump.log
3. python3 chardump_pack.py <out_dir> dump.log                -> PNG parts + cards.json.gz (frame k = entry k)
4. in Blender: kit_cast.Cast(out_dir).place(cid, actor, pos, yaw, cam_loc)  -> the entry's cards, billboarded to the camera
Each entry is one pose (act, expression, view, screen direction) of one person, drawn at the kit origin with the camera on +z.
The kit's characters are flat cards that always face the camera; the view (front / side / back) carries the body's real facing."""
import json, math, os, sys

CAST = {   # who = kit character id; cast = era / outfit / body (kit castparts.ts). Same id + spec = same person in every shot.
    'dad': dict(who='man', cast=dict(era='today', outfit='blazer', body=dict(height=1.05, hair='part', hairCol='#3a2a22', skin=0.2))),   # no hat: reads apart from the capped driver
    'maya': dict(who='youngwoman', cast=dict(era='today', outfit='sundress', body=dict(height=0.8, hair='ponytail', hairCol='#6a3a1e', skin=0.2))),
    'driver': dict(who='cop', cast=None),   # navy uniform, cap, moustache: the guard of the reference
}
ACT = {'run': 'run', 'stand': 'talk', 'walk': 'walk', 'sit_drive': 'sit_chair', 'hold_hand': 'point', 'reach': 'point', 'point': 'point', 'phone': 'think', 'recoil': 'shrug'}   # kit ActName (rig.tsx ACTS): it has no idle and no reach
KIT_ACTS = set('idle walk talk push point cross flex shrug slump bounce cheer tired tiredWalk pull wink lookSide think present proud eureka wave run crouch kneel dig carry lean step_up sit_ground sit_chair sit_desk sit_lean_back sit_side lying_in_bed idle_smug stack_casual lazy_toss classic_shrug point_explain lean_peer shocked_jump'.split())
KIT_EXPR = set('neutral happy fake sad smirk worried surprised closed wink angry smug tired proud rage grin shock dizzy fear gritted scream laugh pain determined suspicious sleepy dead'.split())
def act_of(a): return ACT.get(a) or (a if a in KIT_ACTS else 'talk')
def expr_of(e): return EXPR.get(e) or (e if e in KIT_EXPR else 'neutral')
EXPR = {'fearful': 'fear', 'thinking': 'worried', 'neutral': 'neutral', 'surprised': 'surprised', 'angry': 'angry', 'happy': 'happy', 'smug': 'smug', 'worried': 'worried'}
SEAT_TOP = 0.45   # kit seat height used for the dump; Blender lowers the card group by it onto the real seat

def view_of(pos, yaw, cam):
    """front / side / back and screen direction from the body's facing (Blender: yaw 0 faces -Y) and the camera position"""
    fx, fy = math.sin(yaw), -math.cos(yaw); cx, cy = cam[0] - pos[0], cam[1] - pos[1]; n = math.hypot(cx, cy) or 1; cx, cy = cx / n, cy / n
    d = fx * cx + fy * cy
    if d > 0.55: return 'front', 1
    if d < -0.55: return 'back', 1
    rx, ry = -cy, cx   # screen right = view dir (-c) x up
    return 'side', 1 if fx * rx + fy * ry > 0 else -1

POSE = dict(lying_in_bed='lying_in_bed', seated='sit_chair')   # a pose_mode names the act: nobody stands in a bed or a chair
def moded(d): return {**d, 'act': POSE[d['pose_mode']]} if d.get('pose_mode') in POSE else d


def actor_pose(cid, d):
    """(pos, yaw) the storyboard uses: seat / cab / pos+face"""
    if d.get('seat'): return ((-0.44, 0.22, 1.06), math.pi) if d['seat'] == 'driver' else ((0.44, 0.22, 1.06), math.pi)   # car3 seats (hero_assets.CAR3_SEATS), nose +Y: faces +Y
    if d.get('cab'): return (None, math.pi / 2)
    x, y = d['pos'][:2]; f = d.get('face'); yaw = math.atan2(f[0] - x, -(f[1] - y)) if f else 0.0
    return ((x, y, (d['pos'][2] if len(d['pos']) > 2 else 0.0) + d.get('dz', 0.0)), yaw)

def bill_of(pos, cam): return math.atan2(cam[0] - pos[0], -(cam[1] - pos[1]))   # turns local -Y (kit +z) toward the camera

def hand_points(d, pos, cam, scale=1.0, dr=1):
    """hand targets in the kit's own frame, on the card plane. d['hands'] = {'R': [x,y,z] world, 'L': ...} (a real thing to touch: the point is slid along the camera ray onto the card plane, so hand and object
    meet on screen) or {'R': {'local': [forward, up]}} (metres in the character's own size: a pose without an object). d['grip'] = fist | open | point | thumb."""
    out = {}; b = bill_of(pos, cam); c, s = math.cos(b), math.sin(b)
    for h, p in (d.get('hands') or {}).items():
        if isinstance(p, dict): out[h] = [round(p['local'][0] * dr, 5), round(p['local'][1], 5), 0.0]; continue
        L = []
        for q in (p, cam):
            x, y, z = q[0] - pos[0], q[1] - pos[1], q[2] - pos[2]; L.append(((x * c + y * s) / scale, (-x * s + y * c) / scale, z / scale))
        (px, py, pz), (cx, cy, cz) = L; u = cy / (cy - py) if abs(cy - py) > 1e-6 else 1.0   # ray camera -> point meets the plane y = 0
        x, z = cx + (px - cx) * u, cz + (pz - cz) * u; t = math.radians(d.get('roll') or 0) * dr; out[h] = [round(x * math.cos(t) - z * math.sin(t), 5), round(x * math.sin(t) + z * math.cos(t), 5), 0.0]   # the whole card is tipped about the feet afterwards: the arm is solved for where the thing is then
    if len(out) == 1 and not d.get('held') and not isinstance(next(iter(d['hands'].values())), dict): h, p = out.popitem(); out['L' if p[0] < -.04 else 'R'] = p   # the arm on that side of the picture: it never crosses the chest
    return out

def one_arm(H, side):
    """a single hand on the arm the whole shot uses: a hand that changes arms on its way jumps across the body"""
    if side is None or len(H) != 1 or side in H: return H
    (x, y, z), = H.values(); return {side: [-abs(x) if side == 'L' else abs(x), y, z]}


def grip_of(d, g):
    """a hand with a thing in it wraps it (palm behind, fingers in front), it is not a ball in front of it"""
    return 'grip' if g == 'fist' and d.get('held') and any(c.get('tall') for c in CAST.values()) else g   # older films keep their ball hands

def reach_of(d, pos, cam, scale=1.0, dr=1):
    H = hand_points(d, pos, cam, scale, dr); g = grip_of(d, d.get('grip', 'fist'))
    if len(H) == 2: return dict(reach2=dict(pA=H['L'], pB=H['R'], k=1, grip=g))
    return dict(reach=dict(p=next(iter(H.values())), k=1, hand=next(iter(H)), grip=g)) if H else {}

def key_of(cid, d, view, dr, H=None):
    k = f"{cid}|{act_of(d.get('act', 'stand'))}|{expr_of(d.get('expr', 'neutral'))}|{view}|{dr}|{round(d.get('t', 0.0), 2)}"
    return k + '|' + ';'.join(f'{h}{p[0]:.2f},{p[1]:.2f}' for h, p in sorted(H.items())) + d.get('grip', 'fist') if H else k

def cast_list(shots, cab_loc=(-18.6, -0.62, 3.4)):
    entries, index = [], {}
    for shot in shots:
        for k in (shot.get('keys') or [dict(name='main')]):
            cm = k.get('camera', shot['camera']); chars = {c: dict(d) for c, d in shot['characters'].items()}
            for c, over in k.get('characters', {}).items(): chars.setdefault(c, {}).update(over)
            for cid, d in chars.items():
                d = moded(d); pos, yaw = actor_pose(cid, d); pos = pos or cab_loc
                view, dr = view_of(pos, yaw, cm['loc']); view, dr = d.get('view', view), d.get('dir', dr); sc = d.get('scale', shot.get('char_scale', 1.0)); H = hand_points(d, pos, cm['loc'], sc, dr); key = key_of(cid, d, view, dr, H)
                if key in index: continue
                act = act_of(d.get('act', 'stand')); e = dict(who=CAST[cid]['who'], act=act, expr=expr_of(d.get('expr', 'neutral')), view=view, dir=dr, t=d.get('t', 0.0) * 0.8, cast=CAST[cid]['cast'])
                if act.startswith('sit_'): e['sit'] = SEAT_TOP
                e.update(reach_of(d, pos, cm['loc'], sc, dr))
                index[key] = len(entries); entries.append(e)
    return entries, index

def motion_list(shots):
    """every frame of everybody: (entries, index, tracks). The entry of the still stands in index under its usual name, so placing people works as without motion"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio')); import motion
    E, index, T, last = [], {}, {}, {}
    for n, s in enumerate(shots):
        cam = s['camera']['loc']; T[s['id']] = {}
        for cid, d in s['characters'].items():
            d = moded(d)
            if d.get('cab') or d.get('seat') in ('driver', 'passenger'): continue
            sc = d.get('scale', s.get('char_scale', 1.0)); pos, yaw = actor_pose(cid, d); view, dr = view_of(pos, yaw, cam); view, dr = d.get('view', view), d.get('dir', dr); b4 = last.get(cid); b4 = b4[1] if b4 and b4[0] == d.get('action') and n - b4[2] <= 2 else None
            tr, u = motion.track(s, cid, d, sc, b4); last[cid] = (d.get('action'), u, n); mid = round(motion.still(s) * s['duration'] * motion.FPS); ix, HH = [], []; h0 = d.get('hands') or {}; side = next(iter(hand_points(d, pos, cam, sc, dr))) if len(h0) == 1 and not d.get('held') and not isinstance(next(iter(h0.values())), dict) else None
            for q in tr:
                at = (*q['pos'][:2], q['pos'][2] + q['dz']); pts = lambda h: one_arm(hand_points({**d, 'hands': h, 'roll': q['roll']}, at, cam, sc, dr), side) if h else {}; H, w = pts(q['hands']), 1
                if q.get('mix'):
                    A, B, k = pts(q['mix'][0]), pts(q['mix'][1]), q['mix'][2]; w = 1 if A and B else k if B else 1 - k; H = {h: [round(a * (1 - k) + b * k, 5) for a, b in zip(A.get(h) or B[h], B.get(h) or A[h])] for h in {**A, **B}}
                e = dict(who=CAST[cid]['who'], act=act_of(q['act']), expr=expr_of(q['expr']), view=view, dir=dr, f=q['f'], lf=q['lf'], pace=q['pace'], seed=round(1 + sum(map(ord, cid)) * .37 % 9, 2), cast=CAST[cid]['cast'])
                if e['act'].startswith('sit_'): e['sit'] = SEAT_TOP
                e.update({k_: round(q[k_], 5) if isinstance(q[k_], float) else q[k_] for k_ in (*motion.ACT_KEYS, 'blink', 'head3q') if k_ in q})
                if q.get('talk'): e['talk'] = True
                if q.get('talkW'): e['talkW'] = q['talkW']
                if q.get('from'): e.update({'from': dict(act=act_of(q['from']['act']), expr=expr_of(q['from']['expr'])), 'k': round(q['k'], 3)})
                if H and w > .01: r = dict(k=round(w, 3), grip=grip_of(d, q['grip'])); e.update(dict(reach2=dict(pA=H['L'], pB=H['R'], **r)) if len(H) == 2 else dict(reach=dict(p=next(iter(H.values())), hand=next(iter(H)), **r)))
                ix.append(len(E)); E.append(e); HH.append(H)
            if len(HH[mid]) == 2: [E[i]['reach2'].update(ref=dict(pA=HH[mid]['L'], pB=HH[mid]['R'])) for i in ix if 'reach2' in E[i]]   # one way to bend per shot
            if len(HH[mid]) == 1: [E[i]['reach'].update(ref=next(iter(HH[mid].values()))) for i in ix if 'reach' in E[i]]
            T[s['id']][cid] = dict(e=ix, mid=mid, pos=[[round(v, 4) for v in q['pos']] for q in tr], dz=[round(q['dz'], 4) for q in tr], roll=[round(q['roll'] * dr, 4) for q in tr], dr=dr, H=HH, deg=[round(q['deg'], 2) for q in tr]); index[key_of(cid, d, view, dr, hand_points(d, pos, cam, sc, dr))] = ix[mid]
    return E, index, T

# ---------------------------------------------------------------- Blender side
class Cast:
    def __init__(self, cdir, heights=None):
        import gzip
        if not os.path.isdir(cdir) and '/2dstick3d/' in cdir:   # a spec written on another machine: same place in this checkout
            cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', cdir.split('/2dstick3d/', 1)[1])
        self.cdir = cdir; self.d = json.load(gzip.open(os.path.join(cdir, 'cards.json.gz'), 'rt')); self.index = json.load(open(os.path.join(cdir, 'index.json')))
        self.mats, self.meshes, self.live = {}, {}, {}; t = os.path.join(cdir, 'tracks.json'); self.tracks = json.load(open(t)) if os.path.exists(t) else {}

    def clear(self, cid=None):
        import bpy
        for k in [k for k in self.live if cid is None or k == cid]:
            for o in self.live.pop(k): bpy.data.objects.remove(o, do_unlink=True)

    def place(self, cid, d, pos, yaw, cam, scale=1.0):
        """build cid's cards for this shot: entry by (act, expr, view, dir), root at pos, turned to face the camera. Returns the root empty."""
        d = moded(d)
        import bpy
        from mathutils import Matrix, Vector
        import cards_blender as cb
        self.clear(cid); view, dr = view_of(pos, yaw, cam); view, dr = d.get('view', view), d.get('dir', dr); H = hand_points(d, pos, cam, scale, dr); key = key_of(cid, d, view, dr, H)
        if key not in self.index:   # the live seat / cab position can tip the view the list predicted: take the nearest dumped view of the same pose
            pre = '|'.join(key.split('|')[:3]) + '|'; alt = [k for k in self.index if k.startswith(pre)]
            if not alt: raise KeyError(f'kit_cast: no dumped pose {key}: re-run kit_cast.py list and the CastDump render')
            want = key; key = min(alt, key=lambda k: (k.split('|')[3] != view, k.split('|')[4] != str(dr)))
            print(f'CAST_FALLBACK {cid}: wanted {want}, used {key} (re-run: studio.py cast)'); self.fallbacks = getattr(self, 'fallbacks', []) + [(want, key)]   # silent view swaps were the 'everyone faces away' bug
        bill = bill_of(pos, cam)
        z0 = -SEAT_TOP if d.get('seat') else 0.0
        r = self.build(cid, self.index[key], Vector(pos) + Vector((0, 0, z0 * scale)), bill, scale)
        if d.get('roll'): r.matrix_world = r.matrix_world @ Matrix.Rotation(math.radians(d['roll']) * dr, 4, 'Y')   # falls, slips: the whole body tips in the picture plane about the feet
        bpy.context.view_layer.update(); return r

    def hand(self, cid, which, target=None):
        """world centre of a hand card. The kit draws right / left by screen side, so with a target the nearer hand is the one meant."""
        from mathutils import Vector
        hs = [o for o in self.live.get(cid, []) if str(o.get('pk', '')).startswith('hand')]
        if not hs: return None
        root = self.live[cid][0]; P = [o.matrix_world.translation.copy() for o in hs]
        if target is not None: return min(P, key=lambda p: (p - Vector(target)).length)
        inv = root.matrix_world.inverted(); return (max if which == 'R' else min)(P, key=lambda p: (inv @ p).x)

    def mesh(self, base):
        import cards_blender as cb
        if base not in self.mats:
            tx = self.d['tex'][base]; self.mats[base] = cb.card_material('kc_' + tx['file'][:8], os.path.join(self.cdir, tx['file'])); me = cb.plane_mesh('kc_' + tx['file'][:8]); me.materials.append(self.mats[base]); self.mats[base]['part'] = base.split(':')[0].split('_')[0]; self.meshes[base] = me
        return self.meshes[base]

    @staticmethod
    def kb(m):
        from mathutils import Matrix
        return Matrix(((m[0], m[3], m[6], m[9]), (m[1], m[4], m[7], m[10]), (m[2], m[5], m[8], m[11]), (0, 0, 0, 1)))

    def frame(self, f):
        """{(part, nth of it): card matrix} of dump frame f"""
        if not hasattr(self, 'by'):
            self.by = {}
            for c in self.d['cards'].values():
                b = c['pk'].replace('#far', '')
                if b in self.d['tex']: [self.by.setdefault(k, []).append((b, m)) for k, m in c['m'].items()]
        n, out = {}, {}
        for b, m in self.by.get(str(f), []): out[b, n.setdefault(b, 0)] = self.kb(m); n[b] += 1
        return out

    def build(self, cid, f, pos, bill, scale=1.0):
        """the cards of dump frame f under a new root at pos, turned bill about Z"""
        import bpy
        from mathutils import Matrix, Vector
        import cards_blender as cb
        self.clear(cid); root = bpy.data.objects.new(f'KC_{cid}', None); bpy.context.scene.collection.objects.link(root); objs = [root]
        root.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(bill, 4, 'Z') @ Matrix.Scale(scale, 4)
        for cid_, c in self.d['cards'].items():
            m = c['m'].get(str(f))
            if not m: continue
            base = c['pk'].replace('#far', ''); tx = self.d['tex'].get(base)
            if not tx: continue
            self.mesh(base)
            o = bpy.data.objects.new(f'KC_{cid}_{cid_}', self.meshes[base]); bpy.context.scene.collection.objects.link(o); o.parent = root
            kb = self.kb(m)
            o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = cb.P @ kb @ cb.PI   # same mapping as cards_blender.build_cards
            o['pk'] = base; o.pass_index = 7; o.visible_shadow = True; o.visible_glossy = False; objs.append(o)   # 7 = world_v2.CARD_INDEX: graded separately
        self.live[cid] = objs; return root

if __name__ == '__main__':
    MOTION = '--motion' in sys.argv; MOTION and sys.argv.remove('--motion')   # every frame of every person, not one pose per shot
    if '--cast' in sys.argv:   # extra cast (studio/costume.cast_for output): json {id: {who, cast}}
        i = sys.argv.index('--cast'); CAST.update(json.load(open(sys.argv[i + 1]))); del sys.argv[i:i + 2]
    if len(sys.argv) == 4 and sys.argv[1] == 'list':
        S = json.load(open(sys.argv[2])); S = S if isinstance(S, list) else S['shots']; os.makedirs(sys.argv[3], exist_ok=True)
        e, i = cast_list(S); tf = os.path.join(sys.argv[3], 'tracks.json')
        if MOTION: e, i, t = motion_list(S); json.dump(t, open(tf, 'w'))
        elif os.path.exists(tf): os.remove(tf)
        json.dump(dict(cast=e, chardump=True, tall=any(c.get('tall') for c in CAST.values())), open(os.path.join(sys.argv[3], 'cast.json'), 'w'), indent=0); json.dump(i, open(os.path.join(sys.argv[3], 'index.json'), 'w'), indent=0)
        print(len(e), 'poses')
    else: sys.exit(__doc__)
