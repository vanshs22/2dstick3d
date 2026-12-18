# QA street_1905_scene: FAIL (3 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| environment | z_fight | fail | 2 coplanar overlapping face pairs between objects ([('horse_carriage_014', 'horse_carriage_020'), ('horse_carriage_052', 'horse_carriage_058 | offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one |
| environment | floating | fail | milk_churn: underside 0.12 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | milk_churn.001: underside 0.12 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |

## measured

- environment/count: 887 mesh objects
- camera/shot: WS lens 28.0 f/8.0 purpose: geography of the street: both rows, lamps, depth