# Origins house references

Notes for the Blender-built player houses. Everything here was looked at up close (native resolution crops of the wiki screenshots, frame-by-frame video stills).

## Sources

Wiki screenshots (SgtNathan, Origins 1.8.3, both wikis share the files):

- Hero/Bandit L1: https://static.wikia.nocookie.net/dayz-origins/images/2/27/Dayzhouseslevel1.jpg (2386x783)
- Hero/Bandit L2: https://static.wikia.nocookie.net/dayz-origins/images/0/03/Dayzhouseslevel2.jpg (2404x974)
- Hero L3: https://static.wikia.nocookie.net/dayz-origins/images/1/19/Dayzhousesherolevel3.jpg
- Bandit L3: https://static.wikia.nocookie.net/dayz-origins/images/4/47/Dayzhousesbanditlevel3.jpg
- L3 pair: https://static.wikia.nocookie.net/dayz-origins/images/5/5b/Dayzhouseslevel3.jpg
- Small garage: https://static.wikia.nocookie.net/dayz-origins/images/9/9d/Small_Garage.jpg
- Pages: https://dayz-origins.fandom.com/wiki/Houses, https://dayz-origins.fandom.com/de/wiki/Häuser

Videos:

- P2K, L1 build guide (1.8.3): https://www.youtube.com/watch?v=sXtg15SlN5c
  - 145 s foundation pad, 185 s keypad UI, 200-208 s hero L1 front straight on, 219-223 s hero L1 interior, 227.5 s hero L1 front with door open (used for measurements)
- Deadlegacy, bandit L1 build: https://www.youtube.com/watch?v=BdOctNsG19o
  - 760 s bandit L1 front with door and gate closed, 770-779 s interior, 840-843 s door and wall close up
- House level comparison: https://www.youtube.com/watch?v=ahjYuDnEDv8 (Origins 1.7, B/W filter)
- Hero house lvl 1-3 [ger]: https://www.youtube.com/watch?v=Vg5ddf9gZXg (33-36 s hero L1 left side, roof edge)
- Bandit L1 [ger]: https://www.youtube.com/watch?v=Cd56TePb2_w (162 s foundation pad)

In-game names: hero L1 is "Large Shed (Level 1)", bandit L1 "Wooden Shed".

## Measurements (hero L1, frame 227.5 of sXtg15SlN5c, straight front)

Taking the door opening as 2.05 m:

| | pixels | metres |
|---|---|---|
| front wall width | 473 | 4.5 |
| wall height, floor to roof edge | 258 | 2.46 |
| door opening | 107 x 215 | 1.02 x 2.05 |
| door left edge from left corner | 90 | 0.86 |
| wall box (switch) centre | x 250, 125 above floor | 2.38 from left, 1.2 up |
| white paint patch | 70 x 97 | 0.67 x 0.92, from 2.77 m, 0.8-1.7 m up |

Depth is not visible straight on; interior (two 2 m beds at right angles plus nightstand) needs at least ~3 m, the old kitbash used 3.06 m.

Bandit L1 (frame 760 of BdOctNsG19o): wall w/h about 2.0, door top sits at the underside of the plank band (about two thirds of the wall), door roughly 0.9 x 1.95 m, so the bandit shed uses the same footprint with a slightly taller wall.

## Hero L1 ("Large Shed")

- Closed box, walls of dark green corrugated sheet with fine vertical ribs (~7 cm pitch), one sheet high, dark brown wooden corner posts.
- Flat roof, pale grey-green weathered sheet, small overhang (~15 cm), thin edge. Two hedgehogs lie on the roof as junk. Rusty stovepipe with a cap near the back left corner.
- Door left of centre: weathered white steel door, rust spots, dark viewing slot in the upper third, white frame, hinged on the right, opens outward.
- Small white box (light switch) right of the door at about 1.2 m, a big white paint patch further right.
- Left side: a large beige plywood/OSB board against the wall, pallet with cement sacks and a leaning plank frame in front left corner.
- Interior: back wall light-blue corrugated with heavy rust streaks, side walls painted dark green, dark weathered plank floor, two beds (wood frame, orange/brown patchwork quilt, green pillow), wooden nightstand between them, a poster on the right wall, a bare bulb hanging from the ceiling, a chair by the door.

