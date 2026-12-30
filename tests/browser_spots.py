"""Exercise round timing, map selection and per-floor geometry in Classic Tag."""

import json
import os
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def exercise(p, url, installed=False):
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.goto(url + "#classic")
    p.wait_for_selector("#preview tbody")
    p.click("#zh")
    expect(p.locator("#map")).to_have_value("de_nuke")

    def preview():
        p.click("#run")
        expect(p.locator("#run")).to_be_enabled()
        expect(p.locator("#errors")).to_be_empty()

    def download():
        with p.expect_download() as file:
            p.click("#share")
        return json.loads(Path(file.value.path()).read_bytes())

    def open_picker(selector):
        p.click(selector)
        p.wait_for_selector("#spotMap")

    def choose(level):
        p.click("#spot-" + level)
        expect(p.locator("#spot-" + level)).to_have_attribute("aria-pressed", "true")

    def apply():
        p.click("#spotApply")
        expect(p.locator("#spotDialog")).to_have_count(0)

    expect(p.locator("#tabs")).to_contain_text("截至 20 秒已知")
    p.click("#cutoffIntro summary")
    expect(p.locator("#cutoffIntro")).to_contain_text("第 56 秒")
    column = p.locator("#preview tbody tr td:nth-child(4)")
    expect(column.first).to_have_text("2")
    column.first.click()
    expect(p.locator("#cellInfo")).to_contain_text("第 20 秒已知")
    expect(column.nth(1)).to_have_text("0")
    column.nth(1).press("Enter")
    expect(p.locator("#cellInfo")).to_contain_text("第 2 局")
    expect(column.nth(2)).to_have_text("—")
    column.nth(2).click()
    expect(p.locator("#cellInfo")).to_contain_text("第 14 秒")
    expect(p.locator("#cellInfo")).to_contain_text("回合已结束")
    p.click("#preview tbody tr:nth-child(2) td:last-child")
    expect(p.locator("#cellInfo")).to_contain_text("第 23 秒")
    p.click("#tabs [data-table=later]")
    expect(p.locator("#preview tbody tr:nth-child(2) td:last-child")).to_have_text("0")
    p.click("#tabs [data-table=timing]")
    expect(p.locator("#preview thead")).to_contain_text("确定时间")
    expect(p.locator("#preview tbody")).to_contain_text("回合已结束")
    p.click("#en")
    expect(p.locator("#preview thead")).to_contain_text("Determined at")
    p.fill("#cutoff", "19")
    expect(p.locator("#tabs")).to_contain_text("Known after 19 s")
    preview()
    p.click("#tabs [data-table=later]")
    expect(column.first).to_have_text("2")
    p.fill("#cutoff", "20")
    p.click("#zh")
    preview()
    open_picker("#pickSpot")
    if installed:
        expect(p.locator("#spotSource")).to_contain_text("本机 CS2 雷达")
        expect(p.locator("#spotPlaces")).to_be_hidden()
    else:
        expect(p.locator("#spotSource")).to_contain_text("合成")
        p.select_option("#spotLocate", "Ramp")
        expect(p.locator("#spotApply")).to_be_disabled()
    choose("lower")
    if installed:
        p.click("#spotZoomB")
    p.click("#spotMap")
    p.select_option("#spotSize", "96")
    expect(p.locator("#spotChoice")).to_contain_text("96 × 96")
    p.fill("#spotName", "B 下层")
    apply()
    expect(p.locator("#positionNumbers input").first).to_be_hidden()
    expect(p.locator("#pickSpot")).to_contain_text("下层")
    field = download()["fields"][0]
    assert "place" not in field and field["box_name"] == "B 下层"
    assert (field["at"], field["side"], field["id"]) == (20, "CT", "ct_ramp")
    assert field["box"][-1] < -495 and field["box"][1] - field["box"][0] == 96
    open_picker("#pickSpot")
    choose("main")
    p.keyboard.press("Escape")
    expect(p.locator("#spotDialog")).to_have_count(0)
    assert download()["fields"][0] == field
    open_picker("#pickSpot")
    choose("main")
    apply()
    upper = download()["fields"][0]["box"]
    assert upper[:4] == field["box"][:4] and upper[4] == -495
    p.click("#positionNumbers summary")
    p.fill("#axis4", "-100")
    p.click("#pickSpot")
    expect(p.locator("#spot-custom")).to_have_attribute("aria-pressed", "true")
    if not installed:
        expect(p.locator("#spotLoading")).to_contain_text("这层没有")
        expect(p.locator("#spotApply")).to_be_disabled()
        choose("both")
        expect(p.locator("#spotMap")).to_be_visible()
    p.click("#spotCancel")
    preview()
    p.click("#add-round")
    p.select_option("#coach-on-weapon", "fire")
    open_picker("#coach-on-map")
    choose("both")
    p.locator("#spotMap").scroll_into_view_if_needed()
    rect = p.locator("#spotMap").bounding_box()

    def move(x, y):
        p.mouse.move(
            rect["x"] + rect["width"] * x, rect["y"] + rect["height"] * y, steps=3
        )

    move(0.04, 0.04)
    p.mouse.down()
    move(0.96, 0.96)
    p.mouse.up()
    apply()
    preview()
    rule = download()["fields"][-1]
    assert rule["period"] == "round" and rule["on"]["weapon"] == "fire"
    assert rule["on"]["box"][-2:] == [-65536, 65536]
    p.click("#dataset-grenades")
    p.select_option("#filter-weapon", "fire")
    open_picker("#event-pickSpot")
    p.click("#spotMap")
    p.fill("#spotName", "Throw")
    apply()
    preview()
    saved = download()["filters"]
    assert saved["box_name"] == "Throw" and saved["weapon"] == "fire"
    p.click("#event-clearSpot")
    preview()
    expect(p.locator("#preview tbody tr")).to_have_count(12)
    assert "box_name" not in download()["filters"]
    p.click("#dataset-visits")
    open_picker("#event-pickSpot")
    choose("lower")
    p.click("#spotMap")
    apply()
    preview()
    assert download()["filters"]["box"][-1] < -495
    p.click("#dataset-tactical")
    p.wait_for_selector("#tm-floor")
    p.select_option("#tm-floor", "lower")
    p.click("#tm-draw")
    p.click("#tm-canvas")
    expect(p.locator("#tm-coords")).to_contain_text("下层")
    expect(p.locator("#tm-coords")).to_contain_text("192 × 192")
    p.click("#openEditor")
    p.click("#dataset-rounds")
    p.select_option("#map", "de_inferno")
    p.set_viewport_size({"width": 390, "height": 850})
    open_picker("#pickSpot")
    expect(p.locator("#spotLevels")).to_be_hidden()
    assert p.locator("#spotDialog").evaluate("el=>el.scrollWidth<=el.clientWidth")
    p.click("#spotCancel")
    assert not errors, errors


if __name__ == "__main__":
    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.dict(os.environ, {"CS2FB_CSGO": tmp}),
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            exercise(browser.new_page(), f"http://127.0.0.1:{server.server_port}/")
            print("Timing and floor selection checks passed")
        finally:
            browser.close()
            server.shutdown()
