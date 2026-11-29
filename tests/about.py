# Checks that the version is the same everywhere: Cargo.toml, winres.json, and the About dialog.
# Run from the repository root after `python3 tests/mk.py`. Saves /tmp/about.png.
import asyncio,re,json
from playwright.async_api import async_playwright
cargo=re.search(r'^version = "([^"]+)"',open('Cargo.toml').read(),re.M).group(1)
w=json.load(open('shell/winres/winres.json'))
fv=w['RT_VERSION']['#1']['0000']['fixed']['file_version']
mv=w['RT_MANIFEST']['#1']['0409']['identity']['version']
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=await b.new_page(viewport={'width':1180,'height':760}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(700)
    await pg.evaluate("aboutWin()"); await pg.wait_for_timeout(600)
    t=await pg.inner_text('#dlg .appver')
    await pg.screenshot(path='/tmp/about.png'); await b.close()
  bad=[]
  if t.strip()!='v'+cargo: bad.append(('about',t,cargo))
  if fv!=cargo+'.0': bad.append(('file_version',fv))
  if mv!=cargo+'.0': bad.append(('manifest',mv))
  print('About shows',t.strip(),'| Cargo',cargo,'| winres',fv,mv,'| errors',errs)
  print('OK' if not bad and not errs else 'FAIL %s'%bad)
asyncio.run(main())
