"""Walks through the page the way a visitor and the caretaker would. python tests/flows.py [address] (needs Playwright)."""
import asyncio, sys
from playwright.async_api import async_playwright
U = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8080/'; bad = []
def ok(c, m): print('  ok  ' if c else ' FAIL ', m); c or bad.append(m)
SMALL = """[...document.querySelectorAll('button,input,a')].filter(e=>e.offsetParent&&!e.closest('#spots')).filter(e=>{const r=e.getBoundingClientRect();return r.height<43.5||r.width<41.5}).map(e=>(e.id||e.textContent||e.className)+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height))"""
async def page(b, w, h, lang, extra='', init=''):
    c = await b.new_context(viewport={'width': w, 'height': h}, has_touch=w < 600); g = await c.new_page(); g.set_default_timeout(60000); g.errs = []
    g.on('pageerror', lambda e: g.errs.append(str(e)[:300])); g.on('console', lambda m: g.errs.append(m.text[:300]) if m.type == 'error' or 'INVALID' in m.text else None); g.on('requestfailed', lambda r: g.errs.append('failed ' + r.url))
    if init: await g.add_init_script(init)
    await g.goto(f'{U}?hold&lang={lang}{extra}'); await g.wait_for_function("!document.querySelector('#load')", timeout=120000); return g
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for w, h, lang in ((390, 844, 'en'), (1280, 800, 'zh')):
            print(w, lang); g = await page(b, w, h, lang); E = g.evaluate; settle = 'oneBuilding.settle()'
            ok(await E('document.documentElement.scrollWidth<=innerWidth'), 'no sideways scrolling'); ok((s := await E(SMALL)) == [], f'buttons big enough {s}')
            await g.click('[data-floor="5"]'); await E('oneBuilding.run(1.3)'); await g.click('[data-floor="1"]'); ok(await E('oneBuilding.S.lift.queue.length') == 1, 'second floor waits its turn')
            await E(settle); ok(await E('oneBuilding.S.lift.floor') == 1, 'lift ends at 1'); ok(await g.inner_text('#ind') == '1', 'indicator says 1')
            ok(await g.inner_text('#nl') in ('Flat 1', '1号'), 'the lift offers the flats on this floor'); await g.click('#nr'); await E(settle); ok(await E('oneBuilding.S.view.flat') == 2, 'its button opens the flat')
            await g.click('[data-do=back]'); await E(settle); await g.click('[data-floor="3"]'); await E(settle); await g.screenshot(path=f'/tmp/lift{w}.png', timeout=90000); await g.mouse.click(w*.16 if w < 600 else w*.36, h*.38); await E(settle); ok(await E('oneBuilding.S.view.flat') == 5, 'tapping a front door opens the flat')
            await g.click('[data-do=back]'); await E(settle)
            await g.fill('#range', '1000'); await E(settle); ok(await E('Object.entries(oneBuilding.S.t).filter(e=>e[1]===1).length') == 8, 'eight homes full'); await g.fill('#range', '0'); await E(settle); ok(await E('Object.values(oneBuilding.S.t).every(v=>v===0)'), 'all empty again'); await g.fill('#range', '1000'); await E(settle)
            await g.mouse.click(w*.12 if w < 600 else w*.25, h*.4); await E(settle); ok(await E('oneBuilding.S.view.type') == 'flat', 'tapping a home visits it')
            for n in (1, 2, 3, 5, 6, 7, 8, 10):
                await E(f'oneBuilding.visit({n});oneBuilding.settle()'); r = await E("[...document.querySelectorAll('#spots button')].map(b=>b.getBoundingClientRect()).filter(r=>r.x>-5&&r.right<innerWidth+5&&r.y>60&&r.bottom<document.querySelector('#plate').getBoundingClientRect().top+8).length"); ok(r == 3, f'flat {n}: three dots in clear view ({r})')
            await g.click('#spots button >> nth=1', force=True); ok(await E("document.querySelector('#line').textContent.length") > 5, 'a dot tells you something')
            await E('oneBuilding.visit(4);oneBuilding.settle()'); await g.click('[data-do=ask]'); await g.click('#send'); ok(await g.is_visible('.err'), 'a viewing needs a name')
            await g.fill('#an', 'Ada'); await g.click('[data-day="2"]'); ok(await g.is_disabled('[data-slot="3"]'), 'a taken time cannot be picked'); ok((s := await E(SMALL)) == [], f'form buttons big enough {s}'); await g.click('#send'); ok(not await g.is_visible('#dlg'), 'viewing asked for')
            await g.click('#b-desk'); ok('Ada' in await g.inner_text('.bk'), 'it is in the caretaker’s book'); ok((s := await E(SMALL)) == [], f'desk buttons big enough {s}'); await g.click('[data-yes] >> nth=-1'); await g.click('[data-key="9"]'); await g.screenshot(path=f'/tmp/desk{w}.png', timeout=90000); await g.click('[data-x]'); await E('oneBuilding.visit(9);oneBuilding.settle()'); ok(await g.locator('[data-do=edit]').count() == 0, 'a flat the caretaker let can’t be taken')
            await E('oneBuilding.visit(4);oneBuilding.settle()'); await g.click('[data-do=edit]'); await g.click('[data-set=paper] >> nth=6'); await E(settle); ok((s := await E(SMALL)) == [], f'editor buttons big enough {s}'); await g.screenshot(path=f'/tmp/edit{w}.png', timeout=90000)
            await g.click('[data-tab=door]'); await g.click('[data-set=door] >> nth=3'); await g.fill('#nm', '<b>A very long name indeed</b>'[:28]); await g.click('[data-tab=mat]'); await g.fill('#mt', '欢迎回家' if lang == 'zh' else 'WIPE YOUR FEET'); await g.click('[data-set=thing] >> nth=2'); await E(settle); await g.screenshot(path=f'/tmp/door{w}.png', timeout=90000)
            ok('<' not in await E('oneBuilding.S.home.name'), 'odd characters are dropped'); await g.click('[data-do=save]'); await g.wait_for_selector('#dlg img'); ok(await E("document.querySelector('#dlg img').naturalHeight") == 1440, 'picture made'); open(f'/tmp/pic{w}.jpg', 'wb').write(__import__('base64').b64decode((await E("document.querySelector('#dlg img').src")).split(',')[1])); await g.click('[data-x]')
            l = await E("import('./js/rules.js').then(R=>R.toLink(oneBuilding.S.home)).catch(()=>null)")
            await g.click('[data-do=done]'); await E(settle)
            await g.click('#b-lang'); ok(await E('document.documentElement.lang') == ('zh-CN' if lang == 'en' else 'en'), 'language switches'); await g.click('#b-about'); ok('Tidewright' in await g.inner_text('#dlg'), 'concept note'); await g.click('[data-x]')
            await E("(()=>{const e=oneBuilding.stage().gl.getExtension('WEBGL_lose_context');window.__l=e;e.loseContext()})()"); await g.wait_for_timeout(300); await E('__l.restoreContext()'); await g.wait_for_timeout(2500); await E('oneBuilding.paint()'); await g.screenshot(path=f'/tmp/lost{w}.png', timeout=90000); ok(await E('!oneBuilding.stage().gl.isContextLost()&&oneBuilding.stage().tris>1e5'), 'comes back after the graphics are lost')
            ok(g.errs == [], f'no errors {g.errs[:3]}'); await g.context.close()
        g = await page(b, 390, 844, 'en', '#home=not-a-link', "Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})"); await g.evaluate('oneBuilding.visit(4)'); await g.click('[data-do=edit]'); ok(g.errs == [], f'works with storage blocked and a broken link {g.errs[:2]}'); await g.context.close()
        g = await page(b, 390, 844, 'zh', '&flat'); await g.click('#sd'); ok(await g.is_visible('.board'), 'without 3D, the desk still works'); await g.context.close(); await b.close()
    print('\nFAILED: ' + '; '.join(bad) if bad else '\nAll good'); sys.exit(bool(bad))
asyncio.run(main())
