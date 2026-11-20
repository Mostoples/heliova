import asyncio, os
from playwright.async_api import async_playwright
D = os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1600, 'height': 1000}, device_scale_factor=2)
        for lang in ('en', 'id'):
            await pg.goto(f'http://localhost:8765/app.html?demo=1&lang={lang}', wait_until='networkidle')
            await pg.wait_for_timeout(6000)
            await pg.screenshot(path=os.path.join(D, f'app_overview_{lang}.png'))
            await pg.evaluate("APP.go('array')"); await pg.evaluate("APP.plug()"); await pg.wait_for_timeout(3500)
            await pg.screenshot(path=os.path.join(D, f'app_array_{lang}.png'))
            await pg.evaluate("APP.go('twin')"); await pg.wait_for_timeout(5000)
            await pg.screenshot(path=os.path.join(D, f'app_twin_{lang}.png'))
        m = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=3)
        await m.goto('http://localhost:8765/app.html?demo=1&lang=en', wait_until='networkidle'); await m.wait_for_timeout(5000)
        await m.screenshot(path=os.path.join(D, 'app_mobile.png'))
        await b.close()
asyncio.run(main())
