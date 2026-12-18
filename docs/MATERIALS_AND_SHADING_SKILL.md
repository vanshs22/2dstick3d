# Materials and shading skill
Module: `tools/materials_lib.py` (`ml.get(kind, color, region, scale, bump, variation, wear, rough)`). Kinds in use: painted_metal, metal, wood, brick, concrete, glass, rubber, leather, fabric, stone, plastic, grass, soil.
Rules: every material gets roughness, a texture scale matched to real size (brick 0.22), bump, colour variation 0.3-0.4 and edge wear 0.3; no flat single-colour large surfaces; no heavy dirt noise.
Open: dedicated cobble, corrugated sheet, roof tile, asphalt and aged-paint kinds are still approximated by stone/metal/concrete parameters; not a separate library yet.
