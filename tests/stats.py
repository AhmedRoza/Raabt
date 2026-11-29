import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
SEED=open('/tmp/seed.txt',encoding='utf-8').read()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1366,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(6000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500)
    await pg.evaluate(SEED+"UI.tab='vault';setPath('vault',[]);render()"); await pg.wait_for_timeout(600)
    ok('home no longer shows the dashboard cards',await pg.evaluate("!document.querySelector('#main .dash')&&!document.querySelector('#main .stbar')"))
    await pg.evaluate("UI.tab='stats';render()"); await pg.wait_for_timeout(600)
    txt=await pg.evaluate("document.querySelector('#main').textContent")
    for label in ['الإحصائيات','الأكثر فتحًا','آخر ما فتحت','أكتر وأقل قسم فيه روابط','الروابط والتاجات','الإضافة على مدار 6 شهور']:
      ok('statistics page has '+label,label in txt)
    ok('totals tiles are there',await pg.evaluate("document.querySelectorAll('#main .stt').length")>=3)
    ok('one row per section',await pg.evaluate("document.querySelectorAll('#main .srow[data-act=gosec]').length")==4)
    ok('most-opened card lists real links',await pg.evaluate("document.querySelectorAll('#main .dr').length")>=6)
    ok('monthly chart has six bars',await pg.evaluate("document.querySelectorAll('#main .cbar').length")==6)
    before=await pg.evaluate("document.querySelector('#main .stt b').textContent.trim()")
    await pg.evaluate("S.vault.push({kind:'link',id:'NEW1',title:'N',url:'https://new.example',tags:['جديد'],opens:0});prep(S.vault);persist();render()"); await pg.wait_for_timeout(400)
    ok('numbers follow the data live',int(await pg.evaluate("document.querySelector('#main .stt b').textContent.trim()"))==int(before)+1)
    ok('tag count grows with the new tag',await pg.evaluate("document.querySelector('#main').textContent.includes('جديد')"))
    await pg.evaluate("document.querySelector('#main .srow[data-act=gosec]').click()"); await pg.wait_for_timeout(500)
    ok('clicking a section row jumps to that section',await pg.evaluate("UI.tab")!='stats',await pg.evaluate("UI.tab"))
    await pg.evaluate("S.settings.light=true;persist();applyTheme();UI.tab='stats';render()"); await pg.wait_for_timeout(500)
    ok('statistics page renders in light mode',await pg.evaluate("document.querySelectorAll('#main .cbar').length")==6 and await pg.evaluate("document.body.classList.contains('light')"))
    print('errors',errs); print(len(R)-sum(R),'failed of',len(R))
    await b.close()
asyncio.run(main())
