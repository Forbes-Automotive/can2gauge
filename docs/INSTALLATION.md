# can2gauge: Installation & Assembly Manual

The can2gauge is a 52 mm round digital gauge with a 2.1" touch screen. Give it 12 V and a way to read the car (a Bluetooth OBD adapter, the car's CAN bus or the K-line) and it finds the car and sets itself up from your phone. This manual takes you from the box to a working gauge: what you need, the plugs on the back and every pin, wiring into the car, fitting it in a 52 mm hole or pod, more than one gauge, and First Boot.

It covers the **V3.4 board** (marked "can2gauge V1.0" on the silkscreen) with firmware **1.2.14**.

<!-- github-only -->
> [!TIP]
> A print-ready copy of this manual is in this folder: **[can2gauge-Installation-Manual.pdf](can2gauge-Installation-Manual.pdf)**. The full product README, with every page style, setting and data source explained, is [here](../README.md).
<!-- /github-only -->

## Contents

<!-- toc -->
- [Before You Start](#before-you-start)
  - [What's in the Box](#whats-in-the-box)
  - [What You'll Need](#what-youll-need)
  - [Tools You'll Need](#tools-youll-need)
  - [Choose How It Reads the Car](#choose-how-it-reads-the-car)
  - [The Order of Work](#the-order-of-work)
- [How It Goes Together](#how-it-goes-together)
- [Plugs & Pins](#plugs--pins)
  - [Bus Plugs (4-pin)](#bus-plugs-4-pin)
  - [CAN Termination](#can-termination)
  - [Output Plug (3-pin)](#output-plug-3-pin)
  - [Leads and Plugs](#leads-and-plugs)
- [Wiring It In](#wiring-it-in)
  - [Good Practice](#good-practice)
  - [Connections](#connections)
  - [OBD Port Reference](#obd-port-reference)
  - [Power: Switched or Permanent](#power-switched-or-permanent)
  - [More Than One Gauge](#more-than-one-gauge)
- [Fitting the Gauge](#fitting-the-gauge)
- [First Power-Up & Setup](#first-power-up--setup)
  - [First Boot](#first-boot)
  - [The Web UI](#the-web-ui)
  - [Alerts and the Output](#alerts-and-the-output)
- [Final Checks](#final-checks)
- [Firmware Updates](#firmware-updates)
  - [Updating Over Your Phone's Hotspot](#updating-over-your-phones-hotspot)
- [Troubleshooting](#troubleshooting)
- [Specifications](#specifications)
- [Support](#support)
- [Disclaimer](#disclaimer)
<!-- /toc -->

## Before You Start

### What's in the Box

| Part | Notes |
|---|---|
| The gauge | Assembled, ready to fit |
| U-bracket and two M3 screws | Clamps the gauge into the hole from behind |
| 4-pin bus lead | JST PA 4-pin: 12 V and ground, plus CAN-H / CAN-L if you use the CAN bus |
| 3-pin output lead | JST PA 3-pin, only needed for the output, K-line or dash-light wire |

### What You'll Need

| Part | Notes |
|---|---|
| A 52 mm hole or pod | A-pillar, vent or DIN pods made for 52 mm gauges |
| One way to read the car | A Bluetooth LE OBD adapter, the car's CAN bus, or the K-line. See [Choose how it reads the car](#choose-how-it-reads-the-car) |
| Wire, a fuse and fuse holder | To extend the leads and take a fused 12 V feed |

### Tools You'll Need

- JST PA crimp tool (or a fine open-barrel crimper), only if you make up extra leads
- Wire strippers, solder or good crimp splices, heat-shrink, cable ties
- A multimeter (to find 12 V and check the feed before you plug in)
- A phone with WiFi, for First Boot

### Choose How It Reads the Car

| Way in | Wiring | Good for |
|---|---|---|
| **Bluetooth OBD adapter** (most people) | None: the adapter plugs into the OBD port. The gauge only needs 12 V and ground | Any car with OBD-II. It must be a **Bluetooth LE** ("iPhone compatible") adapter: see [Specifications](#specifications) |
| **CAN bus** | CAN-H and CAN-L on the 4-pin plug | The fastest values and the car's own broadcast: VW / Audi PQ, MQB and MLB |
| **K-line** | One wire, J_OUT pin 2, to OBD pin 7 | Older VWs (Mk4 era), the ME7 logger, OBD-II on older cars |

You can use more than one: First Boot looks for all of them.

### The Order of Work

1. Wire the supplied 4-pin lead into the car (and the 3-pin lead if you need it).
2. Run the wiring to where the gauge will sit, and check it with a meter.
3. Plug in and fit the gauge.
4. Ignition on, then set it up from your phone with First Boot.

## How It Goes Together

![can2gauge exploded view: U-bracket, M2 screws, rear cap, PCB, head and body, the 2.1-inch touch screen and the snap-on bezel](../images/unit-exploded.png)

The gauge comes assembled. From the back to the front:

- **The U-bracket** clamps the gauge into the hole from behind. It fixes to two **M3 inserts** in the rear cap.
- **The rear cap** has a window for each plug, the USB-C port and the pin holes for BOOT and RESET. Three **M2 × 14 screws** hold it to the head.
- **The board** (Ø48 mm) carries everything: the ESP32-S3, the power supply, CAN, K-line and the output. The plugs face out through the rear cap.
- **The head and body**: the Ø51.8 mm body goes through a standard 52 mm hole; the head holds the screen.
- **The 2.1" 480 × 480 touch screen**, under a snap-on bezel.

You don't need to open the gauge to fit it.

<p align="center"><img src="../images/unit-rear.png" width="560" alt="The back of the gauge: J_BUS1, J_BUS2 and J_OUT through their windows, USB-C, BOOT and RESET pin holes, power LED, three M2 screws and the two M3 bracket inserts"></p>

## Plugs & Pins

The back of the gauge has three latching **JST PA (2.0 mm pitch)** plugs: two 4-pin **bus** plugs and a 3-pin **output** plug.

### Bus Plugs (4-pin)

![Bus plug, JST PA 4-pin: 1 +12 V, 2 ground, 3 CAN-H, 4 CAN-L](../images/manual/plug-bus.svg)

| Pin | Signal | Suggested colour | Connect to |
|---|---|---|---|
| 1 | +12 V | Red | 12 V, fused: switched (ignition) or permanent, see [Power](#power-switched-or-permanent) |
| 2 | Ground | Black | Chassis ground |
| 3 | CAN-H | Orange | The car's CAN-H, or the next gauge in the chain |
| 4 | CAN-L | Blue | The car's CAN-L, or the next gauge in the chain |

**J_BUS1 and J_BUS2 are the same**, wired straight through: either can take the car, and the other carries on to the next gauge (or an adc2can). With a Bluetooth adapter, pins 1 and 2 are all you need.

### CAN Termination

The 120 Ω terminator is a setting (**My Car > CAN**), not a jumper:

| Setting | Use it when |
|---|---|
| **Auto** (standard) | Almost always. At power-up the gauge listens: if it hears CAN frames, the bus is already terminated and it stays off. Gauges on their own (bench) switch one terminator on between them |
| **Off** | A gauge in the middle of a chain |
| **On** | The last gauge on a chain with nothing else terminating it |

In a car, the car's wiring already has its terminators: leave it on Auto or Off.

### Output Plug (3-pin)

![Output plug, JST PA 3-pin: 1 output, 2 K-line, 3 dash lights](../images/manual/plug-out.svg)

| Pin | Signal | Suggested colour | Connect to |
|---|---|---|---|
| 1 | Output | Green | A lamp, buzzer or relay coil, switched by a [trigger](#alerts-and-the-output). High-side (switches 12 V) **or** low-side (switches to ground), set in the web UI. Up to **1.5 A** |
| 2 | K-line | Purple | OBD port pin 7. The pull-up is on the board |
| 3 | Dash lights | Yellow | The dash-light feed: VAG 58d (PWM or dimmed 12 V) or 58 |

Every pin on this plug is optional. Leave the plug out if you don't use any of them.

### Leads and Plugs

The leads plug into the gauge through small **JST PA (2.0 mm)** connectors. They latch, and they're polarised, so they only fit one way round: line the plug up with the window in the rear cap and push it fully home until the latch clicks.

- **Go by the pin number,** not the wire colour. Colours in this manual are a suggestion; check any lead with a meter before you plug it in.
- **Making extra leads:** the mating housings are JST **PAP-04V-S** (4-pin) and **PAP-03V-S** (3-pin) with SPHD crimp contacts.
- **Need a longer lead?** Extend it in the middle of the wire: solder and heat-shrink each joint, staggering the joints so they don't sit side by side.
- **Unplugging:** press the latch and ease the plug out by its body, not the wires.

## Wiring It In

### Good Practice

<!-- shared:wiring-practice -->
- **Disconnect the battery** before you cut into or splice any wiring, and reconnect it last.
- **Fuse the feed.** Take power through a fuse (a 3 A fuse is plenty) as close as possible to where you tap into the supply.
- **Use the right supply.** The can2gauge is simplest on **ignition-switched 12 V** (live only with the ignition on). It can also run from a permanent feed: see [Power: switched or permanent](#power-switched-or-permanent).
- **Good grounds.** Use a clean, bare-metal chassis point or the car's own ground at the cluster / ECU. A poor ground is the most common cause of odd readings.
- **Splice properly.** Solder and heat-shrink, or use good-quality crimp splices. Avoid scotch-locks / T-taps: they work loose.
- **Route it safely.** Keep the loom away from ignition HT leads, coils, hot or moving parts, and tie it to existing looms. Use grommets wherever it passes through metal.
- **CAN wires.** Where there are CAN High / CAN Low wires, keep them twisted together as a pair all the way.
<!-- /shared:wiring-practice -->

### Connections

Only power and ground are needed. Add the rest for what you want.

1. **Ground** (bus plug pin 2) to a good chassis ground.
2. **+12 V** (bus plug pin 1) to a fused 12 V feed: ignition-switched is simplest.
3. **CAN** (bus plug pins 3 and 4), if you use it: to the OBD port's pins 6 (CAN-H) and 14 (CAN-L), or to the drivetrain CAN at the gateway for the most data. Keep the pair twisted.
4. **K-line** (output plug pin 2), if you use it: to OBD pin 7.
5. **Dash lights** (output plug pin 3), if you want night dimming from the lights: to the dash-light feed (VAG 58d, or 58). No wire? On a VW PQ, MQB or Audi MLB car with the gauge on the CAN wire, pick **Dim the screen > From the car's CAN dimmer**: it dims with the lights and follows the dimmer wheel. Otherwise the gauge can dim from the car's headlights, found by Scan My Car on VW group cars.
6. **Output** (output plug pin 1), if you want it: to the lamp, buzzer or relay, up to 1.5 A. Use a relay for anything bigger: in high-side mode the load's current goes through the gauge's own input fuse.

### OBD Port Reference

The standard OBD-II port (under the dash), seen from the front:

| OBD pin | Signal | To the gauge |
|---|---|---|
| 4 | Chassis ground | Bus plug pin 2 (or any good ground) |
| 6 | CAN-H | Bus plug pin 3 |
| 7 | K-line | Output plug pin 2 |
| 14 | CAN-L | Bus plug pin 4 |
| 16 | +12 V, **permanent** (live with the ignition off) | Bus plug pin 1 only if you set the gauge up for a permanent feed |

> [!NOTE]
> With a Bluetooth OBD adapter in the port you don't need any of these: just 12 V and ground to the gauge.

### Power: Switched or Permanent

- **Switched feed** (simplest): the gauge is on with the ignition. First Boot sets it up this way.
- **Permanent feed**: the gauge needs to know when the ignition is on. In **Settings > Power & Wiring > Ignition**, pick where it comes from: **CAN (terminal 15)** (VAG PQ, VAG MQB, a custom bit, or any bus traffic), the **dash-light input** wired to an ignition feed, or **another gauge in the chain**. At ignition off it fades the screen and goes to standby, then deep-sleeps after 10 minutes.

> [!WARNING]
> Asleep on a permanent feed, the gauge still draws a few mA. Check before you leave the car standing for weeks.

### More Than One Gauge

![Tap to Number: Set Numbers on the Daisy Chain screen, the ? card, the first gauge numbered 1, then the row's numbers](../images/glass-numbering.png)

1. Run the harness from the car to the first gauge's **J_BUS1**.
2. From its **J_BUS2**, run a 4-pin lead to the next gauge's J_BUS1, and so on.
3. Leave termination on **Auto** on every gauge (or switch it **On** at the last gauge only).
4. Set up any one gauge with First Boot, then press **Set Up the Other Gauges the Same** (the gauges need the same firmware first: Daisy Chain > **Update All Gauges**).
5. Number them: menu > Daisy Chain > **Set Numbers** puts a **?** on every gauge. Tap them left to right.

Gauges also link over WiFi with no chain wire at all: one gauge reads the car and the rest follow. An **adc2can** for extra sensors joins the chain the same way, on J_BUS2 of the last gauge.

## Fitting the Gauge

1. **Wire and check the leads first.** With the ignition on, check 12 V on pin 1 and ground on pin 2 with a meter before you plug into the gauge.
2. **Feed the leads through** the 52 mm hole or pod from behind.
3. **Plug in** the 4-pin lead (J_BUS1) and, if used, the 3-pin lead (J_OUT) through their windows in the rear cap. Push each fully home until it latches.
4. **Push the gauge into the hole** from the front, until the head sits against the panel. Line the screen up the way you want it to read.
5. **Fit the U-bracket** over the back of the gauge and tighten its two M3 screws into the inserts in the rear cap, evenly, until the gauge is held firmly. Don't over-tighten.
6. **Tidy the leads** behind the panel with cable ties, so nothing pulls on the plugs.

> [!TIP]
> If the gauge sits a little crooked in its pod, **Rotation Trim** (Settings > Display) turns the picture up to ±15°, and **Upside Down** flips it for a gauge mounted the other way up. Touch follows the screen.

<!-- pagebreak -->

## First Power-Up & Setup

### First Boot

1. **Ignition on.** A new gauge asks *Set this gauge up from your phone?* Tap **Yes**.
2. **Join its WiFi**, **can2gauge-XXXX** (the last four characters are the gauge's own, shown on its screen under menu > **Devices**; open, no password), and open **192.168.1.1** or **c2g.local**. The First Boot page opens by itself.
3. **Let it look.** It checks every way in (CAN, OBD, K-line, a Bluetooth or WiFi adapter, OpenHaldex, adc2can, usb2ip, other gauges). A Bluetooth adapter it finds is paired there and then, and it runs **Scan My Car** to find what the car can show.
4. **Pick your gauges**, then press **Finish** (or **Apply**). Nothing changes until you press it.

The screen shows a **SETTING UP** ring while it works, then **SET UP**. **Settings > Device > First Boot Setup** runs it again any time.

<p align="center">
  <img src="../images/glass-firstboot-ask.png" alt="The screen on a new gauge: Welcome, set this gauge up from your phone? Not now / Yes" width="240">
  <img src="../images/ui-firstboot.png" alt="First Boot: what is connected, a tick or a cross per source" width="220">
</p>

### The Web UI

Join the gauge's WiFi and open **192.168.1.1** or **c2g.local** (some Android phones need the number while on mobile data). Changes save by themselves. With nobody connected the WiFi goes to sleep: open the menu on the screen to wake it.

| Where | What to check after fitting |
|---|---|
| **Settings > Power & Wiring** | **Ignition** (for a permanent feed), **Output** wiring (high-side or low-side), **Illumination** (dash-light input and when to dim) |
| **CAN** | Termination (**Auto**), and the profile Scan My Car picked |
| **Settings > Display** | Brightness, units, theme, **Upside Down** and **Rotation Trim** |
| **Settings > WiFi** | An access point password, if you want one (8+ characters) |

### Alerts and the Output

**Triggers** (web UI) are 8 set-points on any value. Each raises an **alert** on the screen, switches the **output** (J_OUT pin 1), or both. First Boot suggests a set for the values your car has. Set the output's wiring in **Settings > Power & Wiring > Output**:

| Wiring | Output pin does | Load goes between |
|---|---|---|
| **High-side** | Switches +12 V | Output pin and ground |
| **Low-side** | Switches to ground | +12 V and the output pin |

## Final Checks

- [ ] 12 V and ground good at the bus plug; CAN pair twisted (if used)
- [ ] Every plug fully home and latched
- [ ] Gauge held firmly by the U-bracket, leads tied so nothing pulls on the plugs
- [ ] First Boot done, and the pages show live values with the engine running
- [ ] Night dimming works with the lights on (dash-light wire, the car's CAN dimmer or headlights)
- [ ] Output (if used) switches its load when its trigger fires
- [ ] On a permanent feed: the gauge goes to standby at ignition off
- [ ] Settings backed up: **Settings > Device > Download Backup**

## Firmware Updates

- **Over the internet** (firmware 1.7.0 and later): the gauge goes online through your phone's hotspot (or Home WiFi), checks GitHub and downloads a new version itself, then installs it when you tap **Install**. See [Updating Over Your Phone's Hotspot](#updating-over-your-phones-hotspot) below.
- **Over the air** (Update page): **Update from GitHub** (directly, or through the **Home WiFi** bridge), or **Update from Files** (`littlefs.bin`, then `firmware.bin`). A new firmware must confirm itself within 60 s or the gauge rolls back.
- **By USB**, from the [Forbes Automotive Firmware Updater](https://forbes-automotive.com/pages/module-software-updater) in Chrome or Edge.
- **Gauge to gauge**: update one, then **Update All Gauges** (web UI, Update page) or **Update Now** (menu > Daisy Chain). The newest firmware goes to the others over WiFi, about a minute each. Park first.

Press **Download Backup** (Settings > Device) before any update.

### Updating Over Your Phone's Hotspot

You only type the hotspot's name and password once. After that, the update is done from the gauge's screen.

1. **Save your hotspot on the gauge (once).** Connect to the gauge's WiFi (**can2gauge-XXXX**), open the web UI (192.168.1.1), go to **Settings > WiFi > Phone hotspot** and type your hotspot's name and password (8 to 64 characters). Tip: with the hotspot on, **Find Networks** then **Use** copies the name exactly (iPhone names often contain a curly apostrophe that's hard to type). The gauge's screen has no keyboard, so this is the only place to type them.
2. **Turn on your phone's hotspot.**
   - **iPhone:** Settings > **Personal Hotspot**: turn on **Allow Others to Join** and **Maximize Compatibility** (the gauge only uses 2.4 GHz). **Stay on that screen** until the download has finished: an iPhone switches the hotspot off when nothing has used it for about 90 seconds.
   - **Android:** Settings > Hotspot & tethering > **Wi-Fi hotspot**: set the band to **2.4 GHz** (or turn on Extend Compatibility), security WPA2 or WPA2/WPA3. Turn **Data Saver** off, or the hotspot won't share any data.
3. **On the gauge's screen:** open the menu (pull up, or hold) and swipe to **Update** (just before **Settings**), then tap **Use Phone Hotspot**. The gauge joins the hotspot, checks for a newer version and downloads it (the bar shows how far it has got). The gauge keeps working normally meanwhile.
4. When it says **"1.8.x available - Install?"**, tap **Install**, then tap it again to confirm (or press **Install** on the web UI's Update page > **Update over Internet**). Keep the gauge powered: it shows a progress ring, restarts on the new version and confirms itself within 60 s, or goes back to the old version.
5. Turn the phone's hotspot off afterwards. The gauge leaves the hotspot by itself a couple of minutes after it's done.

Good to know:

- **Home WiFi works too.** If the gauge is joined to your Home WiFi (Settings > Home WiFi), it checks by itself, at most every 12 hours, and downloads new versions in the background. It **never installs without your tap**. Turn **Check and download by itself** off on the OTA tab's **Update over Internet** card to stop that.
- **The gauge's own WiFi stays up** during an update, but it may change channel while it's on the hotspot, so a phone or laptop on the gauge's WiFi can drop for a moment and rejoin.
- **A WiFi OBD adapter** uses the same WiFi connection, so **Use Phone Hotspot** is refused while one is in use (the Update screen says so). Bluetooth adapters are not affected.
- If the Update screen says **"needs a USB update"**, use the [Forbes Automotive Firmware Updater](https://forbes-automotive.com/pages/module-software-updater) by USB instead.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Screen stays dark | No 12 V, or USB power only (the backlight runs from 12 V) | Check 12 V and ground at the bus plug |
| No WiFi network | The WiFi has gone to sleep with nobody connected | Open the menu on the screen (pull up, or hold) to wake it |
| No values over CAN | CAN-H / CAN-L swapped, wrong speed, or the gateway is asleep | Check the pair against the OBD pins and My Car > CAN |
| Bluetooth adapter not found | Not a Bluetooth LE adapter | The gauge needs a BLE ("iPhone compatible") adapter: SPP-only "Android" adapters won't work |
| K-line doesn't answer | Wire on the wrong OBD pin, or ignition off | K-line is OBD pin 7, on J_OUT pin 2; ignition on |
| Doesn't dim at night | No dash-light wire, or the input sense is wrong | Settings > Power & Wiring > Illumination: check the input state and **Input** (High or Low = on) |
| Gauge doesn't wake on a permanent feed | No ignition source set | Settings > Power & Wiring > Ignition |
| Other gauges don't follow | Different firmware, or no chain link | Daisy Chain > **Update All Gauges**; check the chain wiring or WiFi |
| Picture crooked or upside down | Mounting | Settings > Display: **Rotation Trim**, **Upside Down** |
| Update: "Can't find ... - is the hotspot on?" | Hotspot off, on 5 GHz only, or (iPhone) the Personal Hotspot screen was left | iPhone: Maximize Compatibility on, stay on the screen; Android: band 2.4 GHz |
| Update: "... refused the password" | The saved password doesn't match the phone's | Retype it in the web UI, Settings > WiFi > **Phone hotspot** |
| Update: "This hotspot clashes with the gauge's address" | The phone hands out 192.168.1.x addresses, the same as the gauge's own WiFi | Use another phone's hotspot, or Home WiFi |
| Update: joins but never finishes the check | The phone shares no data (Android Data Saver on, or no mobile signal) | Turn Data Saver off; try again where there's signal |
| Menu shows no pictures after an update | Only `firmware.bin` was updated over older web-page files | Update `littlefs.bin` too (the normal update routes do both) |

## Specifications

| Item | Value |
|---|---|
| Size | Standard 52 mm gauge: Ø51.8 mm body, Ø76 mm head, Ø79.2 mm bezel; U-bracket |
| Screen | 2.1" 480 × 480 IPS, capacitive touch |
| Supply | 12 V, switched or permanent; input fuse, surge and reverse-polarity protection |
| CAN | Classic CAN, 500 kbps by default; switchable 120 Ω (Auto / Off / On) |
| K-line | KWP1281, KWP2000, ISO 9141-2 (OBD-II) on OBD pin 7 |
| Bluetooth | Bluetooth LE only (ELM327-type BLE adapters); WiFi ELM327 adapters also work |
| Output | One protected output, high-side or low-side, up to 1.5 A, driven by the triggers |
| Dash-light input | 12 V, dimmed 12 V or 58d PWM |
| Controller | ESP32-S3-WROOM-1-N16R8 |
| Connectors | JST PA 2.0 mm: 2 × 4-pin bus (12 V, ground, CAN), 1 × 3-pin output (output, K-line, dash lights); USB-C |
| Setup | WiFi access point **can2gauge-XXXX**, 192.168.1.1 / c2g.local |

## Support

<!-- shared:support -->
- **Firmware updates:** over WiFi from the web UI's **Update** page, or by USB from the [Forbes Automotive Firmware Updater](https://forbes-automotive.com/pages/module-software-updater) (Chrome or Edge on a computer).
- **Source code, releases and issues:** [Forbes-Automotive/can2gauge on GitHub](https://github.com/Forbes-Automotive/can2gauge)
- **Shop and contact:** [forbes-automotive.com](https://forbes-automotive.com)

When asking for help, include the firmware version (shown in the web interface header), your car, and a photo of the wiring at the module.
<!-- /shared:support -->

## Disclaimer

<!-- shared:disclaimer -->
Forbes Automotive is not responsible for any damage or loss to your vehicle or its contents during or after fitting the can2gauge. By using the product you confirm that you have read and understood this disclaimer and release Forbes Automotive from liability for any such damage or loss.

**Readings and diagnostics.** The gauge reads, and in a few places requests, data on the car's diagnostic buses. IDs, scalings and protocols vary by vehicle, so check them against your own car before relying on any value, alert, trigger or output. Never run diagnostics, adaptations or fault-code clearing while driving. Forbes Automotive accepts no responsibility for incorrect readings or anything that follows from them.

**Limitation of liability.** In no event shall Forbes Automotive be liable for any direct, indirect, incidental, consequential, special or punitive damages arising out of or in connection with the installation or use of the can2gauge, whether in contract, tort, strict liability or any other legal theory.

**Off-road use.** This product is intended for off-road and motorsport use only. It is your responsibility to check that your vehicle remains legal and roadworthy where you drive it.

**Warranty.** Forbes Automotive makes no warranties, express or implied, about the product, including any warranties of merchantability or fitness for a particular purpose. Your statutory rights are not affected.

**Firmware.** The firmware is Forbes Automotive's. Don't load modified or third-party firmware onto the unit: if you do, you take responsibility for what it does.
<!-- /shared:disclaimer -->
