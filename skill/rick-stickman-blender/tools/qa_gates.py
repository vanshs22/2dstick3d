"""qa_gates: the reusable quality gate. A passing script is not enough: every gate returns a finding with WHY it failed and the FIX, and the image gates read the
rendered frame. Stages run in order (environment -> hero asset -> character -> camera -> image); a stage only has to be run when its inputs exist.

    G = qa_gates.Gate(sc)                                    # collects findings
    G.environment(ground_z=lambda x,y: 0.0)                  # missing materials, invalid geometry, floating / buried objects, z-fight, empty regions of the world
    G.asset(root, expect=(w,d,h))                            # size, origin, regions (assets_lib.check)
    G.character(pos, height, seat_z=None)                    # feet on the ground, seated height, scale vs doors / chairs
    G.camera(cam_dict, cam_obj, subjects, faces, props)      # crop, face size, behind-camera, foreground occluder (ray), DOF focus, lens vs shot type
    G.light(cam_obj, face_pts)                               # key / fill reach the faces (not in cast shadow); exposure bounds from the render
    G.image(path, expect=dict(...))                          # empty regions, clipping, flatness, saturation / warmth vs a reference, subject region luminance
    G.glb(path)                                              # GLB re-import: meshes, materials, size, z-fight count
    G.report('out/qa')                                       # qa.json + qa.md (table: stage, gate, status, why, fix)

Thresholds are module constants so a template can override them. Severity: 'fail' blocks the shot, 'warn' is listed, 'info' is a measured number."""
import json, math, os
import bpy
from mathutils import Vector
import camera_grammar as cg

T = dict(floating=0.06, buried=0.12, empty_block=0.012, empty_frac=0.30, clip_hi=0.04, clip_lo=0.30, flat_std=0.085, face_lum=(0.18, 0.88), dof_tol=0.18, face_h_max=0.55, face_h_min=0.04, zfight_max=0)
FIX = {
    'missing_material': 'assign a materials_lib material per region (materials_lib.get(kind, colour, region=...))',
    'invalid_geometry': 'delete zero-area faces / apply scale; mesh must have faces',
    'floating': 'drop the object to the ground / support (location.z -= gap) or add the support it rests on',
    'buried': 'raise the object so its underside is at the ground',
    'z_fight': 'offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one',
    'empty_region': 'add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe',
    'crop': 'widen the lens, step back or shift the subject on screen (camera_grammar.place screen=)',
    'face_too_big': 'use a wider shot type (MS instead of CU) or a shorter lens',
    'behind_camera': 'move the camera or aim at the subject',
    'occluded': 'move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover subject or faces',
    'focus': 'set dof.focus_distance to the subject distance (camera_grammar.place does this)',
    'dof_deep': 'open the aperture (lower f-stop) for a close shot so the subject separates from the background',
    'face_dark': 'raise the camera-side fill (lighting_rigs fill) or turn the key toward the camera',
    'clip_hi': 'lower exposure / sun energy; white clipping loses form',
    'clip_lo': 'raise ambient / fill; large black areas lose the subject',
    'flat': 'add light/shadow contrast, depth haze, and material variation; the frame is a flat tone',
    'palette': 'move the grade toward the reference (lighting_rigs.grade_toward) and check material colours first',
    'glb': 'fix the asset: GLB must re-import with meshes, materials and the same size',
    'scale': 'rescale to real metres (see assets_lib.CATALOGUE nominal size)',
    'shot_variety': 'change shot types so the sequence has wide, medium and close with a purpose each',
    'animation': 'key the contact frames: feet locked on the ground while planted, hands at the object at the reach frame',
}


_ZSKIP = ('KC_', 'ground', 'terrain', 'tree', 'bush', 'flower', 'tuft', 'ridge', 'shaft', 'fern', 'sapling', 'litter')   # cards are layered coplanar by design; foliage and the ground plane never z-fight on screen


