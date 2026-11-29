import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); ctx=await b.new_context(accept_downloads=True); pg=await ctx.new_page()
    await pg.goto('file:///tmp/test.html'); await pg.wait_for_timeout(500)
    L=lambda i,t:"{kind:'link',id:'%s',title:'%s',url:'https://%s.example'}"%(i,t,i)
    await pg.evaluate("S.vault=[{kind:'folder',id:'A',title:'دراسة',children:[%s,{kind:'folder',id:'B',title:'جامعة',children:[%s,%s,{kind:'folder',id:'C',title:'مواد',children:[%s]}]},%s]},{kind:'folder',id:'D',title:'شغل',children:[%s,%s]},%s];S.imports=[];prep(S.vault)"%(L('l1','موقع الكلية'),L('l2','Moodle'),L('l3','بوابة الطالب'),L('l4','Algebra'),L('l5','Khan'),L('l6','Slack'),L('l7','Mail'),L('l8','Home')))
    async with pg.expect_download() as d:
        await pg.evaluate("void exportDocx(expRoots('vault'))")
    await (await d.value).save_as('/tmp/multi.docx')
asyncio.run(main())
