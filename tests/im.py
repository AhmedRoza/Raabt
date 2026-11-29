import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1180,'height':600})
        await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(800)
        d=open('/tmp/img.b64').read()
        await pg.evaluate("""(d)=>{S.vault=[{kind:'link',id:'a',title:'Site with fetched icon',url:'https://example.com/',img:'data:image/png;base64,'+d,tags:[],hist:[],opens:0,added:1,pinned:false},{kind:'link',id:'b',title:'Site without icon',url:'https://plain.example/',tags:[],hist:[],opens:0,added:1,pinned:false}];S.settings.view='grid';render()}""",d)
        await pg.wait_for_timeout(800); await pg.screenshot(path='/tmp/raabt-fetched-icon.png')
        print(await pg.evaluate("[...document.querySelectorAll('#main img')].map(i=>i.naturalWidth)")); await b.close()
asyncio.run(main())
