# Universal studio validation report (PARTIAL)
Six scenes: `skill/rick-stickman-blender/film_spec/universal_validation/make_validation.py` -> `film/universal_validation/`; renders `output/universal_validation/<scene>/shot_{wide,medium,close}.png` (360x640, 16 samples, CPU).
Seen so far (first round, viewed): woodland good (all 3 shots). interior_1940s wide good; medium was a back view (fixed in spec, unverified); close had a stray head (fixed in spec). street_1905 and street_modern wides showed grass (spec re-aimed, unverified). factory_hall medium good, wide column in front, boiler close poor. railway medium/close good, wide tiny.
New asset families used: factory hall + industrial kit, steam_loco/carriage, 1940s interior set, modern street set, 1905 street set.
Historical check (web, this session): sources agree on roughly 12.5 man-hours falling to about 93 man-minutes; they disagree on elapsed vs man time and on the first chassis line date (Aug vs 7 Oct 1913). Sources: [history.com](https://www.history.com/this-day-in-history/moving-assembly-line-at-ford), [cars.com](https://www.cars.com/articles/2013/09/fords-moving-assembly-line-turns-100), [Ford media](https://media.ford.com/content/fordmedia/fna/us/en/features/game-changer--100th-anniversary-of-the-moving-assembly-line.html).
Blender 5.3.1: untested. Remotion integration: untested.

## Second round (viewed, contact sheet `output/universal_validation/validation_contact_sheet.png`, order wide/medium/close per scene)
- woodland: good.  factory_hall: wide now a real hall corridor (good), medium good, close boiler still poor (black cylinder, post in front).
- railway_1905: medium and close good; wide still tiny train in grass: FAIL.
- street_1905: medium good (brick terrace, carriage, cobbles); wide FAIL (tiny block, grass); close shows a wall, not the gentleman: wrong.
- interior_1940s: wide good; medium STILL a back view of the housewife (FAIL); close radio good.
- street_modern: wide FAIL (tree fills frame); medium red van reads as van not sedan, bus stop ok; close ok but only one character.
- Numeric QA 9/18 pass (`output/universal_validation/visual_qa.md`). Result: 3 of 6 scenes have at least one failing wide/medium. Not approved.
