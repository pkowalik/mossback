# Mossback

**A 3D-printed robot meant to softly brush the moss off your roof, while you run it from the ground.**

It hangs from a cord over the ridge, winds itself up, then sweeps moss downhill with a soft, floating brush. No pressure washer, no bleach, and nobody walking on wet shingles.

![Mossback](docs/images/robot.png)

> **Status: first design, not yet built.** The parts, code and instructions are complete, but nobody has printed or driven one, and no real moss has been brushed. Its safety check found problems that still need fixing in the parts. **Read [Safety](#safety) before you build**, and don't put it on a roof until you've fixed and tested them. Want to help? [Start here](CONTRIBUTING.md).

Built with Pacific Northwest roofs in mind: asphalt shingles, from 4 in 12 to 8 in 12.

## Why a soft brush?

- [This Old House](https://www.thisoldhouse.com/roofing/how-to-remove-moss-from-roof) and [Bob Vila](https://www.bobvila.com/articles/how-to-remove-moss-from-roof/) say to brush gently, from the peak down, and never to use a pressure washer.
- [IKO](https://www.iko.com/blog/how-to-remove-moss-from-shingles/), which makes shingles, warns that scrubbing can strip their granules. So the brush is soft nylon, it rests with only about 7 N (1.6 lb), and it always sweeps downhill.

**Whether that's gentle enough, and still strong enough to lift moss, is the big unknown.** Check your shingle maker's advice and warranty first.

## What it does

- **Winds itself up and down** on a self-locking worm-gear winch
- **Brushes downhill only**, one 6½ inch strip at a time
- **Slows down on thick moss**, and gives up on any that won't come off gently
- **Shows where the moss is thickest**, strip by strip
- Runs from **your phone's browser**, on its own Wi-Fi. No app or account
- Is meant to **stop** if it loses your phone, tips, drops, gets stuck or sees the eave
- Prints on a **210 × 210 mm bed**

[![A simulated job](docs/images/simulation.gif)](docs/simulation.mp4)

*Three simulated strips, sped up. This tests the robot's decisions, not how well it removes moss. [Watch the full video](docs/simulation.mp4).*

## Try it without a robot

You need Python 3.9 or newer, and nothing else.

```bash
git clone https://github.com/pkowalik/mossback.git
cd mossback
python tools/demo.py
```

Open `http://localhost:8080`. That's the real control page, running a simulated robot.

## Build one

| Step | Guide |
|---|---|
| 1. Buy the parts: about $345, and $170 for ropes and roof gear | [Parts list with store links](docs/PARTS.md) |
| 2. Print the parts: about 1.3 kg of PETG or ASA | [Print settings](#print-settings) |
| 3. Put it together | [Assembly](docs/ASSEMBLY.md) |
| 4. Load the software and test it | [Setup](docs/SETUP.md) |

**Main components:** Raspberry Pi Pico 2 W, a 5840 worm-gear winch motor, three 25 mm gearmotors, TB6612 and DRV8871 drivers, two distance sensors, a motion sensor, a current sensor and a slim USB-C power bank. Store links for each are in the [parts list](docs/PARTS.md).

## Print settings

**PETG or ASA, never PLA.** 0.2 mm layers. Use supports for `shell_front`, `shell_rear` and `spool`. STL files are already turned the right way up. The [3MF files](hardware/3mf) have the plates laid out with these settings.

| File (one of each) | Walls | Infill |
|---|---|---|
| `tub.stl` | **6** | **35 %** |
| `hood.stl` | **6** | **60 %** |
| `spool.stl` | **6** | **60 %** |
| `sleeve.stl` | 5 | 40 % |
| `slack_bar.stl` | 4 | 60 % |
| `arm_right.stl`, `flap.stl`, `pod_left.stl`, `pod_right.stl` | 4 | 40 % |
| `deck.stl` | 4 | 25 % |
| `core.stl`, `strap.stl` | 4 | 20 % |
| `cradle.stl` | 3 | 30 % |
| `shell_front.stl`, `shell_rear.stl` | 3 | 15 % |

**Don't thin the settings in bold.** The strength estimates for the tub and hood only just meet their targets, and a poor print would fall short. The tub is 206 mm long, so it only just fits the bed.

The two rails are aluminum bar that you saw and drill: [rail drawing](docs/images/rails.png). STEP files for every part are in [`hardware/step`](hardware/step).

![Inside the robot](docs/images/inside.png)

## Safety

This is a 3.3 kg (7 lb) machine above people's heads, on ropes. **A fall could kill or badly injure someone.** Nobody has tested any of it.

**Known problems, still in the parts:**

1. **The slack-cord switch may not work.** The bar that trips it is too light, and only just reaches. If the robot snags on the way down and this fails, loose cord can build up and let it run. The software also watches for stopped wheels, but it can't tell if they're spinning in place. The bar needs a light spring and a longer finger.
2. **A long slide could break it.** If the winch cord fails with a lot of slack in the safety rope, the catch could be stronger than the plastic body was checked for. Keep the slack under 1 ft.
3. **The back of the winch is open.** Fingers can reach the turning spool, and rain can get in. It needs a cover with a small hole for the cord.
4. **The spool's rims are low.** Never wind on more than 6 m of cord.
5. **Nobody has proved that the winch holds with the power off.** Sellers call this motor self-locking. Hang-test yours.

**It doesn't do away with working at height.** Someone still has to set it on the roof's edge and take it off. Use a scaffold tower, or a footed ladder with a stand-off that someone holds. **Never climb onto the roof**, and never go up after a stuck robot.

- **Keep everyone, you included, out from below the roof's edge.** Two people do this job: one with the phone, one on the safety rope.
- **Always use both ropes, on two separate, solid anchors.** Never a car, railing, vent or gutter.
- **Keep ropes and ladders at least 10 ft from power lines.**
- Dry days only. Not in wind.
- Keep hair, sleeves and fingers away from the winch and brush.
- Check the cord, knots, shackle and bolts before each use. Test every stop, too.
- Moss, grit and granules come off the edge. Wear eye protection below, and clear the gutters after.
- **Have someone qualified check the design, your build and your anchors before it goes on a roof.**

## Limits

- Asphalt shingles only. Not tile, slate, metal, cedar shake or old, brittle or curling shingles.
- It leaves about the bottom 3 ft, the ridge, and anywhere near vents, skylights and chimneys. It can't see them.
- Roof slopes up to about 17 ft long.
- It's slow: at 6½ inches a strip, a 30 ft wide roof is over 50 strips.
- It lifts loose moss at best. Moss roots and spores stay, so treat the roof afterwards if you want it to last.

## How it works

1. **Wait:** nothing moves until it has sat still on a slope for two seconds.
2. **Wind up:** the winch does the lifting. The wheels only steer and keep the cord tight, pointing the robot straight down the slope by feeling gravity.
3. **Brush down:** the brush floats on the shingles under its own weight, with a hard stop that's meant to limit how far the bristles bend.
4. **Feel the moss:** the brush motor's current rises in thick moss, so the robot slows down. If it jams, the robot backs up and tries again, up to three times.
5. **Stop:** when the motor stops, the worm gear is meant to hold it in place.

## License

[Apache 2.0](LICENSE) for the code, the design files and the guides, except `firmware/vl53l0x_nb.py`, which is [MIT](firmware/THIRD_PARTY.txt). You can build, change and sell it.
