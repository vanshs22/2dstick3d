"""actions: the action vocabulary. Every action is four phases (anticipation, main, contact, follow) so a pose is never a frozen in-between, and the storyboard frame of a shot can name its phase.

    actions.pose('chop', 'anticipation', prop='axe')          -> dict(act, expr, hands, roll, held, ...) to merge into a shot character
    actions.pose('open', 'contact', target=[x, y, z])         -> the hand goes to that world point (a handle, a lever, a rope)
    actions.track('lift', 0.0, 1.2, fps=30, target=...)       -> [(frame, pose)] for the animation track (anticipation 25 %, main 35 %, contact 15 %, follow 25 %)
Hand positions are [forward, up] in metres of the character's own size (shoulder 0.77, reach 0.43, eyes 1.1); a `target` is a world point and wins. The feet stay on `pos`: only walk / run / fall move the body."""
import math
PH = ('anticipation', 'main', 'contact', 'follow'); SPLIT = (.25, .35, .15, .25)
_h = lambda R=None, L=None: {k: {'local': v} for k, v in (('R', R), ('L', L)) if v}
A = dict
HAFTED = {'axe'}   # long tools held with both hands
# action: phase rows, what the hand must touch ('target' = needs a world point), default held prop
ACTIONS = {
 'walk': A(ph=(A(act='walk', t=0.0), A(act='walk', t=.25), A(act='walk', t=.5), A(act='walk', t=.75)), moves=True),
 'run': A(ph=(A(act='crouch', t=.3), A(act='run', t=.2), A(act='run', t=.4), A(act='run', t=.6)), moves=True),
 'stop': A(ph=(A(act='walk', t=.5), A(act='lean', roll=8), A(act='shrug'), A(act='idle'))),
 'turn': A(ph=(A(act='lookSide'), A(act='idle', view='side'), A(act='idle', view='front'), A(act='idle')), ),
 'look': A(ph=(A(act='idle'), A(act='lookSide', t=.3), A(act='lookSide', t=.6), A(act='think'))),
 'point': A(ph=(A(act='idle', hands=_h([.12, .62])), A(act='point', t=.3), A(act='point', t=.6), A(act='talk')), grip='point'),
 'grab': A(ph=(A(act='idle', hands=_h([.05, .58])), A(act='idle', hands=_h([.28, .7])), A(act='idle', hands='R', grip='fist'), A(act='idle', hands=_h([.18, .72]))), target=True, first='open'),
 'carry': A(ph=(A(act='crouch', t=.4, hands=_h([.2, .3], [.02, .3])), A(act='idle', hands=_h([.22, .55], [-.02, .55])), A(act='walk', t=.25, hands=_h([.22, .6], [-.02, .6])), A(act='walk', t=.6, hands=_h([.22, .6], [-.02, .6]))), both=True),
 'push': A(ph=(A(act='idle', roll=-4, hands=_h([.15, .65], [.1, .6])), A(act='push', t=.3, hands='B'), A(act='push', t=.6, hands='B'), A(act='push', t=.9, hands='B')), target=True, both=True, grip='open'),
 'pull': A(ph=(A(act='idle', roll=5, hands='B'), A(act='pull', t=.3, roll=-6, hands='B'), A(act='pull', t=.6, roll=-12, hands='B'), A(act='idle', roll=-5, hands='B')), target=True, both=True),
 'open': A(ph=(A(act='idle', hands=_h([.15, .6])), A(act='lean', hands='R'), A(act='idle', roll=-5, hands='R'), A(act='present')), target=True),
 'close': A(ph=(A(act='present'), A(act='idle', hands='R'), A(act='lean', hands='R'), A(act='idle')), target=True),
 'sit': A(ph=(A(act='idle'), A(act='crouch', t=.5), A(act='sit_chair'), A(act='sit_lean_back'))),
 'stand': A(ph=(A(act='sit_chair'), A(act='crouch', t=.6), A(act='idle'), A(act='idle'))),
 'fall': A(ph=(A(act='shrug', expr='shock', roll=-10), A(act='cheer', expr='shock', roll=-35, dz=.12), A(act='sit_ground', expr='shock'), A(act='sit_ground', expr='worried')), moves=True),
 'drop': A(ph=(A(act='idle', expr='worried'), A(act='cheer', expr='shock', dz=.14, t=.3), A(act='idle', expr='shock', hands=_h([.36, .58], [-.36, .58]), grip='open'), A(act='proud', expr='happy'))),   # the floor under them falls: feet leave it, then land with bent knees
 'react': A(ph=(A(act='idle', expr='surprised'), A(act='shrug', expr='shock', roll=-9), A(act='bounce', expr='shock', roll=-6), A(act='idle', expr='worried'))),
 'gasp': A(ph=(A(act='idle', expr='worried'), A(act='idle', expr='shock', hands=_h([.1, .92], [-.1, .92]), grip='open', roll=-5), A(act='idle', expr='shock', hands=_h([.12, .95], [-.12, .95]), grip='open'), A(act='idle', expr='surprised'))),
 'cheer': A(ph=(A(act='crouch', expr='happy', t=.3), A(act='cheer', expr='happy', t=.3), A(act='cheer', expr='happy', t=.5), A(act='bounce', expr='happy'))),
 'speak': A(ph=(A(act='idle'), A(act='talk', t=.3), A(act='present', t=.4), A(act='talk', t=.8))),
 'operate': A(ph=(A(act='idle', hands=_h([.2, .6])), A(act='lean', hands='R'), A(act='lean', roll=6, hands='R'), A(act='idle', hands='R')), target=True),   # lever, valve, switch, crank
 'chop': A(ph=(A(act='idle', roll=-8, hands=_h([.02, 1.12], [-.1, 1.02]), prop_deg=-125), A(act='idle', roll=6, hands=_h([.3, 1.0], [.17, .93]), prop_deg=-35), A(act='lean', roll=12, hands=_h([.38, .82], [.26, .74]), prop_deg=8), A(act='idle', roll=2, hands=_h([.3, .5], [.17, .5]), prop_deg=35)), both=True, prop='axe'),
 'hold_up': A(ph=(A(act='idle', hands=_h([.2, .7])), A(act='idle', hands=_h([.34, 1.05])), A(act='idle', hands=_h([.33, 1.12])), A(act='proud', hands=_h([.33, 1.08])))),
 'lick': A(ph=(A(act='idle', hands=_h([.2, .34]), prop_deg=-10), A(act='idle', hands=_h([.12, .42]), expr='happy', prop_deg=-26), A(act='idle', hands=_h([.1, .48]), expr='happy', prop_deg=-30, roll=4), A(act='idle', hands=_h([.12, .42]), expr='happy', prop_deg=-26))),   # what the hand holds is as high as the mouth and leans to it, so the hand itself stays below the chin
 'lie_down': A(ph=(A(act='idle', roll=-78, view='front', dir=1, expr='tired'), ) * 4, target=True),   # flat on a bed, head on its pillow: studio/auto_direct.stand() puts them there
 'read': A(ph=(A(act='idle', hands=_h([.2, .6], [-.04, .6])), ) * 4, both=True, prop='newspaper'),
 'tip_hat': A(ph=(A(act='idle', hands=_h([.1, .8])), A(act='idle', hands=_h([.16, 1.16]), expr='happy'), A(act='idle', hands=_h([.34, 1.0]), expr='happy'), A(act='idle', expr='happy')), prop='top_hat'),
}


