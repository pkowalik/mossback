# Parts to buy

Prices and stock were seen in search results on December 24, 2026. They move often, so check before you order. No link here is an affiliate link. Rows marked *est.* are estimates.

**Expect about $345 for the robot and about $170 for the ropes and roof gear, plus filament.** That includes about $25 for small hardware.

## Electronics

| Part | What it does | Qty | Price each | Buy | Can I swap it? |
|---|---|---|---|---|---|
| Raspberry Pi Pico 2 W, with headers | Runs everything, and makes the Wi-Fi | 1 | $8.80 | [SparkFun](https://www.sparkfun.com/raspberry-pi-pico-2-w-with-headers.html) or [Micro Center](https://www.microcenter.com/product/692334/pico-2w-with-header?storeid=055) | A Pico W works too |
| 5840-31ZY worm gear motor, 12 V, 65 to 80 rpm, 8 mm D shaft | Winds the robot up and lets it down | 1 | $30 *est.* | [NFP Shop](https://nfpshop.com/product/5840-gear-motor-of-high-torque-with-self-locking-double-shafts-model-nfp-5840-31zy-dsh), [eBay](https://www.ebay.com/itm/397968288564) or [AliExpress](https://www.aliexpress.us/item/3256812379769989.html) | **Must be a self-locking worm drive.** Choose 65 or 80 rpm, never the 160 to 470 rpm ones |
| 25 mm gearmotor with encoder, 12 V, 82 rpm (25SG-370CA-103-EN) | Drives a wheel | 2 | $9.75 | [RobotShop](https://robotshop.com/products/e-s-motor-25dx54l-12v-gear-motor-w-magnetic-encoder-82-rpm) | Same size and 4 mm D shaft. Set `counts_per_turn` to match |
| 25 mm gearmotor with encoder, 12 V, 188 rpm (25SG-370CA-45-EN) | Turns the brush. Its encoder isn't used | 1 | $9.75 | [RobotShop](https://www.robotshop.com/products/e-s-motor-25dx52l-12v-gear-motor-with-magnetic-encoder-188-rpm) | Nothing faster. The 3D model calls this one "47" |
| TB6612 motor driver | Powers both wheels | 1 | $6.95 | [Adafruit 2448](https://www.adafruit.com/products/2448) | Other TB6612 boards have a different pin order |
| DRV8871 motor driver | One for the winch, one for the brush | 2 | $7.50 | [Adafruit 3190](https://www.adafruit.com/products/3190) | Keep the current limit it comes with |
| INA219 current sensor | Feels thick moss | 1 | $9.95 | [Adafruit 904](https://www.adafruit.com/products/904) | Must have a 0.1 Ω resistor |
| LSM6DSOX motion sensor | Slope, heading, falls | 1 | $11.95 | [Adafruit 4438](https://www.adafruit.com/products/4438) | No |
| VL53L0X distance sensor | Looks for the eave | 2 | $14.95 | [Adafruit 3317](https://www.adafruit.com/product/3317) or [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/3317/6569762) | Not the VL53L1X |
| USB-C PD trigger, set to 9 V | Asks the power bank for 9 V | 1 | $9.95 | [Adafruit 5991](https://www.adafruit.com/product/5991) | Set it to 9 V, then measure it |
| MP1584 step-down module | Makes 5 V for the Pico | 1 | $4 *est.* | [ProtoSupplies](https://protosupplies.com/product/mp1584-mini-adjustable-dc-dc-step-down-module/) | Up to 22 × 17 mm |
| Slim power bank with 9 V USB-C output | Runs everything | 1 | $26 | [INIU BI-B6](https://www.iniupower.com/iniu-bi-b6/) | Up to 136 × 71 × 15 mm, 20 W or more. **Measure first** |
| 16 mm latching red stop button, 1NO1NC | Cuts motor power | 1 | $7.95 | [eBay](https://www.ebay.com/itm/296179041246) | Must latch, have a normally closed pair, and be 30 mm deep or less |
| KW12 lever micro switch, 5 A | Slack cord, and two for the bumper | 3 | $1 *est.* | Any electronics store | **Buy the lightest lever you can find.** See the slack bar note in [Safety](../README.md#safety) |

## Mechanical

| Part | What it does | Qty | Price each | Buy | Can I swap it? |
|---|---|---|---|---|---|
| 1/10 RC truck tires on 12 mm hex wheels, foam filled, about 120 mm across and up to 58 mm wide | Wheels | 1 pair | $20 *est.* | Search "118 mm 12 mm hex RC wheels", such as [these at Walmart](https://www.walmart.com/ip/16454915384) | 115 to 122 mm. Set `wheel_diameter` to match. Soft rubber only |
| 12 mm hex wheel adapter for a 4 mm shaft, pair | Joins wheels to motors | 1 | $6.95 | [Pololu 2684](https://www.pololu.com/product/2684) | 17 or 18 mm long |
| 2 in soft rubber swivel caster, 1-7/8 × 2-9/16 in plate | Front wheels | 2 | $6.57 | [Home Depot 49477](https://www.homedepot.com/p/203661054) or [Ace](https://www.acehardware.com/p/5035897) | Soft rubber only |
| Easy-cut strip brush, black nylon, 1 in tall, 0.010 in bristles, 5 ft | The brush: six strips, 168 mm each | 1 | $15 *est.* | [McMaster-Carr 7900T1](https://www.mcmaster.com/products/conveyor-brushes/brush-length~5-ft/) | **Nothing stiffer, and never wire** |
| Flange coupling, 8 mm bore, screw holes on a 24 mm circle | Joins the spool to the winch | 1 | $8 *est.* | Any hobby or CNC store | Measure the circle |
| 608-2RS bearing | Spool and brush | 2 | $2 *est.* | Any hardware store | |
| 6061-T6 aluminum flat bar, 1 × 1/8 in, 3 ft | The two rails that take the rope loads | 1 | $10 *est.* | Any hardware store | Not thinner, and not plastic |
| Aluminum tube, 12 mm outside, 8.4 mm inside, or two M8 × 16 mm spacers | Spaces the shackle | 1 | $4 *est.* | Any hardware store | |
| 6 mm stainless bow shackle with screw pin, rated 400 kg or more | The safety rope pulls here | 1 | $8 *est.* | Marine or hardware store | Must have a load rating marked on it |
| M8 × 75 hex bolt, class 8.8 or A2-70, with lock nut | Holds the shackle | 1 | $3 *est.* | Any hardware store | Never an unmarked bolt |
| M6 × 90 hex bolt, **partly threaded (ISO 4014)**, with nut | The winch cord runs over its smooth middle | 1 | $2 *est.* | Any hardware store | A fully threaded bolt would saw at the cord |

## Ropes and roof gear

Don't save money here. These are what's meant to keep the robot on the roof.

| Part | Qty | Price each | Notes |
|---|---|---|---|
| Winch cord, 3 mm braided Dyneema, rated 200 kg or more | 100 ft | $25 *est.* | Up to 6 m goes on the spool. The rest reaches over the ridge to its anchor. Replace it at the first fuzz or flat spot |
| Safety rope, 10 mm low-stretch (semi-static) nylon, EN 1891 or CI 1801 | 100 ft or more | $70 *est.* | Not Dyneema or polyester: it needs some give |
| Spring-cam rope clamp (ascender) for 10 mm rope | 1 | $35 *est.* | Grips when the helper lets go. A belay device may not lock with so light a load |
| Locking steel carabiner, rated 1,000 kg or more | 3 | $8 *est.* | |
| Arborist throw weight and line, 12 oz and 150 ft | 1 | $25 | [Walmart](https://www.walmart.com/c/kp/throwline). Gets the ropes over from the ground |
| Old garden hose | 6 ft | | Pads for the ridge and far eave |

## From any hardware or electronics shop

| Part | Qty |
|---|---|
| M8 × 20 and M8 × 25 hex bolt, with nut | 1 each |
| M5 × 25 cap screw with lock nut | 4 |
| M5 × 16 cap screw with nut | 8 |
| M4 × 10 cap screw | 4 |
| M4 × 12 cap screw | 8 |
| M4 × 20 cap screw with nut | 4 |
| M3 × 8 cap screw | 18 |
| M3 × 12 cap screw | 2 |
| M3 × 6 flat-head screw | 6 |
| M3 × 8 flat-head screw | 7 |
| M3 × 12 flat-head screw, two with nuts | 4 |
| M2 × 12 screw and nut | 6 |
| M2 × 6 self-tapping screw | 4 |
| M3 heat-set insert, 4 to 5 mm long, for a 4 mm hole | 27 |
| M4 heat-set insert, 6 to 8 mm long, for a 5.6 mm hole | 8 |
| USB-C to USB-C cable, 300 mm, right-angle plug | 1 |
| Micro-USB data cable, to load the Pico | 1 |
| 2-pin plug and socket, 5 A | 1 |
| 6-pin plug and socket | 2 |
| 20 kΩ and 10 kΩ resistor | 1 each |
| 470 µF, 25 V capacitor | 2 |
| Stranded wire, 20 AWG red and black, and 26 AWG in several colors | 3 m and 5 m |
| 25 mm hook-and-loop strap, 400 mm | 1 |
| Foam tape, heat-shrink, medium threadlocker, 5-minute epoxy, neutral-cure silicone | a little |

A few more of each small screw is wise: these counts come from the 3D model.

## Filament

**PETG or ASA, never PLA.** Roofs get hot, and PLA goes soft at 55 to 60 °C. About 1.3 kg, plus supports for both shells and the spool. The design uses dark green, moss green and cream.