def _zpairs(objs):
    """[(objA, objB, normal)] of coplanar overlapping faces between different objects (hidden undersides skipped)"""
    buckets = {}
    for o in objs:
        if o.type != 'MESH' or o.hide_render or o.name.startswith(_ZSKIP) or len(o.data.polygons) > 3000: continue
        mw = o.matrix_world; rot = mw.to_3x3()
        for p in o.data.polygons:
            if p.area < 1e-5: continue
            n = (rot @ p.normal).normalized()
            if n.z < -0.9: continue
            c = mw @ p.center; vs = [mw @ o.data.vertices[i].co for i in p.vertices]; lo = tuple(min(v[k] for v in vs) for k in range(3)); hi = tuple(max(v[k] for v in vs) for k in range(3))
            buckets.setdefault((round(n.x, 2), round(n.y, 2), round(n.z, 2), round(c.dot(n), 3)), []).append((o, c, p.area, n, lo, hi))
    out = {}
    for lst in buckets.values():
        if len({l[0].name for l in lst}) < 2: continue
        for i in range(len(lst)):
            for j in range(i + 1, min(len(lst), i + 40)):
                a, b = lst[i], lst[j]
                if a[0] is not b[0] and all(min(a[5][k], b[5][k]) - max(a[4][k], b[4][k]) > -1e-4 for k in range(3)) and sum(min(a[5][k], b[5][k]) - max(a[4][k], b[4][k]) > 0.01 for k in range(3)) >= 2: out[(a[0].name, b[0].name)] = (a[0], b[0], a[3])   # real overlap area, not centre distance (long faces)
    return list(out.values())


def fix_zfight(roots=None, eps=0.003, rounds=5):
    """auto-fix: the smaller object of every coplanar overlapping pair is moved eps along the shared normal, away from the larger one. Returns remaining pair count."""
    for rd in range(rounds):
        objs = [o for r in roots for o in [r] + list(r.children_recursive)] if roots else [o for o in bpy.context.scene.objects if o.type == 'MESH']; bpy.context.view_layer.update(); pairs = _zpairs(objs)
        if not pairs: return 0
        for a, b, n in pairs:
            va = a.dimensions.x * a.dimensions.y * a.dimensions.z; vb = b.dimensions.x * b.dimensions.y * b.dimensions.z; small, large = (a, b) if va <= vb else (b, a)
            s = 1.0 if ((small.matrix_world.translation - large.matrix_world.translation).dot(n)) >= 0 else -1.0
            d = (small.parent.matrix_world.inverted().to_3x3() @ (n * s * eps * (rd + 1))) if small.parent else n * s * eps * (rd + 1); small.location += d
    bpy.context.view_layer.update(); return len(_zpairs([o for r in roots for o in [r] + list(r.children_recursive)] if roots else [o for o in bpy.context.scene.objects if o.type == 'MESH']))


