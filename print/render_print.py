"""Render poster/brochure HTML to PNG + PDF. python print/render_print.py [poster|brochure]"""
import asyncio, os, sys
from playwright.async_api import async_playwright
D = os.path.dirname(os.path.abspath(__file__))
JOBS = {'poster': ('poster.html', 2100, 2970, 'heliova_poster'),
        'brochure': ('brochure.html', 1754, 1240, 'heliova_brochure')}
async def main(names):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for n in names:
            f, w, h, out = JOBS[n]
            pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
            await pg.goto('file:///' + os.path.join(D, f).replace(os.sep, '/'), wait_until='networkidle')
            await pg.wait_for_timeout(1500)
            sh = await pg.evaluate('document.documentElement.scrollHeight')
            print(n, 'content height', sh, 'target', h)
            if n == 'poster':
                await pg.screenshot(path=os.path.join(D, out + '.png'), clip={'x': 0, 'y': 0, 'width': w, 'height': h})
                await pg.pdf(path=os.path.join(D, out + '.pdf'), width=f'{w}px', height=f'{h}px', print_background=True, page_ranges='1')
            else:
                await pg.pdf(path=os.path.join(D, out + '.pdf'), width='297mm', height='210mm', print_background=True)
                pages = await pg.query_selector_all('.page')
                for i, el in enumerate(pages):
                    await el.screenshot(path=os.path.join(D, f'{out}_p{i + 1}.png'))
            await pg.close()
        await b.close()
asyncio.run(main(sys.argv[1:] or list(JOBS)))
