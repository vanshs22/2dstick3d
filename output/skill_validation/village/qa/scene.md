# QA village_scene: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| environment | z_fight | fail | 8 coplanar overlapping face pairs between objects ([('shop_011', 'shop_012'), ('shop_011.001', 'shop_012.001'), ('shop_011.002', 'shop_012.0 | offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one |

## measured

- environment/count: 6895 mesh objects
- camera/shot: WS lens 22 f/8.0 purpose: geography of the street: both rows, lamps, depth