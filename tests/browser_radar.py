"""Exercise the classic/modern switch, calibrated map selections and no-game fallback."""

import os
import runpy
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def rectangle(page):
    page.click("#tm-draw")
    box = page.locator("#tm-canvas").bounding_box()

    def move(a, b):
        page.mouse.move(
            box["x"] + box["width"] * a, box["y"] + box["height"] * b, steps=4
        )

    move(0.72, 0.65)
    page.mouse.down()
    move(0.24, 0.28)
    page.mouse.up()
    expect(page.locator("#tm-region")).to_be_visible()


def exercise(page, url, game="de_test"):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url)
    page.wait_for_selector("#review-map")
    page.click("#zh")
    page.click("#ask-utility")
    page.select_option("#review-round", "3")
    page.click("#review-map")
    expect(page.locator("#tm-list button")).to_have_count(1)
    expect(page.locator("#tm-weapon")).to_have_value("fire")
    expect(page.locator("#tm-from")).to_have_value("5")
    expect(page.locator("#tm-to")).to_have_value("20")
    expect(page.locator("#tm-round")).to_have_value("3")
    page.click("#openEditor")
    page.click("#dataset-grenades")
    page.click("#dataset-tactical")
    page.wait_for_selector("#tm-canvas")
    page.click("#openEditor")
    expect(page.locator("#dataset-grenades")).to_have_attribute("aria-pressed", "true")
    page.reload()
    expect(page.locator("#openEditor")).to_have_attribute("aria-pressed", "true")
    if game == "de_test":
        page.once("dialog", lambda d: d.accept("de_test"))
        page.select_option("#map", index=page.locator("#map option").count() - 1)
    else:
        page.select_option("#map", game)
    page.click("#dataset-tactical")
    page.wait_for_selector("#tm-floor")
    expect(page.locator("#tm-atlas")).to_have_attribute("aria-pressed", "true")
    page.select_option("#tm-floor", "lower")
    page.select_option("#tm-side", "CT")
    page.click("#tm-plus")
    rectangle(page)
    page.fill("#tm-boxName", "Review zone")
    page.fill("#tm-at", "301")
    expect(page.locator("#tm-toTag")).to_be_disabled()
    page.fill("#tm-at", "18.5")
    page.click("#tm-toTag")
    page.wait_for_selector("#axis5")
    expect(page.locator("#box_name")).to_have_value("Review zone")
    expect(page.locator("#side")).to_have_value("CT")
    expect(page.locator("#at")).to_have_value("18.5")
    assert float(page.input_value("#axis5")) < (-12.5 if game == "de_test" else -495)
    assert all(
        float(page.input_value("#axis" + str(i)))
        < float(page.input_value("#axis" + str(i + 1)))
        for i in (0, 2, 4)
    )
    page.click("#openData")
    page.wait_for_selector("#ml-export")
    expect(page.locator("#studioOutput thead")).to_contain_text("zone_1")
    page.click("#openReview")
    page.wait_for_selector("#review-csv")
    page.select_option("#map", "de_inferno")
    page.click("#dataset-tactical")
    page.wait_for_selector("#tm-canvas")
    if game == "de_test":
        expect(page.locator("#tm-origin")).to_contain_text("合成")
        expect(page.locator("#tm-heat")).to_have_attribute("aria-pressed", "true")
    else:
        expect(page.locator("#tm-origin")).to_contain_text("CS2")
        page.click("#tm-heat")
    rectangle(page)
    page.click("#tm-clearbox")
    expect(page.locator("#tm-count")).to_contain_text("10668")
    page.click("#tm-playback")
    page.select_option("#tm-speed", label="4×")
    page.click("#tm-play")
    expect(page.locator("#tm-time")).not_to_have_text("0 s")
    page.click("#tm-play")
    page.click("#en")
    page.set_viewport_size({"width": 390, "height": 850})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert not errors, errors


if __name__ == "__main__":
    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.dict(os.environ, {"CS2FB_CSGO": tmp}),
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
    ):
        runpy.run_path(str(Path(__file__).with_name("test_overviews.py")))["fixture"](
            Path(tmp)
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            exercise(browser.new_page(), f"http://127.0.0.1:{server.server_port}/")
            print("2D and Classic Tag checks passed")
        finally:
            browser.close()
            server.shutdown()
