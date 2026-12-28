"""Optional synthetic UI smoke test. Run from the project root with Playwright and Edge."""

import json
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def exercise(page, directory):
    page.wait_for_selector("tbody tr")
    expect(page.locator("tbody tr")).to_have_count(6)
    page.click("#clone")
    page.fill("#name", "ct_zone")
    rect = page.locator("canvas").bounding_box()
    page.mouse.move(rect["x"] + rect["width"] * 0.48, rect["y"] + rect["height"] * 0.08)
    page.mouse.down()
    page.mouse.move(
        rect["x"] + rect["width"] * 0.8, rect["y"] + rect["height"] * 0.51, steps=8
    )
    page.mouse.up()
    expect(page.locator("#area")).to_have_value("box")
    page.fill("#axis4", "-500")
    page.fill("#axis5", "-300")
    page.select_option("#agg", "mean")
    page.select_option("#metric", "health")
    page.click("#more summary")
    page.fill("#weapon", "AWP")
    page.click("#run")
    first = page.locator("tbody tr:first-child td:last-child")
    expect(first).to_have_text("100")
    page.click("#add")
    page.fill("#name", "ok")
    page.select_option("#kind", "formula")
    page.fill("#expr", "ct_zone > 90")
    page.click("#en")
    expect(page.locator("#expr")).to_have_value("ct_zone > 90")
    page.click("#run")
    expect(first).to_have_text("1")
    page.on("dialog", lambda d: d.accept("Test") if d.type == "prompt" else d.accept())
    page.click("#save")
    page.wait_for_selector("#saved option[value=Test]", state="attached")
    with page.expect_download() as download:
        page.click("#share")
    target = directory / "template.json"
    download.value.save_as(target)
    assert len(json.loads(target.read_text(encoding="utf8"))["fields"]) == 10
    page.click("#example")
    expect(page.locator("#list button")).to_have_count(8)
    page.set_input_files("#json", target)
    expect(page.locator("#list button")).to_have_count(10)
    page.click("#remove")
    page.select_option("#saved", "Test")
    expect(page.locator("#list button")).to_have_count(10)
    page.click("#run")
    expect(first).to_have_text("1")
    with page.expect_download() as download:
        page.click("#download")
    download.value.save_as(directory / "features.csv")
    assert (
        len((directory / "features.csv").read_text(encoding="utf-8-sig").splitlines())
        == 7
    )
    expect(page).to_have_title("CS2 Feature Builder")
    page.reload()
    expect(page.locator("#saved option[value=Test]")).to_have_count(1)
    expect(page.locator("tbody tr")).to_have_count(6)
    page.select_option("#saved", "Test")
    expect(page.locator("#list button")).to_have_count(10)


def event_checks(page, directory):
    page.click("#dataset-grenades")
    page.wait_for_selector("tbody tr")
    expect(page.locator("#col-player_name")).to_be_checked()
    expect(page.locator("#col-player_id")).not_to_be_checked()
    expect(page.locator("tbody tr:first-child td:nth-child(3)")).to_have_text(
        "Player 02"
    )
    page.select_option("#filter-player_id", label="Player 02")
    page.click("#range-0-15")
    expect(page.locator("#filter-to_s")).to_have_value("15")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    expect(page.locator("#filter-player_id")).to_have_value("P02")
    page.select_option("#filter-player_id", "")
    page.click("#range-all")
    expect(page.locator("#filter-from_s")).to_have_value("")
    page.select_option("#filter-weapon", "fire")
    page.check("#col-effect_status")
    page.uncheck("#col-y")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(12)
    expect(page.locator("th").last).to_have_text("effect_status")
    page.select_option("#filter-side", "CT")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    with page.expect_download() as download:
        page.click("#download")
    path = directory / "grenades.csv"
    download.value.save_as(path)
    rows = path.read_text(encoding="utf-8-sig").splitlines()
    assert "effect_status" in rows[0] and all("incgrenade" in line for line in rows[1:])
    for kind in ("kills", "damage"):
        page.click("#dataset-" + kind)
        expect(page.locator("tbody tr")).to_have_count(12)
    page.click("#dataset-grenades")
    expect(page.locator("#filter-weapon")).to_have_value("fire")
    page.wait_for_selector("tbody tr")
    page.click("#dataset-rounds")
    expect(page.locator("#list button")).to_have_count(10)


def tracking_checks(page, directory):
    page.click("#dataset-movement")
    expect(page.locator("#filter-step_s")).to_have_value("1")
    page.select_option("#filter-step_s", "0.25")
    page.select_option("#filter-player_id", "P01")
    page.fill("#filter-to_s", "1")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(30)
    page.fill("#filter-round", "2")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(5)
    page.click("#dataset-visits")
    page.fill("#filter-place", "Ramp")
    page.select_option("#filter-side", "CT")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(9)
    page.select_option("#filter-reuse", "0")
    expect(page.locator("#filter-axis4")).to_have_value("-500")
    page.click("#run")
    page.wait_for_selector("tbody tr")
    page.click("#dataset-bomb")
    page.select_option("#filter-action", "pickup")
    page.fill("#filter-to_s", "-1")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    page.click("#dataset-loadouts")
    expect(page.locator("#filter-from_s")).to_have_count(0)
    page.fill("#filter-at_s", "20")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(50)
    page.click("#dataset-purchases")
    page.select_option("#filter-payment_status", "matched")
    page.fill("#filter-item", "Flashbang")
    page.click("#zh")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("200")
    with page.expect_download() as download:
        page.click("#share")
    dest = directory / "purchase-template.json"
    download.value.save_as(dest)
    assert json.loads(dest.read_text(encoding="utf-8"))["filters"] == {
        "payment_status": "matched",
        "item": "Flashbang",
    }
    page.click("#en")
    page.click("#dataset-rounds")
    page.wait_for_selector("tbody tr")
    expect(page.locator("#errors")).to_be_empty()


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            page = browser.new_page(
                viewport={"width": 1380, "height": 1000}, locale="zh-CN"
            )
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            with tempfile.TemporaryDirectory() as tmp:
                exercise(page, Path(tmp))
                event_checks(page, Path(tmp))
                tracking_checks(page, Path(tmp))
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
