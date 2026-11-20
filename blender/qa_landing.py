import asyncio, os
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl'])
        pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://localhost:8765/index.html?lang=en', wait_until='networkidle'); await pg.wait_for_timeout(3000)
        H = await pg.evaluate('document.documentElement.scrollHeight')
        shots=[]
        for sel, off in [('#problem',0),('#solution',0),('#anatomy',0.35),('#anatomy',0.95),('#how',0),('#modular',0.25),('#aiot',0),('#impact',0),('#films',0),('#specs',0),('#faq',0)]:
            y = await pg.evaluate(f"(()=>{{const e=document.querySelector('{sel}');const r=e.getBoundingClientRect();return r.top+scrollY+{off}*(e.offsetHeight-innerHeight)}})()")
            # step scroll so scroll-triggered reveals fire
            cur = await pg.evaluate('scrollY')
            for k in range(1,9):
                await pg.evaluate(f'window.scrollTo(0,{cur+(y-cur)*k/8})'); await pg.wait_for_timeout(60)
            await pg.wait_for_timeout(1600)
            f=f'renders/qa_l_{len(shots):02d}.png'; await pg.screenshot(path=f); shots.append(f)
        print('height',H); print('\n'.join(errs[:10]))
        await b.close()
asyncio.run(m())
