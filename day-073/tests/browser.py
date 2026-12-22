"""Optional integration suite. Run node build.js first, then python tests/browser.py."""
import csv
import json
import os
from pathlib import Path
import tempfile

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def run(page, folder):
    errors = []
    requests = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("request", lambda request: requests.append(request.url))
    page.set_default_timeout(7000)
    page.goto((ROOT / "dist/KitSight-LotLens.html").as_uri())

    def download(selector):
        with page.expect_download() as event:
            page.click(selector)
        dest = folder / event.value.suggested_filename
        event.value.save_as(dest)
        return dest

    def inspect(name):
        page.select_option("#scenario", name)
        page.click("#scan")
        page.wait_for_selector("#report")
        return json.loads(download("#report").read_text(encoding="utf8"))

    assert page.locator(".cell").count() == 12
    mixed = download("#raw")
    check = inspect("mixed")
    assert check["occupied"] == 12
    assert check["results"][6]["observed"] == "Washer"
    assert page.locator(".wrong.cell").count() == 1
    page.click("#handoff")
    assert "N-17" == page.input_value("#lotSelect")
    assert page.locator("#map button").count() == 1000
    assert page.locator("#map .linked").count() == 37
    assert page.locator("#map .unknown").count() == 6
    assert "ORD-1042" == page.inner_text("#orderId")
    page.locator("#map .unknown").first.click()
    assert "MISSING INPUT" in page.inner_text("#path").upper()
    with download("#exportCSV").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 43
    assert sum(row["stage"] == "Shipped" and row["status"] == "linked" for row in rows) == 22
    page.select_option("#lotSelect", "S-04")
    assert page.locator("#map .linked").count() == 250
    page.click("#next")
    assert page.inner_text("#page").startswith("9")
    page.select_option("#filter", "all")
    page.fill("#query", "ord-1042")
    assert page.locator(".record").count() == 1
    page.click(".record")
    assert "S-04" in page.inner_text("#path")
    page.click("#kitTab")
    assert inspect("missing")["occupied"] == 11
    assert inspect("unknown")["results"][1]["state"] == "review"
    assert all(x["state"] == "match" for x in inspect("good")["results"])
    good = download("#raw")
    page.click("#photos")
    for frame in [good, mixed]:
        page.set_input_files("#photo", frame)
        page.wait_for_selector("#guide")
        if frame == good:
            page.click("#full")
        else:
            box = page.locator("#guide").bounding_box()
            for dx, dy in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                page.mouse.click(box["x"] + 2 + dx * (box["width"] - 4),
                                 box["y"] + 2 + dy * (box["height"] - 4))
        page.click("#apply")
        assert not page.inner_text("#warning")
    page.click("#scan")
    page.wait_for_selector("#report")
    photo = json.loads(download("#report").read_text(encoding="utf8"))
    assert photo["source"] == "photo" and photo["referenceSamples"] == 12
    assert [x["slot"] for x in photo["results"] if x["state"] != "match"] == ["B3"]
    assert page.is_hidden("#handoff")
    page.click("#lotTab")
    custom = folder / "records.csv"
    custom.write_text("id,type,parents,stage\nF,lot,,\nX,order,F,Packed\nY,order,?,Shipped\n")
    page.set_input_files("#fileCSV", custom)
    page.wait_for_selector("#resetData")
    assert page.locator("#map button").count() == 2
    custom.write_text("id,type,parents,stage\nF,lot,,\nX,order,F,Packed\nX,order,?,Shipped\n")
    page.set_input_files("#fileCSV", custom)
    page.wait_for_function("document.getElementById('message').textContent.includes('Duplicate')")
    assert page.locator("#map button").count() == 2
    page.click("#resetData")
    for w in [360, 390, 768, 1024, 1440]:
        page.set_viewport_size({"width": w, "height": 880})
        for tab in ["#lotTab", "#kitTab"]:
            page.click(tab)
            assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    assert not [r for r in requests if r.startswith(("https:", "http:"))]
    print("PASS · four scenarios, tray photo round trip, CSV import, invalid data, exports, five widths, offline")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME_PATH") or None)
        run(browser.new_page(reduced_motion="reduce"), Path(tmp))
        browser.close()
