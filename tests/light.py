import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
SEED="""S.vault=[{kind:'link',id:'L1',title:'A',url:'https://a.example'},{kind:'folder',id:'F1',title:'F',children:[{kind:'link',id:'L2',title:'B',url:'https://b.example'},{kind:'link',id:'L3',title:'C',url:'https://c.example'}]}];S.imports=[{kind:'link',id:'I1',title:'I',url:'https://i.example'}];S.subjects=[{kind:'folder',subj:true,status:'reg',id:'S1',title:'مادة',children:[],color:'#2ecc71',shape:0}];S.secs=[{id:'xk1',title:'الكورسات',icon:'book',tree:[{kind:'link',id:'C1',title:'C',url:'https://c.example'}],st:null,stDef:'todo'}];prep(S.vault);prep(S.imports);prep(S.subjects);prep(S.secs[0].tree);1;"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1280,'height':860}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(6000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500)
    await pg.evaluate(SEED)
    bg=await pg.evaluate("getComputedStyle(document.body).backgroundColor")
    ok('default stays dark',bg in ('rgb(0, 0, 0)','rgb(9, 9, 12)'),bg)
    # light switch in settings
    await pg.click('nav button[data-tab=settings]'); await pg.wait_for_timeout(400)
    ok('light switch exists in settings',await pg.evaluate("!!document.querySelector('[data-act=lightmode]')"))
    await pg.click('[data-act=lightmode]'); await pg.wait_for_timeout(500)
    bg2=await pg.evaluate("getComputedStyle(document.body).backgroundColor")
    ok('light mode makes the background light',bg2 not in ('rgb(0, 0, 0)','rgb(9, 9, 12)') and await pg.evaluate("document.body.classList.contains('light')"),bg2)
    ok('text turns dark on light',await pg.evaluate("(()=>{const c=getComputedStyle(document.body).color.match(/\\d+/g).map(Number);return c[0]<80&&c[1]<80})()"))
    ok('light mode is saved in settings',await pg.evaluate("S.settings.light===true"))
    # every screen renders in light without errors
    for tab in ['vault','imports','subjects','xk1','images','settings','backup']:
      await pg.evaluate(f"UI.tab='{tab}';render()"); await pg.wait_for_timeout(200)
      ok('light mode renders '+tab,await pg.evaluate("document.querySelector('#main').children.length>0"))
    # dialogs and drag overlays in light
    await pg.evaluate("void addLink('vault','https://x.example')"); await pg.wait_for_timeout(400)
    ok('dialog readable in light',await pg.evaluate("(()=>{const d=document.querySelector('#dlg');const c=getComputedStyle(d).backgroundColor.match(/\\d+/g).map(Number);return c[0]>200&&getComputedStyle(document.querySelector('#dlg h3')).color.match(/\\d+/g).map(Number)[0]<90})()"))
    await pg.evaluate("document.querySelector('#dlg [data-x]').click()"); await pg.wait_for_timeout(300)
    ok('drag overlay uses the light palette',await pg.evaluate("(()=>{const v=document.querySelector('#veil');return v&&getComputedStyle(v).backgroundColor.replace(/\\s/g,'').startsWith('rgba(10,15,31')})()"),await pg.evaluate("getComputedStyle(document.querySelector('#veil')).backgroundColor"))
    # free colour picker, both modes
    await pg.evaluate("UI.tab='settings';render()"); await pg.wait_for_timeout(400)
    ok('colour pickers exist',await pg.evaluate("!!document.querySelector('[data-act=acpick]')&&!!document.querySelector('[data-act=ac2pick]')"))
    await pg.evaluate("(()=>{const i=document.querySelector('[data-act=acpick]');i.value='#ff6a00';i.dispatchEvent(new Event('input',{bubbles:true}))})()"); await pg.wait_for_timeout(400)
    ok('custom colour applies as the accent',await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()")=='#ff6a00',await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ac')"))
    ok('custom colour is saved',await pg.evaluate("S.settings.acCustom")=='#ff6a00')
    ok('custom colour survives switching to dark',await pg.evaluate("(()=>{S.settings.light=false;applyTheme();return getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()==='#ff6a00'&&!document.body.classList.contains('light')})()"))
    ok('custom colour survives switching back to light',await pg.evaluate("(()=>{S.settings.light=true;applyTheme();return getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()==='#ff6a00'&&document.body.classList.contains('light')})()"))
    await pg.evaluate("S.settings.acCustom='';S.settings.ac2Custom='';applyTheme();1")
    acv=await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()")
    ok('reset brings the theme colour back',acv.lower()==(await pg.evaluate("fixC(THEMES[0][1])")).lower(),acv+" / theme="+str(await pg.evaluate("S.settings.theme")))
    # statistics page
    await pg.evaluate("UI.tab='vault';setPath('vault',[]);render()"); await pg.wait_for_timeout(500)
    ok('home no longer carries the statistics card',await pg.evaluate("!document.querySelector('#main .stbar')"))
    ok('statistics have their own nav button with a fire icon',await pg.evaluate("(()=>{const b=document.querySelector('nav button[data-tab=stats]');return !!b&&!!b.querySelector('svg')&&!b.textContent.trim()})()"))
    await pg.click('nav button[data-tab=stats]'); await pg.wait_for_timeout(500)
    ok('statistics page opens',await pg.evaluate("UI.tab")=='stats' and await pg.evaluate("document.querySelector('#main').textContent.includes('الإحصائيات')"))
    ok('total counts every link in the program',await pg.evaluate("document.querySelector('#main .stt b').textContent.trim()")=='5',await pg.evaluate("document.querySelector('#main .stt b').textContent"))
    ok('one row per section with its own count',await pg.evaluate("document.querySelectorAll('#main .srow[data-id]').length")==4)
    ok('section rows carry the right counts',await pg.evaluate("[...document.querySelectorAll('#main .srow[data-id] b')].map(b=>b.textContent.trim()).join(',')")=='3,0,1,1',await pg.evaluate("[...document.querySelectorAll('#main .srow[data-id] b')].map(b=>b.textContent.trim()).join(',')"))
    # live update
    await pg.evaluate("S.vault.push({kind:'link',id:'L9',title:'N',url:'https://n.example'});prep(S.vault);persist();render()"); await pg.wait_for_timeout(400)
    ok('statistics follow the data live',await pg.evaluate("document.querySelector('#main .stt b').textContent.trim()")=='6')
    ok('clicking a section row opens that section',await pg.evaluate("(()=>{document.querySelector('#main .srow[data-id=xk1]').click();return true})()") and await pg.wait_for_timeout(400) is None and await pg.evaluate("UI.tab")=='xk1')
    print('errors',errs); print(len(R)-sum(R),'failed of',len(R))
    await b.close()
asyncio.run(main())
