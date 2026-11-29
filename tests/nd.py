import asyncio,json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1180,'height':760}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(4000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500)
    L=lambda i,t:"{kind:'link',id:'%s',title:'%s',url:'https://%s.example',tags:[]}"%(i,t,i)
    await pg.evaluate("S.vault=[%s,%s,%s,{kind:'folder',id:'F',title:'مجلد',color:'#2ecc71',shape:0,children:[]}];S.settings.view='list';prep(S.vault);render()"%(L('a','A'),L('b','B'),L('c','C')))
    ids=lambda:pg.evaluate("[...document.querySelectorAll('#main .card[data-id]')].map(c=>c.dataset.id).join(',')")
    print('order',await ids())
    # drag a onto b => merged folder
    await pg.drag_and_drop('.card[data-id=a]','.card[data-id=b]'); await pg.wait_for_timeout(600)
    if await pg.is_visible('#dlg'): 
        print('dialog',await pg.inner_text('#dlg')); 
        await pg.fill('#dlg input[name=title]','مدموج') if await pg.query_selector('#dlg input[name=title]') else None
        await pg.click('[data-ok="1"]'); await pg.wait_for_timeout(300)
    s=await pg.evaluate("JSON.stringify(S.vault.map(n=>[n.id,n.title,n.kind,(n.children||[]).map(x=>x.id)]))"); print(s)
    ok('link on link makes folder',any(n[2]=='folder' and set(n[3])=={'a','b'} for n in json.loads(s)))
    await pg.keyboard.press('Enter'); await pg.mouse.click(600,700); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(200)
    ok('undo merge',await pg.evaluate("S.vault.filter(n=>n.kind=='link').length")==3)
    # drag to folder
    await pg.drag_and_drop('.card[data-id=c]','.card[data-id=F]'); await pg.wait_for_timeout(400)
    ok('drag into folder',await pg.evaluate("find('F').n.children.map(x=>x.id).join()")=='c', await pg.evaluate("JSON.stringify(S.vault.map(n=>n.id))"))
    print('errors',errs,sum(R),'/',len(R))
asyncio.run(main())
