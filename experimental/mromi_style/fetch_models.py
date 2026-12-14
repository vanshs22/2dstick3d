#!/usr/bin/env python3
"""Download Poly Haven CC0 glTF models (1k) into <out>/<name>/. Uses curl: urllib gets 403."""
import json, os, subprocess, sys
OUT = sys.argv[1]
NAMES = sys.argv[2:] or """fir_tree_01 pine_tree_01 tree_small_02 stone_fire_pit tree_stump_01 shrub_01 rock_moss_set_01 grass_medium_01
fire_hydrant street_lamp_01 painted_wooden_bench metal_trash_can planter_box_01 modular_chainlink_fence trashbag
wooden_bookshelf_worn Shelf_01 WoodenTable_01 WoodenChair_01 book_encyclopedia_set_01 decorative_book_set_01 vintage_oil_lamp potted_plant_01 Rockingchair_01""".split()
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    subprocess.run(["curl", "-sfL", "-m", "120", "--retry", "2", "-o", p, u], check=True)
for n in NAMES:
    try:
        g = json.loads(subprocess.check_output(["curl", "-sf", "-m", "30", "--retry", "2", f"https://api.polyhaven.com/files/{n}"]))["gltf"]["1k"]["gltf"]
        d = f"{OUT}/{n}"
        get(g["url"], f"{d}/{n}.gltf")
        for rel, v in g.get("include", {}).items(): get(v["url"], f"{d}/{rel}")
        print("ok", n)
    except Exception as e: print("FAIL", n, e)
