# Mossback. Copy every file in this folder to a Raspberry Pi Pico 2 W or
# Pico W running MicroPython.

import asyncio
import json
import os
import struct
import time

import machine
import network
from machine import ADC, I2C, PWM, Pin

import brain
import web
from vl53l0x_nb import VL53L0X

SETTINGS = {
    "wifi_name": "Mossback",
    "wifi_password": "",       # filled in the first time it starts
    "country": "US",
    "wheel_diameter": 118.0,   # mm over the tires, with the robot's weight on them
    "counts_per_turn": 11 * 103,
    "flip_right": False, "flip_left": False, "flip_winch": False, "flip_brush": False,
    "accel_axes": [2, 1, 3],   # which sensor axis points uphill, left and out. Minus means reversed
    "winch_mm_s": 110.0,       # cord speed of the free winch at full power on 9 V
}

GRIP = 0.35                          # share of stall torque that the wheels may use
FREE = 82 * 103 * 0.75 / 60 * 11     # counts/s of a free wheel motor on 9 V


def load_settings():
    s = dict(SETTINGS)
    try:
        with open("settings.json") as f:
            s.update(json.load(f))
    except OSError:
        pass
    if len(s["wifi_password"]) < 8:
        letters = "abcdefghjkmnpqrstuvwxyz23456789"
        s["wifi_password"] = "".join(letters[b % len(letters)] for b in os.urandom(10))
    with open("settings.json", "w") as f:
        json.dump(s, f)
    return s


class WheelMotor:
    def __init__(self, pwm, in1, in2, a, b, flip):
        self.pwm = PWM(Pin(pwm))
        self.pwm.freq(20000)
        self.in1, self.in2 = Pin(in1, Pin.OUT, value=0), Pin(in2, Pin.OUT, value=0)
        self.b = Pin(b, Pin.IN, Pin.PULL_UP)
        self.sign = -1 if flip else 1
        self.count = self.seen = 0
        self.speed = self.push = 0.0
        Pin(a, Pin.IN, Pin.PULL_UP).irq(self.tick, Pin.IRQ_RISING, hard=True)

    def tick(self, _):
        if self.b.value():
            self.count -= 1
        else:
            self.count += 1

    def run(self, target, dt):
        """target in counts/s, uphill positive."""
        now = self.count
        self.speed += 0.4 * ((now - self.seen) / dt - self.speed)
        self.seen = now
        target *= self.sign
        if target == 0:
            self.push = 0.0
            self.set(0.0)
            return
        miss = (target - self.speed) / FREE
        self.push = max(-0.4, min(0.4, self.push + 2.5 * miss * dt))
        d = target / FREE + miss + self.push
        # Torque goes with how far the push is ahead of the speed, so this keeps
        # the wheels gentle: they'd sooner stop than scrape the shingles.
        now = self.speed / FREE
        d = max(now - GRIP, min(now + GRIP, d))
        self.set(max(-1.0, min(1.0, d)))

    def set(self, d):
        self.in1.value(1 if d > 0 else 0)
        self.in2.value(1 if d < 0 else 0)
        self.pwm.duty_u16(int(abs(d) * 65535))


class Driver:
    """DRV8871. Eases up to speed, and stops at once."""

    def __init__(self, in1, in2, flip, rate):
        self.pins = PWM(Pin(in1)), PWM(Pin(in2))
        for p in self.pins:
            p.freq(20000)
            p.duty_u16(0)
        self.sign, self.rate, self.now = -1 if flip else 1, rate, 0.0

    def run(self, goal, dt):
        goal = max(-1.0, min(1.0, goal)) * self.sign
        if goal == 0 or goal * self.now < 0:
            self.now = 0.0
        self.now += max(-self.rate * dt, min(self.rate * dt, goal - self.now))
        level = int(abs(self.now) * 65535)
        self.pins[0].duty_u16(level if self.now > 0 else 0)
        self.pins[1].duty_u16(level if self.now < 0 else 0)


class Winch:
    """Winds the cord to match the speed that the wheels measure."""

    def __init__(self, driver, full):
        self.driver, self.full, self.extra = driver, full, 0.0

    def run(self, speed, measured, dt):
        if abs(speed) < 1:
            self.extra = 0.0
            self.driver.run(0, dt)
            return
        self.extra = max(-0.5, min(0.5, self.extra + 1.0 * (speed - measured) / self.full * dt))
        d = speed / self.full + self.extra
        # Never wind the wrong way just to correct a speed
        self.driver.run(max(0.15, d) if speed > 0 else min(-0.15, d), dt)


class Senses:
    IMU, METER = 0x6A, 0x40

    def __init__(self, i2c, axes):
        self.i2c, self.axes = i2c, axes
        if i2c.readfrom_mem(self.IMU, 0x0F, 1)[0] != 0x6C:
            raise OSError("Tilt sensor not found")
        i2c.writeto_mem(self.IMU, 0x12, b"\x44")
        i2c.writeto_mem(self.IMU, 0x10, b"\x40")
        # Current sensor with a 0.1 ohm resistor: 320 mV range, averaging 8 readings
        i2c.writeto_mem(self.METER, 0x00, struct.pack(">H", 0x3DDF))

    def accel(self):
        raw = struct.unpack("<3h", self.i2c.readfrom_mem(self.IMU, 0x28, 6))
        return tuple((raw[abs(a) - 1] if a > 0 else -raw[abs(a) - 1]) * 0.000061 for a in self.axes)

    def amps(self):
        raw = struct.unpack(">h", self.i2c.readfrom_mem(self.METER, 0x01, 2))[0]
        return abs(raw) * 0.00001 / 0.1


