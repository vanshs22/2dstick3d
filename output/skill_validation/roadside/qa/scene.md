# QA roadside_scene: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| environment | z_fight | fail | 4 coplanar overlapping face pairs between objects ([('truck_035', 'truck_070'), ('truck_035', 'truck_104'), ('truck_036', 'truck_087'), ('tr | offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one |

## measured

- environment/count: 19644 mesh objects
- camera/shot: WS lens 28.0 f/8.0 purpose: the truck on the road in its landscape