## Bandit L1 ("Wooden Shed")

- Same footprint; rough wooden poles at the corners reaching the roof.
- Lower wall left of the door: weathered grey concrete blocks (running bond). Upper band all round: two wide bleached grey planks. Right of the door: four big pale plywood panels in a 2x2 grid.
- Door: weathered pale door with rust, dark slot near the top, roughly centre-right.
- Roof: thicker slab with rotten edges, broken red bricks lined along the front edge, larger overhang (~30 cm), slightly tilted.
- Outside: blue garbage bags at the left corner, two stacked wire cages at the right side, a rusty stovepipe back left.
- Interior: back wall blue corrugated, right wall yellow-painted horizontal planks with postcards, dark plank floor, two beds with patchwork quilts, a wooden chest, a small desk with papers, a red flag with white/blue stripes on the back wall, bare bulb.

## Shared yard

- Plank fence about 1.1-1.3 m: square posts, two horizontal rails, vertical weathered planks of uneven width and height with gaps, some missing.
- Gate opening in front of the door. Bandit: plank gate with a rounded top. Hero: leaf seen open, dark.
- White/grey code keypad box on the fence post right of the gate (Origins code lock).
- Blue Russian post box ("ПОЧТА") on a post by the fence left of the gate.
- Ring of rusty steel Czech hedgehogs outside the fence, some leaning on the fence.
- Foundation (stage 1): plain light concrete pad, slightly larger than the house.

## Level 2 and 3 (for later)

- Hero L2: small brick cottage, whitewash flaking off red brick, gable roof of grey corrugated sheets, wooden door frame, window boarded with planks.
- Bandit L2: A-frame, crossed log rafters at the ridge, roof of patchwork corrugated sheets (grey, red, yellow, light blue, wooden louvres), gable of corrugated sheet over cinder block (left) and red brick (right).
- Hero L3: green corrugated cottage with a grey corrugated gable roof, gutter and downpipe, two boarded windows, white door, wheelbarrow and sacks at the side.
- Bandit L3: log-cornered cottage, light block walls, corrugated roof with patches, yellow gable, boarded windows, tyre and cages at the side, white door with step.

## Level 2 and 3 as built (Blender, `tools/blender/house_cottage.py`)

Sizes are estimates from the wiki screenshots, scaled by the 1.8 m character and a 2.05 m door.

| House | Shape | Footprint | Walls | Roof |
|---|---|---|---|---|
| Hero L2 | eave-front cottage on a stone plinth, step | 5.0 x 4.2 m, walls 2.55 m | red brick with flaking whitewash, dark wood door frame, boarded window right of the door and one on the side | grey corrugated asbestos, 30 degrees |
| Bandit L2 | A-frame, door in the gable left of centre | 5.4 m wide, 5.6 m deep, apex 4.7 m | gable: cinder blocks left, whitewashed brick right, corrugated sheet above 2.2 m | patchwork of grey, red, orange, light-blue sheets, yellow boards and wooden louvres, crossed log rafters and a ridge log |
| Hero L3 | eave-front cottage on a stone plinth, step | 6.0 x 4.6 m, walls 2.7 m | dark green vertical boards, arched boarded windows either side of the door, vent, light switch, gutter and downpipe | grey corrugated asbestos |
| Bandit L3 | eave-front cottage with log corners and sill/top logs | 6.0 x 4.6 m, walls 2.6 m | pale cinder blocks, weathered planks on the right side, yellow board gables, boarded windows | grey corrugated asbestos with a rusty sheet patch |

Extras: hero L3 has a plank lean-to on the right with a wheelbarrow and cement sacks; bandit L3 a tyre and two wire cages; bandit L2 black and blue garbage bags and cages. All have the plank fence, keypad, post box and hedgehog ring.

Preview renders: `docs/references/houses_l2_l3_previews.jpg`.
