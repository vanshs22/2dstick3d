"""Writes the forest validation specs (4 unrelated forests + the regenerated wrong_way-style walker forest). Render: python scenes/validate_scenes.py --specs film_spec/forest --out output/forest_validation --gpu
Every spec uses spec['forest'] (preset name or dict overriding species/zones/floor/density): see tools/forest_lib.py FOREST_TYPES."""
import json, os
OUT = os.path.dirname(os.path.abspath(__file__))
def person(x, y, h=1.65): return [[x, y, 0.0], [x, y, h]]
def save(name, d): json.dump(d, open(os.path.join(OUT, name + '.json'), 'w'), indent=1); print(name)
def shots(az=(10, 0, -12)): return [dict(id='wide', shot='WS', subject='walker', az=az[0], el=3, purpose='figure small in the forest: scale, depth, silhouettes'), dict(id='medium', shot='MWS', subject='walker', az=az[1], el=2, purpose='walking beat with understory and trunks around'), dict(id='close', shot='MCU', subject='walker', az=az[2], el=2, purpose='face against layered foliage', screen=[0.5, 0.45])]
def forest(id, preset, seed, char, act, expr, az, over=None, design=''):
    f = preset if not over else dict(type=preset, **over)
    save(id, dict(id=id, template='forest', forest=f, seed=seed, res=[540, 960], zfight_fix=False, zfight=False, scene_gate=False, ridge_opts=dict(dist=230, base='#58745a', far='#a7b5bf', n=2), design=dict(purpose=design, mood=preset),
        subject_clear=1.0, corridor=2.2, subjects=dict(walker=person(0.0, 8.0)), characters=[dict(id=char, act=act, expr=expr, pos=[0.0, 8.0], face=[10, 8.0])], shots=shots(az)))
forest('forest_summer', 'summer', 21, 'maya', 'walk', 'happy', (10, 0, -12), design='bright green summer woodland: oak / maple / birch, shrubs, grass, light litter, exposed soil')
forest('forest_dense', 'dense', 22, 'dad', 'stand', 'worried', (-8, 6, -14), dict(density=1.15), design='dense dark-green conifer forest: spruce / pine mass, ferns, moss, deadwood')
forest('forest_autumn', 'autumn', 23, 'dad', 'walk', 'neutral', (14, -4, 10), design='warm autumn woodland: maple / birch / oak in red-orange-ochre, heavy leaf litter, golden light')
forest('forest_misty', 'misty', 24, 'maya', 'stand', 'neutral', (0, 8, -8), dict(zones=dict(mid=dict(birch=3, willow=2, spruce=1))), design='misty birch and spruce woodland with a willow, mossy ground, pale haze depth')
forest('forest_walker', 'summer', 33, 'dad', 'walk', 'neutral', (10, 0, -12), dict(theme='forest_bright'), design='the attached scene regenerated: same walker and shots, organic forest')
