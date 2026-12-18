# QA factory_hall_scene: FAIL (9 fail, 3 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| environment | z_fight | fail | 16 coplanar overlapping face pairs between objects ([('belt_machine_001', 'belt_machine_002'), ('belt_machine_001', 'belt_machine_003'), ('b | offset the coplanar faces by 2-5 mm along the normal, or delete the hidden one |
| environment | floating | fail | tool_rack: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.001: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.002: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.003: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.004: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.005: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.006: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | floating | fail | tool_rack.007: underside 0.95 m above ground | drop the object to the ground / support (location.z -= gap) or add the support it rests on |
| environment | buried | warn | factory_hall_brick_mill: underside 0.20 m below ground | raise the object so its underside is at the ground |
| environment | buried | warn | tool_rack.008: underside 0.45 m below ground | raise the object so its underside is at the ground |
| environment | buried | warn | factory_clock: underside 0.54 m below ground | raise the object so its underside is at the ground |

## measured

- environment/count: 1150 mesh objects
- camera/shot: WS lens 14.0 f/8.0 purpose: the working hall: shafting, machines, boiler at the end