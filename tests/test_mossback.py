import asyncio
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import simroof as sr  # noqa: E402
import brain  # noqa: E402
import web  # noqa: E402

FT = 304.8


def go(feet=12, passes=1, **kw):
    r = sr.ready(sr.Roof(**kw))
    assert r.brain.start(r.t, feet, passes), r.brain.message
    return r


def until(r, test, limit=400):
    while not test(r):
        r.brain.hello(r.t)
        r.step()
        limit -= 0.04
        assert limit > 0, r.brain.message
    return r


@pytest.mark.parametrize("seed", range(8))
def test_cleans_a_strip_and_ends_where_it_started(seed):
    r = go(seed=seed)
    before = r.total(750, 0, 3200)
    sr.run(r, 900)
    assert "Strip done" in r.brain.message
    assert 0 < r.y < 90
    assert r.brain.far < 12 * FT + 30
    assert 1 - r.total(750, 0, 3200) / before > 0.9


@pytest.mark.parametrize("pitch", [14.0, 18.4, 26.6, 33.7])
def test_works_from_3_to_8_in_12(pitch):
    r = sr.run(go(pitch=pitch), 900)
    assert "Strip done" in r.brain.message


@pytest.mark.parametrize("pitch", [0, 8, 41, 50])
def test_wont_start_on_the_wrong_slope(pitch):
    r = sr.ready(sr.Roof(pitch=pitch))
    assert not r.brain.start(r.t, 12)
    assert r.out == (0.0, 0.0, False)


def test_brush_turns_whenever_the_robot_moves():
    """It rests on the shingles, so a still brush would drag up against them."""
    r = go(passes=2, tough=[(1000, 0.9)])
    ups = 0
    for _ in range(30000):
        r.brain.hello(r.t)
        r.step()
        speed, _, brush = r.out
        assert brush or not speed
        ups += speed > 0
        if r.brain.state == brain.IDLE:
            break
    assert r.brain.state == brain.IDLE and ups > 100


def test_warns_if_it_slides_while_stopped():
    r = until(go(), lambda r: r.y > 1500)
    r.brain.stop()
    sr.run(r, 2, until_idle=False)
    assert "slid" not in r.brain.message
    r.y -= 60
    sr.run(r, 0.2, until_idle=False)
    assert "slid" in r.brain.message and r.out == (0.0, 0.0, False)


def test_two_passes():
    r = go(passes=2)
    sr.run(r, 1500)
    assert r.brain.done == 2 and "Strip done" in r.brain.message


def test_steering_hits_a_line():
    r = go(seed=3)
    r.brain.turn(r.t, 8)
    until(r, lambda r: r.y > 2500)
    assert r.heading == pytest.approx(8, abs=2.5)
    assert r.x > 950              # to the right, facing uphill
    r.brain.turn(r.t, 90)
    assert r.brain.steer == brain.STEER_LIMIT


def test_stops_without_the_phone():
    r = until(go(), lambda r: r.y > 800)
    sr.run(r, 1.0, keep_talking=False)
    assert r.brain.state == brain.IDLE and "phone" in r.brain.message
    assert r.out == (0.0, 0.0, False)


def test_red_button_and_no_surprise_restart():
    r = until(go(), lambda r: r.y > 800)
    r.powered = False
    sr.run(r, 0.2, until_idle=False)
    assert r.brain.state == brain.IDLE
    r.powered = True
    sr.run(r, 5, until_idle=False)
    assert r.brain.state == brain.IDLE and r.out == (0.0, 0.0, False)


@pytest.mark.parametrize("accel", [(0, 0, 0.1), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-0.45, 0, 0.9)])
def test_stops_when_dropped_or_tipped(accel):
    r = until(go(), lambda r: r.y > 800)
    r.accel = accel
    sr.run(r, 1.5, until_idle=False)
    assert r.brain.state == brain.IDLE
    assert not r.brain.start(r.t, 12)


def test_tough_moss_is_left_alone():
    r = sr.run(go(tough=[(1500, 1.0)]), 900)
    assert "gently" in r.brain.message
    assert r.y > 1500


