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
EXPR = {'fearful': 'shock', 'thinking': 'worried', 'neutral': 'neutral', 'surprised': 'surprised', 'angry': 'angry', 'happy': 'happy', 'smug': 'smug', 'worried': 'worried'}
SEAT_TOP = 0.45   # kit seat height used for the dump; Blender lowers the card group by it onto the real seat

def view_of(pos, yaw, cam):
    """front / side / back and screen direction from the body's facing (Blender: yaw 0 faces -Y) and the camera position"""
    fx, fy = math.sin(yaw), -math.cos(yaw); cx, cy = cam[0] - pos[0], cam[1] - pos[1]; n = math.hypot(cx, cy) or 1; cx, cy = cx / n, cy / n
    d = fx * cx + fy * cy
    if d > 0.55: return 'front', 1
    if d < -0.55: return 'back', 1
    rx, ry = -cy, cx   # screen right = view dir (-c) x up
    return 'side', 1 if fx * rx + fy * ry > 0 else -1

def actor_pose(cid, d):
    """(pos, yaw) the storyboard uses: seat / cab / pos+face"""
    if d.get('seat'): return ((-0.44, 0.22, 1.06), math.pi) if d['seat'] == 'driver' else ((0.44, 0.22, 1.06), math.pi)   # car3 seats (hero_assets.CAR3_SEATS), nose +Y: faces +Y
    if d.get('cab'): return (None, math.pi / 2)
    x, y = d['pos'][:2]; f = d.get('face'); yaw = math.atan2(f[0] - x, -(f[1] - y)) if f else 0.0
    return ((x, y, 0), yaw)

def key_of(cid, d, view, dr):
    return f"{cid}|{ACT.get(d.get('act', 'stand'), 'talk')}|{EXPR.get(d.get('expr', 'neutral'), 'neutral')}|{view}|{dr}|{round(d.get('t', 0.0), 2)}"

def cast_list(shots, cab_loc=(-18.6, -0.62, 3.4)):
    entries, index = [], {}
    for shot in shots:
        for k in (shot.get('keys') or [dict(name='main')]):
            cm = k.get('camera', shot['camera']); chars = {c: dict(d) for c, d in shot['characters'].items()}
            for c, over in k.get('characters', {}).items(): chars.setdefault(c, {}).update(over)
            for cid, d in chars.items():
                pos, yaw = actor_pose(cid, d); pos = pos or cab_loc
                view, dr = view_of(pos, yaw, cm['loc']); key = key_of(cid, d, view, dr)
                if key in index: continue
                act = ACT.get(d.get('act', 'stand'), 'talk'); e = dict(who=CAST[cid]['who'], act=act, expr=EXPR.get(d.get('expr', 'neutral'), 'neutral'), view=view, dir=dr, t=d.get('t', 0.0) * 0.8, cast=CAST[cid]['cast'])
                if act == 'sit_chair': e['sit'] = SEAT_TOP
                index[key] = len(entries); entries.append(e)
    return entries, index

# ---------------------------------------------------------------- Blender side
class Cast:
    def __init__(self, cdir, heights=None):
        import gzip
        self.cdir = cdir; self.d = json.load(gzip.open(os.path.join(cdir, 'cards.json.gz'), 'rt')); self.index = json.load(open(os.path.join(cdir, 'index.json')))
        self.mats, self.meshes, self.live = {}, {}, {}

    def clear(self, cid=None):
        import bpy
        for k in [k for k in self.live if cid is None or k == cid]:
            for o in self.live.pop(k): bpy.data.objects.remove(o, do_unlink=True)

    def place(self, cid, d, pos, yaw, cam, scale=1.0):
        """build cid's cards for this shot: entry by (act, expr, view, dir), root at pos, turned to face the camera. Returns the root empty."""
        import bpy
        from mathutils import Matrix, Vector
        import cards_blender as cb
        self.clear(cid); view, dr = view_of(pos, yaw, cam); key = key_of(cid, d, view, dr)
        if key not in self.index:   # the live seat / cab position can tip the view the list predicted: take the nearest dumped view of the same pose
            pre = '|'.join(key.split('|')[:3]) + '|'; alt = [k for k in self.index if k.startswith(pre)]
            if not alt: raise KeyError(f'kit_cast: no dumped pose {key}: re-run kit_cast.py list and the CastDump render')
            want = key; key = min(alt, key=lambda k: (k.split('|')[3] != view, k.split('|')[4] != str(dr)))
            print(f'CAST_FALLBACK {cid}: wanted {want}, used {key} (re-run: studio.py cast)'); self.fallbacks = getattr(self, 'fallbacks', []) + [(want, key)]   # silent view swaps were the 'everyone faces away' bug
        bill = math.atan2(cam[0] - pos[0], -(cam[1] - pos[1]))   # turns local -Y (the kit camera side, kit +z) toward the camera
        z0 = -SEAT_TOP if d.get('seat') else 0.0
        return self.build(cid, self.index[key], Vector(pos) + Vector((0, 0, z0 * scale)), bill, scale)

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
            if base not in self.mats:
                self.mats[base] = cb.card_material('kc_' + tx['file'][:8], os.path.join(self.cdir, tx['file'])); me = cb.plane_mesh('kc_' + tx['file'][:8]); me.materials.append(self.mats[base]); self.meshes[base] = me
            o = bpy.data.objects.new(f'KC_{cid}_{cid_}', self.meshes[base]); bpy.context.scene.collection.objects.link(o); o.parent = root
            kb = Matrix(((m[0], m[3], m[6], m[9]), (m[1], m[4], m[7], m[10]), (m[2], m[5], m[8], m[11]), (0, 0, 0, 1)))
            o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = cb.P @ kb @ cb.PI   # same mapping as cards_blender.build_cards
            o['pk'] = base; o.pass_index = 7; o.visible_shadow = True; o.visible_glossy = False; objs.append(o)   # 7 = world_v2.CARD_INDEX: graded separately
        self.live[cid] = objs; return root

if __name__ == '__main__':
    if '--cast' in sys.argv:   # extra cast (studio/costume.cast_for output): json {id: {who, cast}}
        i = sys.argv.index('--cast'); CAST.update(json.load(open(sys.argv[i + 1]))); del sys.argv[i:i + 2]
    if len(sys.argv) == 4 and sys.argv[1] == 'list':
        S = json.load(open(sys.argv[2])); S = S if isinstance(S, list) else S['shots']; os.makedirs(sys.argv[3], exist_ok=True)
        e, i = cast_list(S); json.dump(dict(cast=e, chardump=True), open(os.path.join(sys.argv[3], 'cast.json'), 'w'), indent=0); json.dump(i, open(os.path.join(sys.argv[3], 'index.json'), 'w'), indent=0)
        print(len(e), 'poses')
    else: sys.exit(__doc__)
