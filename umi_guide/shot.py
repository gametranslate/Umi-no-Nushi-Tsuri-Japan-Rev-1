import asyncio,sys
from playwright.async_api import async_playwright
B='file:///home/claude/umi_guide/1_guide/preview/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (1100,375):
            c=await b.new_context(viewport={'width':w,'height':900}); 
            for f in ('1-hub','2-complete-walkthrough','3-fish-list','4-animals','5-secrets'):
                pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.on('console',lambda m:er.append(m.text) if m.type=='error' and 'fonts' not in m.text and 'ERR_' not in m.text else 0)
                await pg.goto(B+f+'.html',wait_until='load')
                await pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); await pg.wait_for_timeout(1500)
                r=await pg.evaluate("""()=>{const o={over:document.documentElement.scrollWidth-innerWidth,img:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),anch:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.getAttribute('href').slice(1))).map(a=>a.getAttribute('href')),dup:[...document.querySelectorAll('[id]')].map(e=>e.id).filter((x,i,a)=>a.indexOf(x)!=i),prog:(document.getElementById('og-progtxt')||{}).textContent};return o}""")
                print(w,f,r,er)
                await pg.screenshot(path=f'/tmp/p_{w}_{f}.png',full_page=(f in('1-hub',)))
            await c.close()
        # tick + tìm kiếm
        c=await b.new_context(viewport={'width':1100,'height':900}); pg=await c.new_page(); await pg.goto(B+'3-fish-list.html'); await pg.click('input.og-ck[data-id="fish-044"]'); print(await pg.inner_text('#og-progtxt')); await pg.reload(); print('sau tải lại',await pg.inner_text('#og-progtxt'))
        await pg.goto(B+'2-complete-walkthrough.html'); print('walk',await pg.inner_text('#og-progtxt'), await pg.evaluate("[...document.querySelectorAll('input[data-id=\"fish-044\"]')].map(x=>x.checked)"))
        await pg.fill('#og-q','grouper rod'); await pg.wait_for_timeout(500); print(await pg.inner_text('#og-count')); await pg.click('#og-next'); await pg.wait_for_timeout(900); await pg.screenshot(path='/tmp/p_search.png')
        await pg.fill('#og-q',''); await pg.wait_for_timeout(400); 
        for i,(sel,n) in enumerate((('#chapter-02','ch2'),('#octopus-solution','oct'),('#reference','ref'))):
            await pg.evaluate(f"document.querySelector('{sel}').scrollIntoView()"); await pg.wait_for_timeout(700); await pg.screenshot(path=f'/tmp/p_{n}.png')
        for f,s,n in (('3-fish-list','#all-fish','fl'),('4-animals','#breakwater','an'),('5-secrets','#funetaro','se')):
            await pg.goto(B+f+'.html'); await pg.evaluate(f"document.querySelector('{s}').scrollIntoView()"); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/p_{n}.png')
        c=await b.new_context(viewport={'width':375,'height':900}); pg=await c.new_page()
        for f,s,n in (('3-fish-list','#all-fish','fl'),('4-animals','#breakwater','an'),('2-complete-walkthrough','#chapter-02','c2'),('2-complete-walkthrough','#octopus-solution','oc')):
            await pg.goto(B+f+'.html'); await pg.evaluate(f"document.querySelector('{s}').scrollIntoView()"); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/m_{n}.png')
        await b.close()
asyncio.run(main())
