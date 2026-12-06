# Shot list v2: "The Career Development Room" (30 s)

Same narration and voice as v1 (`../remotion_story30`). What changed: every shot is now planned from a reference frame, the rooms are closed boxes (floor, ceiling, walls, skirting) so oblique cameras always see two converging planes, and each line is shown as a change on screen.

Rules used: at most one frontal eye-level shot; each shot shows two converging planes (wall + floor, corner, ceiling); two or three inserts with no character; the shot-1 framing returns in shot 12; every camera move lands on a spoken word; background blur only where a shot needs it (`dof` per key).

In `K(at, subject, size, az, el, fov)`: az turns the camera round the subject (0 = straight on), el > 0 looks down, el < 0 looks up.

| # | Time | Narration | What the viewer sees change | Size / az / el / fov | Move (lands on) | Reference it follows |
|---|------|-----------|-----------------------------|----------------------|-----------------|----------------------|
| 1 | 0.0 | In Japan, nobody gets fired. | Smug man seated by his desk, shoji window and ceiling tiles behind | WS 30 / -6 / 52 | dolly in to MS (fired) | ref 1: low angle, seated full body, ceiling visible |
| 2 | 2.4 | They just move your desk. | HR woman pushes his desk across the room; he steps aside | MS -38 / 22 / 56 | arc (move) | wide, high 3/4 |
| 3 | 4.8 | First, they take your computer. | Down on the cluttered desk with a taped outline; the monitor is taken | MS -18 / 52 / 46 | dolly (computer) | ref 2: top-down desk with props |
| 4 | 7.2 | Then your phone. | Low side angle at desk level; the phone is lifted away | MS 72 / -4 / 44 | arc (phone) | low desk-level angle |
| 5 | 9.1 | Then the boss arrives with a box. | Boss comes through the doorway carrying the box | WS -26 / -10 / 58 | dolly (box) | ref 3: figure in the doorway |
| 6 | 11.9 | Inside: a key. | Insert: lid opens, glowing key rises | MS 12 / 62 / 46 | dolly (key) | insert, no character |
| 7 | 13.8 | Your friends move to the new tower. | Street-level look up a night facade at a lit window with the friends, crane up to the new tower | WS 6 / -26 / 56 | pull-push + crane (tower) | ref 4: facade, one lit window |
| 8 | 16.4 | You stay behind. | Close on him, crane out to a high wide of the dark empty office | MCU 20 / 8 / 40 to EWS 40 / 38 / 60 | pull-push (stay) | isolation |
| 9 | 18.3 | Your new office: the Career Development Room. | He walks down the corridor to a door with the sign; sign fills the frame | WS -18 / -6 / 54 to CU 6 / 2 / 34 | arc (Career), dolly (Room) | ref 5: sign, door, foreground head |
| 10 | 21.4 | Population: you. | High wide: one tiny man in a huge empty room | EWS 24 / 28 / 64 | dolly (you) | joke shot |
| 11 | 23.0 | No work. No calls. No computer. | One take along the desk: empty tray, dead phone, taped outline | CU, three keys | arc (calls), dolly (computer) | insert, no character |
| 12 | 26.1 | Thirty years later, he's still there. | Shot 1 framing again: old man, dust, cobweb, golden light | WS 30 / -6 / 52 | dolly in (still) | callback to shot 1 |

Sets (40 m apart, all in `set.tsx`): office (day, then after hours), Career Development Room (same layout as the office, so shots 1 and 12 rhyme), corridor with door, night facade.
