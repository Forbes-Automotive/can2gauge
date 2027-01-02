# can2gauge

**can2gauge** is a 52 mm round digital gauge with a 2.1" 480 × 480 touch screen. Plug a Bluetooth OBD adapter into
the car, give the gauge 12 V, and it finds the car and sets itself up from your phone: no laptop, no app. It can also
read the car's **CAN bus** or **K-line** directly, an **OpenHaldex** controller, an aftermarket ECU through **usb2ip**,
or 0-5 V sensors through an **adc2can**. With the **can2gauge Link** Android app it shows **Google Maps' next turn** too.

<p align="center">
  <img src="images/unit-iso.png" alt="The assembled can2gauge: 52 mm gauge body, bezel and the round screen showing the RPM needle page" width="430">
  &nbsp;
  <img src="images/glass-hero.gif" alt="can2gauge on a Mk4 pull: RPM needle, boost arc, Custom page with coolant / oil / battery, then the Haldex lock" width="310">
</p>

> [!NOTE]
> **Firmware 1.8.1:** a mode forced by ESP off or the hazards on an OpenHaldex shows here too, and a refused mode change says why. New since 1.7.0: [web pages laid out afresh](#the-web-ui), [Build Your Own pages](#build-your-own) with the Windows
> [can2gauge Designer](#can2gauge-designer), boot scenes and mascots, a theme for each page,
> [each gauge's pages chosen from one gauge](#choosing-what-each-gauge-shows), [tap to change](#tap-to-change), the
> [My Car page](#the-my-car-page), [MED9.1 fast logging](#engine-ecu), warning lights in
> [triggers](#alerts-and-triggers), and value libraries for 41 makes.
> The source is free for non-commercial use: see [Credits and Licences](#credits-and-licences).
> Some paths still need their first test on a car: see [Still Being Tested](#still-being-tested).

**Installation & Assembly Manual:** [read it on GitHub](docs/INSTALLATION.md) or [download the print-ready PDF](docs/can2gauge-Installation-Manual.pdf): plugs and pins, wiring, fitting and first setup, step by step.

## Contents

1. [What You Need](#what-you-need)
2. [Fitting It](#fitting-it): mounting, the plugs, wiring, more than one gauge
3. [Setting It Up](#setting-it-up): First Boot from your phone
4. [Using It](#using-it): the screen, pages, Build Your Own, quick actions, the menu, looks, alerts, navigation, logging
5. [The Web UI](#the-web-ui) and the [can2gauge Designer](#can2gauge-designer) for Windows
6. [Updating](#updating)
7. [Where the Data Comes From](#where-the-data-comes-from): OBD adapters, Scan My Car, CAN, K-line, diagnostics, OpenHaldex, gearbox, add-ons
8. [Hardware](#hardware)
9. [Still Being Tested](#still-being-tested), [Credits](#credits-and-licences), [Disclaimer](#disclaimer)

---

## What You Need

- **The gauge** with its U-bracket and two M3 screws, and the 4-pin bus and 3-pin output leads (all supplied).
- **A 52 mm hole or pod** (A-pillar, vent or DIN pods made for 52 mm gauges), or print one from [Enclosures/Mounts](https://github.com/Forbes-Automotive/can2gauge/tree/main/Enclosures/Mounts).
- **12 V and ground**: a switched (ignition) feed is simplest.
- **One way to read the car**:

| Way in | Wiring | Good for |
|---|---|---|
| **Bluetooth OBD adapter** (most people) | None: it plugs into the OBD port | Any car with OBD-II. See the [adapters that work](#obd-adapters) |
| **CAN bus** | Two wires to the car's CAN | The fastest values, the car's own broadcast, VW / Audi PQ, MQB and MLB |
| **K-line** | One wire to OBD pin 7 | Older VWs (Mk4 era), the ME7 logger, OBD-II on older cars of any make |

Optional extras: [OpenHaldex](#openhaldex), an [adc2can](#adc2can-and-usb2ip) for 0-5 V sensors, a
[usb2ip](#adc2can-and-usb2ip) for an aftermarket ECU, more gauges in a [daisy chain](#more-than-one-gauge), and an
Android phone for [navigation](#turn-by-turn-navigation).

---

## Fitting It

> [!TIP]
> The **[Installation & Assembly Manual](docs/INSTALLATION.md)** ([PDF](docs/can2gauge-Installation-Manual.pdf)) covers the plugs, wiring, fitting and First Boot step by step.

### Mounting

The Ø51.8 mm body goes through a standard 52 mm hole and the U-bracket clamps it from behind. Everything plugs into
the rear cap.

<p align="center">
  <img src="images/unit-rear.png" alt="Rear of the gauge: J_BUS1, J_BUS2 and J_OUT through their windows, USB-C, BOOT and RESET pin holes, power LED, three M2 screws and the two M3 bracket inserts" width="420">
</p>

### The Plugs

Three latching JST PA (2.0 mm) plugs on the back.

| Plug | Pin | Signal | Notes |
|---|---|---|---|
| **J_BUS1 / J_BUS2** (PA-4) | 1 | 12 V | Switched feed, or permanent (see [Power](#power)) |
| | 2 | GND | |
| | 3 | CAN-H | The car's CAN, or the next gauge |
| | 4 | CAN-L | |
| **J_OUT** (PA-3) | 1 | OUT | 12 V high-side **or** ground low-side, up to 1.5 A |
| | 2 | K-LINE | OBD pin 7 |
| | 3 | DASH LIGHTS | 58d (PWM or dimmed 12 V) or 58 |

The two bus plugs are wired straight through, so either can take the car and the other goes on to the next gauge.

![Rear plugs: J_BUS1 / J_BUS2 PA-4 (12 V, GND, CAN-H, CAN-L) and J_OUT PA-3 (OUT, K-line, dash lights)](images/pcb-connectors.png)

### Wiring

Only power and ground are needed. Add the rest for what you want.

- **Bluetooth adapter only**: 12 V and ground on J_BUS1, the adapter in the OBD port. That's it.
- **CAN**: CAN-H / CAN-L to the OBD port's pins 6 and 14, or to the drivetrain CAN at the gateway for the most data.
  The 120 Ω termination is a setting (**Auto** by default), not a jumper.
- **K-line**: J_OUT pin 2 to OBD pin 7. The pull-up is on the board.
- **Dash lights**: J_OUT pin 3 to the dash-light feed (VAG 58d, or 58) drops the screen to its night brightness with
  the lights on. No wire? The gauge can [dim from the car's headlights](#night-dimming) instead.
- **Output**: J_OUT pin 1 switches a lamp, buzzer or relay from a [trigger](#alerts-and-triggers). Use a relay for
  anything big: in high-side mode the load goes through the gauge's input fuse.

#### Power

On a **switched feed** the gauge is on with the ignition. On a **permanent feed** it takes the ignition from **CAN
terminal 15** (VAG PQ, MQB, any bit you enter, or just bus traffic), the **dash-light wire on an ignition feed**, or
another gauge in the chain. Ignition off plays Rev's goodbye, fades the screen and goes to standby; after 10 minutes it
deep-sleeps. It still draws a few mA asleep, so check before leaving one for weeks.

### More Than One Gauge

Run the harness from the car to the first gauge's J_BUS1, and from its J_BUS2 to the next. Leave termination on
**Auto**, or switch it on at the last gauge only. Gauges also link over WiFi with no chain wire at all: a new gauge
finds the others by itself. One gauge reads the car and the rest follow.

<p align="center">
  <img src="images/chain-cinematic.gif" alt="Three can2gauges in a row: the car's loom plugs into the first gauge's J_BUS1, a jumper runs from each J_BUS2 to the next gauge's J_BUS1 and each power light comes on; from the front the three boot logos start together, Show Numbers puts 1, 2 and 3 on them, then each shows its own page on a pull (RPM, boost, Haldex) and its own screen (the menu, Haldex, Gearbox)" width="720">
</p>

---

## Setting It Up

### First Boot

1. **Ignition on.** A new gauge asks *Set this gauge up from your phone?* Tap **Yes**.
2. **Join its WiFi**, `can2gauge-XXXX` (no password until you set one; with more than one gauge, menu > **Devices** shows which name is which), and open **`http://192.168.1.1`** or
   **`http://c2g.local`**. The First Boot page opens by itself.
3. **Let it look.** It checks every way in (CAN, OBD, K-line, a Bluetooth or WiFi adapter, OpenHaldex, adc2can,
   usb2ip, other gauges). A Bluetooth adapter it finds is paired there and then. When there's a way in it runs
   [Scan My Car](#scan-my-car) too.
4. **Pick your gauges**, then **Finish** (or **Apply**). Nothing changes until you press it.

**Just an OBD adapter?** You get one card: *Found your car* (the adapter, the car from its VIN, the units) and a
starter set of gauges for what the car can show. The gauge is set for a switched 12 V feed. **Show All Settings**
opens the full page.

**Anything more** (CAN, K-line, add-ons) gets the full page: what was found, one row per suggested setting with the
reason (CAN profile and the car's DBC, K-line, power, dimming, units, colours, boot logo, menu items), the gauges and
[triggers](#alerts-and-triggers), and **Your Car**: the car its VIN says it is, as a picture in its paint. Press **This
Is My Car**.

The screen shows a **SETTING UP** ring while it works, then **SET UP**. **Settings > Device > First Boot Setup** runs
it again.

<p align="center">
  <img src="images/glass-firstboot-ask.png" alt="The screen on a new gauge: Welcome, set this gauge up from your phone? Not now / Yes" width="260">
  &nbsp;
  <img src="images/ui-firstboot.png" alt="First Boot: what is connected, a tick or a cross per source" width="240">
  &nbsp;
  <img src="images/ui-firstboot-pages.png" alt="First Boot: the starter set of gauges and triggers, only ones the car can show" width="240">
</p>

### Several Gauges

Set up any one of them. With the others heard, **Set Up the Other Gauges the Same** gives them the same gauges,
triggers and car settings when you press Apply. Each keeps its own WiFi, wiring and number, and starts on its own page
by its place in the row. The gauges need the same firmware first (Daisy Chain > **Update All Gauges**).

**Copying settings between gauges**: you pick which gauge has the right ones. On that gauge open menu > Daisy Chain >
**Copy Settings**, tap the gauge to send them to (or All Gauges), then **Send**. The web UI has the same on its Daisy
Chain page, and can also bring another gauge's settings to the one you're on. The pages, triggers, menu, units and car
settings on the gauge that gets them are replaced, Build Your Own pages included. It keeps its own WiFi, name, number,
adapter and wiring. The gauges need the same firmware, and the car parked.

**Adding a gauge later** (1.4.0): power up the new gauge (brand new or factory reset) with the others. It finds them
by itself, switches its daisy chain on if it was off, and its screen says **Gauge Found** with the gauge it will copy
(the master, or else gauge 1 in the row). Tap **<** or **>** beside its name to copy a different one:

- **Copy Settings**: that gauge sends its gauges, triggers, menu and car settings, and the new gauge is ready. No
  First Boot needed. The theme, units, screensaver, ignition and boot logo follow the chain by themselves.
- **Copy & Update**: every gauge first goes to the newest firmware in the chain (a new gauge often has newer firmware
  than the car's gauges), then the copy. Greyed out when every gauge is on the same firmware.
- **From Phone**: the usual First Boot on your phone instead.

Copy Settings needs the gauge being copied to have firmware 1.4.0 or later; if it's older, **Copy & Update** brings it
up to date first.

**Which gauge reads the car** (1.4.2): nothing to set. The gauge with the most to read (the OBD adapter, OBD over CAN,
the gearbox) reads the car and the others show its values; a gauge added later never takes over from one already
reading. Buying several at once? Set up the gauge that's plugged into the car (the K-line wire, or the one you pair
the adapter to) first, and the others copy it. Master / Follower by hand is still there on the Daisy Chain page.

**Check the numbers**: menu > Daisy Chain > **Show Numbers** puts each gauge's number on its screen for 15 s (tap to
hide it).

**Number them**: menu > Daisy Chain > **Set Numbers** puts a **?** on every gauge. Tap them left to right and each
takes the next number. It ends by itself once all have one (or **Done**, or **Cancel** to keep the old numbers). The
numbers decide each gauge's start page and the order of the row wave.

![Tap to Number: Set Numbers on the Daisy Chain screen, the ? card, the first gauge numbered 1, done, then the row's circles 1 and 2](images/glass-numbering.png)

Gauges are called **Gauge 1, 2, 3** everywhere (screen, web UI, Daisy Chain page) by their place in the row; a gauge
not numbered yet comes after the numbered ones.

#### Choosing What Each Gauge Shows

All from one gauge's web page, without joining each gauge's WiFi (the gauges need the same firmware):

- **First Boot**: under the gauges you ticked, **Choose What Each Gauge Shows** gives each gauge a row of big buttons
  for those gauges. Every gauge gets the full set first, then its own choice.
- **Later**: the top of the **Gauges** page, **Gauges Shown On**: pick another gauge, its pages load, and every change
  goes to that gauge (its screen says **NEW PAGES**). **This Gauge** or leaving the page comes back.

---

## Using It

### On the Screen

| Do this | On a gauge page |
|---|---|
| **Swipe** left / right | Next or previous page (up to 8) |
| **Tap** | [Changes the value you tapped](#tap-to-change) to the next of its kind; on a sprite page the sprite reacts; on a Haldex page, the [Haldex quick settings](#openhaldex) |
| **Double tap** | Start this page's peak again |
| **Pull down** | [Quick actions](#quick-actions) |
| **Pull up**, or **hold** 1.5 s | [The menu](#the-menu) |

A page waiting for data says why under the value (*"No OBD adapter paired"*, *"Waking module 0x01"*). A value that
stops arriving shows `--`.

### Pages

Every page is one of twelve ready-made styles or your own ([Build Your Own](#build-your-own)), and any value can go on any page with its own range, redline, decimals and label.

![The twelve page styles: Needle, Arc, Bar, Graph, Single, Dual, Triple, Quad, Haldex, Gear (DSG), Oil (PQ) and Custom](images/glass-pages.png)

**Needle**, **Arc**, **Bar**, **Graph** (the last 30 s), **Single**, **Dual**, **Triple**, **Quad** (2 × 2), **Haldex**
(target and actual lock), **Gear** (P R N D S M and the gear), **Oil (PQ)** (the OEM oil temperature and level) and
**Custom** (an arc with three readouts in the middle). Any page can show **Rev**, the can2gauge mascot, instead of its
dial. Values carry their icons and their own decimals (lambda reads 1.00).

**Setting up a page**: the web UI's **Gauges** page. Open a gauge, pick its **Style**, **Where From** (**All (My Car)** lists
everything [Scan My Car](#scan-my-car) found, with a Find box) and its value; a sensible range, redline and decimals
fill in by themselves. **More Options** has Min, Max, Redline, Decimals, Sprite and **Peak Marker**. **Move Up / Down**
sets the swipe order. Changes show on the screen straight away and save by themselves.

Each page can have its own theme, or follow the gauge's.

The page on the screen is read as fast as the source allows (about 13 values a second through a good adapter); the
others start the moment you swipe to them.

### Build Your Own

Lay out a page yourself in the [can2gauge Designer](#can2gauge-designer) and send it to the gauge:

- Dials, rings, bars, numbers, words, badges and warning lights, up to 24 parts and five values a page.
- A back cover or your own photo behind it, with shaped needles and number fonts.
- All eight pages can be your own.

<p align="center">
  <img src="images/glass-own.png" alt="Build Your Own pages on the screen: carbon quad, dress watch, synthwave boost, rally map, arcade and more" width="720">
</p>

### Tap to Change

Tap a value on a gauge page and it changes to the next value of the same kind, with its own range and label; its name
shows for a moment. A speed read through OBD steps through OBD values, an adc2can sensor through the other sensors. On
**Dual** tap the top or bottom half, on **Triple** and **Quad** the value's own part of the screen, on **Custom** one of
the three rows (anywhere else is the main value). The change stays (it saves itself 2 s after the last tap).

The lists are short and always in the same order, so the value you want is always the same number of taps away:

- **OBD**: Speed, RPM, Coolant, Oil temperature, Intake air, Intake pressure, Engine load, Throttle, Timing, Air mass,
  Lambda, Battery, Fuel level, Outside air - only those the car says it has.
- **CAN**, **ECU (usb2ip)**, **ADC**, **Tyres**: the values of that kind the gauge has heard since it woke.

A value already on the same page is skipped. K-line, Diagnostics, DBC and logger values are changed in the web UI.
With **Peak Values** on, a single tap waits a moment to make sure it isn't a double tap.

### Quick Actions

Pull down on a gauge page:

- **Layout**: steps the page through the styles its values suit.
- **Peak Values**: this page's peak marker on or off.
- **Sprite**: Rev on this page or off.
- **Units**: this reading's units, metric ↔ imperial (bar / psi, °C / °F ...): every page and gauge follows.
- **Change Value**: every value you can put on this page, as a scrolling wheel. **Source** steps through the same
  sources as the web page's Where From buttons (All, CAN, K-line, OBD ...), each with the same values. On a Dual, Triple,
  Quad or Custom page, **Changing** picks which value. **Use This** saves it.

It saves and closes with **Back**, a hold, or after 10 s.

<p align="center">
  <img src="images/glass-quick.png" alt="Quick actions on the BOOST page: Layout Arc, Peak Values On, Sprite Off, Units bar, Change Value and Back" width="280">
  &nbsp;
  <img src="images/glass-pick.png" alt="Change Value on the BOOST page: the Source button on CAN, the values on a wheel with Boost large in the middle, and Use This" width="280">
</p>

### The Menu

Pull up (or hold) for the menu: one item per screen with a live status. Swipe for the next, tap to open, hold or wait
10 s to go back. Items for things you don't have are hidden (Settings > Device > **Menu and Tabs**, which hides the
web UI page too).

<p align="center">
  <img src="images/glass-menu.gif" alt="The mode menu: Gauges, Navigation, CAN bus, Haldex, ADC, usb2ip, K-line, Oil, Gearbox, Bluetooth OBD, Triggers, Daisy chain, Output, Drag Timer, Settings" width="280">
</p>

| Item | What's behind it |
|---|---|
| **Gauges** | Back to the pages |
| **Navigation** | The phone link: **Off**, **Pop Up** or **Route** |
| **CAN Bus** | Every ID on the bus, decoded with the car's DBC, or raw |
| **Haldex** | The Haldex gauge: swipe to change the OpenHaldex mode, tap for its quick settings |
| **ADC / usb2ip / Oil** | The adc2can sensors, the ECU over WiFi, the OEM oil temperature and level |
| **K-Line** | Wakes the module picked in the web UI and shows its measuring blocks |
| **Gearbox** | Selector and gear full screen, speed, temperature, lock-up |
| **Bluetooth OBD** | The adapter's connection, then pages of live PIDs |
| **Triggers** | Each trigger: fired, or what it reads now |
| **Daisy Chain** | Every gauge in the row, **Show Numbers**, **Set Numbers** and **Update Now**, or **Copy Settings** once every gauge is on the same firmware (**Turn On** while the chain is off) |
| **Output** | The output, what's switching it, and the dash-light state |
| **Drag Timer** | [0-100 km/h](#drag-timer) |
| **Devices** | This gauge's **WiFi name**, then your OBD adapter, add-ons and the other gauges: find, pair and check them. Tap a gauge for its WiFi name, its firmware and **Update All Gauges**, or the Daisy Chain screen. Always on the menu |
| **Scan Tool** | **Pause Reading** while another scan tool is plugged in, **Resume Reading** after. On the menu when a gauge is reading the car |
| **Update** | New firmware over your phone's hotspot or Home WiFi: **Use Phone Hotspot**, **Check Now**, **Install** ([how](#over-your-phones-hotspot)). Always on the menu |
| **Settings** | Brightness, Units, Boot Logo, Theme, Number Font, Screensaver, **Screen** (straighten), Reboot |

![The mode screens: menu, Navigation, CAN bus, Haldex, ADC, usb2ip, K-line, Oil, Gearbox, Bluetooth OBD, Triggers, Daisy chain, Output, Settings](images/glass-modes.png)

### Looks

- **Themes**: 71. 65 manufacturer cluster colours across 31 makes (VW blue, Audi red, BMW amber ...), house palettes,
  Custom, and **Match Car**, which picks the make and era from the VIN.
- **Number fonts**: the readings in the style of VDO, Smiths, Stack / Autometer, Defi, a digital LCD, VW, Audi, BMW or
  Ford.
- **Themes per page**: a page can have a theme of its own.
- **Boot scenes and mascots**: your car driving across the screen at start-up, or another character in Rev's place, made
  in the [can2gauge Designer](#can2gauge-designer).
- **Boot logos**: can2gauge (its dial sweeps like a cluster), Forbes, OpenHaldex, your text, 33 make logos, **My Car**
  (a picture of your car in its paint), **Sprite** (Rev wakes up and the gauges in a row wave hello) or **any image**
  (converted in the browser).
- **Screen rotation**: **Upside Down**, and **Rotation Trim** (±15°) for a gauge that sits crooked. Touch follows.
  On the screen (1.4.4): menu > Settings > **Screen**. Tap the top of the gauge as you see it from your seat, then the
  bottom, and it turns the picture to match. Then tap the left or right edge to turn it half a degree, the top for
  upside down, the bottom for straight again, and the middle when it's level.

In a daisy chain, theme, font, brightness, units and boot logo are shared: change them on any gauge.

<details>
<summary>The number fonts</summary>

![The RPM needle page in the standard font and the nine gauge fonts: VDO, Smiths, Stack / Autometer, Defi, Digital LCD, VW, Audi, BMW and Ford](images/glass-fonts.png)
</details>

![The RPM needle page in twelve themes: Forbes teal, VW blue, VW green, Audi red, BMW amber, Skoda green, Mercedes, Porsche, Mazda red, Subaru red, Nissan amber, Saab green](images/glass-themes.png)

### Rev, the Screensaver and Rev Runner

**Rev** is the can2gauge mascot: a white figure whose quiff is a gauge needle. On an rpm page he idles, runs and
sprints with the revs, bounces off the limiter and blows off when the boost drops; on a Haldex page he braces for the
lock. On any page you pick his **reaction** to the value going past its redline (Overheating, Thirsty, Low Battery,
Panic ...). At ignition off he waves goodbye, along the row in a chain.

The **screensaver** (Settings > Logo & Sprites, off by default) brings Rev up once the car is still and the screen
untouched. Double-tap it for **Rev Runner**, a jump-the-cones game (the brake pedal jumps too, on a CAN car).

<p align="center">
  <img src="images/glass-rev.gif" alt="Rev on an rpm page during a pull: running with the revs, then a PSSH blow-off as the boost drops" width="280">
</p>

### Alerts and Triggers

**Triggers** (web UI) are 8 set-points on any value: above or below, hysteresis, hold time and latch. Each raises an
**alert** (a red pulsing card over any page), switches the **output**, or both. **No Reading** decides what a failed
sensor does. The car's **warning lights** (engine light, EPC, traction control, ESC) are simple **is On / is Off**
choices. Tick the ones you want in First Boot, or later in Triggers, and they show as **icons**: big when one comes on,
then small on every page. They stay out of the way in the menus; your own triggers still show there. None is on until you pick it. First Boot also suggests triggers for the values your
car has.

<p align="center">
  <img src="images/glass-alert.gif" alt="A coolant alert pulsing red over the coolant arc" width="280">
</p>

### Night Dimming

With the dash-light wire fitted, the screen drops to its night brightness with the lights on. On a VW PQ (Mk4 / Mk5
era), MQB or Audi MLB car with the gauge on its CAN wire, **Output / Lights > Dim the screen > From the car's CAN
dimmer** (1.7.0) needs no wire at all: the screen dims with the car's lights and follows the dimmer wheel, the wheel at
the top giving the night brightness. In a chain the master passes the wheel on and every gauge changes together. Until the car sends it, the dash-light wire decides. That frees pin 3 for the
ignition on cars on permanent power. On a PQ-era VW with only an OBD adapter (Golf Mk5, A3 8P ...) the same setting
reads the dash lighting from the central electrics through the adapter every few seconds. No wire and no dimmer on CAN? Scan My Car reads the
body computer (VW group) and, when it finds the low beam, sets **When the car's headlights are on**. In a chain, one
gauge dims them all.

### Turn-by-Turn Navigation

**can2gauge Link** for Android reads the turn Google Maps already shows and sends it over Bluetooth LE. Maps isn't
changed and Android Auto isn't needed. Download it from **[can2gauge.com/app](https://can2gauge.com/app)** (Android
8.0+) and keep it on the same version as the gauge.

- Web UI > **Navigation** > switch **Nav Link** on. In the app allow notification access and Bluetooth, and set
  battery use to Unrestricted. **Show Test Turn** tries it with no phone.
- It **pops up near a turn** (300 m by default) or shows the **whole route**. A tap goes back to the gauges.
- In a chain, switch it on in one gauge only. Android only: iOS doesn't let apps read other apps' notifications.

<p align="center">
  <img src="images/glass-nav.png" alt="The nav card: a right-turn arrow and 250 m on the accent band, Turn right onto Test Street, the arrival time" width="280">
</p>

### Drag Timer

Menu > **Drag Timer** times **0-100 km/h** (or 0-60 mph). Tap with the car still: a 5 s countdown under the green
flag, then the clock runs (or starts the moment the car moves). The chequered flag lifts at the finish. Double-tap for
the **best 10**; the web UI's Log page has them too. It's as exact as the speed source: best over CAN.

![The drag timer: ready, the countdown under the green flag, running with the ring part full, finished under the chequered flag, and the scoreboard](images/glass-drag.png)

### Data Logger and Fault Codes

- **Log** page: up to **16 values**, 1-50 times a second (what your pages show, or 16 you pick). Live **graphs** on
  the phone, **Download CSV** for Excel, MegaLogViewer or Datazap. Up to 4 MB in memory (about 1 h 40 min of 16 values
  at 10 a second); a power cut loses it, so download first.
- **Diagnostics** page: **read and clear fault codes** on any module (K-line, CAN or the adapter; OBD-II on any make), with
  descriptions for the standard codes and many makes' own, **Scan Modules**, and the **throttle body adaptation** (060 / 098) over the
  K-line.

> [!WARNING]
> Ignition on, engine off for an adaptation. Clearing an engine's faults also resets its emissions readiness monitors.

---

## The Web UI

Join the gauge's WiFi and open **`http://192.168.1.1`** or **`http://c2g.local`** (some Android phones need the
number while on mobile data). Changes save by themselves. With nobody connected the WiFi sleeps until you open the menu
on the screen (**WiFi stays on** in Settings > WiFi turns that off).

Each card shows the everyday settings; **More Options** holds the fine-tuning and the **(i)** on a title the help.
Nine pages. On a phone the first four are along the bottom and the rest are under **More**; on a PC they're all along the
top. The other pages open from a list on one of those, and **Back** returns. Nothing is hidden: the less used settings are
under **More Options** on each card.

<p align="center">
  <img src="images/ui-dashboard.png" alt="Dashboard: a dial of what the screen shows, and the live values" width="240">
  &nbsp;
  <img src="images/ui-gauges.png" alt="Gauges: one line per gauge, the first one open with its style, label and the Where From buttons" width="240">
  &nbsp;
  <img src="images/ui-carscan.png" alt="Scan My Car after a scan: the modules found and their values with Add to Gauge" width="240">
</p>

| Page | What's there |
|---|---|
| **Dashboard** | What the glass shows now as a dial, with next / previous, **Change Gauge** and **Record**; Navigation, live values, Haldex buttons, **Gauge Control** (works the screen from the phone) |
| **Gauges** | The [pages](#pages), on this gauge or [another in the chain](#choosing-what-each-gauge-shows) |
| **My Car** | [What the gauge is connected to](#the-my-car-page): what's working first. Each row opens its settings and live view: CAN, [Engine ECU](#engine-ecu), OBD Adapter, Gearbox, Oil, usb2ip, adc2can, Tyre Sensors, OpenHaldex. Also [Scan My Car](#scan-my-car) |
| **Log** | The [data logger](#data-logger-and-fault-codes) and the drag timer's scores |
| **Navigation** | The [phone link](#turn-by-turn-navigation) |
| **Diagnostics** | [Fault codes](#data-logger-and-fault-codes), Scan Modules, [Module Values](#diagnostics-uds--tp20), K-line Blocks, DID Scan, DID Library, Throttle Body Adaptation |
| **Settings** | Display, Boot Logo and Sprites, Warning Lights and [Triggers](#alerts-and-triggers), Output Wire, Daisy Chain, Gauge Menu, WiFi, Home WiFi, Power and Ignition, Backup and Reset (First Boot, factory reset) |
| **System** | The gauge's own health, and the workshop tools: CAN Messages, SavvyCAN, Adapter Terminal |
| **Update** | [Updates](#updating), for this gauge or all of them |

![can2gauge web UI: dashboard, gauge pages, Haldex, CAN / DBC, K-line, OBD adapter, display / themes and OTA](images/can2gaugeUI.png)

### The My Car Page

One page for "how is the gauge getting my car's data?":

- **How the Gauge Reads Your Car**: the gauge's CAN wire, the OBD adapter and the K-line wire, each lit when the gauge
  hears the car that way, and which it is using.
- **Your Car**: the car and engine the gauge found, where the dash lighting comes from, and the modules Scan My Car
  found.
- **Working** and **Not Connected**: everything the gauge can read from, with a green dot on what's answering now. Tap one
  for its settings. **Engine ECU** has the fast loggers: [ME7, MED9.1 and EDC](#engine-ecu), and the K-line under them.
- **What Plugs in Where**: a drawing of the gauge's plugs and what each pin is for.

<p align="center">
  <img src="images/ui-car.png" alt="My Car: the car, and a list of everything that reads it" width="240">
</p>

The detailed settings are one tap away: tap CAN, Engine ECU or OBD Adapter in the list.

### can2gauge Designer

A Windows app for setting up the gauge from a laptop, over a **USB cable** or WiFi:

- **Drag and drop** styles and values onto a picture of the gauge, then **Send to Gauge**. No gauge needed to design.
- **Build Your Own** pages, from a library of faces, back covers, needles, badges and fonts, or your own pictures.
- **Scene Maker**: a boot screen with your car on it. **Mascots**: 22 characters to put in Rev's place.
- **Share** a page as a file, or with everyone through **Community**.
- **Logging** straight to the laptop as a `.csv`, for as long as you like.
- The gauge's own web pages, opened inside the app.

Get it from [Forbes Automotive on GitHub](https://github.com/Forbes-Automotive). There's nothing to install: run the
`.exe`. It isn't signed, so Windows may ask first (**More Info** > **Run Anyway**).

<p align="center">
  <img src="images/designer-own.png" alt="can2gauge Designer: a Build Your Own page being edited, the library on the left, the eight gauges along the bottom" width="720">
</p>
<p align="center">
  <img src="images/designer-scene.png" alt="The Scene Maker: a background, a car and its paint picked for the boot screen" width="355">
  &nbsp;
  <img src="images/designer-mascots.png" alt="Mascots: the characters that can take Rev's place" width="355">
</p>

---

## Updating

**Over the air** (Update page): **Update over Internet** (the gauge fetches it itself, [below](#over-your-phones-hotspot)),
**Update from GitHub** (directly, or through the **Home WiFi bridge**), or **Update from Files** (`littlefs.bin`, then
`firmware.bin`). A new firmware must confirm itself within 60 s or the gauge rolls back.

### Over Your Phone's Hotspot

From 1.7.0 the gauge can go online by itself, through your phone's hotspot or Home WiFi, check GitHub for a newer
version, download it in the background and install it when you tap **Install**.

1. **Once:** in the web UI, Settings > WiFi > **Phone hotspot**, type your hotspot's name and password (8 to 64
   characters). With the hotspot on, **Find Networks** and **Use** copies the name exactly; iPhone names often have a
   curly apostrophe that's hard to type. Or on the screen: menu > **Update** > **Set Up Hotspot**.
   A hotspot with **no password** works too: turn on **No password (open hotspot)**, or just pick it;
   the screen marks it "No password" and doesn't ask for one. The update is still checked (GitHub's certificate and a
   fingerprint of every byte), so an open hotspot can't slip in bad firmware.
2. **Set the phone up:**
   - **iPhone:** Settings > Personal Hotspot: **Allow Others to Join** on and **Maximize Compatibility** on (the gauge
     only sees 2.4 GHz). Stay on that screen until the download is done: an iPhone stops the hotspot when nothing has
     used it for about 90 seconds.
   - **Android:** Hotspot & tethering > Wi-Fi hotspot: band **2.4 GHz** (or Extend Compatibility), security WPA2 or
     WPA2/WPA3 (or none). Turn **Data Saver** off, or the hotspot shares no data.
3. **On the screen:** menu > **Update** > **Use Phone Hotspot**. The gauge joins, checks, and downloads a newer
   version by itself (the bar shows how far). The old firmware keeps running meanwhile.
4. **Install** (tap it twice on the screen, or **Install** on the Update page's **Update over Internet** card). The screen
   shows the progress ring; keep the gauge powered. It restarts on the new version and confirms itself within 60 s, or
   goes back to the old one.

Notes:

- **Home WiFi counts too.** With Home WiFi joined (Settings > Home WiFi), the gauge checks by itself at most every 12 hours and
  downloads a new version in the background. It never installs without a tap. Turn **Check and download by itself**
  off on the Update over Internet card to stop that; **Beta releases too** also offers beta versions.
- **The gauge's own WiFi moves channel while it is on a hotspot.** A phone on the gauge's WiFi may drop for a moment
  and rejoin; the gauge's web UI stays up. Gauges in a daisy chain may lose each other for a moment too.
- **Most phones can't share a hotspot and stay on the gauge's WiFi at the same time,** so start the hotspot route
  from the screen. The web UI card shows the same thing from another phone or laptop on the gauge's WiFi.
- **A WiFi OBD adapter** uses the same WiFi connection: while it is in use the hotspot route is refused (the Update
  screen says so). Bluetooth adapters are not affected.
- **Some versions need USB** (the Update screen says "needs a USB update"): use the
  [updater page](https://forbes-automotive.com/pages/module-software-updater).
- **The menu's pictures live in the web-page files from 1.7.0.** A firmware-only update (Update from Files with just
  `firmware.bin`) over older web-page files shows the menu without its pictures until `littlefs.bin` is updated too.
  The normal routes update both.
- **Pages, scenes and mascots from the Designer are cleared when the web-page files are updated.** Open the Designer and
  it offers to put them back.

**By USB** from the [Forbes Automotive updater page](https://forbes-automotive.com/pages/module-software-updater) in
Chrome or Edge.

**Gauge to gauge**: update one, then **Update All Gauges** (web UI, Update page) or **Update Now** (menu > Daisy
Chain) on any gauge. The newest firmware goes to the others over WiFi, one at a time, about a minute each. Park first.

> [!WARNING]
> **1.2.2 resets every setting once** (the paired OBD adapter is kept). Press **Download Backup** (Settings > Device)
> before updating and **Import Backup** after. Update every gauge in a chain together: older gauges no longer share
> settings with 1.2.2.

> [!WARNING]
> **A gauge that has only ever been updated over WiFi from before 0.39.8 can't save its settings** (its settings store
> is too small, so it starts on the defaults every time). The boot log and the web UI say so. Update it **once by USB**
> (bootloader, partitions, firmware and filesystem); after that WiFi updates are fine.

---

## Where the Data Comes From

Every source writes into one catalogue of values, and every page, trigger, log and gauge in the chain reads from it.
Most of this is set up by [First Boot](#first-boot) and [Scan My Car](#scan-my-car).

### OBD Adapters

An **ELM327-type adapter over Bluetooth LE or WiFi** gives the gauge the car with no wiring. The ESP32-S3 has
**Bluetooth LE only**, so a Bluetooth adapter must be a BLE ("iPhone compatible") one: SPP-only "Android" adapters and
the OBDLink MX+ / LX won't work.

| Adapter | Link | Notes |
|---|---|---|
| **Vgate iCar Pro BLE 4.0** | BLE | The reference |
| **OBDLink CX** | BLE | Recommended |
| **Veepeak OBDCheck BLE / BLE+** | BLE | |
| **vLinker MC+ / BM+ / FD** | BLE | "FD" means Ford MS-CAN, not CAN FD |
| Generic BLE ELM327 clones | BLE | Slower; can't wake VAG modules |
| Any **WiFi ELM327** | WiFi | Usually 192.168.0.10:35000; the gauge's own WiFi stays up |

- **Paired once**: it connects by itself at power-up, and stays paired through updates and backups (only **Forget**
  or **Factory Reset** unpairs it). An adapter that isn't there stops being looked for after about a minute.
- **11 and 29-bit CAN cars**, **VIN**, every standard PID, **UDS to any module** (gearbox, AWD ...), the car's CAN
  broadcast, VW **TP2.0** and VAG K-line blocks through the adapter.
- **Fast**: the page on the screen gets every turn; values from a module are asked three at a time, and the first
  read of each module probes how fast it can go (kept per car, **Probe Speed Again** on My Car > OBD Adapter).
- **Bench tests** (Diagnostics > Adapter Fault Codes and Tests) try a new adapter's paths.

| Through an adapter | Yes | No (needs the gauge's own wiring) |
|---|---|---|
| | OBD-II PIDs, VIN, UDS, fault codes, KWP2000 engine blocks, TP2.0 (with raw CAN), MED9.1 logging, PQ night dimming | **KWP1281** (Mk4 blocks, cluster oil level), the ME7 logger on an unpatched ECU, the ME7 flash read, throttle body adaptation |

### Scan My Car

One button (on My Car, and part of First Boot) asks the car what it can show, so nobody needs to know about PIDs,
DIDs or measuring blocks. Ignition on.

1. It finds the **way in** (CAN, the adapter, or the K-line) and the car from its **VIN**.
2. It finds the **modules fitted** and identifies each (part number, software). It asks every diagnostic address
   whether anything is there, so it finds modules of any make, even ones the value library doesn't list. Engine and
   gearbox are ticked; tick any others.
3. It **deep-scans** the ticked ones: the OBD PIDs each answers, and the module's own values from the **value
   library**: over 54,000 values for 21 maker groups on the gauge (VW group, BMW, Mercedes, Stellantis, Honda, Toyota,
   Ford, Nissan, Hyundai / Kia and more), with 20 more makes as packs you upload in Diagnostics > DID Library. Older VWs are
   read over TP2.0 or the K-line; older cars of any make over **OBD-II on the K-line**.

No VIN from the car? It asks **which make it is**. The list of modules shows as it goes, and **Stop** ends it.

**Wired to the powertrain CAN** (1.4.4): the engine, gearbox, ABS and the other modules on that bus are scanned and
read straight over the gauge's CAN wire, no adapter needed, even when the engine doesn't answer OBD there. Modules
behind the gateway (the body computer) can't be reached from the powertrain bus: with an OBD adapter also set up,
the scan asks it for those, and their values go through the adapter while the rest stay on the wire. The car's VIN
(and so its make and value library) is read from whichever module on the wire gives it, any make (1.4.5).

Then **Add to Gauge** beside any value, **Fill the gauges from this scan**, or **Suggested Gauges and Triggers** (the
same starter set First Boot makes). The result is the **Car** source on every page. The screen shows **SCANNING**, then
**SCANNED** and the count.

<p align="center">
  <img src="images/ui-carscan-suggest.png" alt="Scan My Car's Suggested Gauges and Triggers from the scan" width="240">
  &nbsp;
  <img src="images/ui-gauges-car.png" alt="Gauges: gauge 1 on All (My Car) showing oil temperature" width="240">
</p>

**Scan Tool** on the gauge's menu (or **Enable Other Scanners** in Settings > Device) stops every gauge in the row asking
the car anything until you resume it or it restarts, so another scan tool can have it.

### CAN

Classic CAN, 500 kbps (125 / 250 / 1000 too), listen-only unless a profile asks.

- **Profiles**: **VAG PQ** (rpm, pedal, coolant, intake, boost, speed, fuel litres, gear, oil temperature and
  pressure warning), **VAG MQB**, **VAG MLB** (Audi C7 / D4 / Q5 8R with the ZF 8HP), **OBD-II** (asks, up to six PIDs a
  request, alongside a profile too) and **MaxxECU**. OpenHaldex (0x6B0) is always decoded.
- **Any DBC**: 108 opendbc DBCs on the gauge (VW / Audi translated to English), ranked against the IDs on the bus to
  identify the car, or your own `.dbc` converted in the browser. **Three at once**, and they can feed the gauge's own
  values: included for **EMU Black, MaxxECU, Link, Haltech, Holley EFI and Megasquirt**. A `.dbc` you upload feeds
  them too when it carries the gauge's `GaugeKey` attributes (as the included ones do).
- **Holley EFI** (HP, Dominator, Terminator X): Holley's own CAN stream or its Racepak output, at 1000 kbps. Holley puts
  the ECU's serial number in every CAN ID; the gauge takes it out (the DBC's `GaugeIdMask`), so it finds any Holley by
  itself. Oil temperature, EGT and ethanol are inputs the tuner adds, so pick them by hand (Source CAN, InputN).
  Details: [docs/Holley_CAN.md](docs/Holley_CAN.md).
- **Megasquirt** (MS3 / MS3Pro, MS2/Extra 3.4 or newer), at 500 kbps: the Simplified Dash broadcast (0x5E8-0x5EC)
  or MS3's Real-time Data Broadcast (from 0x5F0; if its base was moved in TunerStudio, set the slot's Base ID). Turn
  the broadcast on in TunerStudio first. Megasquirt sends temperatures in F and AFR rather than lambda; the gauge
  converts them (lambda = AFR / 14.7, petrol). Boost uses the Megasquirt's own baro when its DBC sends it. Older MS2
  firmware with no broadcast (it only answers requests) and MS1 aren't supported. Details:
  [docs/Megasquirt_CAN.md](docs/Megasquirt_CAN.md).
- **Termination Auto** switches the 120 Ω on only when nothing else terminates the bus. The gauge wakes a sleepy
  gateway and recovers from bus-off by itself.

### K-line

An L9637D on OBD pin 7.

- **KWP1281 and KWP2000** VAG measuring blocks: every value with its unit, straight from the module. Browse any
  module on the screen or in the web UI. Field names and specs show when a label pack is on the gauge; none comes
  with it (make one from label files you already have with `tools/labels/lbl_tool.py`, which says how to upload it).
- **OBD-II on the K-line** (ISO 9141-2, KWP2000) for any make, about 7-15 answers a second, VIN included.
- **Fault codes** in plain words for many makes. Subaru SSM2, Rover MEMS 2J and MEMS 1.9 show live values only for now.
- **ME7 logger**: tick the variables, over the K-line, or over CAN or an OBD adapter with an ECU patch: about 34 samples a second, or about 50 with **Fast** (a tiny routine in the ECU's
  RAM, never the flash). 18 maps come with the gauge, and it picks yours by the ECU's part number and
  software version: 1.8T **06A906032** HJ, HN, LP, MJ, QN, RP, TL, **1ML906032**, **8E0909518**, **8L0906018M**, **8N0906018** BH, CB, J, and
  the R32's **022906032CP**. For others upload the `.ecu` from ME7Info.
- **ME7 flash read**: a read-only 1 MB dump to a `.bin`. Nothing is ever written.

### Engine ECU

**My Car > Engine ECU** holds the ME7, MED9.1 and EDC loggers, one button each. It opens on the one your car has and
lists every value of the ECU, the ticked ones first. The same values are on the Gauges page under **All (My Car)**.

**MED9.1** is fast engine logging for Bosch MED9.1 ECUs (VW group 2.0 / 1.8 TFSI, about
2004-2010: Golf GTI / R Mk5, A3 8P, Leon / Octavia 2, TT 8J), on the gauge's CAN or through an OBD adapter. Like the
ME7 logger it reads the ECU's own RAM values by address, so one request brings back about 20 values at once: many times
faster than measuring blocks. Through a Bluetooth adapter it's about 5 reads a second (tried on a Golf Mk5 2.0 TFSI).
Nothing is written to the ECU.

- **Check My ECU**: finds the engine, reads its exact software from the ECU itself, picks the map for it, compares the
  logger's rpm and coolant with the ECU's own block 001 and tries three link speeds, then keeps the fastest. Copy the
  result to send if something fails. Scan My Car and First Boot point here when they find a MED9.1.
- Tick the values to log (English names for the common ones: boost, load, timing, knock retard per cylinder,
  lambda ...); they show on gauge pages under Source **Diagnostics**, and in a CSV under `/logs`.
- Maps come with the gauge for **8P0907115** (D915A_41W200), **1K0907115J** (D915A_N43J003) and **1K0907115T**
  (D915A_44B303), each with about 80 of the most useful values. Others are made from the ECU's read with
  `tools/med9/med9_varmap.py` and uploaded (My Car > Engine ECU > **Add a Map File**).
- **ME7.x** cars log over the K-line: switch it on, check the map and tick the values.
- **Bosch EDC diesels** (1.7.40, **not tried on an ECU yet**): the same idea for VW group TDIs. **EDC15** is read over the
  K-line, **EDC16** and **EDC17** over the gauge's own CAN. Each software version needs its own map. Maps come with the gauge
  for **038906012FK** (3357), **038906019HK** (1492) and **038906019NJ** (7331), and the gauge picks one by asking the ECU.
  Any other EDC15 map is made from the ECU's own 512 KB read; an EDC16 or EDC17 needs its A2L file. Keep to 10 values on an
  EDC15: more are read one by one. See [docs/edclogger.md](docs/edclogger.md).

### Diagnostics (UDS / TP2.0)

**Diagnostics > Module Values** reads up to **32 measuring values** from any modules, any make: **UDS** on modern
modules, **KWP2000 over TP2.0** on VW PQ-era ones, over the CAN or the adapter. Any request / answer ID (11 or 29-bit,
BMW extended addressing), any run of bits, scale and offset; and the **DID Library** to search and **Add**. Scan My
Car fills these slots for you. **Turbo** packs values into one request and reads them back to back.

**DID Scan** (on Diagnostics too) asks the module for every data number in a range and logs each one it answers. Then it
watches them while you work a switch, so you can see which value follows it (for example the headlights). It works
over the CAN wire or the adapter, on any make. Read only.

### OpenHaldex

can2gauge started as the OpenHaldex companion display.

- Lock target and actual, mode and more over **CAN** or **WiFi** (OpenHaldex broadcasts it with no pairing).
- **Swipe** the Haldex screen to change mode. **Tap** a Haldex page for its quick settings: the **generation** (Set),
  **Learn**, **Standalone** and **Use CAN** (two taps each, car stopped), and which OpenHaldex is linked.

<p align="center">
  <img src="images/glass-hdxquick.png" alt="Haldex quick settings: Generation 1, Learn, Linked: OpenHaldex-C6, Standalone and Use CAN" width="280">
</p>

### Gearbox

DSG and **ZF 8HP** (Audi / VW and BMW): selector and gear from the CAN broadcast (PQ, MQB, MLB), plus lock-up, input
speed and slip on MQB / MLB. Diagnostic reads (UDS or TP2.0, CAN or adapter) for gear, oil temperature and selector;
Scan My Car sets them up for a VW gearbox or a BMW EGS it finds. On a BMW F-series (8HP) the gear number is read
straight from the gearbox (1.2.17: 22 DA2E, reverse included); P, N and D can't be told apart from it yet.

**MaxxECU 8HP** (1.2.18, My Car > CAN > MaxxECU 8HP): the GEAR page shows the drive mode (Street / Sport / Track / Drag)
and P R N D M from two MaxxECU user channels, and a **tap on the GEAR page changes the drive mode**: the gauge sends
the next mode (1, 3, 5, 10) on a CAN ID you pick, for MaxxECU's CAN Inputs > Transmission Drivemode, or a 1 per tap
for a counter in MaxxECU. Setup steps on the page and in [docs/8HP_research.md](docs/8HP_research.md) section 8.5.

**Tyre pressures** (1.3.0, My Car > Tyre Sensors): aftermarket Bluetooth tyre sensors (valve caps or in-tyre) - the "TPMS1_" /
ZEEPIN / TP630 kind and the SYTPMS "BR" kind. Switch it on, pick each sensor's wheel, and Add Tyre Pressure Gauge makes
a Quad page (front left / right on top, rear below) with the tyre-lamp icons; temperatures too. Pressures follow the
Units setting, a trigger can warn of a low tyre, and one gauge with the sensors feeds the whole chain. Reading a car's
own tyre system: [docs/TPMS_OEM.md](docs/TPMS_OEM.md). 1.3.1: on a VW group car with factory tyre sensors (module 65),
Scan My Car > Tyre Pressures makes the same gauge from the car's own module, each wheel read from the car.

### OEM Oil

Mk4-era VAG cars with the **G266** sender: oil temperature from the CAN, or temperature **and level** from the cluster
over the K-line, on the **Oil (PQ)** page.

### adc2can and usb2ip

- **adc2can**: up to two boards, 16 × 0-5 V sensors, over the CAN or WiFi. Each sensor's scaling and dial range come
  from the adc2can and can be edited from the gauge's My Car > adc2can page.
- **usb2ip**: Forbes Automotive's wireless USB bridge for an **Ignitron, MaxxECU, Link (G4X / G5), Haltech (Elite /
  Nexus)** or **ECUMaster EMU PRO**. The everyday values fill the gauge's own, and **every channel** can go on a page
  (Source = ECU). From 1.7.1 (with usb2ip 2.2) the gauge wakes the usb2ip itself: while the ignition is on it asks
  for data every 2 s, and the usb2ip powers the ECU and starts reading it with no phone connected.
  From 1.7.35 (with usb2ip 2.3) the gauge fetches the ECU's whole channel list once (names, units, scaling), so any
  channel can be searched and added to a page, and usb2ip then sends only the channels your pages show. When a usb2ip
  update changes the list, the gauge fetches it again by itself. **Update both**: with usb2ip 2.3, a gauge before 1.7.35
  shows an Ignitron's everyday values but not its single channels.

### Daisy Chain

One gauge reads the car (the one with the OBD adapter, or the most to read) and shares every value over CAN or WiFi;
the rest show them and follow its ignition, night dimming and, if you like, its page. Shared settings (ignition, shutdown, screensaver, theme, font, brightness, units,
boot logo) match on every gauge. Each gauge's own pages can be [chosen from any gauge](#choosing-what-each-gauge-shows).

<p align="center">
  <img src="images/glass-number.png" alt="The gauge's number in the row, 2, big on its screen with its name and role" width="260">
  &nbsp;
  <img src="images/ui-chain.png" alt="Daisy Chain: each gauge's number and role" width="240">
</p>

---

## Hardware

A standard 52 mm gauge: a Ø51.8 body, a Ø76 head carrying the touch screen under a snap-on Ø79.2 bezel, a rear cap
with a window per plug, and a U-bracket. Housing files and notes: [Enclosures/](Enclosures/README_CT.md).

![Exploded view: U-bracket, M2 screws, rear cap, PCB, head and body, the 2.1-inch touch screen and the snap-on bezel](images/unit-exploded.png)

A Ø48 mm, 4-layer board sits behind the screen.

| Block | Parts | Notes |
|---|---|---|
| MCU | ESP32-S3-WROOM-1-**N16R8** (16 MB flash, 8 MB PSRAM), USB-C, BOOT / RESET | Arduino and LVGL 9 |
| Display | Saef SFTO210XC-7478A-CT, 2.1" 480 × 480 IPS, ST7701S | CST826 capacitive touch |
| 12 V in | Pass-through plugs, input PTC, SMF24CA TVS, SS54 | Power and CAN arrive together on either plug |
| 5 V / 3V3 | TPS62933 buck, CH213K OR-ing with USB, AMS1117-3.3 | Runs from USB on the bench |
| Backlight | AL8860 constant-current **from 12 V** | Stays dark on USB power alone |
| CAN | TCAN1044V, PESD2CAN, switched 120 Ω | Classic CAN only |
| K-line | L9637D, tester pull-up | Fast enough for ME7 at 56000 baud |
| Output | DRV8876 half-bridge | High- **or** low-side, 1.5 A limit, protected |
| Dash lights | Peak detector | 12 V, dimmed 12 V or 58d PWM |
| I/O expander | TCA9554 | LCD and touch reset, termination, output, dash-light and fault inputs |

The same firmware also runs on the **Waveshare ESP32-S3-Touch-LCD-2.1** development board.

<details>
<summary>ESP32-S3 pin map</summary>

| Group | Signal | GPIO |
|---|---|---|
| LCD RGB | DATA0-15 (B1-5, G0-5, R1-5) | 42, 45, 48, 47, 21 · 14, 13, 12, 11, 10, 9 · 46, 3, 8, 18, 17 |
| LCD timing | HSYNC / VSYNC / DE / PCLK | 38 / 39 / 40 / 41 |
| LCD init (3-wire SPI) | SCK / SDA | 2 / 1 |
| Backlight | AL8860 CTRL | 6 |
| I2C | SDA / SCL (TCA9554 0x20, touch 0x15) | 15 / 7 |
| Touch | INT | 16 |
| CAN | TX / RX | 4 / 5 |
| K-line | TX / RX | 44 / 43 |
| USB | D- / D+ | 19 / 20 |
| Boot | BOOT button | 0 |

| TCA9554 port | P0 | P1 | P2 | P3 | P4 / P5 | P6 (in) | P7 (in) |
|---|---|---|---|---|---|---|---|
| Signal | LCD_RST | TP_RST | LCD_CS | CAN_TERM_EN (low = 120 Ω in) | DRV8876 IN1 / IN2 | Dash lights | Output fault |
</details>

<details>
<summary>The board and schematic</summary>

![The routed can2gauge V3.4 board (silkscreen can2gauge V1.0)](images/pcb-top.png)

![can2gauge V3.4 schematic](images/pcb-schematic.png)

The EasyEDA Pro project and the BOM are in [PCB/](PCB/).
</details>

---

## Still Being Tested

Written but not yet proven on a car or the bench:

- **Build Your Own, scenes and mascots** (1.7.16): eight pages, a scene and a mascot have run together on the bench over
  USB, the right way up and turned. Still to try: over WiFi, and in a car.
- **ME7 logging through the Bluetooth adapter's K-line** (1.7.41): run on one bench ME7.5 (06A906032HJ), about 2 samples a second
  for 11 values. Not in a car yet. Needs an adapter that can do K-line (Vgate iCar Pro).
- **Your Engine card** (1.7.41), on Scan My Car and First Boot: only tried in the simulator.
- **ME7 flash read** (1.7.14): partly rewritten, not yet run on an ECU since.
- **Waking usb2ip** (1.7.1 with usb2ip 2.2): the gauge's wake-up call, usb2ip powering the ECU and launching its read
  with no phone connected, and the idle shutdown after the ignition goes off.
- **Tap to change** (1.7.1): the tap zones on each layout, the OBD list filtered by the car's PIDs, and the save.
- **Choosing each gauge's pages from one gauge** (1.7.2): First Boot's Choose What Each Gauge Shows and the Gauges
  page's Gauges Shown On, with two or more real gauges.
- **Change Value** (every source from 1.8.0): run on the bench over CAN and K-line, not yet in a car. **Gauge 1, 2, 3** names in a real chain.
- **BMW E-series CAN profile, finding a BMW engine on K-line, and the K-line retries** (1.8.0): tested against simulated ECUs only,
  not on a gauge or a car.
- **The nine web pages** (1.8.0): run on the bench gauge, not yet in a car.
- **Devices on the round screen** (1.7.2): the list, pairing an OBD adapter, and accepting a chain update with a tap.
- **Find the Speed** (1.7.2): on a real CAN bus at each of the four speeds.
- **Dash lights through an OBD adapter** (1.7.2): whether each adapter is quick enough to keep it switched on.
- **BMW engine values** (1.7.2): the engine asked the same way as the gearbox, on the F15.
- **Scan My Car's start commands, longer waits and wider module search** (1.7.2): on any car, above all an older Nissan,
  Mitsubishi, Renault or Mercedes for the start commands.
- **Bosch EDC diesel logging** (1.7.40): all of it, on any ECU. EDC15 has only run against three ECU files in an emulator;
  EDC16 and EDC17 only against made-up ECUs.
- **Bosch MED9.1 fast logging** (1.7.1): through an OBD adapter it has run on a Golf Mk5 (1K0907115T). Still to try:
  the gauge's own CAN wire, the 1K0907115J and 8P0907115 maps on their cars, and some 1K0907115T values (the knock
  retard per cylinder).
- **Updates over a phone hotspot** (1.7.0): the whole route is untested: iPhone and Android hotspots (and WPA3-only
  ones), an iPhone hotspot holding past 90 s, the screen during a background download, and the daisy chain while the
  gauge's WiFi changes channel.
- **1.2.x**: Tap to Number, the Sprite boot logo's hello wave, per-page peak markers, and settings saving on gauges
  updated by USB from the old layout.
- **Reading speed** (1.1.3): the module speed probe and grouped reads on cars other than the 2025 Tiguan.
- **Night dimming from the headlights** on a car whose body computer answers.
- **Night dimming through an OBD adapter** on PQ VWs other than the Golf Mk5 it was tried on.
- **Night dimming from the car's CAN dimmer** (1.7.0): PQ Kombi_2 byte 6 with the lights on and the wheel at the bottom
  (it must stay above 0), and MQB / MLB Dimmung_01 on a real car (which byte follows the wheel, and whether the frame
  reaches the gauge's CAN). In a chain, whether every gauge changes at the same moment (the agreed moment, 60 ms after the master decides).
- **Scan My Car** on a PQ-era VW (TP2.0), a Mk4 (K-line) and non-VW cars, and the maker value lists by make.
- **usb2ip** with Link, Haltech and EMU PRO (EMU PRO channel names unconfirmed).
- **MaxxECU 8HP drive mode** (1.2.18): the user channels' scaling and the MTune CAN input set-up on a real MaxxECU.
- **Car's tyre module** (1.3.1): checked against recorded answers from Audi and Porsche cars, not yet on a VW-badged
  car or a 2025-on car (Tyre Sensors > Copy Report).
- **Bluetooth tyre sensors** (1.3.0): written from other people's decodes, not yet tried with real sensors; also
  how the quiet listen affects the OBD adapter's speed (OBD page passes a second with tyres on and off).
- **Holley EFI** (1.2.16): both streams were checked against captures from a running Holley, not yet on a gauge; the
  native stream is ~6,700 frames/s at 1 Mbit (`/api/status` can.rxMissed should stay 0).
- **Megasquirt**: both broadcasts are written from Megasquirt's documents, not yet seen from a real ECU or on a gauge
  (temperatures F x10, speed m/s x10, the frame lengths, and that the CAN page finds it by itself at 0x5E8 / 0x5F0).
- **ZF 8HP** on a BMW X5 F15 through the adapter (the 1.2.17 gear read, and what P / N send) and on an Audi / VW MLB car.
- **K-line**: the ME7 Fast logger on more ECUs, the flash read on an unmodified ECU, the cluster oil level on a G266
  car, and OBD-II over the K-line on other makes.
- **Choosing the reading gauge** (1.4.2): a gauge added later staying a follower, and the same gauge reading the car
  after every power-up.
- **Powertrain CAN scanning** (1.4.4): the diagnostics sweep as the way in, and the CAN wire + adapter split per
  module. **Straighten's two taps** (1.4.4) on the screen.
- **Gauge Found** (1.4.0): a new gauge copying a set-up one, Copy & Update in both directions (the new gauge newer,
  and older), and a copy carried on after the new gauge's restart.
- **Daisy chain** across three gauges: shared settings, the row wave, and Update All Gauges with a power cut half way.
- **Drag timer** against a GPS timer, and the **Nav link** on a real phone and route.
- **Asleep current** on a permanent feed.

---

## Credits and Licences

can2gauge's own code is under the **PolyForm Noncommercial Licence** ([LICENSE.md](LICENSE.md)): free to use, change and
share, but not to sell. For commercial use, ask Forbes Automotive.

- **opendbc** (comma.ai, MIT): the DBC library.
- **OBDb** ([github.com/OBDb](https://github.com/OBDb), CC BY-SA 4.0): the DID library, shared under the same licence.
- **OBDex** ([github.com/foerbsnavi/OBDex](https://github.com/foerbsnavi/OBDex), CC0): the fault code descriptions.
- **Waveshare ESP32-S3-Touch-LCD-2.1** (MIT): the ST7701S start-up sequence and display pin map the board started from.
- **EliasTuning MED9RamReader** and **Cakku ecu_azx** (MIT): the MED9.1 logging requests (10 89, 2C F0, 21 F0)
  seen working elsewhere, checked against the ECU's code before use; no code taken.
- **vagflasher** ([github.com/engcolombo/vagflasher](https://github.com/engcolombo/vagflasher), MIT, dspl1236): the two
  sums in the ME7 flash read. Thanks to **NefMoto** for the community's work on ME7.
- **EDC diesel logging**: facts from Bosch's EDC15 function descriptions, **moffa13**'s VAGEDC15Logger and
  VAGEDC15LoggerPatcher (GPL-3), **MTajik**'s McMess notes and **motorlogik**; no code taken.
- Every other project whose work helped the K-line profiles is listed in [THIRD_PARTY.md](THIRD_PARTY.md).
- **LVGL**, **NimBLE-Arduino**, **ESPAsyncWebServer / AsyncTCP** (mathieucarbou) and **ArduinoJson**.
- **uPlot** (Leon Sorokin, MIT): the Log page's graphs.
- **Espressif esp-bsp / esp_lvgl_port** (Apache-2.0): the ESP32-S3 SIMD blend routines.
- **MaxxECU**: its published "Default CAN output" specification.
- **Holley**: its published "EFI 1st Party CAN Communications Protocol" and DBC channel list; the Racepak-mode layout
  from AiM's and AEM's Holley guides. Captures from a running Holley: **AutoDashBackEnd** (Michael Mathews, MIT); the
  Holley files gathered by **holley-efi-parser** (HackingLZ, MIT).
- **Megasquirt**: its published CAN documents (the Simplified Dash broadcast and the MS3 Real-time Data Broadcast).
- **Kile Thomson at Rokketek** (RokketGauge): the Simos 18 values, their scaling and how fast the engine can be asked.
- The gauge fonts are free (SIL OFL) look-alikes; the makers' names describe the style only.
- Thanks to **Garage Tinkering's Ultimate Gauge Board** for the inspiration.

## Disclaimer

Forbes Automotive accepts no responsibility for any incidents arising from the use of this gauge. It reads, and in a
few places requests, data on the car's diagnostic buses. IDs, scalings and protocols vary by vehicle, so check them
against your own car before relying on any value, trigger or output, and never run diagnostics while driving.
