import asyncio,re
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1280,'height':820}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(6000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500)
    await pg.evaluate("""S.vault=[{kind:'link',id:'L1',title:'A',url:'https://a.example'}];S.imports=[{kind:'link',id:'I1',title:'I',url:'https://i.example'}];S.subjects=[];S.secs=[];S.bk={};S.images=[{id:'im1',name:'x',size:10}];prep(S.vault);prep(S.imports);
      window.__saved=[];B.saveTo=async(n,d,dir)=>{__saved.push({n,d,dir});return true};UI.tab='vault';render()""")
    # default schedule + default folder
    ok('default schedule is manual',await pg.evaluate("bkOf('vault').mode==='manual'"))
    await pg.evaluate("window.__appDir='C:\\\\Raabt'")
    ok('default folder is النسخ الاحتياطي beside the program',await pg.evaluate("bkDirOf('vault')")=='C:\\Raabt\\النسخ الاحتياطي',await pg.evaluate("bkDirOf('vault')"))
    # first backup: file name + payload scope
    r=await pg.evaluate("(async()=>await doSecBackup('vault',true))()")
    ok('first backup writes a file',r=='ok' and await pg.evaluate("__saved.length")==1)
    nm=await pg.evaluate("__saved[0].n"); print('name:',nm)
    ok('file name is خزنة 1 + date + 12h time + ص/م (.html)',bool(re.match(r'^خزنة 1 \d{4}-\d{2}-\d{2} \d{2}-\d{2} [صم]\.html$',nm)),nm)
    ok('file lands in the النسخ الاحتياطي folder',await pg.evaluate("__saved[0].dir")=='C:\\Raabt\\النسخ الاحتياطي')
    st=await pg.evaluate("bkUnembed(__saved[0].d).state")
    ok('vault backup holds the vault only',('vault' in st) and ('imports' not in st) and ('images' not in st),list(st.keys()))
    ok('backup file is a real bookmarks HTML page',await pg.evaluate("__saved[0].d.includes('<DL>')||__saved[0].d.toLowerCase().includes('<dl')"))
    ok('backup HTML reads back as bookmarks with the same links',await pg.evaluate("allLinks(parseBookmarks(__saved[0].d)).length===allLinks(S.vault).length"),await pg.evaluate("[allLinks(parseBookmarks(__saved[0].d)).length,allLinks(S.vault).length]"))
    # unchanged manual -> asks, cancel writes nothing
    await pg.evaluate("void doSecBackup('vault',true)"); await pg.wait_for_timeout(300)
    ok('unchanged manual backup asks first',await pg.evaluate("!!document.querySelector('[data-pick=yes]')"))
    await pg.click('#dlg .acts button:last-child'); await pg.wait_for_timeout(200)
    ok('cancel writes nothing',await pg.evaluate("__saved.length")==1)
    # unchanged automatic -> silent skip
    r=await pg.evaluate("(async()=>await doSecBackup('vault',false))()")
    ok('automatic skips unchanged data silently',r=='skip' and await pg.evaluate("__saved.length")==1)
    # change -> new file beside the old one
    await pg.evaluate("S.vault.push({kind:'link',id:'L2',title:'B',url:'https://b.example'});persist()")
    r=await pg.evaluate("(async()=>await doSecBackup('vault',false))()")
    ok('change writes a new file, old kept',r=='ok' and await pg.evaluate("__saved.length")==2)
    ok('two backups have different names',await pg.evaluate("__saved[0].n!==__saved[1].n"))
    # other sections keep their own schedule/last
    ok('sections are independent',await pg.evaluate("bkOf('imports').last===0&&bkOf('vault').last>0"))
    r=await pg.evaluate("(async()=>await doSecBackup('imports',false))()")
    ok('imports backup is its own file',r=='ok' and await pg.evaluate("__saved[2].n.startsWith('الاستيراد ')"))
    ok('imports payload only imports',await pg.evaluate("Object.keys(bkUnembed(__saved[2].d).state).join()")=='imports')
    # restore one section
    await pg.evaluate("__saved[1].d=bkEmbed('<html><body><dl></dl></body></html>',JSON.stringify({format:'raabt-backup',version:5,scope:'vault',state:{vault:[{kind:'link',id:'R1',title:'R',url:'https://r.example'}]}}))")
    await pg.evaluate("void restoreSecText('vault',__saved[1].d)"); await pg.wait_for_timeout(300)
    await pg.click('[data-ok="1"]'); await pg.wait_for_timeout(400)
    ok('restore replaces that section only',await pg.evaluate("S.vault.length===1&&S.vault[0].id==='R1'&&S.imports.length===1"),await pg.evaluate("JSON.stringify([S.vault.length,S.imports.length])"))
    # whole-program backup
    await pg.evaluate("S.settings.fullDir='D:\\\\bak'")
    await pg.evaluate("(async()=>await fullBackup())()")
    fn=await pg.evaluate("__saved[__saved.length-1].n"); print('full name:',fn)
    ok('whole-program file is named البرنامج + date + time (.json settings file)',bool(re.match(r'^البرنامج \d{4}-\d{2}-\d{2} \d{2}-\d{2} [صم]\.json$',fn)),fn)
    ok('whole-program uses its own folder',await pg.evaluate("__saved[__saved.length-1].dir")=='D:\\bak')
    ok('whole-program has every section and settings, no images',await pg.evaluate("(()=>{const o=JSON.parse(__saved[__saved.length-1].d);return o.format==='raabt-full'&&!!o.state.settings&&!!o.state.vault&&!!o.state.imports&&o.state.images===undefined})()"))
    # whole-program restore
    await pg.evaluate("""(()=>{const o={format:'raabt-full',version:1,state:{vault:[{kind:'link',id:'W1',title:'W',url:'https://w.example'}],subjects:[],imports:[],secs:[{id:'x9',title:'قسم',icon:'star',tree:[{kind:'link',id:'W2',title:'W2',url:'https://w2.example'}]}],trash:[],counters:{},statuses:null,bk:{},settings:{theme:3,view:'list'}}};window.__full=JSON.stringify(o)})()""")
    await pg.evaluate("void fullRestoreText(__full)"); await pg.wait_for_timeout(300)
    await pg.click('[data-ok="1"]'); await pg.wait_for_timeout(400)
    ok('whole-program restore brings sections and settings back',await pg.evaluate("S.vault.length===1&&S.vault[0].id==='W1'&&S.secs.length===2&&!!S.secs.find(x=>x.id==='khazna')&&S.secs.find(x=>x.id!=='khazna').tree.length===1&&S.settings.theme===3"),await pg.evaluate("JSON.stringify([S.vault.length,S.secs.length,S.settings.theme])"))
    ok('restore keeps the images library',await pg.evaluate("S.images.length===1"))
    ok('restored custom section is browsable',await pg.evaluate("(UI.tab='x9',render(),document.querySelector('#main .crumbs').textContent.includes('قسم'))"))
    # a plain browser-exported bookmarks file restores folders and links
    plain='<!DOCTYPE NETSCAPE-Bookmark-file-1><DL><p><DT><A HREF="https://plain.example/q">Q</A></DL>'
    await pg.evaluate("(t)=>{void restoreSecText('vault',t)}", plain); await pg.wait_for_timeout(400)
    ok('plain bookmarks file warns it only brings links',await pg.evaluate("!!document.querySelector('#dlg [data-ok]')"))
    await pg.click('#dlg [data-ok]'); await pg.wait_for_timeout(500)
    ok('plain bookmarks file restored into the section',await pg.evaluate("S.vault.some(x=>x.url==='https://plain.example/q')"),await pg.evaluate("JSON.stringify(S.vault.map(x=>x.url))"))
    # encrypted per-section backup: one HTML file, restorable with the password
    await pg.evaluate("(async()=>{const r=encSecBackup('vault');await new Promise(s=>setTimeout(s,250));document.querySelector('#dlg input[name=pw]').value='s3cret';document.querySelector('#dlg [data-ok]').click();await r})()")
    await pg.wait_for_timeout(900)
    enc=await pg.evaluate("(()=>{const x=__saved[__saved.length-1];return [x.n,x.d.includes('raabt-enc:')]})()"); print('enc',enc)
    ok('encrypted backup is an HTML file with the payload inside',enc[0].endswith('.html') and enc[1] is True,enc)
    print('errors',errs,sum(R),'/',len(R)); await b.close()
asyncio.run(main())
