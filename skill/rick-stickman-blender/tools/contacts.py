"""contacts: measured touch. After the cards of a shot are placed, every declared hand target, held prop and foot is checked in world units.
    rows = contacts.check(cast, chars, cam)   -> [dict(char, what, gap, ok)]; gap in metres on the picture plane (cards are flat, so the hand meets the object along the camera ray)
A failed row means: move the character (reach is 0.43 x its size) or the object, never the camera to hide it."""
from mathutils import Vector
MAX = 0.05


def _screen_gap(p, q, cam):
    """distance between p and q as seen from the camera, in metres at p's depth"""
    c = Vector(cam); d = Vector(p) - c; u = (Vector(q) - c).normalized(); s = d.dot(u); return (d - u * s).length


def check(cast, chars, cam):
    out = []
    for c in chars:
        cid = c['id']; live = cast.live.get(cid)
        if not live: out.append(dict(char=cid, what='placed', gap=None, ok=False)); continue
        for h, t in (c.get('hands') or {}).items():
            if isinstance(t, dict): continue
            p = cast.hand(cid, h, t); g = _screen_gap(p, t, cam) if p is not None else 9.0; out.append(dict(char=cid, what=f'hand {h} on target', gap=round(g, 3), ok=g <= MAX))
        if c.get('held'):
            r = [o for o in live if o.get('held_by') == cid]; g = min(((o.matrix_world.translation - Vector(o['grip'])).length for o in r), default=9.0); out.append(dict(char=cid, what=f"grip of {c['held']['kind']}", gap=round(g, 3), ok=g <= MAX))
        if not c.get('sit') and not c.get('dz') and not c.get('roll') and not c.get('pose_mode'):
            z = min((o.matrix_world @ Vector(v)).z for o in live if o.type == 'MESH' and 'pk' in o and not str(o['pk']).startswith('shadow') for v in o.bound_box); g = abs(z - c['pos'][2]); out.append(dict(char=cid, what='feet on the floor', gap=round(g, 3), ok=g <= .06))
    return out
