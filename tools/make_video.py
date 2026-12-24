"""Make the demo video from a simulated job: three strips of a mossy roof.

    pip install cairocffi     (ffmpeg must be installed too)
    python tools/make_video.py docs/simulation.mp4
"""

import math
import subprocess
import sys
from pathlib import Path

import cairocffi as cairo

sys.path.insert(0, str(Path(__file__).parent))

import simroof as sr  # noqa: E402

W, H, FPS = 1280, 720, 24
INK, DIM, CREAM = (0.10, 0.14, 0.09), (0.34, 0.38, 0.31), (0.96, 0.93, 0.84)
MOSS, SHELL, RED = (0.36, 0.52, 0.16), (0.24, 0.36, 0.16), (0.72, 0.13, 0.10)
S, LEFT, EAVE_Y = 0.118, 60, 632           # px per mm, x of the roof's left edge, y of the eave
STRIPS = (420, 580, 740)
FEET = 9.5


def main(out_file):
    r = sr.Roof(length=4500, across=5200, seed=7, tough=[])
    first = [row[:] for row in r.moss]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", out_file], stdin=subprocess.PIPE)
    X = lambda mm: LEFT + mm * S
    Y = lambda mm: EAVE_Y - (mm - r.eave) * S
    ridge = Y(r.length)

    def text(x, y, s, size, colour=INK, bold=False):
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        c.set_source_rgb(*colour)
        c.move_to(x, y)
        c.show_text(s)

    def box(x, y, w, h, colour):
        c.rectangle(x, y, w, h)
        c.set_source_rgb(*colour)
        c.fill()

    # The roof itself never changes, so it's drawn once
    base = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    b, c = c, cairo.Context(base)
    c.set_source_rgb(0.86, 0.91, 0.93)
    c.paint()
    box(X(0), EAVE_Y, r.across * S, 90, (0.93, 0.90, 0.82))
    box(X(0), ridge, r.across * S, EAVE_Y - ridge, (0.42, 0.42, 0.43))
    c.set_source_rgb(0.33, 0.33, 0.35)
    c.set_line_width(1)
    course = 143 * S
    for k in range(int((EAVE_Y - ridge) / course) + 1):
        y = EAVE_Y - k * course
        c.move_to(X(0), y)
        c.line_to(X(r.across), y)
        for q in range(18):
            x = X(0) + (q + (k % 2) / 2) * 305 * S
            if x < X(r.across):
                c.move_to(x, y)
                c.line_to(x, max(ridge, y - course))
    c.stroke()
    box(X(0) - 6, ridge - 9, r.across * S + 12, 11, (0.28, 0.28, 0.30))
    box(X(0) - 6, EAVE_Y - 2, r.across * S + 12, 12, (0.97, 0.97, 0.96))
    c = b
    roll = [0.0]

    def draw(caption, times, ropes=True):
        c.set_source_surface(base, 0, 0)
        c.paint()
        k = sr.CELL * S
        for j, row in enumerate(r.moss):
            y = EAVE_Y - (j + 1) * k
            for i, d in enumerate(row):
                if d > 1.2:
                    c.set_source_rgba(MOSS[0] - d * 0.006, MOSS[1] - d * 0.007, MOSS[2], min(0.95, 0.25 + d / 11))
                    c.rectangle(X(0) + i * k, y, k + 0.5, k + 0.5)
                    c.fill()
        x, y = X(r.x), Y(r.y)
        if ropes:
            for colour, off, wide in ((0.95, 0.95, 0.90), -3, 2.2), ((0.93, 0.45, 0.10), 3, 2.2):
                c.set_source_rgb(*colour)
                c.set_line_width(wide)
                c.move_to(x + off, y - 20)
                c.line_to(X(anchor) + off, ridge - 6)
                c.stroke()
        c.save()
        c.translate(x, y)
        c.rotate(math.radians(r.heading))
        c.scale(S, S)
        roll[0] += r.spin * 1.7
        for side in (-1, 1):
            c.rectangle(side * 119 - 28, -100, 56, 120)
        c.set_source_rgb(0.13, 0.13, 0.14)
        c.fill()
        c.rectangle(-90, 165, 180, 85)
        c.set_source_rgb(0.93, 0.87, 0.62)
        c.fill()
        c.set_source_rgb(0.60, 0.52, 0.30)
        c.set_line_width(8)
        for q in range(5):
            yy = 165 + (roll[0] * 12 + q * 17) % 85
            c.move_to(-90, yy)
            c.line_to(90, yy)
        c.stroke()
        c.save()
        c.scale(92, 150)
        c.arc(0, -0.05, 1, 0, 7)
        c.restore()
        c.set_source_rgb(*SHELL)
        c.fill()
        c.rectangle(-90, -20, 180, 34)
        c.set_source_rgb(*CREAM)
        c.fill()
        c.arc(-45, -95, 18, 0, 7)
        c.set_source_rgb(*RED)
        c.fill()
        c.restore()
        tx = 730
        text(tx, 100, "Mossback", 54, SHELL, True)
        text(tx, 136, "Soft moss brushing from the ground", 23, DIM)
        text(tx, 236, caption, 30, bold=True)
        text(tx, 270, f"{max(0, r.y - r.y0) / 304.8:.0f} ft up the roof, " + ("real speed" if times == 1 else f"sped up {times:.0f}x"), 22, DIM)
        text(tx, 340, "Brush", 20, DIM)
        on = r.out[2]
        text(tx + 90, 340, "turning, always downhill" if on else "off", 20, SHELL if on else INK, True)
        text(tx, 376, "How thick the moss was in this strip", 20, DIM)
        for n, a in sorted(r.brain.load.items()):
            f = min(1.0, a / sr.brain.JAM_AMPS)
            colour = (0.75, 0.22, 0.17) if f > 0.8 else (0.85, 0.58, 0.17) if f > 0.55 else MOSS
            box(tx + n * 12, 480 - f * 84, 10.5, f * 84 + 1, colour)
        box(tx, 481, 12 * 30, 3, INK)
        text(tx, 508, "start", 17, DIM)
        text(tx + 325, 508, "top", 17, DIM)
        text(tx, 566, "White: winch cord.  Orange: safety rope.", 19, DIM)
        text(LEFT, 694, "SIMULATION. No robot has been built yet. Moss removal is only illustrated.", 22, RED, True)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))

    def tick(caption, times):
        steps = max(1, round(times / FPS / 0.04))
        for _ in range(steps):
            r.brain.hello(r.t)
            r.step(times / FPS / steps)
        draw(caption, times)

    for n, x in enumerate(STRIPS):
        x = x + 1500
        anchor = x
        r.place(x, 920)              # the brush starts 3 ft above the eave
        r.brain.reset_start()
        for _ in range(int(FPS * (2.3 if n == 0 else 2.2))):
            tick("Waiting until it sits still" if n == 0 else "Moved over one brush width", 1)
        if not r.brain.start(r.t, FEET):
            sys.exit(r.brain.message)
        while r.brain.state == sr.brain.UP:
            tick("Winding itself up", 14)
        while r.brain.state != sr.brain.IDLE:
            tick("Brushing down, one strip at a time", 14 if n else 10)
    for _ in range(FPS * 4):
        tick("Three strips done", 1)
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    before = sum(map(sum, first))
    print(f"Saved {out_file}: {r.t:.0f} s of robot time. {r.brain.message}. Moss left on the whole roof: {r.total() / before:.0%}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
