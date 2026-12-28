"""Optional synthetic UI smoke test. Run from the project root with Playwright and Edge."""

import json
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.exports import sample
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


def map_checks(page):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    page.fill("#map", "de_inferno")
    expect(page.locator("#list button")).to_have_count(8)
    expect(page.locator("#list")).not_to_contain_text("gear")
    expect(page.locator("#list")).not_to_contain_text("ramp")
    expect(page.locator("#places option[value=Ramp]")).to_have_count(0)
    expect(page.locator("#place")).to_have_value("Banana")
    expect(page.locator("#ruleSummary")).to_contain_text("香蕉道")
    expect(page.locator("thead")).to_contain_text("t_apts_20s")
    page.click("#fieldGuide summary")
    expect(page.locator("#guideFormula")).to_contain_text("ct_banana_20s >= 2")
    page.click("#tryAdd")
    expect(page.locator("#tryAdd")).to_be_disabled()
    expect(page.locator("#name")).to_have_value("t_mid_30s")
    expect(page.locator("#ruleWarning")).to_contain_text("截止后")
    expect(page.locator("#ruleSummary")).to_contain_text("中路")
    page.click("#run")
    last = page.locator("tbody tr:first-child td:last-child")
    expect(last).to_have_text("—")
    page.locator("#tabs button").nth(1).click()
    expect(last).to_have_text("2")
    page.fill("#cutoff", "30")
    page.locator("#tabs button").first.click()
    expect(page.locator("#ruleWarning")).to_be_empty()
    page.click("#run")
    expect(last).to_have_text("2")
    page.click("#add")
    page.fill("#name", "ct_banana_20s")
    expect(page.locator("#ruleWarning")).to_contain_text("同名")
    page.fill("#name", "winner")
    expect(page.locator("#name")).to_have_attribute("aria-invalid", "true")
    page.fill("#name", "ct_zone")
    page.select_option("#area", "tag")
    expect(page.locator("#place")).to_have_value("Banana")
    page.click("#remove")
    page.set_viewport_size({"width": 375, "height": 812})
    assert page.evaluate("document.body.scrollWidth <= window.innerWidth")
    page.set_viewport_size({"width": 1380, "height": 1000})
    page.fill("#map", "de_mirage")
    expect(page.locator("#list button")).to_have_count(6)
    expect(page.locator("thead")).to_contain_text("ct_hp_20s")
    expect(page.locator("#places option")).to_have_count(0)
    page.fill("#map", "Inferno")
    page.press("#map", "Enter")
    expect(page.locator("#map")).to_have_value("de_inferno")
    expect(page.locator("#cutoff")).to_have_value("30")
    expect(page.locator("thead")).to_contain_text("t_mid_30s")
    page.click("#dataset-grenades")
    expect(page.locator("#fieldGuide")).to_be_hidden()
    expect(page.locator("#options-place option[value=Banana]")).to_have_count(1)
    page.click("#dataset-rounds")
    expect(page.locator("#list button")).to_have_count(9)
    page.fill("#map", "de_nuke")
    expect(page.locator("#list button")).to_have_count(8)
    expect(page.locator("#place")).to_have_value("Ramp")
    page.click("#en")
    expect(page.locator("#guideSnapshot")).to_contain_text("Outside")


def probe_checks(page):
    def fake_file(name, marker):
        return {
            "name": name + ".dem",
            "mimeType": "application/octet-stream",
            "buffer": b"PBDEMS2\x00" + marker + bytes(70000),
        }

    def fake_source(doc, path=None, **kwargs):
        data = sample(doc)
        data["demo"] = kwargs.get("digest") or path.read_bytes()[8:9].decode() * 64
        return data, {"ticks": 1, "fresh": True}

    def fake_header(path):
        assert path.stat().st_size == 65536
        return {
            "map_name": "de_inferno" if path.read_bytes()[8:9] == b"a" else "de_nuke"
        }

    with (
        patch("cs2_feature_builder.web.parser_for") as parser,
        patch("cs2_feature_builder.web.source", fake_source),
    ):
        from unittest.mock import Mock

        parser.side_effect = lambda path: Mock(parse_header=lambda: fake_header(path))
        sample_a, sample_b = fake_file("sample1", b"a"), fake_file("sample2", b"b")
        page.reload()
        page.wait_for_selector("tbody tr")
        page.click("#dataset-grenades")
        page.select_option("#filter-weapon", "fire")
        page.set_input_files("#files", sample_a)
        expect(page.locator("#map")).to_have_value("de_inferno")
        expect(page.locator("#filter-weapon")).to_have_value("fire")
        expect(page.locator("tbody tr")).to_have_count(12)
        page.click("#dataset-rounds")
        expect(page.locator("thead")).to_contain_text("ct_banana_20s")
        page.set_input_files("#files", [sample_a, sample_b])
        expect(page.locator("#map")).to_have_value("*")
        expect(page.locator("#list button")).to_have_count(6)
        expect(page.locator("tbody tr")).to_have_count(12)
        page.set_input_files("#files", sample_b)
        expect(page.locator("thead")).to_contain_text("ct_ramp")
        page.set_input_files("#files", sample_a)
        expect(page.locator("thead")).to_contain_text("ct_banana_20s")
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
                map_checks(page)
                probe_checks(page)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
