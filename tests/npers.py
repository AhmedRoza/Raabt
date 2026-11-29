import asyncio,io,base64,json
from PIL import Image
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,x,flush=True)
SETUP="window.__m={};BIN.write=async(d,n,u)=>{__m[d+'/'+n]=Array.from(u instanceof Blob?new Uint8Array(await u.arrayBuffer()):u);return true};BIN.del=async(d,n)=>{delete __m[d+'/'+n];return 1};BIN.read=async(d,n)=>__m[d+'/'+n]?new Uint8Array(__m[d+'/'+n]):null;window.__sv={};B.save=async(n,t)=>{__sv[n]=t;return true}"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1180,'height':820}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.set_default_timeout(5000)
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500); await pg.evaluate(SETUP)
    buf=io.BytesIO(); Image.new('RGB',(300,100),(30,160,40)).save(buf,'PNG'); b64=base64.b64encode(buf.getvalue()).decode()
    await pg.evaluate("async(a)=>{const u=Uint8Array.from(atob(a),c=>c.charCodeAt(0));return await addImageBlob(new Blob([u],{type:'image/png'}))}",b64)
    await pg.wait_for_timeout(500)
    saved=await pg.evaluate("__sv['vault.json']"); files=await pg.evaluate("Object.keys(__m)"); ok('image bytes + thumb written to images store',len(files)==2,files); ok('vault.json lists image',len(json.loads(saved)['images'])==1)
    bytes_=await pg.evaluate("__m")
    bk=await pg.evaluate("backupJson('both')"); ok('backup json lists image',len(json.loads(bk)['state']['images'])==1)
    # RELAUNCH: fresh page, load saved vault.json + same bytes
    pg2=await b.new_page(viewport={'width':1180,'height':820}); pg2.on('pageerror',lambda e:errs.append(str(e))); pg2.set_default_timeout(5000)
    await pg2.goto('file:///tmp/test.html'); await pg2.wait_for_timeout(500)
    await pg2.evaluate(SETUP); await pg2.evaluate("(a)=>{const[s,m]=a;Object.assign(__m,m);const o=JSON.parse(s);S={...S,...o,settings:{...S.settings,...o.settings}};S.images=S.images||[];prep(S.vault)}",[saved,bytes_])
    await pg2.evaluate("S.vault=[{kind:'folder',id:'F1',title:'x',color:'#7c5cff',shape:0,children:[]}];prep(S.vault);render();void editNode('F1')"); await pg2.wait_for_timeout(300)
    await pg2.click('#imglib'); await pg2.wait_for_timeout(900)
    ok('after relaunch library shows my image',await pg2.evaluate("document.querySelectorAll('.libp [data-lk^=u]').length")==1)
    print(await pg2.evaluate("document.querySelector('.libp [data-lk^=u]').outerHTML.slice(0,200)"))
    ok('and its thumbnail painted',await pg2.evaluate("(()=>{const e=document.querySelector('.libp [data-lk^=u]');const im=e.querySelector('img');return !!im&&im.naturalWidth>0||getComputedStyle(e).backgroundImage.includes('url')})()"))
    await pg2.click('.libp [data-lk^=u]'); await pg2.wait_for_timeout(500)
    dims=await pg2.evaluate("(async()=>{const i=new Image();i.src=document.querySelector('#dlg input[name=imgdata]').value;await i.decode();return [i.naturalWidth,i.naturalHeight]})()"); ok('picked after relaunch keeps 300x100',dims==[300,100],dims)
    await pg2.click('#dlg [data-x]'); await pg2.wait_for_timeout(300)
    # RESTORE: wipe images store (simulated lost folder, then Go mirror would restore bytes); state restored from backup json
    await pg2.evaluate("S.images=[]"); await pg2.evaluate("window.rbMirror=async m=>0"); 
    await pg2.evaluate("(t)=>{void restoreBackup(t)}",bk); await pg2.wait_for_timeout(500); await pg2.click('[data-ok="1"]'); await pg2.wait_for_timeout(800)
    ok('restore brings image back into library list',await pg2.evaluate("S.images.length")==1)
    print('errors',errs,sum(R),'/',len(R)); await b.close()
asyncio.run(main())
