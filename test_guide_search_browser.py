"""Actual offline Chromium QA; run with installed Playwright browser."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for width in (360,1280):
        ctx=browser.new_context(viewport={'width':width,'height':820},offline=True)
        page=ctx.new_page()
        requests=[];errors=[]
        page.on('request',lambda r: requests.append(r.url))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(Path(__file__).with_name('guide-search.html').resolve().as_uri())
        assert page.locator('#doc-count').inner_text()=='277'
        assert page.locator('#ref-count').inner_text()=='300'
        assert page.locator('#results li').count()==30
        page.locator('#more').click()
        assert page.locator('#results li').count()==60
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('#query').fill('https://github.com/py-pdf/pypdf/issues/4770')
        assert page.locator('#results li').count()==2
        assert all('/blob/d2c75d6598995769326d97b162d8c7d2f4f96251/' in x for x in page.locator('#results a').evaluate_all('(els)=>els.map(x=>x.href)'))
        page.locator('#repo').select_option('digitwitness')
        assert page.locator('#results li').count()==0
        page.locator('#repo').select_option('')
        page.locator('#query').fill('4770')
        assert 'Enter the full' in page.locator('#status').inner_text()
        page.locator('#mode').select_option('title')
        page.locator('#query').fill('text ink')
        assert page.locator('#results a').filter(has_text='Text ink').count()>=1
        page.locator('#query').fill('<img src=x>')
        assert page.locator('#results img').count()==0
        assert not errors,errors
        assert not [r for r in requests if not r.startswith('file:')],requests
        print({'browser':browser.version,'viewport':width,'external_requests':0,'errors':0})
        ctx.close()
    browser.close()
