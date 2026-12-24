# Software setup

Everything runs on the Pico. There's nothing to install on your phone.

## 1. Load the Pico

1. Download MicroPython for your board: [Pico 2 W](https://micropython.org/download/RPI_PICO2_W/) or [Pico W](https://micropython.org/download/RPI_PICO_W/).
2. Hold BOOTSEL, plug the Pico into your computer, and drop the `.uf2` file onto the drive that appears.
3. Open [Thonny](https://thonny.org) and save these files from `firmware/` to the Pico, with the same names: `brain.py`, `web.py`, `page.html`, `vl53l0x_nb.py` and `main.py`.

## 2. Get its Wi-Fi password

With the Pico still plugged into your computer, press the green Run button in Thonny. The robot makes up a password the first time, and prints it:

```
Wi-Fi name: Mossback
Password:   ...
Then open:  http://192.168.4.1
```

It needs its sensors wired before it gets that far. Write the password inside the shell. It's also in `settings.json` on the Pico. Outside the US, change `country` there too.

## 3. Check it on the bench

**Rest the body on a box with the wheels in the air, and keep hands, hair and sleeves away from the spool and brush.** The 9 V board and the 5.0 V converter must already be set and measured, as in the [assembly guide](ASSEMBLY.md).

The robot only runs on a slope, so prop the box at about 6 in 12 (27°) with the brush end down.

1. Join the `Mossback` Wi-Fi on your phone and open `http://192.168.4.1`. If your phone says there's no internet, stay connected.
2. After a few seconds, the page should show about 6 in 12 and no red message. If it doesn't, change `accel_axes` in `settings.json`. The three numbers say which sensor axis points uphill, left (as you face uphill) and out of the roof. A minus reverses one.
3. Swing the rope end a little to your right as you face uphill. On the real robot the wheels should then try to turn it back. Swap the sign of the second number if they turn it further.
4. Hold **Up**. Both wheels should roll uphill, and the feet should count up. If a wheel goes the wrong way or races, change `flip_right` or `flip_left`. If it still races, swap that motor's two encoder wires.
5. While you hold **Up**, the winch must wind cord **in**, from the underside of the spool. If not, change `flip_winch`. Do this before any rope work.
6. The brush must sweep **downhill** where it touches the roof. If not, change `flip_brush`. It turns whenever the robot moves, up or down, because a still brush would drag up against the shingles.
7. Try every stop, one at a time, while holding **Up** or **Down**. The motors must stop each time:
   - Press the red button.
   - Turn off your phone's Wi-Fi. It must stop within a second.
   - Tip the robot on its side.
   - Hold both wheels still for two seconds.
   - Holding **Down**: let the slack bar drop, press the bumper flap, and hold a hand 6 in below an edge sensor's normal height.

**Don't go on until all of these work, at your roof's slope.** The slack bar is the likeliest to fail: see [Safety](../README.md#safety).

Set `wheel_diameter` to what you measure over the tires with the robot's weight on them.

## 4. Try it low

Do the ramp test in the [assembly guide](ASSEMBLY.md) on a shingled board, with both ropes. **Look at the shingles before and after ten passes.** If you see bare spots or a pile of granules, don't use it on a roof, and please open an issue.

## 5. Brush a roof

Follow the last steps of the [assembly guide](ASSEMBLY.md). In short, with two people, on a dry day:

1. Get both ropes over from the ground, on two separate anchors.
2. Set the robot at the roof's edge from a tower or a footed ladder, with both ropes tight. Climb down and get everyone clear.
3. Hold **Up** until the brush is 3 ft above the eave. Your helper ties the stopper knot. Press **This is the start**.
4. Set how many feet to go up. Stop at least 2 ft short of the ridge, vents and skylights: the robot can't see them from below.
5. Press **Start this strip**. It winds up, then brushes down.
6. For the next strip, use the steering slider to lean a little to one side. When that runs out, move both anchors over.

If it stops with **"It slid down while stopped"**, the winch isn't holding. Stand clear, have your helper keep hold of the safety rope, and don't use it again until you know why.

## Try the page without a robot

```bash
python tools/demo.py
```

Then open `http://localhost:8080`. It needs only Python 3.9 or newer.
