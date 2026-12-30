"""Optional Edge check for the map without any real demo or downloaded image."""

import csv
import struct
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def exercise(page, url, folder):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url + "#tactical")
    page.wait_for_selector("#tm-canvas")
    page.click("#zh")
    expect(page.locator("#tm-count")).to_contain_text("10668")
    expect(page.locator("#map")).to_have_value("de_inferno")
    expect(page.locator("#tm-place")).to_be_visible()

    def save(selector):
        with page.expect_download() as event:
            page.click(selector)
        path = folder / event.value.suggested_filename
        event.value.save_as(path)
        return path

    page.click("#tm-fire")
    expect(page.locator("#tm-list button")).to_have_count(6)
    expect(page.locator("#tm-list")).to_contain_text("未确认")
    page.locator("#tm-list button").nth(2).click()
    expect(page.locator("#tm-hover")).to_contain_text("7.1875")
    page.check("#tm-anon")
    path = save("#tm-csv")
    with path.open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    assert len(records) == 6 and records[2]["effect_status"] == "unmatched"
    assert "player_name" not in records[0] and records[2]["event_id"] == "G00012"
    page.click("#tm-full")
    path = save("#tm-saveReport")
    assert struct.unpack(">II", path.read_bytes()[16:24]) == (1600, 1090)
    page.click("#tm-close")
    assert struct.unpack(">II", save("#tm-png").read_bytes()[16:24]) == (1480, 995)
    page.click("#tm-trade")
    expect(page.locator("#tm-stats")).to_contain_text("60% · 3/5")
    page.select_option("#tm-round", "2")
    expect(page.locator("#tm-list")).to_contain_text("未及时补枪")
    page.click("#tm-reset")
    page.click("#tm-contact")
    expect(page.locator("#tm-list button")).to_have_count(5)
    page.fill("#tm-from", "15")
    expect(page.locator("#tm-list button")).to_have_count(2)
    page.click("#tm-entry")
    expect(page.locator("#tm-side")).to_have_value("CT")
    page.click("#tm-reset")
    page.click("#tm-playback")
    page.locator("#tm-clock").fill("8")
    page.click("#tm-play")
    expect(page.locator("#tm-time")).not_to_have_text("8 s")
    page.click("#tm-play")
    page.select_option("#tm-round", "3")
    expect(page.locator("#tm-clock")).to_have_attribute("max", "13.75")
    page.click("#tm-heat")
    page.click("#tm-reset")
    page.select_option("#tm-place", "Banana")
    expect(page.locator("#tm-chartTip")).to_contain_text("1.6 (n=5)")
    page.fill("#tm-low", "0")
    expect(page.locator("#tm-png")).to_be_disabled()
    page.fill("#tm-high", "-2")
    expect(page.locator("#tm-invalid")).to_be_visible()
    page.click("#tm-reset")
    page.click("#tm-fit")
    page.click("#tm-plus")
    page.click("#tm-minus")
    page.locator("#tm-custom summary").click()
    page.locator("#tm-image").set_input_files(path)
    for k, v in [("ox", "-1000"), ("oy", "1000"), ("scale", "4")]:
        page.fill("#tm-" + k, v)
    page.click("#tm-apply")
    expect(page.locator("#tm-imageError")).not_to_be_empty()
    square = folder / "grid.png"
    page.screenshot(path=square, clip={"x": 0, "y": 0, "width": 250, "height": 250})
    page.locator("#tm-image").set_input_files(square)
    page.click("#tm-apply")
    expect(page.locator("#tm-imageError")).to_be_empty()
    page.click("#tm-remove")
    page.click("#en")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    page.set_viewport_size({"width": 1400, "height": 1050})
    for map_name in (
        "nuke",
        "mirage",
        "dust2",
        "anubis",
        "ancient",
        "train",
        "overpass",
        "vertigo",
        "inferno",
    ):
        page.select_option("#map", "de_" + map_name)
        expect(page.locator("#tm-count")).to_contain_text("10668")
        expect(page.locator("#tm-title")).to_contain_text(map_name.capitalize())
    page.click("#openEditor")
    page.click("#dataset-movement")
    expect(page.locator("tbody tr")).to_have_count(200)
    page.click("#dataset-rounds")
    expect(page.locator("tbody tr")).to_have_count(6)
    assert not errors, errors


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
        tempfile.TemporaryDirectory() as folder,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            exercise(
                browser.new_page(),
                f"http://127.0.0.1:{server.server_port}/",
                Path(folder),
            )
            print("Tactical browser checks passed")
        finally:
            browser.close()
            server.shutdown()