class Gate:
    def __init__(self, sc=None, name='scene'):
        self.sc = sc or bpy.context.scene; self.name = name; self.f = []

    def add(self, stage, gate, sev, why, data=None):
        self.f.append(dict(stage=stage, gate=gate, sev=sev, why=why, fix=FIX.get(gate, ''), data=data or {})); return sev

    # ---------------------------------------------------------------- environment
    def environment(self, ground_z=lambda x, y: 0.0, roots=None, check_zfight=True):
        n_obj = 0; zbuckets = {}
        for o in self.sc.objects:
            if o.type != 'MESH' or o.hide_render: continue
            n_obj += 1
            if not any(m for m in o.data.materials): self.add('environment', 'missing_material', 'fail', f'{o.name}: no material')
            me = o.data
            if len(me.polygons) == 0 or any(not math.isfinite(v) for v in o.scale): self.add('environment', 'invalid_geometry', 'fail', f'{o.name}: {len(me.polygons)} faces / bad scale')
        if check_zfight:
            hits = {(x.name, y.name): 1 for x, y, _n in _zpairs([o for o in self.sc.objects if o.type == 'MESH'])}
            top = sorted(hits)[:6]
            self.add('environment', 'z_fight', 'fail' if len(hits) > T['zfight_max'] else 'info', f'{len(hits)} coplanar overlapping face pairs between objects ({top})' if hits else 'no coplanar overlapping faces', dict(n=len(hits)))
        # floating / buried: lowest point of every top-level root against the ground
        dg = bpy.context.evaluated_depsgraph_get()
        for r in (roots or [o for o in self.sc.objects if o.parent is None and (o.type == 'EMPTY') and o.children]):
            zs = []
            for ch in [r] + list(r.children_recursive):
                if ch.type != 'MESH': continue
                oe = ch.evaluated_get(dg); me = oe.to_mesh(); zs += [(oe.matrix_world @ v.co) for v in me.vertices[:400]]; oe.to_mesh_clear()
            if not zs: continue
            lo = min(zs, key=lambda p: p.z); g = r.get('support_z', ground_z(lo.x, lo.y)); gap = lo.z - g
            if gap > T['floating'] and not r.get('airborne'): self.add('environment', 'floating', 'fail', f'{r.name}: underside {gap:.2f} m above ground', dict(gap=gap))
            elif gap < -T['buried'] and not r.get('sunk_ok'): self.add('environment', 'buried', 'warn', f'{r.name}: underside {-gap:.2f} m below ground', dict(gap=gap))
        self.add('environment', 'count', 'info', f'{n_obj} mesh objects')

    def asset(self, root, expect=None):
        import assets_lib as al
        r = al.check(root, expect); for_s = 'fail' if r['problems'] else 'info'
        self.add('asset', 'scale' if any('size' in p for p in r['problems']) else 'invalid_geometry', for_s, f"{root.name}: size {r['size']} regions {r['regions']} {r['problems']}", r)
        return r

    def character(self, name, pos, height, ground=0.0, seat_z=None, feet_z=None):
        if feet_z is not None and abs(feet_z - (seat_z if seat_z is not None else ground)) > 0.05 and seat_z is None:
            self.add('character', 'floating', 'fail', f'{name}: feet {feet_z - ground:.2f} m from the ground')
        if not 0.9 <= height <= 2.1: self.add('character', 'scale', 'fail', f'{name}: height {height:.2f} m')
        else: self.add('character', 'scale', 'info', f'{name}: height {height:.2f} m')

    # ---------------------------------------------------------------- camera
    def camera(self, cam, cam_obj=None, subjects=None, faces=(), props=(), shot_list=None):
        subjects = subjects or {}
        occ = None
        if cam_obj is not None:
            dg = bpy.context.evaluated_depsgraph_get(); ids = {n.split('_')[0] for n in subjects}
            def occ(loc, p):
                d = Vector(p) - Vector(loc); L = d.length
                if L < 0.2: return False
                hit, hp, _n, _i, ob, _m = self.sc.ray_cast(dg, Vector(loc), d.normalized(), distance=L - 0.15)
                if not hit or ob is None or 'ground' in ob.name or 'terrain' in ob.name or ob.get('subject'): return False
                if any('glass' in (m.name if m else '') for m in ob.data.materials if True) if ob.type == 'MESH' else False: return False   # glass does not hide a subject
                return not any(ob.name.startswith(f'KC_{i}_') for i in ids)   # a subject's own card is not an occluder; another character's card is
        for code, msg, fix in cg.check(cam, subjects, faces=faces, props=props, occluders=occ): self.add('camera', code, 'fail', msg)
        if cam['shot'] in ('CU', 'ECU', 'MCU', 'MS') and cam['fstop'] > 8: self.add('camera', 'dof_deep', 'warn', f"{cam['shot']} at f/{cam['fstop']}: subject will not separate")
        if cam_obj is not None and subjects:
            first = next(iter(subjects.values())); c = Vector((sum(p[0] for p in first) / len(first), sum(p[1] for p in first) / len(first), sum(p[2] for p in first) / len(first)))
            dist = (c - cam_obj.location).length; fd = cam_obj.data.dof.focus_distance
            if cam_obj.data.dof.use_dof and abs(fd - dist) > T['dof_tol'] * dist + 0.25: self.add('camera', 'focus', 'fail', f'focus {fd:.2f} m vs subject {dist:.2f} m')
        if shot_list:
            for code, msg, fix in cg.variety(shot_list): self.add('camera', 'shot_variety', 'fail', msg)
        self.add('camera', 'shot', 'info', f"{cam['shot']} lens {cam['lens']} f/{cam['fstop']} purpose: {cam.get('purpose', '')}")

    def light(self, cam_obj, face_pts):
        import lighting_rigs as lr
        if not face_pts: return
        res = lr.face_readable(self.sc, cam_obj, face_pts)
        dark = [p for p, ok in res.items() if not ok]
        if dark: self.add('light', 'face_dark', 'fail', f'{len(dark)}/{len(res)} face points do not reach key or fill (in cast shadow)', dict(points=dark))
        else: self.add('light', 'face_dark', 'info', 'all face points reach a light')

    # ---------------------------------------------------------------- image
    def image(self, path, expect=None, face_box=None, subject_box=None):
        from PIL import Image
        import numpy as np
        im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255.0; H, W, _ = im.shape; lum = im @ np.array([0.2126, 0.7152, 0.0722])
        hi = float((lum > 0.985).mean()); lo = float((lum < 0.03).mean()); sd = float(lum.std())
        self.add('image', 'clip_hi', 'fail' if hi > T['clip_hi'] else 'info', f'{hi * 100:.1f}% pixels clipped to white', dict(v=hi))
        self.add('image', 'clip_lo', 'fail' if lo > T['clip_lo'] else 'info', f'{lo * 100:.1f}% pixels crushed to black', dict(v=lo))
        self.add('image', 'flat', 'fail' if sd < T['flat_std'] else 'info', f'luminance std {sd:.3f}', dict(v=sd))
        # empty regions: blocks with almost no gradient energy and low colour variation (flat sky is allowed in the top 25% of an outdoor frame)
        gy, gx = np.gradient(lum); g = np.hypot(gx, gy); bs = max(16, W // 18); empty = []; tot = 0
        for by in range(0, H - bs + 1, bs):
            for bx in range(0, W - bs + 1, bs):
                tot += 1; blk = lum[by:by + bs, bx:bx + bs]
                if g[by:by + bs, bx:bx + bs].mean() < T['empty_block'] and blk.std() < 0.025:
                    if (expect or {}).get('sky_top') and by < H * 0.40: continue
                    empty.append((bx / W, by / H))
        frac = len(empty) / max(tot, 1); self.add('image', 'empty_region', 'fail' if frac > (expect or {}).get('empty_max', T['empty_frac']) else 'info', f'{frac * 100:.0f}% of the frame is flat / empty', dict(frac=frac, blocks=empty[:12]))
        if face_box:
            x0, y0, x1, y1 = [int(v) for v in (face_box[0] * W, face_box[1] * H, face_box[2] * W, face_box[3] * H)]; fl = float(lum[max(y0, 0):y1, max(x0, 0):x1].mean())
            self.add('image', 'face_dark', 'fail' if not T['face_lum'][0] <= fl <= T['face_lum'][1] else 'info', f'face region luminance {fl:.2f}', dict(v=fl))
        mx = im.max(2); mn = im.min(2); sat = float(np.where(mx > 0.02, (mx - mn) / np.maximum(mx, 1e-3), 0).mean()); warm = float((im[..., 0] > im[..., 2]).mean())
        self.add('image', 'palette', 'info', f'sat {sat:.2f} warm {warm:.2f}', dict(sat=sat, warm=warm))
        if expect and 'sat' in expect and abs(sat - expect['sat']) > 0.12: self.add('image', 'palette', 'warn', f"sat {sat:.2f} vs reference {expect['sat']:.2f}", dict(sat=sat, ref=expect['sat']))
        if expect and 'warm' in expect and abs(warm - expect['warm']) > 0.2: self.add('image', 'palette', 'warn', f"warm {warm:.2f} vs reference {expect['warm']:.2f}", dict(warm=warm, ref=expect['warm']))
        return dict(sat=sat, warm=warm, std=sd, empty=frac, clip_hi=hi, clip_lo=lo)

    def glb(self, path, expect_size=None):
        """re-import a GLB in a throwaway scene state and count meshes / materials / bounds; the live scene is untouched (objects are removed after)"""
        before = set(bpy.data.objects)
        try: bpy.ops.import_scene.gltf(filepath=path)
        except Exception as e: return self.add('glb', 'glb', 'fail', f'{os.path.basename(path)}: import failed {e}')
        new = [o for o in bpy.data.objects if o not in before]; meshes = [o for o in new if o.type == 'MESH']
        lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
        for o in meshes:
            for c in o.bound_box: p = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        size = tuple(round(hi[i] - lo[i], 2) for i in range(3)) if meshes else (0, 0, 0); mats = {m.name for o in meshes for m in o.data.materials if m}
        bad = (not meshes) or (not mats) or (expect_size and any(abs(size[i] - expect_size[i]) > 0.25 * max(expect_size[i], 0.1) for i in range(3)))
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
        return self.add('glb', 'glb', 'fail' if bad else 'info', f'{os.path.basename(path)}: {len(meshes)} meshes, {len(mats)} materials, size {size}', dict(size=size, meshes=len(meshes), mats=len(mats)))

    # ---------------------------------------------------------------- report
    def summary(self):
        fails = [x for x in self.f if x['sev'] == 'fail']; return dict(name=self.name, n=len(self.f), fails=len(fails), warns=sum(x['sev'] == 'warn' for x in self.f), passed=not fails)

    def report(self, out_dir, stem=None):
        os.makedirs(out_dir, exist_ok=True); stem = stem or self.name; S = self.summary()
        json.dump(dict(summary=S, findings=self.f), open(os.path.join(out_dir, stem + '.json'), 'w'), indent=1, default=str)
        L = [f"# QA {self.name}: {'PASS' if S['passed'] else 'FAIL'} ({S['fails']} fail, {S['warns']} warn)", '', '| stage | gate | status | why | fix |', '|---|---|---|---|---|']
        for x in self.f:
            if x['sev'] == 'info': continue
            L.append(f"| {x['stage']} | {x['gate']} | {x['sev']} | {x['why'][:140]} | {x['fix'][:110]} |")
        L += ['', '## measured', ''] + [f"- {x['stage']}/{x['gate']}: {x['why'][:160]}" for x in self.f if x['sev'] == 'info']
        open(os.path.join(out_dir, stem + '.md'), 'w').write('\n'.join(L)); return S
