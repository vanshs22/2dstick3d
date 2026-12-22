"""props_held: objects that sit in a hand. Each is built with its GRIP at the origin, its long axis along +X, front to -Y, so `attach` can put the grip exactly on the hand card and turn it in the picture plane.
    props_held.attach(cast, 'otis', dict(kind='axe', hand='R', deg=-120), cam)  -> root empty, or raises if the hand card is missing
Sizes are for a 1.7 m character. contacts.check() measures grip -> hand distance after placing."""
import math, bpy
from mathutils import Matrix, Vector
import materials_lib as ml, sbl
from rail_assets import Rig
from env_assets import _bar, mesh
m = lambda k, c, r='', **o: ml.get(k, c, region=r, **o)


def axe(R):
    w = m('wood', '#c08a4e', 'haft'); P = [(-.30, 0, .02), (-.12, 0, 0), (.12, 0, .012), (.42, 0, .0), (.66, 0, -.01)]
    for a, b in zip(P, P[1:]): _bar(R, a, b, .021, w)
    R.sph((.035, .026, .034), (-.31, 0, .015), w); st = m('metal', '#8d969e', 'steel'); ed = m('metal', '#e4eaee', 'edge', rough=.12)
    mesh(R, [(x, y, z) for y in (-.022, .022) for x, z in ((.55, .05), (.67, .05), (.67, -.05), (.55, -.05))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], st)
    mesh(R, [(.55, -.02, -.05), (.67, -.02, -.05), (.55, .02, -.05), (.67, .02, -.05), (.49, -.004, -.19), (.73, -.004, -.19), (.49, .004, -.19), (.73, .004, -.19)], [(0, 4, 5, 1), (3, 7, 6, 2), (0, 2, 6, 4), (1, 5, 7, 3)], st); mesh(R, [(.49, -.005, -.19), (.73, -.005, -.19), (.61, 0, -.225), (.49, .005, -.19), (.73, .005, -.19)], [(0, 2, 1), (3, 4, 2)], ed)


