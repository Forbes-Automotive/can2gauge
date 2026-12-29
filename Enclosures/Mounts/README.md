# can2gauge mounts V1.2 (29 Dec 2026)

Download a set, or pick single files from the [Mounts page](https://can2gauge.com/mounts/):

- [Made for one car](zips/can2gauge_mounts_cars.zip): the vent pods and the Mk4 ashtray
- [Universal](zips/can2gauge_mounts_universal.zip): radio slots, column, dash, panels, round vents, curve cards and shared parts
- [Pillar pods](zips/can2gauge_mounts_pillar.zip): 1, 2 and 3 gauges. Get the universal set too, it has the clamp bar, caps and curve cards

- [Built-in versions](zips/can2gauge_mounts_built-in.zip): everything except the pillar pods, which are too big for one zip. Pick those singly from the page or [the folder](built-in/pillar/)

## Clamp-in or built in

Every type comes two ways (apart from the Mk4 ashtray):

- **Clamp-in:** the finished gauge drops in and clamps up. Nothing to take apart, and any 52 mm gauge fits. That's what the rest of this page covers.
- **Built in:** the bare screen and board screw straight into the mount, for one clean face. You have to take the gauge apart. Files and steps are in [built-in](built-in/README.md).

![built-in mounts](built-in/built-in_overview.png)

Holders for the can2gauge: radio slots, panels, pillars, steering column, dash top and round vents. Laid out like the SpeedPulser speedo housings, one folder per type.

Print `common/c2g_seat-test-ring.stl`, a clamp bar and one screw cap first. If the gauge drops in, clamps up and the cap pushes in, everything else uses the same sizes.

If you fit one, let me know how it went: the car, the file you used, and whether it needed anything changing. That's how the library gets better.

![overview](can2gauge_mounts_overview.png)

## Safety, read this first

- **Never put a pillar pod on a pillar with a curtain airbag.** Check the handbook. No SRS mark on the trim doesn't mean there's no airbag.
- Keep dash mounts off the passenger airbag lid and out of its path. Keep column pods clear of any knee airbag, the stalks and the column adjuster.
- Check what's behind the trim before you drill.
- Sit in your normal driving position and check you can still see the road, the **speedo** and all the warning lights. The twin column pod is 166 mm wide, so it's the one to watch.
- **Screws hold the pods and panels, the tape doesn't.** Tape alone isn't enough.
- **A DIN holder must be bolted or strapped as well as clicked in.** The clicks only position it.
- When it's fitted, pull it hard by hand. If it moves, it isn't ready to drive.

## Pick the right curve

Print the cards in `curve-gauges/` and hold each edge on the trim. The one with no daylight under it is the file to print.

1. **Across the trim:** curve cards A to C for pillars and columns, D for hollow shapes, E to G for dash tops.
2. **Along a pillar:** the bow strips. Straight, 4000, 2000, 1333, 1000 or 750.
3. If you can see a gap over 0.5 mm along the feet of the mount, try the next curve. If nothing fits, the radius is one number in the 3D design.

| Mount | Curves | Bow along the length |
|---|---|---|
| Pillar, 1/2/3 gauges | flat, R450, 225, 150, 112, 90, 75, 64, 56, 50, 45, 41, and hollow 450, 225, 150, 112 | straight, plus 2000/1000/750 (1 gauge) or 4000/2000/1333/1000 (2 and 3) |
| Column, 1/2 gauges | same as the pillar | - |
| Dash top, 1/2/3 gauges and the swivel base | flat, R2000, 1000, 650, 500, 400, 330, and hollow 2000, 1000, 650, 500, 400 | - |


Between two sizes, the worst gap works out at about 0.3 mm across a pillar foot and 0.7 mm under a column or dash pod. It's 1.2 mm on column curves tighter than R75, and up to 1.4 mm along a three-gauge pillar pod. Fill what's left with foam-backed tape.

## Three gauges on a pillar

The three gauge pod is in `pillar/3-gauge-heavy/`. It has two screws at each end instead of one, and needs 6 walls and 100 % infill. There was a slimmer one, but it came out too weak on the computer so I've left it out.

## Fitting a pod

1. Pick the curve with the cards and dry fit it.
2. Mark and drill pilot holes, 2.5 to 3 mm for a No. 8 self-tapper. Stop as soon as you're through the trim.
3. Clean both faces with isopropyl. Put 1.1 mm foam tape round the edge if you want it to sit quiet.
4. Fit the screws. Nip them up, don't crush the plastic.
5. Push the caps in. A small screwdriver in the notch lifts the flat ones back out.
6. Tape takes 72 hours to reach full strength, so don't rely on it before then.

## How they all hold the gauge

- The gauge goes in from the front. The seat is 8.1 mm thick with a 52.3 mm bore, for the 51.8 mm tube.
- A flat clamp bar goes across the back, held by 2 x M3 x 8 into the two M3 inserts already in the cap. It replaces the U-bracket.
- The bar works at any angle, so turn the gauge upright whichever way the mount sits.
- Snug the screws, don't lean on them.
- The optional trim collar slides over the head from behind before fitting, and hides the side of it.
- Works with both touch housings (CT and CT2). The bezel stays outside the mount, so it still twists off.

## What's in each folder

| Files | What it is | Fixings |
|---|---|---|
| `common/c2g_clamp-bar` | Needed for every gauge except the close-pitch triple | 2 x M3 x 8 |
| `common/c2g_screw-cap_flat` | Hides the screws on everything but the pillar pods | push fit |
| `common/c2g_screw-cap_pillar` | Same for the pillar pods. Its top is sloped to match the foot | push fit |
| `common/c2g_trim-collar`, `short-cup`, `rear-cover` | Collar is optional, short cup is for round vents, rear cover closes the back of either cup | cover: M3 x 4 insert in the bar, M3 x 25 |
| `pillar/1-gauge`, `2-gauge` | 116 pods, 12 degree lean | 2 x No. 8 or M4 x 25 countersunk, 2 pillar caps |
| `pillar/3-gauge-heavy` | 64 heavy triple pods, same lean | 4 x No. 8 or M4 pan head (not countersunk) + 9 mm washers, 4 pillar caps. The plastic under the washer is 21 to 42 mm thick depending on the curve, so poke something down the hole, measure it and add 12 mm |
| `column/` | 32 pods, face tilted up 10 degrees. The screws are on a tail behind the pod, out of sight | 2 x No. 8 or M4 x 30 countersunk, 2 flat caps |
| `dash/1-gauge`, `2-gauge`, `3-gauge` | 36 fixed dash-top pods, same idea as the column pods | as column |
| `dash/swivel` | Base (12 curves), stalk and cup. Turns and tips | 3 x No. 8 or M4 x 20 countersunk, 3 flat caps, M5 x 16 cap head + washer, M5 x 30, 2 x M5 nyloc |
| `din/` | Click-in holders for 1, 2 or 3 gauges, and the double to single frame | see below |
| `din/bracket/` | Sleeves and screw-on faces for cars with side brackets | see below |
| `panel/c2g_panel_flush` | Flat plate over your own cut-out. Cut 68 mm holes at 84 mm centres | 4 x M4 x 16 countersunk, 4 flat caps |
| `panel/c2g_panel_underdash` | Hangs under the dash, face tilted up 12 degrees | 2 x M5 or No. 10 x 20 countersunk, 2 flat caps |
| `vent-round/` | Plugs into a round vent, 60 to 90 mm in 5 mm steps | short cup, M3 x 4 insert in the bar, M3 x 10, 3 mm O-ring cord |
| `vw/golf-mk4-ashtray/` | Mk4 Golf ashtray with a fold-flat gauge. Has its own [README](vw/golf-mk4-ashtray/README.md) | in its README |
| `vw/golf-mk3-vent/` | VW Golf Mk3 centre vent. Has its own [README](vw/golf-mk3-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `vw/golf-mk4-vent/` | VW Golf Mk4 vent. Has its own [README](vw/golf-mk4-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `vw/golf-mk5-vent/` | VW Golf Mk5 vent. Has its own [README](vw/golf-mk5-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `audi/a3-8l-vent/` | Audi A3 8L vent. Has its own [README](audi/a3-8l-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `bmw/e46-vent/` | BMW E46 vent. Has its own [README](bmw/e46-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `ford/fiesta-mk7-vent/` | Ford Fiesta Mk7 round vent. Has its own [README](ford/fiesta-mk7-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `toyota/gt86-brz-vent/` | Toyota GT86 / Subaru BRZ round vent. Has its own [README](toyota/gt86-brz-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `audi/tt-8n-vent/` | Audi TT 8N round vent. Has its own [README](audi/tt-8n-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `mazda/mx5-na-nb-vent/` | Mazda MX-5 NA / NB round vent. Has its own [README](mazda/mx5-na-nb-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `mini/r53-vent/` | MINI R50 / R52 / R53 round vent. Has its own [README](mini/r53-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `honda/civic-ep3-vent/` | Honda Civic EP3 vent. Has its own [README](honda/civic-ep3-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `bmw/f-series-vent/` | BMW 1 / 2 / 3 / 4 Series F-chassis centre vent. Has its own [README](bmw/f-series-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `vw/golf-mk6-vent/` | VW Golf Mk6 side vent. Has its own [README](vw/golf-mk6-vent/README.md) | 2 x M3 x 8, no clamp bar |
| `curve-gauges/` | Cards and strips for picking a curve. PLA is fine | none |

STEP files are in `step/` for everything but the triple. The pods are there in one curve each, because the rest are the same model with a different radius.

## Radio slots

**Which one:**

- **Plain slot or tray** (182 x 53 or 182 x 102): the click-in holders in `din/`.
- **Radio bolted between two side brackets:** the sleeve and screw-on face in `din/bracket/`. The faces are bigger than the hole in the trim, so they can't go in with the trim off like a radio does.

**Click-in holders**

- The box is 178 mm wide, the same as a radio.
- Each side has slots for M5 screws. Use M5 x 12 with a washer and nyloc nut inside, or run perforated strap from the 5.4 mm rear holes to something solid. The triple has the side slots but no strap holes.
- I couldn't find a published size for where radio bracket holes sit. Radios have several sets because brackets vary. So these are slots: three rows 12 mm apart on a single, seven on a double. If yours lands between rows, mark it through the bracket and drill it.
- Work out at about 13 N to pull straight out on the clicks alone, against about 3 N of weight. That's why it needs bolting or strapping too.
- The 182 x 102 double opening is my own working size. Measure yours.

**Sleeve and screw-on face**

1. Press 4 x M3 heat-set inserts (4 mm hole) into the front of the sleeve.
2. Bolt the sleeve between the brackets with M5 x 12, washers and nyloc nuts, front edge level with the back of the trim. Refit the trim.
3. Screw the face on through the trim opening: 4 x M3 countersunk, about 25 mm on the single and 16 mm on the double. Then 4 flat caps.

**Before you finish:** gauges stick out about 31 mm on a single DIN and 20 mm on a double. Go through every gear, and check you can still reach the hazard switch and heater controls. The single DIN faces overlap the trim by about 16 mm above and below the slot.

**Three gauges in a single DIN** takes three bare CT2 panels and PCBs, 9 x M2 x 3 inserts, 9 x M2 x 14 and 3 of the V4.16 caps. No clamp bars. It doesn't suit the large-lens CT panel. The holder has its supports built in, so print it with slicer supports **off**. For three gauges in a double DIN hole, put it in the double to single frame.

## Dash swivel

The nut now sits in the underside of the base and can't turn. If the swivel works loose, take the cup off and nip up the M5 cap screw from above, without lifting the base.

## Wiring

A gauge draws 3 A at most, and that includes its switched output.

1. Disconnect the battery.
2. Take the 12 V from an ignition-switched feed. Fit a **5 A in-line blade fuse as close to that feed as you can**, one per gauge. The fuse on the PCB covers the gauge and its output, but not the wire feeding it.
3. Use 1 mm2 automotive thin-wall wire from the feed to the gauge loom.
4. If you're daisy-chaining, add up every gauge and output on the chain. Keep the total under 3 A, or give each gauge its own feed.
5. Tape up or cap off the old radio plugs. One of them is often live all the time.
6. Put a grommet in every hole a cable goes through.
7. Tie the loom clear of the pedals and the steering column. Turn the wheel lock to lock and move the column through all its travel to check nothing pulls or rubs.
8. Reconnect the battery and check everything works before the trim goes back.

## Printing

- ASA, 0.2 mm layers, 4 walls, 25 % infill unless it says otherwise.
- **Pillar, column and dash pods: 5 walls, 50 % infill.** They need it, see below.
- **Heavy triple pillar pod: 6 walls, 100 % infill.**
- Clamp bar and stalk 60 %. Screw caps 100 %.
- Everything is already the right way up and needs no supports.

## What's been checked

- **On the computer only:** I loaded the pods with 20 times their own weight, at 60 C, and aimed for them to take twice that.

| Pod | Times the load it should take |
|---|---|
| Column, 1 gauge | 4.3 |
| Pillar, 1 gauge | 5.7 |
| Pillar, 2 gauges | 2.1 |
| Pillar, 3 gauges, heavy | 2.5 to 3.2 across the curves I tried, with the plastic at only 30 % of its normal strength |

- The column figure treats the screws as completely rigid, so it's on the hopeful side. The pillar ones only let the screw heads push.
- **A bad print is a different story.** With poor layer bonding, the two gauge pillar pod could break below that load. Dry the filament, keep the chamber warm, and scrap anything with visible layer splits.
- That doesn't cover the screws pulling out of the trim, or the trim itself.
- Edges you could hit are rounded to 3 mm. The mouth of the cubby is only 1 mm, because the wall is 2.4 mm thick.

None of this is crash testing. If you're not sure about a position, ask someone who knows vehicle interiors.

## Brands and holders I looked at

Only the type of mount was taken from these, no shapes were copied or measured.

- [Prosport single DIN triple panel](https://ebay.co.uk/p/20012440095) and [GlowShift triple radio face pod](https://www.glowshiftdirect.com/universal-triple-gauge-single-din-radio-face-pod)
- [SPS triple DIN holder, tilted to the driver](https://sps-motorsportshop.com/en/part-shop/performance-parts/mazda-mx-5-na-1989-1998/electronics/displays/1560/triple-gauge-mounting-for-radio-din-slot) and [EXO Racing billet triple for Hondas](https://exoracing.co.uk/52mm-triple-gauge-holder-aluminium-for-honda-civic-integra-ek-eg-dc2-ep3)
- [AutoMeter gauge panels](https://www.autometer.com/2-3-hole-gauge-panel-black-aluminum.html)
- [GlowShift universal pillar pods](https://glowshiftdirect.com/universal-a-pillar-gauge-pods), [Lotek pillar pods](https://maperformance.com/collections/lotek)
- [New South column pods](https://awesomegti.com/parts/styling/gauges-pods/?page=5), [CJM column pod](https://wctperformance.ca/cjm-industries-52mm-steering-column-pod-vw-mk7-mk7-5-golf-gti-r)
- [CravenSpeed FlexPod](https://www.cravenspeed.com/the-flexpod-gauge-mount-for-mazda-mx-5-miata-4th-gen-nd-52mm/), [Rexpeed dash pod](https://www.ftspeed.com/products/fr34-rexpeed-triple-dash-gauge-pod), [VUDU vent pod](https://vuduperformance.com/products/ford-fiesta-mk7-vent-pod)

DIN sizes: [ISO 7736](https://en.wikipedia.org/wiki/ISO_7736), and [182 x 53 mm slot](https://www.paruzzi.com/en/radio-mounting-console/543-101). Radio width and M5 x 8 bracket screws: [Kenwood install guide](https://manuals.jvckenwood.com/download/files/B5K-1159_ref_K_En_20b.pdf). Why the bracket holes vary: [Installdr](https://www.installdr.com/TechDocs/999015.pdf).

`viewer/` is a light copy of the three gauge DIN holder for the website's 3D view, print the one in `din/`. `extra.json` is the website's list of new mounts.
