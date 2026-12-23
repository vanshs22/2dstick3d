# Make a film: the only page you need

You fill in one form. The skill does the cameras, the acting, the light, the voice, the music and the checks. You never write a coordinate, a lens or a second.

```
bash skill/rick-stickman-3d/film3d/setup.sh            # once on a new machine
bash skill/rick-stickman-3d/film3d/film.sh --list      # every name you may use: parts, scenes, places, things, actions, faces, clothes
bash skill/rick-stickman-3d/film3d/film.sh film_spec/<id>/form.py /tmp/<id>
```

If something is wrong it stops and says which row to change and to what. Change that row in `form.py` and run the same command again. Never edit `story.py`: it is written from the form.

## 1. Find the story

Pick one true, odd thing with a cause people do not expect. Look it up in two sources and keep the links. Write each fact down once under `facts`. If the sources disagree, leave the detail out. Do not invent quotes from real people that matter to the facts: small talk is `invented=True`.

## 2. Write the rows

8 to 11 rows, 95 to 150 words, in this order:

| part | what the row does | energy |
|---|---|---|
| oddity | the strange fact itself, at most 16 words, no year | 3-5 |
| setup | who, and what they were doing | 1-4 |
| question | the puzzle, ends with `?` | 2-4 |
| worse (two or more) | begins with But, Then, Until... each one worse or stranger | 1-5 |
| you_see | begins `You see,` and gives the reason in plain words | 2-4 |
| answer | what happened in the end, two thirds of the way in | 4-5 |
| after (if needed) | what came of it | 1-4 |
| echo | says the first line again, now that we know why | 2-4 |

How it should sound: a friend telling it fast. Short words. Long and short sentences mixed. Say "a barber", not a name nobody knows. One year at most, three figures at most. One comparison that makes people smile: copy it into `joke`. One person says one short line in quotation marks.

Energy is how loud the row feels, 1 to 5. Go up and down. One row is 5. The row before a 5 is quiet.

## 3. Choose a scene for each row

| scene | use it when | give it |
|---|---|---|
| odd_object | the film opens on a strange thing | thing, who |
| walk_in | someone arrives | who |
| at_work | hands do something | who, do, thing |
| how_it_works | the reason, over the parts of a thing, ending on the person who understands it | thing, parts, who |
| danger | it goes wrong, then the face. For a thing taller than a person name in `parts` the part that breaks, so the crash fills the picture | who, thing, parts, hit |
| before_after | the camera stands still and the thing changes in front of us: slowly from the word `on`, at once with a `hit` | thing, state, on |
| turned | a person before and after: ill in bed, then up and well (`do='lie_down'` needs a bed as `thing`) | who, do, then_do, on |
| pull_reveal | close first, then the whole place | who or thing |
| one_take | one long moving shot | who, thing |
| says | someone speaks: `who` is the one who says the words in quotes, his mouth moves on them | who, other |
| crowd | many people | crowd |
| alone | quiet, dark, one thing | thing |
| discover | a face sees it, then we see it | who, thing |
| show_off | someone holds the answer up | who, do, hold |
| strike | one hits, and it happens to the other | who, other |
| hurry | against time | who |
| pull_out | hands pull, and on the word it comes free: the pull itself is seen | who, thing, hold, state |
| loop_end | the end, from the person down to the thing the film began with, so the film can start again | who, thing |
| last_look | the end | who, thing or hold |

Something that changes in the picture: `things` holds how it is before, the row says how it ends, `state={'hoist': {'p': .16, 'rope': 'broken'}}`. With a `hit` it falls and lands on that word; without one it moves slowly, like a door that closes or mould that spreads. `petri_dish` takes `mould` and `soda_glass` takes `frozen` as a number from 0 to 1, so a thing can also change halfway. Do not write the wreck in `things`: then nothing falls.

Other slots for a row: `place` (stays until you name another), `do` (action), `face`, `spot` (centre, left, right, back...), `look` (a person, a thing, 'away', 'camera'), `hit` with `on='<word>'` (what bangs, and on which word), `then` (what the second picture shows), `behind=['a','b']` (roles living their lives in the background; only in rows where everybody stands on the ground), `state` (a thing changes).

`shows` is one sentence with a verb: what a deaf viewer sees. If it says someone points, `do` must be point.

## 4. Direct it: every row changes something

Write `direct=True` at the top of the form. Then every row also needs `was` and `now`: what the picture looks like before the line and after it. The script check stops when

- `was` and `now` are missing or the same;
- nothing in the row can change: no `state`, no action that moves something, nothing to hold;
- an earlier picture already shows a change that comes later. Write in `places` how each thing is at first: `opts=dict(mould=False)`. Builders have defaults, and `petri_dish` has mould by default;
- the last row repeats the pose of the answer.

Which camera, how fast, when to cut, how to act: [DIRECTOR.md](DIRECTOR.md).

## 5. The form

Copy `film_spec/ice_pop/form.py` and change it. Rules for the top: every person in `roles` has `who` (man, woman, boy, girl), a hair colour and clothes from the list for that year. Every thing a row names is in `things` of its place. One place is dark (`light='night'`), and the quiet row plays there.

## 6. Look at it

When the checks pass, open every picture in `/tmp/<id>/x/st` and read `/tmp/<id>/critic.md`: it names the three weakest pictures and what to change in their rows. Change those rows once, run again, then make the moving preview the command prints at the end. Drawing the final film on a rented card costs money: show the preview and ask first.
