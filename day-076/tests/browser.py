import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH'))
    p=b.new_page(viewport={'width':1280,'height':860})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_default_timeout(4000)
    p.goto(Path('dist/CoatLab.html').resolve().as_uri())
    assert '43.8%' in p.inner_text('#scores')
    p.click('#run')
    p.wait_for_function("Number(document.querySelector('#progress').value)<1000")
    p.click('#two')
    assert '90.6%' in p.inner_text('#scores')
    p.click('#normal')
    assert '9.4%' in p.inner_text('#scores')
    p.set_input_files('#file','examples/patch.csv')
    p.wait_for_function("document.querySelector('#pattern').value==='csv'")
    with p.expect_download() as d:
        p.click('#download')
    assert d.value.suggested_filename=='PatchIQ.json'
    p.click('#reset')
    for w in (1280,768,390,320):
        p.set_viewport_size({'width':w,'height':850})
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('Browser checks passed')
    b.close()
