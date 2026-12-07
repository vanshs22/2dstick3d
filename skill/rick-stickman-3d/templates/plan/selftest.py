#!/usr/bin/env python3
"""Self-test: schemas are valid draft 2020-12, PLAN_FILES.md examples pass, two broken shots fail for the right reason."""
import json, pathlib, re
from jsonschema import Draft202012Validator as V
here = pathlib.Path(__file__).parent
sch = {n: json.loads((here / f"{n}.schema.json").read_text()) for n in ["story", "world", "scenes", "acting", "shots"]}
for s in sch.values(): V.check_schema(s)
doc = (here / "../../references/PLAN_FILES.md").read_text()
ex = dict(re.findall(r"```json (\w+)\n(.*?)```", doc, re.S))
assert set(ex) == set(sch), sorted(ex)
for n, t in ex.items(): V(sch[n]).validate(json.loads(t))
shot = {"name": "s1", "scene": "camp", "intent": "establish", "sub": "woman", "from": "WS", "angle": "eye", "move": "push",
        "start": 0, "land": "CAMP", "why": "show the camp", "transition": "cut", "cut_word": "THE"}
v = V(sch["shots"]); v.validate([shot])
e1 = list(v.iter_errors([{k: x for k, x in shot.items() if k != "why"}]))
assert len(e1) == 1 and e1[0].validator == "required" and "'why'" in e1[0].message, e1
e2 = list(v.iter_errors([dict(shot, move="spin")]))
assert len(e2) == 1 and e2[0].validator == "enum" and list(e2[0].path) == [0, "move"], e2
v.validate([{k: x for k, x in shot.items() if k not in ("angle", "move", "transition", "cut_word")}])
assert list(V(sch["shots"]).iter_errors([{k: x for k, x in shot.items() if k != "scene"}]))
story, world, acting = json.loads(ex["story"]), json.loads(ex["world"]), json.loads(ex["acting"])
def bad(n, inst, validator):
    es = list(V(sch[n]).iter_errors(inst)); assert es and es[0].validator == validator, (n, es)
bad("story", {k: x for k, x in story.items() if k != "true"}, "required")
V(sch["story"]).validate({"kind": "lookbook", "length": 7, "types": {}, "nouns": []})
w = json.loads(json.dumps(world)); w["places"]["harbour"]["objects"][0]["s"] = [1]
bad("world", w, "minItems")
w = json.loads(json.dumps(world)); w["places"]["harbour"]["objects"][1]["kit"] = "Bx"
assert list(V(sch["world"]).iter_errors(w))
a = json.loads(json.dumps(acting)); a[0]["faces"][0][1] = "bored"
assert list(V(sch["acting"]).iter_errors(a))
print(f"selftest OK: 5 schemas valid, {len(ex)} doc examples pass, shots optional fields ok, 6 negatives rejected")
