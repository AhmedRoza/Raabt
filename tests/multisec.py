import asyncio,json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
SEED="""S.vault=[{kind:'link',id:'L1',title:'A',url:'https://a.example'}];S.imports=[{kind:'link',id:'I1',title:'I',url:'https://i.example'}];S.subjects=[];S.secs=[];S.bk={};S.trash=[];window.__appDir='C:\\\\Raabt';ensureKhazna();prep(S.vault);prep(S.imports);prep(S.subjects);for(const x of S.secs)prep(x.tree);window.__saved=[];B.saveTo=async(n,d,dir)=>{__saved.push({n,d,dir});return true};1;"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1366,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(8000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(600)
    await pg.evaluate(SEED); await pg.wait_for_timeout(300)

    # create three sections from the settings page, like he would
    for name in ['الكورسات','الشغل','أفلام']:
      await pg.evaluate("UI.tab='settings';render()"); await pg.wait_for_timeout(150)
      await pg.click('[data-act=secadd]'); await pg.wait_for_timeout(250)
      await pg.fill('#dlg input[name=title]',name); await pg.click('[data-ok="1"]'); await pg.wait_for_timeout(300)
    ok('three new sections were created',await pg.evaluate("S.secs.filter(x=>!x.builtin).length===3"),await pg.evaluate("JSON.stringify(S.secs.map(x=>x.title))"))
    ok('each new section opens like a fresh vault',await pg.evaluate("(()=>{const ids=S.secs.filter(x=>!x.builtin).map(x=>x.id);return ids.every(id=>Array.isArray(ctxRoot(id))&&stListOf(id).length===3&&bkOf(id).mode==='manual')})()"))
    # put content in each one
    for i,(title,url) in enumerate([('React','https://react.dev'),('Notion','https://notion.so'),('IMDb','https://imdb.com')]):
      await pg.evaluate("(a)=>{const s=S.secs.filter(x=>!x.builtin)[a.i];s.tree.push({kind:'folder',id:'F'+a.i,title:'مجلد '+a.i,children:[{kind:'link',id:'K'+a.i,title:a.t,url:a.u}]});prep(s.tree);persist()}",{'i':i,'t':title,'u':url})
    await pg.evaluate("UI.tab='stats';render()"); await pg.wait_for_timeout(400)
    rows=await pg.evaluate("JSON.stringify([...document.querySelectorAll('#main .srow[data-id]')].map(r=>[r.dataset.id,r.querySelector('b').textContent.trim()]))")
    print('stats rows:',rows)
    d=dict(json.loads(rows))
    ok('statistics list every new section with its own count',[v for k,v in d.items() if k not in ('vault','subjects','imports','khazna')]==['1','1','1'],rows)
    ok('the basic خزانة is counted too',d.get('khazna')=='0',d.get('khazna'))

    # per-section backup for each new section
    await pg.evaluate("__saved=[]")
    names=[]
    for sid in await pg.evaluate("S.secs.filter(x=>!x.builtin).map(x=>x.id)"):
      r=await pg.evaluate("(id)=>doSecBackup(id,true)",sid); names.append(r)
    ok('every new section writes its own backup file',names==['ok','ok','ok'],names)
    files=await pg.evaluate("JSON.stringify(__saved.map(s=>s.n))")
    print('files:',files)
    ok('each file is named after its own section',all(t in files for t in ['الكورسات','الشغل','أفلام']),files)
    ok('each section file carries only its own links',await pg.evaluate("__saved.every((s,i)=>allLinks(parseBookmarks(s.d)).length===1)"))

    # all-sections backup covers them, one folder each
    await pg.evaluate("__saved=[]")
    r=await pg.evaluate("(async()=>await doAllBackup(true))()")
    ok('all-sections backup still writes one file',r=='ok' and await pg.evaluate("__saved.length===1"),r)
    tree=await pg.evaluate("JSON.stringify(parseBookmarks(__saved[0].d).map(n=>n.title))")
    print('tree:',tree)
    ok('the all-sections file has a folder for every new section',all(t in tree for t in ['الكورسات','الشغل','أفلام']),tree)
    st=await pg.evaluate("bkUnembed(__saved[0].d).state")
    ok('its payload carries all three sections',len([x for x in st['secs'] if x['id'] not in ('khazna',)])==3,[x['title'] for x in st['secs']])

    # rename is reflected everywhere
    await pg.evaluate("UI.tab='settings';render()"); await pg.wait_for_timeout(200)
    await pg.click('[data-act=secren]'); await pg.wait_for_timeout(250)
    await pg.fill('#dlg input[name=title]','كورساتي'); await pg.click('[data-ok="1"]'); await pg.wait_for_timeout(300)
    ok('rename shows in the section list',await pg.evaluate("S.secs.some(x=>x.title==='كورساتي')"))
    await pg.evaluate("UI.tab='stats';render()"); await pg.wait_for_timeout(300)
    ok('statistics use the new name',await pg.evaluate("document.querySelector('#main').textContent.includes('كورساتي')"))
    await pg.evaluate("UI.tab='vault';UI.paths.vault=[];render()"); await pg.wait_for_timeout(300)
    ok('the section chip uses the new name',await pg.evaluate("[...document.querySelectorAll('#main .secchip')].some(c=>c.textContent.includes('كورساتي'))"))
    await pg.evaluate("__saved=[]"); await pg.evaluate("(id)=>doSecBackup(id,true)",await pg.evaluate("S.secs.find(x=>x.title==='كورساتي').id"))
    ok('its backup file takes the new name',await pg.evaluate("__saved[0].n.indexOf('كورساتي')===0"),await pg.evaluate("__saved[0].n"))

    # delete removes it from stats, backup list and the chips
    await pg.evaluate("UI.tab='settings';render()"); await pg.wait_for_timeout(200)
    await pg.evaluate("(id)=>{void secDel(id)}",await pg.evaluate("S.secs.find(x=>x.title==='أفلام').id")); await pg.wait_for_timeout(300)
    await pg.click('#dlg [data-ok]'); await pg.wait_for_timeout(400)
    ok('deleting a section removes it',await pg.evaluate("!S.secs.some(x=>x.title==='أفلام')"))
    await pg.evaluate("UI.tab='stats';render()"); await pg.wait_for_timeout(300)
    ok('statistics drop it',await pg.evaluate("!document.querySelector('#main').textContent.includes('أفلام')"))
    await pg.evaluate("UI.tab='vault';UI.paths.vault=[];render()"); await pg.wait_for_timeout(300)
    ok('its chip is gone',await pg.evaluate("!document.querySelector('#main .secchip[data-id=xk3]')"))
    await pg.evaluate("__saved=[]"); await pg.evaluate("(async()=>await doAllBackup(true))()")
    ok('a new all-sections backup no longer lists it',await pg.evaluate("!parseBookmarks(__saved[0].d).some(n=>n.title==='أفلام')"))
    ok('its content went to the trash',await pg.evaluate("S.trash.some(t=>t.ctx&&t.ctx.length>0)"))

    # whole-program backup covers new sections and restores them
    await pg.evaluate("__saved=[]"); await pg.evaluate("(async()=>await fullBackup())()"); await pg.wait_for_timeout(400)
    d=await pg.evaluate("__saved[0].d"); o=json.loads(d)
    ok('whole-program backup includes the new sections',len(o['state']['secs'])==len(json.loads(await pg.evaluate("JSON.stringify(S.secs)"))),len(o['state']['secs']))
    await pg.evaluate("(t)=>{void fullRestoreText(t)}",d); await pg.wait_for_timeout(300)
    await pg.click('#dlg [data-ok]'); await pg.wait_for_timeout(600)
    ok('whole-program restore brings the sections back',await pg.evaluate("S.secs.filter(x=>!x.builtin).length===2&&S.secs.some(x=>x.title==='كورساتي')"))

    print('errors',errs); print(len(R)-sum(R),'failed of',len(R))
    await b.close()
asyncio.run(main())
