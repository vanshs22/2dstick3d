# Character production skill
Characters are the kit's own (skill/rick-stickman-3d). Wardrobes per era in `kit/.../wardrobes` (1890s, 1910s, 1940s, today...). `studio/costume.py` maps role -> era -> outfit and checks the era covers the year.
Placement: feet on ground (z=0 or seat height), face point sets yaw, camera must see the front or 3/4 of the face for a performing character (`film_spec.compile_shots` places the camera in front of the facing, +-25..40 deg). Back views only when the story needs them.
Cast pipeline: `studio.py cast <film_dir> <cast_dir>`.
