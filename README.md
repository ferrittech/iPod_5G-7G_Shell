<p align="center">
  <img src="images/banner.jpg" alt="iPod 5G-7G Shell V5" width="800">
</p>

# iPod Video and Classic (5th to 7th Gen) Backplate

A replacement backplate designed to neatly fit the components I use in my custom iPod modifications. It fastens to the front half of the iPod with six screws, replacing the original clip-based backplate. That makes opening and servicing the build much faster and easier, and stops you damaging it with the sharp metal tools normally needed to open the stock backplate. It keeps full 30-pin dock compatibility, something I've noticed most other custom backplates and USB-C mods sacrifice.

<p align="center">
  <img src="images/overview-1.jpg" alt="Finished build" width="400">
  <img src="images/overview-2.jpg" alt="Finished build, rear" width="400">
</p>

## Contents

1. [Features](#features)
2. [Versions](#versions)
3. [What's in this repo](#whats-in-this-repo)
4. [Parts and tools](#parts-and-tools)
5. [Required modifications](#required-modifications)
6. [Preparing the printed parts](#preparing-the-printed-parts)
7. [USB-C wiring](#usb-c-wiring)
8. [Battery configuration](#battery-configuration)
9. [Bluetooth integration](#bluetooth-integration)
10. [AirTag integration (V5.2 only)](#airtag-integration-v52-only)
11. [Need help?](#need-help-with-the-build)

> [!WARNING]
> This is a precision-fit mod with delicate microsoldering. Soldering to the wrong pins or accidentally bridging connections can damage the iPod's logic board and other components, especially if power is applied before the issue is corrected. Take your time during assembly and disassembly. You are responsible for any damage to your own hardware.

Don't want to build it yourself? I also take commissioned builds. If you want this mod but don't have the soldering skills or aren't comfortable doing it yourself, get in touch and I'll build one for you.

## Features

- USB-C charging
- USB 2.0 data transfer over USB-C
- Bluetooth transmitter with a dedicated button and indicator LEDs
- iPhone XS Taptic Engine for haptic feedback
- Custom 4000 mAh battery
- Screw-based assembly for easy access and servicing
- V5.2 only: Apple AirTag (2nd Gen) integration, allowing continuous tracking without ever needing to replace its battery

Everything is held together with screws instead of adhesives, so the build is easier to take apart and you can go back to the original stock exterior and functionality if you want.

## Versions

| Version | What it is |
|---|---|
| V5.1 | Base version |
| V5.2 | Includes AirTag (2nd Gen) integration |

## What's in this repo

```
Shell/              Shell V5.1 and V5.2 (AirTag G2)
Other Components/   Back Plate, BT Button, Lock Switch Bracket
Lockswitch/         Switch 1PC, Switch Front, Switch Back
STEP Files/         STEP files for V5.1 and V5.2
images/             Photos used in this guide
```

## Parts and tools

### Electronics

- Battery: Samsung Note 9 (EB-BN965ABU) 4000 mAh
- Haptics: iPhone XS Taptic Engine
- Bluetooth: UGREEN CM872-V02 (3.5 mm, BT 6.0), de-shelled. Other transmitters may work
- Bluetooth button: 6 x 4.5 mm tactile switch
- USB-C: Adafruit USB Type-C Downstream Connection Breakout Board (or a clone)
- Storage: iFlash uDual adapter (or a dual TF to ZIF AliExpress adapter)
- Wire: 26 to 30 AWG silicone for the internal wiring, enameled wire, Litz wire

### Additional electronics (V5.2 only)

- AirTag 2
- MCP1703 3.0 V LDO regulator
- 2x 1 uF tantalum capacitors
- Perfboard

### Mechanical

- 1 mm thick sheet material (aluminium, carbon fibre or similar)
- Side screws: M1.4 x 4 to 6 mm, into the original faceplate screw holes
- Rear plate screws: M2 x 4 mm

A few more shorter M1.4 screws are handy for fastening components internally. Old phones are a good screw source for anything 2 to 4 mm, and several original iPod screws are reused as well.

From the donor iPod: everything except the stock HDD and backplate. Keep its original battery to salvage the BMS from.

### Tools

- Soldering equipment
- Hobby knife
- Dremel or hacksaw, files and sandpaper
- Drill bits: 2 mm and 3.5 mm (or 9/64 in)

## Required modifications

These are needed before everything will fit correctly. They aren't optional.

### Removing the top clip tab

Cut the top clip tab off of both the faceplate and the midframe, and sand the area until it sits flush with the surrounding material. This needs to be done because the tab gets in the way of the Bluetooth button.

<p align="center">
  <img src="images/tab-cut-1.jpg" alt="Top clip tab on the faceplate" width="350">
  <img src="images/tab-cut-2.jpg" alt="Top clip tab removed and sanded flush" width="350">
</p>

### Modifying the headphone jack FPC

A small section of the headphone jack's FPC needs to be trimmed with a hobby knife, exactly as shown in the reference photos. This needs to be done because it gets in the way of the wall the AUX jack screws into. It wasn't an issue with the original stainless steel backplate, since the jack screwed into a threaded tab that left space for the FPC to sit underneath it and the screw. FDM printing can't reliably make a tab that thin while still keeping it strong and accurate, so the jack screws into a wall instead.

<p align="center">
  <img src="images/fpc-trim-1.jpg" alt="Headphone jack FPC before trimming" width="350">
  <img src="images/fpc-trim-2.jpg" alt="Headphone jack FPC after trimming" width="350">
</p>

This removes a small section of the ground plane without affecting the data-carrying traces. I've tested it on multiple OEM and aftermarket flex ribbons without issues, but some replacement ribbons have different trace layouts, so yours might not be identical. Be particularly careful not to damage any of the functional traces. Do this at your own risk.

## Preparing the printed parts

### Undersized holes

The AUX jack and Bluetooth button holes are intentionally printed undersized. Printed holes tend to come out tighter than their specified size on FDM machines, and this varies between printers. It's easier to open them up to the right size than to deal with holes that are too big.

Open both holes with a 3.5 mm drill bit, or the inch equivalent (9/64 in), by hand or carefully with a drill.

The lock switch slot and USB-C opening are also fairly tight and may need a bit of sanding depending on your printer's tolerances.

<p align="center">
  <img src="images/holes.jpg" alt="Undersized AUX and button holes" width="450">
</p>

### Rear plate

The rear plate is made from 1 mm thick sheet material. You can cut it yourself using the supplied template or have it laser-cut using the provided files.

It adds rigidity and a little extra internal space. Printing this part in plastic won't give enough rigidity, which is why I recommend real sheet material.

To make it yourself, use the template to mark and cut the plate with a Dremel or hacksaw. File and sand the edges smooth, then drill the mounting holes with a 2 mm bit. Countersink the holes so the screw heads sit flush.

<p align="center">
  <img src="images/rear-plate-template.jpg" alt="Rear plate template" width="350">
  <img src="images/rear-plate-done.jpg" alt="Finished rear plate" width="350">
</p>

### Fastening

The backplate screws into the original faceplate and midframe side screw holes using six M1.4 screws, 4 to 6 mm long. These replace the shorter screws originally used.

The separate rear plate is secured with M2 x 4 mm screws. I prefer a heat-assisted method for these. Heating the screws with a lighter and pressing them into the plastic lets the surrounding material reflow around the threads, which makes a much stronger fastening point than cutting threads into the plastic. The screws hold very securely this way and are much less likely to strip out.

There isn't enough room in the model for brass threaded inserts, as everything already fits quite tightly.

This completely replaces the original clip-based fastening, so the assembly can be opened and serviced without repeatedly stressing or damaging plastic clips.

<p align="center">
  <img src="images/screws-heat-1.jpg" alt="Heat-setting an M2 screw" width="350">
  <img src="images/screws-heat-2.jpg" alt="Screws installed in the rear plate" width="350">
</p>

### Relocated lock switch

The original lock switch is moved to the left-hand side of the assembly. You'll need to print the replacement lock switch bracket and clamp from the files, which replace the original white plastic bracket.

1. Remove the metal plate attached to the ribbon by loosening the 2 screws holding it to the white plastic bracket.
2. Press the metal plate into the lock switch clamp. It should sit completely flush when pressed in.
3. Secure it with the same 2 screws it used to attach to the white bracket. One screw also comes in from the opposite side, pulling the plate in.
4. Fold the FPC over itself so it sits flush to the rear plate. DO NOT CREASE THE FPC, it will snap the copper traces. Cover the fold with Kapton tape so it doesn't unravel.

<p align="center">
  <img src="images/lockswitch-1.jpg" alt="Lock switch plate removed" width="250">
  <img src="images/lockswitch-2.jpg" alt="Plate pressed into the clamp" width="250">
  <img src="images/lockswitch-3.jpg" alt="Plate screwed in" width="250">
  <img src="images/lockswitch-4.jpg" alt="FPC folded and taped" width="250">
</p>

## USB-C wiring

The USB-C breakout board provides both charging and USB 2.0 data transfer while keeping the original 30-pin connector, so existing docks and accessories still work.

Looking at the PCB with the 30-pin port facing down, count from RIGHT to LEFT:

| Pin | Signal |
|---|---|
| 15 / 16 | GND |
| 23 | VBUS |
| 25 | D- |
| 27 | D+ |

<p align="center">
  <img src="images/usbc-pinout.jpg" alt="30-pin connector pinout" width="500">
</p>

### Wiring to the 30-pin connector

Cut four lengths of Litz wire, about 15 cm each. Solder one to each of the VBUS, GND, D+ and D- pins on the back of the 30 pin connector. Once all four are soldered on, apply B-6000 or similar over the wires on the backside of the 30 pin connector. This acts as strain relief, so the joints don't get pulled or damaged during assembly. I prefer B-6000 because it's easy to remove if the iPod ever needs servicing again, but UV adhesive works too. Once the glue has set, braid the four wires together in a loose 4 round braid, then cut the braided bundle to roughly 13 cm. That leaves enough slack for assembly.

<p align="center">
  <img src="images/usbc-30pin-1.jpg" alt="Wires soldered to the 30-pin connector" width="350">
  <img src="images/usbc-30pin-2.jpg" alt="Glued and braided" width="350">
</p>

### Wiring to the USB-C breakout

Solder the free ends of the four wires to the matching pads on the USB-C breakout. Keep the joints as flat and compact as you can, since there's very little room behind the breakout once it's in the shell. Double check each wire is on the right pad and that nothing is bridged before moving on. I slide a piece of heatshrink over the braid where the wires split off at the breakout, which keeps the wires tidy and takes the strain off the joints.

<p align="center">
  <img src="images/usbc-breakout-1.jpg" alt="Wires soldered to the breakout" width="350">
  <img src="images/usbc-breakout-2.jpg" alt="Heatshrink over the braid" width="350">
</p>

## Battery configuration

> [!CAUTION]
> Modifying lithium-ion batteries can be dangerous and can cause fires. Incorrect connections can result in thermal runaway in either the cell or the BMS. I suggest doing research before attempting this, or do what you want.

<details>
<summary>Show battery steps</summary>

<br>

1. Remove all Kapton tape and plastic wrapping around the BMS on both the Note 9 battery and the donor iPod battery. Check which tab is positive and which is negative on BOTH the battery cells and the BMS boards, and take note of it.

   <img src="images/battery-1.jpg" alt="BMS exposed on both batteries" width="400">

2. Remove the stock BMS from both the phone battery and the old donor iPod battery. Snipping the foil pads off is preferable, though desoldering quickly at high heat also works fine.

   <img src="images/battery-2.jpg" alt="BMS removed" width="400">

3. The Bluetooth transmitter and LDO regulator also need their own power connections from the battery supply. In my builds I make two bare spots on the battery FPC to solder two wires to, tied directly to the output terminals going into the iPod. Some aftermarket batteries have BMS boards that look different from Apple OEM, and even some of those differ, so use your multimeter to check where to tap from. Depending on the board, you may already have a test pad you can solder to.

   <img src="images/battery-3.jpg" alt="Power taps on the battery FPC" width="400">

4. Fold your iPod BMS up neatly to fit the new cell as shown and glue it onto the cell so the connector going into the logic board sits in the bottom-left corner. Putting Kapton tape underneath before gluing keeps things clean and insulated.

   <img src="images/battery-4.jpg" alt="BMS folded onto the cell" width="400">

5. Spot-weld nickel strip or solder 26 AWG wire from the cell to the BMS, following the polarity notes you took earlier. Doing this the wrong way around can cause thermal runaway of either the cell or the BMS.

   <img src="images/battery-5.jpg" alt="Cell connected to the BMS" width="400">

6. Once everything is wired and tested, wrap the entire top of the assembly in Kapton tape so no connections are left exposed.

   <img src="images/battery-6.jpg" alt="Finished battery wrapped in Kapton" width="400">

</details>

## Bluetooth integration

The Bluetooth transmitter is a de-shelled UGREEN CM872-V02 Bluetooth 6.0 adapter. Removing its housing lets it fit in the space available in the iPod.

To make the board thin enough to fit, the reset button and mode-toggle switch need to be desoldered. The two closest pads on the sliding mode switch, which tell the MCU to operate in TX mode, are bridged to keep the transmitter in that mode.

Bluetooth is controlled with a separate 6 x 4.5 mm momentary tactile switch. It slides into the dedicated opening at the top of the backplate, next to the AUX port, so the transmitter can be controlled from outside. The button is printed in translucent PETG, with the indicator LEDs mounted directly above it so their light shines through.

<p align="center">
  <img src="images/bluetooth-1.jpg" alt="De-shelled transmitter" width="350">
  <img src="images/bluetooth-2.jpg" alt="Button and LEDs in the backplate" width="350">
</p>

### Dual LED indicators

<details>
<summary>Show LED details</summary>

<br>

I replaced the onboard LEDs with a green and a blue LED, driven from the board's red and blue LED signals, to give separate indicators for the Bluetooth board's operating state. Getting both LEDs working took some experimenting, particularly with the red LED signal.

The issue came down to where the signal was tapped from the original LED circuit. At first I used the LED side of its series resistor, but that point couldn't reliably drive the additional LED.

After probing both sides, I found that the MCU side of the resistor gives a proper low signal when the LED is on and about 3 V when it is off. That makes it suitable for controlling the extra indicator. Each new LED also needs its own series resistor. A 1 kΩ SMD resistor works well for the blue LED and a 100 Ω (101) SMD resistor for the green LED.

I'll add a more detailed explanation of the LED connections and a wiring schematic in a later update.

<img src="images/led-1.jpg" alt="LED tap points on the board" width="400">

</details>

## AirTag integration (V5.2 only)

<details>
<summary>Show AirTag steps</summary>

<br>

- Remove the AirTag's shell and coin cell.
- Power the bare board from the iPod battery through the 3 V LDO. It's needed because the cell sits above 3 V (up to 4.2 V when full) and the AirTag expects its coin cell voltage.
- Put a 1 uF tantalum capacitor on both the LDO input and the output to keep it stable.

<img src="images/airtag-1.jpg" alt="Bare AirTag board with LDO" width="400">

### Rebuilding the speaker diaphragm

The AirTag's speaker is a coil that uses the shell as a diaphragm. If you glue the coil straight to the backplate, removing the rear plate will rip it off.

Instead, glue a thin film (PET or Kapton) onto the underside of the shell, covering that side of the AirTag, and glue the coil to the center of the film. That way the backplate comes off without ripping the coil out. CA glue or B-6000 both work.

<img src="images/airtag-2.jpg" alt="Speaker coil glued to a film diaphragm" width="400">

</details>

## Need help with the build?

This guide is still a work in progress. If you get stuck, reach out and I'll help.

- Discord: ftech
- Reddit: u/F_Tech_
- Email: fourief460@gmail.com
