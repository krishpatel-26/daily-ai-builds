"""Integration checks for the portable report. Run after node cli.js and node build.js."""
import csv
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright


def run(page,temp):
    issues, remote = [], []
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.on('request',lambda r:remote.append(r.url) if r.url.startswith(('https:', 'http:')) else None)
    page.set_default_timeout(6000)
    page.goto(Path('dist/MetalsLab.html').absolute().as_uri())
    expected=json.loads(Path('out/results.json').read_text())
    def switch(tab):
        page.click('[data-page="'+tab+'"]')
    def download(selector):
        with page.expect_download() as d:
            page.click(selector)
        path=temp/d.value.suggested_filename
        d.value.save_as(path)
        with path.open() as f:
            return list(csv.DictReader(f))
    def check(rows,ref):
        with Path(ref).open() as f:
            truth=list(csv.DictReader(f))
        assert len(rows)==len(truth)
        for a,b in zip(rows,truth):
            assert a['date']==b['date']
            assert abs(float(a['equity'])-float(b['equity']))<1e-8
    assert 'Failed validation' in page.inner_text('#gate')
    for scope in ['gold','silver','both']:
        page.select_option('#scope',scope)
        val=expected['daily'][scope]['trend']['cagr']
        assert f'{val:.2%}' in page.inner_text('#summary')
        check(download('#dailyExport'),'out/'+scope+'.csv')
    page.select_option('#window','validation')
    assert '-0.17%' in page.inner_text('#summary')
    page.select_option('#window','holdout')
    assert '-16.50%' in page.inner_text('#concentration')
    for name in ['gold','silver','slip','long','short']:
        page.fill('#in-'+name,'0')
    page.click('#apply')
    assert '4.06%' in page.inner_text('#summary')
    page.click('#base')
    page.click('#loadData')
    page.set_input_files('#combined',{'name':'bad.csv','mimeType':'text/csv','buffer':b'date,xauusd,xagusd\n2008-05-01,0,0'})
    page.click('#importNow')
    page.wait_for_function("document.getElementById('importErr').textContent.includes('Invalid')")
    page.set_input_files('#combined',Path('data/paired.csv'))
    page.click('#importNow')
    page.wait_for_selector('#resetImport')
    assert 'Custom D1' in page.inner_text('#dataInfo')
    page.click('#resetImport')
    switch('asia')
    check(download('#hourExport'),'out/session.csv')
    assert '-11.48%' in page.inner_text('#sessionTiles')
    page.locator('#feeSlider').evaluate("x=>{x.value=0;x.dispatchEvent(new Event('input'))}")
    assert '3.34%' in page.inner_text('#sessionTiles') and '-11.48%' not in page.inner_text('#sessionTiles')
    page.select_option('#section','later')
    assert '80 sessions' in page.inner_text('#sessionTiles')
    switch('size')
    assert '$41.30' in page.inner_text('#sized')
    page.fill('#in-equity','100')
    assert 'Zero size' in page.inner_text('#sized')
    page.click('#sampleSize')
    page.select_option('#side','short')
    assert 'wrong sides' in page.inner_text('#sized')
    switch('journal')
    t=b'date,symbol,gross_usd,cost_usd,risk_usd\n2026-03-04,XAUUSD,42,3,25\n2026-03-05,XAGUSD,-18,2,20'
    page.set_input_files('#tradeFile',{'name':'trades.csv','mimeType':'text/csv','buffer':t})
    page.wait_for_selector('#personal .tile')
    assert '$19.00' in page.inner_text('#personal')
    for w in [360,390,768,1024,1440]:
        page.set_viewport_size({'width':w,'height':880})
        for tab in ['daily','asia','size','journal']:
            switch(tab)
            assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'),(tab,w)
    assert not issues,issues
    assert not remote,remote
    print('PASS: ledger parity, both studies, cost changes, data import, planner, journal, five widths, offline')


if __name__=='__main__':
    with TemporaryDirectory() as folder,sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)
        run(b.new_page(),Path(folder))
        b.close()
