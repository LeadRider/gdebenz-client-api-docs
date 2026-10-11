import asyncio
import sys

sys.path.insert(0, ".")

from providers.gdebenz import GdeBenzProvider


async def main():
    p = GdeBenzProvider()
    nearby = await p.nearby(55.75, 37.60, 5)
    print("nearby:", len(nearby))
    for s in nearby[:3]:
        print(" ", s["brand"], s["status"], s["prices"])

    bbox = await p.bbox(55.7, 37.5, 55.8, 37.7)
    print("bbox:", len(bbox))
    if bbox:
        print(" ", bbox[0]["name"], bbox[0]["prices"])

    await p.close()


asyncio.run(main())