def pose(name, phase='main', target=None, target2=None, prop=None, expr=None, **over):
    """one phase of an action as shot-character fields. An action that touches something raises without its target: no grabbing at thin air."""
    a = ACTIONS[name]; r = dict(a['ph'][PH.index(phase)]); h = r.get('hands')
    if isinstance(h, str):
        if target is None: raise ValueError(f'action {name}/{phase} needs target=[x,y,z] (the thing the hand is on)')
        r['hands'] = {'R': list(target)} if h == 'R' else {'R': list(target), 'L': list(target2 or [target[0], target[1], target[2] - .22])}
    if r.get('hands'): r.setdefault('grip', a.get('grip', 'fist'))
    p = prop if prop is not None else a.get('prop')
    if p and r.get('hands'): r['held'] = dict(kind=p, hand='R', deg=r.get('prop_deg', 0))
    if p in HAFTED and len(r.get('hands') or {}) == 2 and 'local' in r['hands']['R']:   # both fists on the shaft: the lower one 0.17 m down it, wherever the shaft points
        a = math.radians(r.get('prop_deg', 0)); x, y = r['hands']['R']['local']; r['hands'] = dict(R=r['hands']['R'], L=dict(local=[round(x - .17 * math.cos(a), 3), round(y + .17 * math.sin(a), 3)])); r['held']['shaft'] = {h: q['local'] for h, q in r['hands'].items()}
    r.pop('prop_deg', None)
    if expr: r['expr'] = expr
    r['action'] = name; r['phase'] = phase; r.update(over); return r


def track(name, t0, dur, fps=30, **k):
    """keys of one action: phase starts at 25 / 60 / 75 % of its time. Movement between the keys is the renderer's (3-6 frame ease)."""
    out = []; t = t0
    for p, s in zip(PH, SPLIT): out.append((round(t * fps), pose(name, p, **k))); t += dur * s
    return out


if __name__ == '__main__':
    for n, a in ACTIONS.items():
        for p in PH: pose(n, p, target=[0, 0, 1] if a.get('target') else None)
    need = 'walk run stop turn look point grab carry push pull open close sit stand fall react speak operate'.split(); assert all(n in ACTIONS for n in need); print(len(ACTIONS), 'actions x 4 phases ok')
