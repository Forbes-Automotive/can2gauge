# Built-in mounts

Same mounts, but the bare screen and board screw straight into them. The front is one clean face with no gauge head sitting on top.

**You have to take your gauge apart for these.** If you'd rather not, use the clamp-in ones in the folders above. They take the finished gauge, and any other 52 mm gauge if you change your mind later. These only fit the can2gauge.

![overview](built-in_overview.png)

They all use the same insides as the Mk4 Golf triple. The fit has been checked on the computer, so print one and try it before you do a set. Let me know how you get on: the car, the file, and whether it needed anything changing.

## What you need for each gauge

- A can2gauge with the **59 mm glass** screen. The older one with the 71 mm lens doesn't fit.
- 3 x M2 x 3 heat-set inserts
- 3 x M2 x 14 screws and the back cap, both off your gauge
- A 0.5 mm foam pad behind the screen

One-gauge mounts use the twist-on bezel off your gauge. Two and three gauges share a bezel, `common/c2gb_bezel_2-gauge` or `3-gauge`. The radio ones have their own.

## Taking the gauge apart

1. Unplug it. Do this on a clean bench and don't touch the parts on the board.
2. Twist the bezel off.
3. Undo the three M2 screws in the back cap and lift the cap off.
4. Open the latch on the ribbon connector and slide the ribbon out. Take a photo first so you know which way round it goes.
5. Lift the board out, then push the screen out from behind. Go gently on the ribbon.

## Putting it in the mount

1. Break the supports out from the front. They come out in a few pieces.
2. Press the three inserts in from the back with a soldering iron. There's a clear path to each one.
3. Stick the foam pad in, then fit the screen from the front with the ribbon through the slot at the bottom.
4. Fit the board from the back, slide the ribbon in and close the latch.
5. **Plug it in and check the picture and touch now**, before it all goes together.
6. Cap on, three screws. Nip them up, don't crush the plastic.
7. Bezel on. The twist-on one turns clockwise until it clicks. The bigger ones push on until all the clips click.
8. Fix the mount to the car.

## What's here

| Folder | What | Fixings |
|---|---|---|
| `din/` | Single and double DIN click-in, 1 or 2 gauges. The three gauge one is [in the main folder](../din/) | M5 bolts or strap, same as the clamp-in ones |
| `din/bracket/` | Faces for the bracket sleeve. The sleeve is the [same one](../din/bracket/) | 4 x M3 countersunk, 20 mm on the single, 12 mm on the double |
| `pillar/` | 1, 2 and 3 gauges, all the same curves and bends. Pick `right` or `left` for the pillar on the driver's right or left | 1 and 2: 2 x No. 8 or M4 x 25 countersunk. 3: 4 x pan head and 9 mm washers. Pillar caps |
| `column/`, `dash/` | Same curves as the clamp-in ones | 2 x No. 8 or M4 x 30 countersunk, 2 flat caps |
| `dash/swivel/` | Cup for the swivel. Base and stalk are the [same ones](../dash/swivel/) | M5 x 30 |
| `panel/` | Flush and under-dash | flush: 4 x M4 x 16. Under-dash: 2 x M5 x 20 |
| `vent-round/` | One piece, 60 to 90 mm | 3 mm O-ring cord |
| `common/` | Bezels and push-in back covers | none |
| `cars/` | Made for one car, see below | in each car's own README |

- **Pillar screens are turned 30 degrees** so they read upright on a sloping pillar. Settings > Display > Rotation Trim does another 15 either way.
- **Flush panel cut-outs:** 78 mm hole for one, round-ended slot 148 x 78 mm for two, 218 x 78 mm for three.
- **60 mm round vent:** the tube has three gaps in it where the soldering iron goes in. It's the thinnest one here.

How far they stand out:

| | Clamp-in | Built in |
|---|---|---|
| Single DIN, click-in | 31 mm | 16 mm |
| Double DIN, click-in | 20 mm | 7 mm |
| Pillar, 1 and 2 gauges, glass to pillar | 48 mm | 36 mm |

## Made for one car

The vent sizes and fitting are the same as the clamp-in version, so read that car's README too. It's in the same folder name one level up.

| Mount | Folder | Slimmer by | Slicer supports |
|---|---|---|---|
| Golf Mk3 vent | `cars/vw/golf-mk3-vent/` | 13 mm | no |
| Golf Mk4 vent | `cars/vw/golf-mk4-vent/` | 13 mm | no |
| Golf Mk5 vent | `cars/vw/golf-mk5-vent/` | 11 mm | yes, vent side only |
| Audi A3 8L vent | `cars/audi/a3-8l-vent/` | 11 mm | yes, vent side only |
| BMW E46 vent | `cars/bmw/e46-vent/` | 11 mm | yes, vent side only |
| Fiesta Mk7 vent | `cars/ford/fiesta-mk7-vent/` | 11 mm | no |
| GT86 / BRZ vent | `cars/toyota/gt86-brz-vent/` | 13 mm | no |
| Audi TT 8N vent | `cars/audi/tt-8n-vent/` | 15 mm | no |
| MX-5 NA / NB vent | `cars/mazda/mx5-na-nb-vent/` | 11 mm | no |
| MINI R53 vent | `cars/mini/r53-vent/` | 11 mm | no |
| Civic EP3 vent | `cars/honda/civic-ep3-vent/` | 11 mm | no |
| BMW F-series vent | `cars/bmw/f-series-vent/` | 11 mm | yes, vent side only |
| Golf Mk6 vent | `cars/vw/golf-mk6-vent/` | 11 mm | yes, vent side only |
| Golf Mk4 triple, radio tray | `cars/vw/golf-mk4-din/` | - | no |

**Golf Mk4 triple:** three gauges in the radio tray, turned 12.5 degrees up and 7 degrees to the driver, for right-hand drive. It clicks into the tray. It stands 5 mm out at the top right and 44 mm at the bottom left, so check every gear. You need 9 inserts, 9 screws and 3 caps.

There's no built-in version of the Mk4 ashtray. The gauge folds in that one and there isn't the room.

## Printing

- ASA, 0.2 mm layers, face down as they come. **Slicer supports off**, they're already in the file (apart from the vents marked above).
- 4 walls and 25 % infill. Pillar 1 and 2, column and dash: 5 walls, 50 %. Three gauge pillar: 6 walls, 100 %.
- The three gauge pillar is laid diagonally and needs a 256 mm bed.

## Safety

Everything in the [main README](../README.md) applies: airbags, screws not tape, fuses, and pull it hard by hand before you drive.

I compared the pillar pods with the clamp-in ones on the computer, same load and same screws. The one gauge came out about the same, and the two and three gauge ones are under less stress. That's a rough check, not a crash test.
