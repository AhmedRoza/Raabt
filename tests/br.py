import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("S.imports=[];UI.tab='imports';render()")
        await pg.select_option('#brsel','Brave'); await pg.set_input_files('#file','fixtures/brave-example.html'); await pg.wait_for_timeout(700)
        print(await pg.evaluate("""JSON.stringify((function w(a){return a.map(n=>n.kind==='folder'?n.title+'['+w(n.children)+']':n.title+'<'+n.url+'>')})(S.imports))"""))
        print('script in DOM',await pg.evaluate("document.documentElement.innerHTML.includes('<a>')"), errs); await b.close()
asyncio.run(main())
