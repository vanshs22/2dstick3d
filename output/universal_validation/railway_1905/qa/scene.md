# QA railway_1905_scene: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| environment | z_fight | fail | 2 coplanar overlapping face pairs between objects ([('steam_loco_274', 'steam_loco_284'), ('steam_loco_291', 'steam_loco_301')]) | offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one |
| environment | floating | fail | milk_churn: underside 0.12 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |

## measured

- environment/count: 648 mesh objects
- camera/shot: WS lens 28.0 f/8.0 purpose: the station: loco, carriage, canopy, signal, water tower