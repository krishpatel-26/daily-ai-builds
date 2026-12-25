"""Optional local Chromium smoke test. Run from day-075 after node build.js."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME_PATH'))
    p = b.new_page(viewport={'width':1440, 'height':900}, reduced_motion='reduce')
    p.set_default_timeout(8000)
    errors, remote = [], []
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda req:remote.append(req.url) if req.url.startswith('http') else None)
    p.goto(Path('dist/VectorLab.html').resolve().as_uri())
    p.wait_for_selector('#belief .prob')
    assert p.inner_text('#state')=='Seeking'
    p.click('#truth')
    assert p.inner_text('#truth')=='Hide start'
    p.click('#plan')
    assert p.get_attribute('#plan','aria-pressed')=='true'
    for i in range(4):
        p.click('#step')
    assert p.inner_text('#state')=='Located'
    with p.expect_download() as download:
        p.click('#exportMap')
    assert json.loads(Path(download.value.path()).read_text())['outcome']=='correct'
    p.click('#newRun')
    p.select_option('#map','mirror')
    assert p.inner_text('#state')=='Unresolved' and p.is_disabled('#run')
    p.click('#edit')
    p.fill('#editor','invalid')
    p.click('#apply')
    assert p.inner_text('#err')
    p.fill('#editor',Path('examples/racks.txt').read_text())
    p.click('#apply')
    assert p.input_value('#map')=='custom'
    p.click('#bench')
    assert '300' in p.inner_text('#dialogBody')
    p.click('#close')
    p.click('#reset')
    p.click('#speed')
    p.click('#run')
    p.wait_for_function("document.getElementById('state').textContent==='Located'")
    p.click('#navDrift')
    assert p.inner_text('#fault')=='Wheel slip'
    for value,label in [('freeze','LiDAR freeze'),('gyro','Gyro bias'),('idle','Review')]:
        p.select_option('#signal',value)
        assert p.inner_text('#fault')==label
    p.set_input_files('#uploader','examples/gyro.csv')
    p.wait_for_function("document.getElementById('filename').textContent==='gyro.csv'")
    assert p.inner_text('#fault')=='Gyro bias'
    with p.expect_download() as download:
        p.click('#exportDrift')
    assert len(json.loads(Path(download.value.path()).read_text())['steps'])==241
    p.set_input_files('#uploader',{'name':'bad.csv','mimeType':'text/csv','buffer':b'invalid'})
    p.wait_for_function("document.getElementById('toast').textContent.includes('20,000')")
    assert p.inner_text('#filename')=='gyro.csv'
    p.click('#rewind')
    p.click('#watch')
    p.wait_for_function("Number(document.getElementById('cursor').value)>20")
    p.click('#watch')
    p.click('#bench')
    assert '257' in p.inner_text('#dialogBody')
    p.click('#close')
    for width in (1440,1024,900,768,390,320):
        p.set_viewport_size({'width':width,'height':840})
        for tab in ('#navEcho','#navDrift'):
            p.click(tab)
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(tab,width)
            canvas=p.locator('canvas:visible')
            assert canvas.bounding_box()['width']>200
    assert not errors and not remote,(errors,remote)
    print('Passed run, step, maps, benchmarks, classifier, file handling, exports and 6 width checks')
    b.close()