def test_sees_the_eave():
    # Put down 700 mm up, but the eave is really just below that
    r = sr.Roof(eave=-330)
    r.place(750, 0)
    sr.ready(r)
    assert r.brain.start(r.t, 12)
    until(r, lambda r: r.brain.state == brain.BRUSH)
    r.sense_edges = lambda: [80.0, 400.0] if r.y < 600 else [80.0, 80.0]
    sr.run(r, 900)
    assert "eave" in r.brain.message
    assert r.y > 600


def test_slack_rope_stops_the_winch():
    r = until(go(), lambda r: r.brain.state == brain.BRUSH and r.y < 3000)
    r.frozen = True
    sr.run(r, 60)
    assert r.brain.state == brain.IDLE
    assert r.rope < 60


def test_stops_paying_out_even_if_the_slack_switch_fails():
    r = until(go(), lambda r: r.brain.state == brain.BRUSH and r.y < 3000)
    r.frozen, r.switch_broken = True, True
    most = 0
    for _ in range(3000):
        r.brain.hello(r.t)
        r.step()
        most = max(most, r.rope)
    assert r.brain.state == brain.IDLE and most < 100


def test_caught_rope_going_up():
    r = go()
    r.caught = 1500
    sr.run(r, 200)
    assert "climb" in r.brain.message


def test_bump_backs_away():
    r = until(go(), lambda r: r.brain.state == brain.BRUSH and r.y < 2500)
    y = r.y
    r.bumped = True
    sr.run(r, 60, until_idle=False)
    assert r.brain.state == brain.IDLE and r.y > y


def test_driving_down_stops_at_the_eave():
    r = sr.ready(sr.Roof())
    for _ in range(3000):
        r.brain.drive(r.t, -1)
        r.step()
    assert r.y > r.eave + sr.AHEAD - 10
    y = r.y
    for _ in range(100):
        r.brain.drive(r.t, 1)
        r.step()
    assert r.y > y + 60


def test_bad_requests():
    r = sr.ready(sr.Roof())
    for feet in (0, -3, 100, float("nan"), float("inf")):
        assert not r.brain.start(r.t, feet)
    r.brain.drive(r.t, float("nan"))
    r.brain.turn(r.t, float("nan"))
    assert r.brain.state == brain.IDLE and r.brain.steer == 0


def test_heading_sign():
    assert brain.slope((0.4, 0.1, 0.9))[1] > 0
    assert brain.slope((0.5, 0, 0.866))[0] == pytest.approx(30, abs=0.1)


async def ask(port, method, path, body=b"", ours=True):
    r, w = await asyncio.open_connection("127.0.0.1", port)
    w.write(f"{method} {path} HTTP/1.1\r\nHost: x\r\n{'X-Mossback: 1' if ours else 'A: b'}\r\n"
            f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
    await w.drain()
    out = (await r.read()).decode()
    w.close()
    return int(out.split(" ")[1]), out.split("\r\n\r\n", 1)[1]


def test_web():
    async def go():
        r = sr.ready(sr.Roof())
        s = await web.serve(r.brain, lambda: r.t, "127.0.0.1", 0, str(ROOT / "firmware/page.html"))
        port = s.sockets[0].getsockname()[1]
        assert "Mossback" in (await ask(port, "GET", "/"))[1]
        assert (await ask(port, "POST", "/start", b'{"feet":12}', ours=False))[0] == 403
        assert r.brain.state == brain.IDLE
        for bad in (b"{", b"[]", b"{}", b'{"feet":"x"}', b'{"feet":null}'):
            assert (await ask(port, "POST", "/start", bad))[0] == 400
        code, body = await ask(port, "POST", "/start", b'{"feet":12,"passes":1}')
        assert code == 200 and json.loads(body)["state"] == brain.UP
        assert json.loads((await ask(port, "POST", "/stop"))[1])["state"] == brain.IDLE
        assert (await ask(port, "POST", "/nope"))[0] == 404
        s.close()
    asyncio.run(go())


def test_page_fits_in_the_picos_memory():
    assert (ROOT / "firmware/page.html").stat().st_size < 12000
    assert math.isfinite(brain.LONGEST)
