"""Try the control page on your computer, with a simulated robot on a simulated roof.

    python tools/demo.py        then open http://localhost:8080
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import simroof  # noqa: E402  (this also makes firmware/ importable)
import web  # noqa: E402


async def main():
    r = simroof.Roof()
    await web.serve(r.brain, lambda: r.t, "127.0.0.1", 8080,
                    str(Path(__file__).parents[1] / "firmware/page.html"))
    print("Open http://localhost:8080 in your browser. Press Ctrl+C to finish.")
    while True:
        await asyncio.sleep(0.04)
        r.step()


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
