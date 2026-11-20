"""QA screenshots. python blender/shoot.py <url> <out.png> [w h] [fullpage] [scroll_to_selector]"""
import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    url, out = sys.argv[1], sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 1440
    h = int(sys.argv[4]) if len(sys.argv) > 4 else 900
    full = len(sys.argv) > 5 and sys.argv[5] == 'full'
    sel = sys.argv[6] if len(sys.argv) > 6 else None
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        logs = []
        pg.on('console', lambda m: logs.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: logs.append(f'PAGEERROR: {e}'))
        await pg.goto(url, wait_until='networkidle')
        await pg.wait_for_timeout(3500)
        if full:
            hgt = await pg.evaluate('document.body.scrollHeight')
            for y in range(0, hgt, 500):
                await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(120)
            await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(800)
        if sel:
            await pg.evaluate(f"document.querySelector('{sel}').scrollIntoView()"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=out, full_page=full)
        for l in logs[:15]: print(l)
        await b.close()
asyncio.run(main())
