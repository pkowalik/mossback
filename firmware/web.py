# A tiny web server for the control page. Runs on the Pico and on a computer.

import asyncio
import json

MAX = 2048


async def handle(reader, writer, bot, clock, page):
    code, kind, body = "404 Not Found", "application/json", b"{}"
    try:
        line = (await asyncio.wait_for(reader.readline(), 5)).decode().split(" ")
        if len(line) < 2:
            raise ValueError
        method, path = line[0], line[1]
        ours, size = False, 0
        for _ in range(40):
            h = (await asyncio.wait_for(reader.readline(), 5)).decode().strip().lower()
            if not h:
                break
            # Other web pages can't send this header, so they can't run the robot.
            if h.startswith("x-mossback:"):
                ours = True
            elif h.startswith("content-length:"):
                size = int(h.split(":")[1])
        if not 0 <= size <= MAX:
            raise ValueError
        data = json.loads(await asyncio.wait_for(reader.readexactly(size), 5)) if size else {}
        if method == "GET" and path == "/":
            code, kind, body = "200 OK", "text/html; charset=utf-8", None
        elif not ours:
            code = "403 Forbidden"
        elif method == "GET" and path == "/status":
            code, body = "200 OK", json.dumps(bot.status()).encode()
        elif method == "POST":
            now, known = clock(), True
            if path == "/hello":
                bot.hello(now)
            elif path == "/start":
                bot.start(now, float(data["feet"]), int(data.get("passes", 1)))
            elif path == "/drive":
                bot.drive(now, float(data["want"]))
            elif path == "/turn":
                bot.turn(now, float(data["degrees"]))
            elif path == "/stop":
                bot.stop()
            elif path == "/start-here":
                bot.reset_start()
            else:
                known = False
            if known:
                code, body = "200 OK", json.dumps(bot.status()).encode()
    except (ValueError, KeyError, TypeError, AttributeError):
        code, body = "400 Bad Request", b"{}"
    except (OSError, EOFError, asyncio.TimeoutError):
        code = None
    try:
        if code:
            writer.write(("HTTP/1.0 %s\r\nContent-Type: %s\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
                          % (code, kind)).encode())
            if body is None:           # send the page in pieces, to save memory
                with open(page, "rb") as f:
                    while True:
                        part = f.read(1024)
                        if not part:
                            break
                        writer.write(part)
                        await writer.drain()
            else:
                writer.write(body)
            await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except OSError:
            pass


async def serve(bot, clock, host="0.0.0.0", port=80, page="page.html"):
    async def one(reader, writer):
        await handle(reader, writer, bot, clock, page)
    return await asyncio.start_server(one, host, port)
