import asyncio
from playwright.async_api import async_playwright
async def main():
    s=open('/home/claude/umi_guide/2_patch_post/post.html').read().replace('/wp-content/uploads/2026/12/','file:///home/claude/umi_guide/2_patch_post/media/')
    import re; s=re.sub(r'\[if_donator\].*?\[/if_donator\]','',s,flags=re.S); s=re.sub(r'\[/?if_free\]','',s)
    open('/tmp/post.html','w').write('<meta charset=utf-8><meta name=viewport content="width=device-width"><body style="font-family:Arial;max-width:900px;margin:auto;padding:12px">'+s)
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (1000,375):
            pg=await b.new_page(viewport={'width':w,'height':900}); await pg.goto('file:///tmp/post.html'); await pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); await pg.wait_for_timeout(800)
            print(w,await pg.evaluate("[document.documentElement.scrollWidth-innerWidth,[...document.images].filter(i=>!i.naturalWidth).length]")); await pg.screenshot(path=f'/tmp/post{w}.png',full_page=True)
        await b.close()
asyncio.run(main())
