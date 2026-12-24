"""cine: camera set-ups that a film asks for by name. Each gives (keys, lens, fstop): keys = [(fraction of the shot, eye)], eased by placing them, so a push starts fast and settles.
    keys, lens, fstop = cine.shot('HERO_HOOK_LOW', aim, distance, side)     aim = the thing the line is about; side = azimuth in degrees (0 = from the front, + = from the right)
Also: a film may set clip=[nx, ny, nz, d] (file axes) on a shot: what lies past that plane is not drawn (cut-open view; no coloured cut face yet)."""
import math

# name: pitch of the camera from the aim (degrees up), lens (mm), f-stop, share of the distance travelled, sideways travel in metres
T = dict(
    HERO_HOOK_LOW=(-8, 40, 2.2, .04, 0),             # from below, slow push: the contradiction looms
    CONTRAST_METAPHOR_CUTAWAY=(11, 33, 2.8, .07, 0),  # another place, the other colour of light
    MINI_WORLD_DIVE=(19, 31, 2.8, .2, 0),            # cranes down into the small thing
    CROSS_SECTION_CLIP=(4, 40, 4, .05, 0),
    AERIAL_PHYSICS_DIAGRAM=(72, 24, 8, 0, 0),        # nearly from above: where things are and which way they go
    SIDE_TRACK_PROFILE=(-4, 24, 4, 0, .5),           # travels sideways with a walker
    WIDE_REVERSE_PAYOFF=(-5, 27, 2.8, .03, 0),       # from behind the hero thing, low
)


def shot(name, aim, distance, side=0.0):
    pitch, lens, fstop, push, track = T[name]; a, p = math.radians(side), math.radians(pitch)
    at = lambda d, s: [round(aim[0] + d * math.cos(p) * math.sin(a) + s * math.cos(a), 3), round(aim[1] - d * math.cos(p) * math.cos(a) + s * math.sin(a), 3), round(aim[2] + d * math.sin(p), 3)]
    D = lambda k: distance * (1 - push * k)
    keys = [(0.0, at(D(0), -track / 2)), (.35, at(D(.7), -track * .15)), (1.0, at(D(1), track / 2))] if push else [(0.0, at(distance, -track / 2)), (1.0, at(distance, track / 2))]
    return keys, lens, fstop


if __name__ == '__main__':
    k, lens, _ = shot('HERO_HOOK_LOW', (0, 0, 1.5), 5)
    assert k[0][1][2] < 1.5 and k[-1][1][1] > k[0][1][1], 'from below, moving in'
    assert k[1][1][1] - k[0][1][1] > (k[-1][1][1] - k[1][1][1]), 'fast first, then settling'
    k, _, _ = shot('SIDE_TRACK_PROFILE', (0, 0, 1.5), 4); assert k[-1][1][0] - k[0][1][0] > .4, 'it travels sideways'
    assert shot('AERIAL_PHYSICS_DIAGRAM', (0, 0, 1), 3)[0][0][1][2] > 3.5; print('cine ok')
