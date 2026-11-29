import asyncio,re,json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
SEED="""S.vault=[{kind:'link',id:'L1',title:'A',url:'https://a.example'},{kind:'folder',id:'F1',title:'F',children:[{kind:'link',id:'L2',title:'B',url:'https://b.example'}]}];S.imports=[{kind:'link',id:'I1',title:'I',url:'https://i.example'}];S.subjects=[{kind:'folder',subj:true,status:'reg',id:'S1',title:'مادة',children:[{kind:'link',id:'S2',title:'S',url:'https://s.example'}],color:'#2ecc71',shape:0}];S.secs=[{id:'xk1',title:'الكورسات',icon:'book',tree:[{kind:'link',id:'C1',title:'C',url:'https://c.example'}],st:null,stDef:'todo'}];S.bk={};S.trash=[];window.__appDir='C:\\\\Raabt';ensureKhazna();prep(S.vault);prep(S.imports);prep(S.subjects);prep(S.secs[0].tree);prep(S.secs[1].tree);window.__saved=[];B.saveTo=async(n,d,dir)=>{__saved.push({n,d,dir});return true};1;"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1366,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(6000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(600)
    await pg.evaluate(SEED); await pg.evaluate("UI.tab='vault';UI.paths.vault=[];render()"); await pg.wait_for_timeout(400)

    # --- top bar holds only the fixed destinations
    tabs=await pg.evaluate("[...document.querySelectorAll('nav button')].map(b=>b.dataset.tab).join(',')")
    ok('top bar = الخزنة، المواد، الاستيراد، الصور، الإحصائيات، النسخ، الإعدادات',tabs=='vault,subjects,imports,images,stats,backup,settings',tabs)
    ok('no custom section tab in the top bar',await pg.evaluate("!document.querySelector('nav button[data-tab=xk1]')&&!document.querySelector('nav button[data-tab=khazna]')"))

    # --- sections area under the Vault
    ok('vault page shows a sections area',await pg.evaluate("!!document.querySelector('#main .secsbar')"))
    chips=await pg.evaluate("[...document.querySelectorAll('#main .secchip')].map(c=>c.textContent.replace(/\\s+/g,' ').trim()).join('|')")
    print('chips:',chips)
    ok('every vault (main + sections) has a chip',await pg.evaluate("[...document.querySelectorAll('#main .secchip[data-id]')].map(c=>c.dataset.id).join(',')")=='vault,khazna,xk1')
    ok('the chips area is labelled الخزائن',await pg.evaluate("document.querySelector('#main .secsbar .sbl').textContent.trim()")=='الخزائن')
    ok('chip carries the section name and its item count',await pg.evaluate("(()=>{const c=document.querySelector('#main .secchip[data-id=xk1]');return c.textContent.includes('الكورسات')&&c.querySelector('b').textContent.trim()==='1'})()"))
    await pg.evaluate("document.querySelector('#main .secchip[data-id=xk1]').click()"); await pg.wait_for_timeout(400)
    ok('clicking a chip opens that section',await pg.evaluate("UI.tab")=='xk1')
    ok('section page shows its own items and breadcrumb',await pg.evaluate("document.querySelector('#main').textContent.includes('الكورسات')&&!!document.querySelector('#main .card[data-id=C1]')"))
    ok('vault chips also show inside a section page (to go back)',await pg.evaluate("!!document.querySelector('#main .secsbar')"))
    await pg.evaluate("UI.tab='vault';UI.paths.vault=[];render()"); await pg.wait_for_timeout(300)
    ok('active chip is marked',await pg.evaluate("!!document.querySelector('#main .secchip.cur')"))

    # --- sidebar: sections nested under the vault
    await pg.evaluate("S.settings.sideOpen=true;render()"); await pg.wait_for_timeout(400)
    rows=await pg.evaluate("[...document.querySelectorAll('#side .sn')].map(r=>r.dataset.sec+(r.classList.contains('snsub')?':sub':'')).join(',')")
    print('side rows:',rows)
    ok('sidebar lists the vault, its sections, then المواد والاستيراد',rows=='vault,khazna:sub,xk1:sub,subjects,imports',rows)

    # --- built-in section: exists, empty, not deletable, renameable
    ok('خزانة exists as a real section',await pg.evaluate("(()=>{const s=secOf('khazna');return !!s&&s.title==='خزانة'&&Array.isArray(s.tree)})()"))
    ok('خزانة is marked basic',await pg.evaluate("secOf('khazna').builtin===true"))
    ok('nothing was moved into it',await pg.evaluate("secOf('khazna').tree.length===0&&S.vault.length===2"))
    ok('its delete is refused',await pg.evaluate("(async()=>{await secDel('khazna');return !!secOf('khazna')})()"))
    ok('settings shows أساسي instead of حذف for it',await pg.evaluate("(()=>{UI.tab='settings';render();return true})()") and await pg.wait_for_timeout(300) is None and await pg.evaluate("(()=>{const bars=[...document.querySelectorAll('#main .bar')].filter(b=>b.textContent.includes('خزانة'));const b=bars[0];return !!b&&!b.querySelector('[data-act=secdel]')&&b.textContent.includes('أساسي')})()"))
    ok('custom sections still show a delete button',await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#main .bar')].filter(b=>b.textContent.includes('الكورسات'))[0];return !!b&&!!b.querySelector('[data-act=secdel]')})()"))
    ok('خزانة can still be renamed',await pg.evaluate("(()=>{secOf('khazna').title='خزانة ٢';render();const t=secOf('khazna').title;secOf('khazna').title='خزانة';return t==='خزانة ٢'})()"))

    # --- chip menu offers rename + backup, and delete only for non-basic sections
    await pg.evaluate("UI.tab='vault';UI.paths.vault=[];render()"); await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('#main .secchip[data-id=khazna] .chipm').click()"); await pg.wait_for_timeout(300)
    m1=await pg.evaluate("document.querySelector('#pop').textContent")
    ok('basic section menu: rename + backup, no delete','تعديل الاسم' in m1 and 'نسخ احتياطي' in m1 and 'حذف' not in m1,m1)
    await pg.evaluate("document.querySelector('#pop').style.display='none'")
    await pg.evaluate("document.querySelector('#main .secchip[data-id=xk1] .chipm').click()"); await pg.wait_for_timeout(300)
    m2=await pg.evaluate("document.querySelector('#pop').textContent")
    ok('custom section menu includes delete','حذف القسم' in m2,m2)
    await pg.evaluate("document.querySelector('#pop').style.display='none'")

    # --- drag between sections still asks copy or move
    await pg.evaluate("void dropInto('L1','','xk1')"); await pg.wait_for_timeout(400)
    ok('dropping into another section asks نسخ ولا نقل',await pg.evaluate("(()=>{const d=document.querySelector('#dlg');return d&&d.style.display!=='none'&&d.textContent.includes('نسخ ولا نقل')})()"))
    ok('the dialog names both sections',await pg.evaluate("(()=>{const t=document.querySelector('#dlg').textContent;return t.includes('خزنة 1')&&t.includes('الكورسات')})()"))
    await pg.evaluate("document.querySelector('#dlg .acts button:last-child').click()"); await pg.wait_for_timeout(300)
    ok('cancelling changes nothing',await pg.evaluate("S.vault.length===2&&secOf('xk1').tree.length===1"))
    await pg.evaluate("void dropInto('L1','','xk1')"); await pg.wait_for_timeout(400)
    await pg.evaluate("document.querySelector('#dlg [data-pick=move]')?document.querySelector('#dlg [data-pick=move]').click():document.querySelector('#dlg [data-ok]').click()"); await pg.wait_for_timeout(500)
    ok('choosing نقل moves it into the section',await pg.evaluate("S.vault.length===1&&secOf('xk1').tree.length===2"),await pg.evaluate("S.vault.length+'/'+secOf('xk1').tree.length"))
    # clean up the copy
    await pg.evaluate("secOf('xk1').tree=secOf('xk1').tree.filter(n=>n.id!=='L1');S.vault=[{kind:'link',id:'L1',title:'A',url:'https://a.example'},{kind:'folder',id:'F1',title:'F',children:[{kind:'link',id:'L2',title:'B',url:'https://b.example'}]}];prep(S.vault);prep(secOf('xk1').tree);render()"); await pg.wait_for_timeout(300)

    # --- per-section backup, search and statistics cover the basic section
    r=await pg.evaluate("(async()=>{__saved=[];return await doSecBackup('khazna',true)})()")
    ok('خزانة has its own backup file',r=='ok' and await pg.evaluate("__saved.length===1"),r)
    ok('its backup file is named after the section',await pg.evaluate("__saved[0].n.indexOf('خزانة')===0"),await pg.evaluate("__saved[0].n"))
    ok('search finds a link inside خزانة',await pg.evaluate("(async()=>{secOf('khazna').tree.push({kind:'link',id:'K1',title:'كتاب',url:'https://k.example'});prep(secOf('khazna').tree);UI.tab='khazna';UI.q='كتاب';render();const n=document.querySelectorAll('#main .card').length;UI.q='';return n>0})()"))
    await pg.evaluate("UI.tab='stats';render()"); await pg.wait_for_timeout(500)
    ok('statistics count خزانة like any section',await pg.evaluate("[...document.querySelectorAll('#main .srow')].map(r=>r.dataset.id).includes('khazna')"))

    # --- all-sections HTML: every section is a top-level bookmark folder
    r=await pg.evaluate("(async()=>{__saved=[];const x=await doAllBackup(true);return x})()")
    ok('all-sections backup writes one file',r=='ok' and await pg.evaluate("__saved.length===1"),r)
    tree=await pg.evaluate("parseBookmarks(__saved[0].d)")
    ok('the browser sees one folder per section',[n['title'] for n in tree]==['خزنة 1','المواد','الاستيراد','خزانة','الكورسات'],[n['title'] for n in tree])
    ok('each of them is a folder, not a link',all(n['kind']=='folder' for n in tree),[n.get('kind') for n in tree])
    ok('every section folder holds that section own items',[len(n.get('children',[])) for n in tree]==[2,1,1,1,1],[len(n.get('children',[])) for n in tree])
    ok('inner folders stay folders inside the section folder',await pg.evaluate("(()=>{const t=parseBookmarks(__saved[0].d);const v=t.find(x=>x.title==='خزنة 1');return v.children.some(c=>c.kind==='folder'&&c.title==='F')})()"))
    ok('the bookmarks page is valid netscape html',await pg.evaluate("(()=>{const d=__saved[0].d;return d.includes('<!DOCTYPE NETSCAPE-Bookmark-file-1>')&&d.includes('<DL>')&&d.includes('</DL>')})()"))
    ok('links keep their urls',await pg.evaluate("(()=>{const t=parseBookmarks(__saved[0].d);const k=t.find(x=>x.title==='الكورسات');return allLinks([k]).some(l=>l.url==='https://c.example')})()"))

    # --- Raabt restore of the all-sections file brings sections back as sections
    html=await pg.evaluate("__saved[0].d")
    await pg.evaluate("(()=>{S.vault=[];S.subjects=[];S.imports=[];S.secs=[{id:'khazna',title:'خزانة',icon:'folder',tree:[],st:null,stDef:'todo',builtin:true}];prep(S.vault);prep(S.subjects);prep(S.imports);prep(S.secs[0].tree);render()})()")
    ok('wipe leaves every section empty',await pg.evaluate("S.vault.length===0&&S.secs.length===1"))
    await pg.evaluate("(t)=>{void restoreAllSecText(t)}",html); await pg.wait_for_timeout(600)
    ok('restore asks for confirmation first',await pg.evaluate("(()=>{const d=document.querySelector('#dlg');return d&&d.style.display!=='none'})()"))
    await pg.evaluate("document.querySelector('#dlg [data-pick=move]')?document.querySelector('#dlg [data-pick=move]').click():document.querySelector('#dlg [data-ok]').click()"); await pg.wait_for_timeout(700)
    st=await pg.evaluate("JSON.stringify({v:S.vault.length,i:S.imports.length,s:S.subjects.length,secs:(S.secs||[]).map(x=>[x.title,x.tree.length])})")
    print('after restore:',st)
    d=json.loads(st)
    ok('vault, imports and subjects come back as sections',d['v']==2 and d['i']==1 and d['s']==1,d)
    ok('custom sections come back as their own sections',d['secs']==[['خزانة',1],['الكورسات',1]],d['secs'])
    ok('nothing became a folder inside one section',await pg.evaluate("!S.vault.some(n=>n.title==='المواد'||n.title==='الكورسات'||n.title==='خزانة')"))
    ok('خزانة stays basic after restore',await pg.evaluate("secOf('khazna').builtin===true&&secOf('khazna').title==='خزانة'"))
    ok('top bar is unchanged after restore',await pg.evaluate("[...document.querySelectorAll('nav button')].map(b=>b.dataset.tab).join(',')")=='vault,subjects,imports,images,stats,backup,settings')

    # --- a plain browser export still lands in Imports as folders
    plain=await pg.evaluate("wcall('rb_write_html',JSON.stringify([{kind:'folder',title:'من المتصفح',children:[{kind:'link',title:'X',url:'https://x.example'}]}]))")
    await pg.evaluate("S.imports=[];prep(S.imports);render()")
    await pg.evaluate("(()=>{const arr=parseBookmarks(%s);walk(arr,n=>{n.title=clip(n.title,300);if(n.kind==='link')n.url=clip(n.url,2048)});S.imports=arr;prep(S.imports);render()})()"%json.dumps(plain)); await pg.wait_for_timeout(400)
    ok('a browser file imported into Raabt becomes folders in الاستيراد',await pg.evaluate("S.imports.length>0&&S.imports.some(n=>n.kind==='folder')"),await pg.evaluate("S.imports.map(n=>n.title+'/'+n.kind).join(',')"))

    print('errors',errs); print(len(R)-sum(R),'failed of',len(R))
    await b.close()
asyncio.run(main())
