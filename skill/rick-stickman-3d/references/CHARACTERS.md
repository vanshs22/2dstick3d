# Casting: who the characters are

Every character is one of the 12 `who` ids in acting.json. An id is a slot, not a fixed person. Without further fields the slot is the kit's 1930s preset. With `era`, `outfit` and `body` the same slot becomes a different person, the same in every frame: nothing is random at run time, every number comes from a hash of `body.seed` (default: the `who` id).

The art style does not change: wide-ellipse white head, noodle limbs, painted clothes, stick arms, flat cards. Casting changes size, proportions, hair, skin tint and clothes.

## The fields (acting.json, on the character's rows)

```json
{"beat": "1", "who": "kid", "era": "1950s", "outfit": "greaser",
 "body": {"height": 0.66, "head": 1.12, "hair": "slick", "skin": 0.6}, ...}
```

Give them on every row of the character, or only on the first. Rows that disagree fail the lint. Every field is optional; a field left out is filled from the seed, so two characters with the same fields and different ids still look different.

| field | range | what it does |
|---|---|---|
| `era` | 1890s, 1950s, 1970s, 1990s, today | picks the wardrobe file `kit/src/engine/chars/wardrobe/<era>.json` |
| `outfit` | a name from that era (table below) | silhouette, colours, hat, garment layers. Omitted: one is picked from the id |
| `body.height` | 0.6 to 1.15 | whole-body scale. 1.0 adult, 0.66 child, 0.9 short, 1.1 tall |
| `body.torso` | 0.8 to 1.5 | body width. 0.9 slim, 1.0 standard, 1.35 broad |
| `body.head` | 0.85 to 1.3 | head size. 1.0 standard, 1.12 child, 0.95 small |
| `body.nose` | 0 to 1 | 0 none (the kit's default face), 0.3 small, 1 big. Front view: a hook line. Side view: a bump on the outline |
| `body.ears` | 0 to 1 | 0 tiny, 0.4 the preset size, 1 big. Front-view ears appear when this is set |
| `body.hair` | 12 styles (below) | hair shape |
| `body.skin` | 0 to 1 | head tint: 0 is the kit's white face, 0.2 pale, 0.4 light tan, 0.6 tan, 0.8 brown, 1 deep brown |
| `body.hairCol` | `#rrggbb` | hair colour. Default from the seed |
| `body.seed` | any string | default is the `who` id. Change it to get a different person in the same outfit |

Body presets:

| person | height | torso | head |
|---|---|---|---|
| child | 0.66 | 1.0 | 1.12 |
| teen | 0.9 | 0.85 | 1.05 |
| short adult | 0.9 | 1.0 | 1.0 |
| standard adult | 1.0 | 1.0 | 1.0 |
| tall slim | 1.1 | 0.85 | 0.95 |
| broad | 1.0 | 1.35 | 1.1 |
| elder | 0.92 | 1.1 | 1.08 |

Cast a group so no two neighbours share height class, hair and skin tint. Two people with the same silhouette in one shot read as one person twice.

## Twelve hair styles

`part` (side part, the preset), `slick`, `kid` (tufts), `bob`, `wave`, `bun`, `bald` (side tufts only), `buzz`, `curly` (tall and round), `long` (centre part, falls past the chin), `ponytail`, `pigtails`. A hat sits over any of them.

## Wardrobe by era

An outfit is a silhouette (`suit`, `vest`, `overalls`, `dress`, `kid`), colours, an optional hat, and a list of garment layers painted over the body in order.

| era (years) | outfits |
|---|---|
| 1890s (1880-1899) | gentleman (top hat, frock coat), clerk (bowler, waistcoat), lady (bonnet, high collar, long skirt), worker (flat cap, braces), sailor_child |
| 1950s (1950-1959) | businessman (fedora, grey suit, skinny tie), housewife (polka dots, apron), greaser (leather jacket, jeans), poodle_skirt |
| 1970s (1970-1979) | disco (wide collar, white suit), hippie (headband, beads), office (brown suit, wide tie), tracksuit |
| 1990s (1990-1999) | grunge (beanie, flannel), preppy (cap, polo), hiphop (bucket hat, baggy), power_suit |
| today (2010 on) | hoodie (beanie), blazer, puffer, sundress (bucket hat), tee_jeans (cap) |

Hats: fedora, cloche, cap, boater (the presets), top, bowler, bonnet, beanie, bucket, band.
Garment layers (`k`): shirt, coat (lapel, buttons, zip, `to` = hem height), trousers (belt, cuff, stripe), skirt, tie (tie, skinny, wide, bow), scarf, apron, stripes, dots, plaid, hood, pocket, beads, belt, braces, collar (big, sailor, round, high).

To add an outfit, copy one in `wardrobe/<era>.json`: `shape`, `main` (the shirt colour under everything), `hat`, `hair` (the styles the seed may pick), `glasses` / `mustache` (true, false, or a chance 0 to 1 that the seed decides), `hem` (extra body length below the hips in metres, for a long coat), `layers`. Keep colours to the set's oranges, teals and creams.

## Story year

`story.json` takes `"year": 1953`, or a list `[1786, 2024]` when the story cuts between times. It is required as soon as any character declares an `era`. The lint rule `era` fails when:

- the era's span (`from` to `to` in its wardrobe file) covers none of the story's years (a 1950s coat in a 1890s story);
- the story has no `year`;
- the outfit does not exist in the era, or an `outfit` is given without an `era`;
- the rows of one character give different era / outfit / body values.

A year no wardrobe covers (1786, 1930) cannot carry an era: leave `era` out and the character keeps the 1930s preset clothes.

## Framing

Casting sets `scale` and `headK` of the character. The camera and the HEADROOM, CARD and FACE gates, seat and reach heights already read those, so a tall or short character is framed by the same code. A tall (1.1) character in a shot planned for a standard one has less headroom: run `tools/gate.sh` after casting.
