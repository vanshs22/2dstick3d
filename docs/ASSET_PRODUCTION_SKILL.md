# Asset production skill
13-step workflow: need -> reference -> era window -> dimensions -> silhouette blockout -> primary forms -> secondary parts -> bevel/detail -> material zones -> pivot/origin (ground centre, vehicles face +X) -> scale check -> multi-view review -> register in the catalogue (`al.CATALOGUE`, `period_db.ERA_KINDS`).
Acceptance views: front, side, rear, three-quarter, close-up, material preview, scale reference, environment preview. One render never approves an asset.
Families: `tools/period_assets.py` (1900s street/transport/factory, 1940s interior, modern street), `tools/industrial_lib.py` (factory hall, workbench, parts bin, crate stack, barrel, tool rack, line shaft, yard surroundings). Catalogue sheet: `studio/catalogue.py build`.
This round: Model T rebuilt (louvred hood, tall brass radiator with honeycomb core and filler cap, brass lamps), chassis builder, assembly line with rope/winch, factory clock, Kahn-type factory, steam_loco and carriage registered.
Weak and open: horse (blocky), gas lamp and shopfront not re-reviewed in all views, no GLB export yet for the new kinds.
