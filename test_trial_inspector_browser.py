from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]).resolve()
downloads=Path(sys.argv[2]).resolve()
archives=sorted(downloads.glob("*.zip"))
assert archives
names=sorted(p.stem for p in archives)
requests=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    ctx=browser.new_context(viewport={"width":360,"height":800},device_scale_factor=2)
    page=ctx.new_page()
    page.on("request", lambda r:requests.append(r.url))
    errors=[];page.on("pageerror",lambda x:errors.append(str(x)))
    page.goto((root/"trial-inspector.html").as_uri())
    assert page.locator("#catalog-count").inner_text()=="(43/43)"
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator("#search").fill("model-input")
    assert page.locator("#catalog li").count()==1
    page.locator("#search").fill("")
    page.locator("#files").set_input_files(archives)
    page.locator("#inspect").click()
    page.wait_for_function("document.querySelector('#progress').textContent.startsWith('Finished')",timeout=30000)
    assert page.locator("#matched").inner_text()==str(len(archives))
    assert page.locator("#unique").inner_text()==str(len(archives))
    assert page.locator("#unknown").inner_text()=="0"
    assert page.locator("#duplicates").inner_text()=="0"
    for n in names:
        assert page.locator("#results a").filter(has_text=n).count()>=1,n
    f=archives[0]; data=f.read_bytes()
    bad=bytes([data[0]^1])+data[1:]
    page.locator("#files").set_input_files([
        {"name":"alternate name.zip","mimeType":"application/zip","buffer":data},
        {"name":"再次.zip","mimeType":"application/zip","buffer":data},
        {"name":f.name,"mimeType":"application/zip","buffer":bad},
        {"name":"<img src=x>.zip","mimeType":"application/zip","buffer":b""}])
    page.locator("#inspect").click()
    page.wait_for_function("document.querySelector('#progress').textContent.startsWith('Finished')",timeout=30000)
    assert [page.locator("#"+k).inner_text() for k in ("matched","unique","duplicates","unknown")]==["2","1","1","2"]
    assert page.locator("#results img").count()==0
    page.locator("#clear").click()
    assert page.locator("#results li").count()==0
    assert page.locator("#inspect").is_disabled()
    assert not errors,errors
    assert not [r for r in requests if not r.startswith("file:")],requests
    print(json.dumps({"browser":browser.version,"archives":len(archives),"matched":len(archives),"duplicate_trial_control":[2,1,1,2],"mobile_width":360,"external_requests":0,"js_errors":0,"bytes":sum(p.stat().st_size for p in archives)},sort_keys=True))
    browser.close()
