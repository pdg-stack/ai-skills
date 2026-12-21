# Electronics 101

- **Base URL:** https://electronics-101-six.vercel.app/
- **Author:** Dilum Sanjaya
- **Route pattern:** clean paths, `https://electronics-101-six.vercel.app/<slug>` (listed in `/sitemap.xml` and in the page's static HTML).
- **Interactivity (verified):** the truly hands-on site. A 3D scene of real-looking parts (battery, switch, bulb). Click a highlighted part to change it (flip a switch, change a value) and the current readout and lamp update. Orbit and pan (drag or WASD), rotate (Q/E), zoom (scroll). Diagram and Breadboard views. Tabs: Overview, Components, Circuit, Maths. A lesson strip at the bottom moves between lessons. 10 modules, 68 lessons.
- **Quirks:** JavaScript only, and the 3D scene takes several seconds to load. The static HTML shows only titles and one-line summaries. When the user wants to experiment, the site beats any visual you can build in chat, so say so.

## Topic to URL (module, lesson order)

| Module | Lesson | Slug |
|---|---|---|
| Basics | 1 Open and closed circuits | closed-loop |
| Basics | 2 Conductors and insulators | conductors |
| Basics | 3 Volts, amps and ohms (Ohm's law) | ohms-law |
| Basics | 4 Types of circuit (open, short, series, parallel) | circuit-types |
| Basics | 5 Batteries: series and parallel | cells |
| Basics | 6 AC and DC | ac-dc |
| Basics | 7 Using a breadboard | breadboard |
| Basics | 8 Using a multimeter | multimeter |
| Basics | 9 Kirchhoff's two rules | kirchhoff |
| Resistors | 1 How a resistor works | resistor |
| Resistors | 2 Colour code | colour-code |
| Resistors | 3 In series | series |
| Resistors | 4 In parallel | parallel |
| Resistors | 5 Standard values (E12) | e12 |
| Resistors | 6 Voltage divider | divider |
| Resistors | 7 Variable resistor (potentiometer) | pot |
| Resistors | 8 Pull-up and pull-down | pullup |
| Resistors | 9 Power and heat | power |
| Resistors | 10 Wheatstone bridge | bridge |
| LEDs and diodes | 1 Polarity | led-polarity |
| LEDs and diodes | 2 Colours and forward voltage | led-colours |
| LEDs and diodes | 3 Too much current | led-burn |
| LEDs and diodes | 4 Plain diode | diode |
| LEDs and diodes | 5 Zener diode | zener |
| LEDs and diodes | 6 Bridge rectifier | rectifier |
| LEDs and diodes | 7 LEDs in series | led-series |
| LEDs and diodes | 8 RGB colour mixing | rgb |
| Capacitors | 1 Water-tank analogy | cap-tank |
| Capacitors | 2 Charging | cap-charge |
| Capacitors | 3 Fading light | cap-fade |
| Capacitors | 4 Only while charging | cap-flash |
| Capacitors | 5 In series and parallel | cap-pair |
| Capacitors | 6 Smoothing | cap-smooth |
| Capacitors | 7 Timed delay | cap-delay |
| Capacitors | 8 Reading the code | cap-code |
| Capacitors | 9 Two flashing LEDs | flasher |
| Switches | 1 Push button | push-button |
| Switches | 2 Slide switch | slide-switch |
| Switches | 3 AND and OR | and-or |
| Switches | 4 Two-way switch | two-way |
| Transistors | 1 Current control | transistor-control |
| Transistors | 2 As a switch | transistor-switch |
| Transistors | 3 Current gain | transistor-gain |
| Transistors | 4 NPN and PNP | npn-pnp |
| Transistors | 5 Touch switch (Darlington) | darlington |
| Transistors | 6 NOT gate | transistor-not |
| Sensors | 1 Light sensor (LDR) | ldr-meter |
| Sensors | 2 Night light | night-light |
| Sensors | 3 Temperature sensor (thermistor) | thermistor |
| Sensors | 4 Reed switch | reed |
| Sensors | 5 Heat alarm | heat-alarm |
| Sensors | 6 Adjustable night light | night-set |
| Sensors | 7 Hall-effect sensor | hall |
| Op-amps | 1 Comparing | opamp-compare |
| Op-amps | 2 Voltage follower | follower |
| Op-amps | 3 Amplifier with gain | amplifier |
| Op-amps | 4 Comparator night light | comparator |
| Op-amps | 5 Hysteresis (Schmitt trigger) | schmitt |
| 555 timer | 1 One-shot timer (monostable) | monostable |
| 555 timer | 2 Flasher and duty cycle (astable) | astable |
| 555 timer | 3 Tone generator | tone |
| 555 timer | 4 PWM dimmer | pwm |
| Logic | 1 Logic gates | gates |
| Logic | 2 NAND builds everything | nand |
| Logic | 3 What counts as a 1 | logic-levels |
| Logic | 4 Latch (memory) | latch |
| Logic | 5 Binary counter | counter |
| Logic | 6 7-segment display | display |

Full URL = base URL + slug, for example `https://electronics-101-six.vercel.app/ohms-law`.

## Visual guidance for this domain

Use the real 3D/live-circuit route (three.js, editable values, live current readout) only when the user wants to experiment; otherwise a 2D schematic with a slider for the key value (voltage, resistance, capacitance) and a live current/brightness readout is enough. Show the formula being used (for example V = I x R) and update its numbers as the slider moves.
