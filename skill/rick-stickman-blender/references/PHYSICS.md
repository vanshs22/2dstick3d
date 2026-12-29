# Physics: things that fall, break, fly

Jolt Physics (MIT) moves them; nothing is keyed by hand. A thing in a shot says when it lets go:

```python
thing('cell', 'germ_wall', (.0, 3.1), .9, physics=dict(at=.8, out=1.3, up=1.5, spin=14, floor=.9, bounce=.35))
```

| key | meaning |
|---|---|
| `at` | share of the shot when it lets go; before that it holds still |
| `out`, `up` | m/s away from the middle of the thing, and upward; each part gets its own |
| `spin` | tumble, radians a second |
| `floor` | height it lands on (a bench top, the jelly) |
| `statics` | boxes it can hit: `[dict(at=[x,y,z], half=[x,y,z])]` |
| `skip` | part of a name that stays put |

Every part of the thing (each mesh) is one body with a box shape. The same film gives the same motion every time (`tests/test_physics.py`).
`logic.py` lets such parts fly and lie where they land. People are drawn cards and are not simulated.

Good for: a cell wall bursting, a tower of dishes toppling, things dropped or knocked off a bench, debris. Not for: cloth, liquid, people.
