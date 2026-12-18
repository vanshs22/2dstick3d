# Environment production skill
Interiors: `industrial_lib.factory_hall(ctx, w, d, h, variant)`; variants brick_mill, concrete_ford, steel_shed. Floor with joints and oil stains, piers, steel-sash windows with bright exterior emitter, columns, girders, trusses, purlins, skylights, line shafting with belts, steam pipes, side storage, pendant lamps. See-through parts are flagged `no_occlude` so camera tests ignore them.
Exteriors: `yard_surroundings` (cinder yard, siding, coal, crates, fence, background sheds, chimneys). Domestic rooms: `scene_templates.room_shell`. Woodland: `forest_lib`.
Rules: close the hall's end walls so wide shots cannot be taken from outside; give each location a `bounds` box for cameras.
