import asyncio
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
ROOT=Path(__file__).parent
H=(ROOT/'standalone.html').read_text(encoding='utf-8')
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  for name,w,h in [('desktop',1440,900),('mobile',390,844),('small',360,800)]:
   page=await b.new_page(viewport={'width':w,'height':h})
   errors=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   await page.set_content(H,wait_until='load')
   await page.wait_for_timeout(320)
   hasOverflow=await page.evaluate('document.documentElement.scrollWidth > innerWidth')
   await page.locator('#siteSearch').fill('Google 계정')
   results=await page.locator('.search-result').count()
   await page.keyboard.press('Enter')
   hash=await page.evaluate('location.hash')
   await page.locator('#tocToggle').click()
   tocHidden=await page.locator('#tocList').evaluate('(e)=>e.hidden')
   await page.locator('#btnAllFaq').click()
   faqOpen=await page.locator('.faq-item[open]').count()
   await page.locator('#themeButton').click()
   theme=await page.locator('html').get_attribute('data-theme')
   if w<680:
    await page.locator('#openMenu').click()
    await page.locator('#mobileDrawer a[href="#s2-a"]').click()
    hash=await page.evaluate('location.hash')
   print(name,'overflow',hasOverflow,'search_results',results,'anchor',hash,'tocHidden',tocHidden,'faqOpen',faqOpen,'theme',theme,'errors',errors)
   assert not hasOverflow and results>0 and hash and tocHidden and faqOpen==0 and theme in ('light','dark') and not errors
   await page.close()
  await b.close()
asyncio.run(main())
soup=BeautifulSoup(H,'html.parser')
assert len(soup.select('.faq-item'))==9
assert len(soup.select('.wiki-heading'))==10
assert len(soup.select('.ext-link'))==2
assert not soup.find(src='app.js')
print('standalone size',len(H),'all checks passed')