def lantern(R): b = m('metal', '#b8892f', 'brass'); _bar(R, (0, 0, 0), (0, 0, -.1), .008, b); R.cyl(.07, .03, (0, 0, -.12), b, 'z'); R.cyl(.055, .16, (0, 0, -.22), sbl.principled('lampglow', '#ffd98a', emit='#ffb84a', emit_strength=6), 'z', seg=20); R.cyl(.075, .04, (0, 0, -.32), b, 'z'); [_bar(R, (.068 * c, .068 * s, -.13), (.068 * c, .068 * s, -.31), .005, b) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]
def newspaper(R): p = m('paper', '#efe8d6', 'paper'); [R.box((.24, .006, .34), (x, 0, .1), p, rot=(0, 0, math.radians(a))) for x, a in ((-.01, 8), (-.24, -8))]; k = m('plastic', '#2a2824', 'ink'); R.box((.4, .004, .04), (-.12, -.024, .22), k); [R.box((.09, .004, .008), (x, -.028, .15 - i * .026), k) for i in range(7) for x in (-.29, -.17, -.05, .06)]
def top_hat(R): f = m('fabric', '#1f1c24', 'felt'); R.cyl(.17, .018, (.0, 0, 0), f, 'z', seg=32); R.cyl(.105, .2, (0, 0, .1), f, 'z', r2=.115, seg=32); R.cyl(.108, .04, (0, 0, .03), m('fabric', '#8a3a34', 'band'), 'z', seg=32)
def cane(R): _bar(R, (0, 0, .03), (0, 0, -.72), .013, m('wood', '#3a2216', 'cane')); R.sph(.03, (0, 0, .05), m('metal', '#c79a3e', 'knob'))
def hammer(R): _bar(R, (-.12, 0, 0), (.24, 0, 0), .015, m('wood', '#c08a4e', 'haft')); R.box((.05, .05, .15), (.25, 0, 0), m('metal', '#6f787f', 'steel'), bevel=.008)
def wrench(R): s = m('metal', '#9aa3aa', 'steel'); R.box((.34, .018, .035), (.08, 0, 0), s, bevel=.006); [R.box((.07, .022, .03), (.27, 0, z), s, bevel=.006) for z in (-.03, .035)]
def letter(R): R.box((.22, .005, .15), (.06, 0, .03), m('paper', '#f3ecd8', 'paper')); R.sph((.018, .005, .018), (.06, -.005, .03), m('plastic', '#a3241c', 'seal'))
def rope_end(R): r = m('fabric', '#cfae72', 'rope'); [_bar(R, (0, 0, -.1 * i), (.01 * (-1) ** i, 0, -.1 * (i + 1)), .018, r) for i in range(5)]; [_bar(R, (0, 0, .0), (.02 * k, 0, .07), .005, r) for k in (-2, -1, 0, 1, 2)]
def suitcase(R): l = m('leather', '#8a5a34', 'case'); R.box((.46, .15, .32), (0, 0, -.22), l, bevel=.02); R.box((.13, .03, .03), (0, 0, -.02), m('leather', '#3a2216', 'handle'), bevel=.01); [R.box((.03, .155, .325), (x, 0, -.22), m('leather', '#3a2216', 'strap')) for x in (-.13, .13)]
def bucket(R): R.cyl(.1, .22, (0, 0, -.25), m('metal', '#9aa3a8', 'zinc'), 'z', r2=.13, seg=24); [_bar(R, a, b, .006, m('metal', '#5a6066', 'wire')) for a, b in (((-.125, 0, -.15), (0, 0, 0)), ((0, 0, 0), (.125, 0, -.15)))]
def flask(R): R.cyl(.075, .13, (0, 0, .0), m('ceramic', '#3fa0c8', 'liquid', rough=.1), 'z', r2=.04, seg=20); R.cyl(.08, .16, (0, 0, .02), m('glass', '#e2f1f3', 'glassware'), 'z', r2=.024, seg=20); R.cyl(.024, .08, (0, 0, .13), m('glass', '#e2f1f3', 'glassware'), 'z', seg=16)
def phone(R): R.box((.075, .012, .15), (0, 0, .03), m('plastic', '#16181c', 'phone', rough=.15), bevel=.008); R.box((.066, .004, .135), (0, -.007, .03), sbl.principled('screen', '#9fd0ff', emit='#7fb8ff', emit_strength=1.4))


KINDS = {f.__name__: f for f in (axe, lantern, newspaper, top_hat, cane, hammer, wrench, letter, rope_end, suitcase, bucket, flask, phone)}
UPRIGHT = {'lantern', 'cane', 'suitcase', 'bucket', 'flask', 'phone', 'top_hat', 'newspaper', 'letter', 'rope_end'}   # hang or stand by gravity: `deg` is measured from vertical


def attach(cast, cid, held, cam, scale=1.0, dr=1):
    """put the prop's grip on the hand. deg turns it in the picture plane (0 = along the forward direction, negative = up for a +X facing person)."""
    p = cast.hand(cid, held.get('hand', 'R'), held.get('at'))
    if p is None: raise ValueError(f'{cid} has no hand card to hold {held["kind"]}')
    root = cast.live[cid][0]; R = Rig(f'KCP_{cid}_{held["kind"]}'); KINDS[held['kind']](R); b = math.atan2(cam[0] - root.location.x, -(cam[1] - root.location.y)); fw = Vector((math.sin(b), -math.cos(b), 0))
    k = scale * held.get('size', 1.0); R.root.matrix_world = Matrix.Translation(p + fw * .03) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(math.radians(held.get('deg', 0)) * dr, 4, 'Y') @ Matrix.Diagonal((k * dr, k, k, 1)); R.root['grip'] = list(p); R.root['held_by'] = cid
    cast.live[cid] += [R.root] + R.parts; return R.root
