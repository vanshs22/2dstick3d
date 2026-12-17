"""Canonical film cast built on sbl.Stick (CHARACTER_BIBLE.md). One definition per character, scaled from the canonical goldman spec, plus a pose
library of named actions solved with the Stick's two-bone IK. Forward = -Y at yaw 0. Units: metres.
make(id) -> Actor; Actor.pose_frame(frame, pos, yaw=0, act='stand', expr='neutral', t=0.0, target=None)"""
import math, bpy
from mathutils import Vector, Matrix
import sbl

CAST = {
  'dad':    dict(k=1.20, hat=True,  glasses=True,  body='#2d4a6e', apron='#e9e1cf', tie='#b3262c', hat_color='#5a3320', hair='#1a0d0b'),
  'maya':   dict(k=0.84, hat=False, glasses=False, body='#f2b632', apron='#fff3d6', tie='#f2b632', hat_color='#000000', hair='#3b2216', pony=True),
  'driver': dict(k=1.15, hat=True,  glasses=False, body='#24324f', apron='#2c3c5e', tie='#c9a24a', hat_color='#1d2840', hair='#2a1a12'),
}

def scaled_spec(k):
    sp = dict(sbl.load_canon()) if hasattr(sbl, 'load_canon') else {}
    out = {}
    for key, v in sp.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool): out[key] = v * k
        elif isinstance(v, (list, tuple)) and all(isinstance(x, (int, float)) for x in v): out[key] = [x * k for x in v]
        else: out[key] = v
    return out

class Actor:
    def __init__(self, cid):
        c = CAST[cid]; self.id = cid; self.k = c['k']; col = sbl.collection('CH_' + cid)
        self.s = sbl.Stick(cid, col, hat=c['hat'], glasses=c['glasses'], body=c['body'], apron=c['apron'], tie=c['tie'], hat_color=c['hat_color'], hair=c['hair'], spec=scaled_spec(c['k']))
        if c.get('pony'):
            hr = self.s.hr; p = sbl.sphere(cid + '_pony', r=(hr[0] * 0.28, hr[0] * 0.34, hr[0] * 0.42), loc=(0, hr[1] * 0.95, -hr[2] * 0.05), mat=sbl.principled(cid + '_ponyhair', c['hair'], rough=0.8), col=col)
            p.parent = self.s.head; sbl.ink(p, 0.008)
            hair = self.s.hair; hair.location = (0, hr[1] * 0.10, hr[2] * 0.40); hair.scale = (1.12, 1.12, 0.80)   # crown + fringe line above the brows, face stays clear
            self.s.tie.hide_render = True
        self.sp = self.s.sp

    def height(self): return self.sp['hip_h'] + self.sp['torso_h'] + self.s.hr[2] * 1.9

    def pose_frame(self, f, pos, yaw=0.0, act='stand', expr='neutral', t=0.0, target=None, blink=False):
        """act: stand, wave, point, run, walk, sit_drive, reach, phone, hold_hand, recoil, crouch, look_back. t = phase 0..1 for cycles. target = world point (point/reach/hold_hand)"""
        sp = self.sp; k = self.k; P = Vector(pos); R = Matrix.Rotation(yaw, 3, 'Z'); fwd = R @ Vector((0, -1, 0)); side = R @ Vector((1, 0, 0)); up = Vector((0, 0, 1))
        sh = lambda sg: P + up * (sp['hip_h'] + sp['sh_z']) + side * (sg * sp['sh_x'])
        kw = {}
        if act == 'wave':
            kw = dict(hand_r=sh(-1) + up * 0.38 * k + side * (-0.12 * k) + fwd * (0.05 * k + 0.06 * math.sin(t * 6.28)))
        elif act == 'point':
            tg = Vector(target) if target else sh(1) + fwd * k
            d = (tg - sh(1)); d = d.normalized() * 0.4 * k; kw = dict(hand_l=sh(1) + d, head_pitch=0.0)
        elif act in ('run', 'walk'):
            amp = 0.30 if act == 'run' else 0.16; ph = math.sin(t * 6.28)
            kw = dict(lean=0.32 if act == 'run' else 0.06, bob=abs(ph) * 0.03 * k,
                      foot_l=P + fwd * (amp * ph * k) + side * (sp['hip_x'] + 0.02) + up * (0.03 + max(0, -ph) * 0.12 * k),
                      foot_r=P - fwd * (amp * ph * k) - side * (sp['hip_x'] + 0.02) + up * (0.03 + max(0, ph) * 0.12 * k),
                      hand_l=sh(1) - fwd * (amp * 0.9 * ph * k) - up * 0.3 * k + up * (0.12 if act == 'run' else 0) * k,
                      hand_r=sh(-1) + fwd * (amp * 0.9 * ph * k) - up * 0.3 * k + up * (0.12 if act == 'run' else 0) * k)
            if target is not None: kw['hand_r'] = Vector(target)   # running while holding someone's hand
        elif act == 'sit_drive':
            seat = P.copy(); P = P - up * (sp['hip_h'] - 0.10 * k)
            kw = dict(foot_l=P + fwd * 0.42 * k + side * 0.09 + up * 0.03, foot_r=P + fwd * 0.42 * k - side * 0.09 + up * 0.03,
                      hand_l=sh(1) - up * (sp['hip_h'] - 0.10 * k) + fwd * 0.33 * k + up * 0.02, hand_r=sh(-1) - up * (sp['hip_h'] - 0.10 * k) + fwd * 0.33 * k + up * 0.02)
        elif act == 'reach':
            tg = Vector(target) if target else sh(-1) + fwd * 0.5 * k; kw = dict(hand_r=tg, lean=0.15)
        elif act == 'hold_hand':
            kw = dict(hand_r=Vector(target)) if target is not None else {}
        elif act == 'phone':
            kw = dict(hand_l=P + up * (sp['hip_h'] + sp['torso_h'] + self.s.hr[2] * 0.6) + side * (self.s.hr[0] * 0.95) + fwd * 0.02, head_roll=0.12)
        elif act == 'recoil':
            kw = dict(lean=-0.2, hand_l=sh(1) + up * 0.25 * k + fwd * 0.25 * k + side * 0.1, hand_r=sh(-1) + up * 0.25 * k + fwd * 0.25 * k - side * 0.1)
        elif act == 'crouch':
            kw = dict(lean=0.5, bob=-0.18 * k, squash=0.85, hand_l=sh(1) - up * 0.15 + fwd * 0.2 * k, hand_r=sh(-1) - up * 0.15 + fwd * 0.2 * k)
        elif act == 'look_back':
            kw = dict(head_roll=0.0)
            yaw_head = 0.6
        self.s.pose(f, tuple(P), yaw=yaw, **kw); self.s.show_face(expr, f, blink=blink)
        return self

def make(cid): return Actor(cid)
