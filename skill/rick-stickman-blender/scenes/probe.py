"""probe: the bare geometry of places and things, so studio/auto_direct.py can stage and shoot them before anything is drawn. No materials, no pictures.
    <bpy python> scenes/probe.py <jobs.json>        jobs: [{"out": x.npz, "place": {spec}} | {"out": x.npz, "thing": {"kind": k, "opts": {}}}]
Each npz: T (n, 3, 3) world triangles in metres, I (n) index into N, N names 'root|object|material', L (n) 1 where light passes (glass, water). Files are named by a hash of what they hold, so nothing is built twice."""
import json, os, re, subprocess, sys
import bpy, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]


def dump(out, keep=None):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); T, I, L, N, mem = [], [], [], {}, {}
    for i in dg.object_instances:
        o = i.object; own = (i.parent if i.is_instance else o).original
        if o.type != 'MESH' or own.hide_render or (keep and own not in keep) or own.name.startswith('sky'): continue
        top = own
        while top.parent: top = top.parent
        me = o.data; key = o.original.data.name if not o.original.modifiers else o.name
        if key not in mem: me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); t = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); m = np.empty(n, 'i'); me.loop_triangles.foreach_get('material_index', m); mem[key] = (v.reshape(-1, 3), t.reshape(-1, 3), m, [x.name if x else '' for x in me.materials] or [''])
        v, t, m, mats = mem[key]
        if not len(t): continue
        w = np.array(i.matrix_world, 'f'); T.append((v @ w[:3, :3].T + w[:3, 3])[t]); root = top.get('cc0_id') or top.name
        ids = np.array([N.setdefault(f'{root}|{own.name}|{x}', len(N)) for x in mats]); m = np.minimum(m, len(mats) - 1); I.append(ids[m]); L.append(np.array([bool(re.search(r'glass|water|pane(?!l)|haze|shaft', x, re.I)) for x in mats])[m])
    np.savez(out + '.tmp.npz', T=np.concatenate(T).astype('f4'), I=np.concatenate(I).astype('i4'), L=np.concatenate(L), N=np.array(list(N))); os.replace(out + '.tmp.npz', out); print('PROBED', os.path.basename(out), sum(map(len, T)), 'triangles', flush=True)


def one(j):
    import scene_templates as st
    if 'place' in j: st.build(dict(j['place'], web=True)); return dump(j['out'])
    import sbl, env_builders as eb, env_assets, forest_lib, materials_lib as ml; sc = sbl.reset(res=(90, 160)); ml.reset(); env_assets.register(); ctx = st.Ctx({}, sc); r = eb._prop(ctx, j['thing']['kind'], 0, 0, **j['thing'].get('opts', {})); bpy.context.view_layer.update()
    if r is None: sys.exit(f"thing {j['thing']['kind']} could not be built")
    dump(j['out'])


if __name__ == '__main__':
    J = [j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['out'])] if sys.argv[1].endswith('.json') else [json.loads(sys.argv[1])]
    if sys.argv[1].endswith('.json'):   # one process each: bpy 4.2 does not survive many rebuilt scenes
        run, bad = [], 0
        while J or run:
            while J and len(run) < 3: j = J.pop(0); run.append((j, subprocess.Popen([sys.executable, __file__, json.dumps(j)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
            j, p = run.pop(0); o = p.communicate()[0]; ok = os.path.exists(j['out']); bad += not ok; print(next((l for l in o.splitlines() if l.startswith('PROBED')), ''), end='\n' if ok else '')
            if not ok: print('PROBE FAILED', j.get('thing') or j['place']['id'], *o.splitlines()[-6:], sep='\n  ')
        sys.exit(1 if bad else 0)
    one(J[0]); sys.stdout.flush(); os._exit(0)