class Edges:
    """The two VL53L0X sensors that look down at the roof beside the brush.
    One that stops answering counts as past the eave, so the robot stops."""

    STALE = 300                          # ms without a new reading

    def __init__(self, i2c, resets):
        self.sensors, self.pins = [], [Pin(p, Pin.OUT, value=0) for p in resets]
        time.sleep_ms(10)
        for n, pin in enumerate(self.pins):   # both start at 0x29, so wake and move one at a time
            pin.value(1)
            time.sleep_ms(10)
            i2c.writeto_mem(0x29, 0x8A, bytes([0x30 + n]))
            self.sensors.append(VL53L0X(i2c, 0x30 + n, 0.1))
        self.mm = [999.0] * len(resets)
        self.when = [time.ticks_ms()] * len(resets)

    def read(self):
        now = time.ticks_ms()
        for n, s in enumerate(self.sensors):
            try:
                if not s.range_started:
                    s.start_range_request()
                elif s.reading_available():
                    self.mm[n], self.when[n] = float(s.get_range_value()), now
            except (OSError, RuntimeError, TypeError):
                pass
            if time.ticks_diff(now, self.when[n]) > self.STALE:
                self.mm[n] = 999.0
        return self.mm


def clock():
    """Seconds since it started. Safe for days of running."""
    global _ticks, _seconds
    t = time.ticks_ms()
    _seconds += time.ticks_diff(t, _ticks) / 1000
    _ticks = t
    return _seconds


_ticks, _seconds = time.ticks_ms(), 0.0


class Bot(brain.Brain):
    origin = 0.0

    def reset_start(self):
        if self.state == brain.IDLE:
            self.origin += self.pos
        super().reset_start()


async def control(bot, right, left, winch, brush, standby, senses, edges, slack, bump, stop, mm, dog):
    last, misses, before, measured = clock(), 0, 0.0, 0.0
    accel, amps = (0, 0, 0), 0.0
    while True:
        await asyncio.sleep_ms(20)
        now = clock()
        dt, last = max(0.001, now - last), now
        powered = stop.read_u16() > 30000      # about 3 V while the red button is released
        try:
            accel, amps, misses = senses.accel(), senses.amps(), 0
        except OSError:
            misses += 1
            if misses > 5:                     # no tilt sensor means no moving
                accel = (0, 0, 0)
        ground = (right.count * right.sign + left.count * left.sign) / 2 * mm
        measured += 0.3 * ((ground - before) / dt - measured)
        before = ground
        # The switches open when pressed, so a broken wire also reads as pressed
        speed, turn, sweep = bot.step(now, ground - bot.origin, amps, accel, slack.value() == 1,
                                      bump.value() == 1, edges.read(), powered)
        standby.value(1 if speed else 0)
        pull = speed * (0.95 if speed > 0 else 1.1)     # the wheels help to keep the cord tight
        if abs(speed) < 1:
            turn = 0.0
            pull = -15.0 if speed < 0 else 0.0          # creep down to take up slack
        # Positive turns are clockwise seen from above. Right and left are as seen facing uphill
        right.run((pull - turn) / mm, dt)
        left.run((pull + turn) / mm, dt)
        winch.run(speed, measured, dt)
        brush.run(1 if sweep else 0, dt)
        dog.feed()


async def main():
    s = load_settings()
    right = WheelMotor(2, 3, 4, 16, 17, s["flip_right"])
    left = WheelMotor(5, 6, 7, 18, 19, s["flip_left"])
    standby = Pin(8, Pin.OUT, value=0)
    brush = Driver(10, 11, s["flip_brush"], 2.0)
    winch = Winch(Driver(12, 13, s["flip_winch"], 3.0), s["winch_mm_s"])
    slack, bump = Pin(14, Pin.IN, Pin.PULL_UP), Pin(15, Pin.IN, Pin.PULL_UP)
    i2c = I2C(0, sda=Pin(20), scl=Pin(21), freq=400000)
    edges = Edges(i2c, (22, 9))
    senses = Senses(i2c, s["accel_axes"])
    bot = Bot()
    network.country(s["country"])
    ap = network.WLAN(network.AP_IF)
    ap.config(ssid=s["wifi_name"], password=s["wifi_password"])
    ap.active(True)
    while not ap.active():
        await asyncio.sleep_ms(100)
    print("Wi-Fi name: %s\nPassword:   %s\nThen open:  http://%s" % (
        s["wifi_name"], s["wifi_password"], ap.ifconfig()[0]))
    await web.serve(bot, clock)
    Pin("LED", Pin.OUT).value(1)
    mm = 3.14159 * s["wheel_diameter"] / s["counts_per_turn"]
    # If the program ever hangs, this restarts the Pico, which turns the motors off.
    dog = machine.WDT(timeout=2000)
    await control(bot, right, left, winch, brush, standby, senses, edges, slack, bump, ADC(26), mm, dog)


asyncio.run(main())
