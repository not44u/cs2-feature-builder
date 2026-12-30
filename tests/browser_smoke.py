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


def custom_name(page, value):
    page.select_option("#name", ":other:")
    page.fill("#customName", value)
    page.click("#applyName")
    expect(page.locator("#name")).to_have_value(value)


def exercise(page, directory):
    page.wait_for_selector("tbody tr")
    expect(page.locator("datalist,input[list]")).to_have_count(0)
    expect(page.locator("tbody tr")).to_have_count(6)
    page.click("#clone")
    custom_name(page, "ct_zone")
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
    page.select_option("#weapon", "AWP")
    expect(page.locator("#weapon option[value='AK-47']")).to_have_count(1)
    page.click("#run")
    first = page.locator("tbody tr:first-child td:last-child")
    expect(first).to_have_text("100")
    page.click("#add")
    custom_name(page, "ok")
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
        expect(page.locator("tbody tr")).to_have_count(10)
        page.select_option("#filter-weapon", "ak47")
        expect(page.locator("#filter-weapon option[value=m4a1]")).to_have_count(1)
        page.select_option("#filter-weapon", "m4a1")
        page.click("#run")
        expect(page.locator("tbody tr")).to_have_count(5)
        page.select_option("#filter-weapon", "")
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
    page.select_option("#filter-round", "2")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(5)
    page.click("#dataset-visits")
    page.select_option("#filter-place", "Ramp")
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
    page.select_option("#filter-item", "Flashbang")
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
    expect(page.locator("select#map")).to_have_value("de_nuke")
    expect(page.locator("#map option[value=de_mirage]")).to_have_count(1)
    page.select_option("#map", "de_inferno")
    expect(page.locator("#list button")).to_have_count(8)
    expect(page.locator("#list")).not_to_contain_text("gear")
    expect(page.locator("#list")).not_to_contain_text("ramp")
    expect(page.locator("#place option[value=Ramp]")).to_have_count(0)
    expect(page.locator("#place option[value=Middle]")).to_have_count(0)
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
    page.select_option("#name", ":other:")
    page.fill("#customName", "ct_banana_20s")
    expect(page.locator("#nameIssue")).to_contain_text("同名")
    page.fill("#customName", "winner")
    expect(page.locator("#customName")).to_have_attribute("aria-invalid", "true")
    expect(page.locator("#applyName")).to_be_disabled()
    page.fill("#customName", "ct_zone")
    page.press("#customName", "Enter")
    expect(page.locator("#name")).to_have_value("ct_zone")
    page.select_option("#area", "tag")
    expect(page.locator("#place")).to_have_value("Banana")
    page.click("#remove")
    page.set_viewport_size({"width": 375, "height": 812})
    assert page.evaluate("document.body.scrollWidth <= window.innerWidth")
    page.set_viewport_size({"width": 1380, "height": 1000})
    page.select_option("#map", "de_mirage")
    expect(page.locator("#list button")).to_have_count(8)
    expect(page.locator("thead")).to_contain_text("ct_middle_20s")
    expect(page.locator("#place option[value=Banana]")).to_have_count(0)
    page.select_option("#map", ":other:")
    expect(page.locator("#map")).to_have_value("test")
    page.select_option("#map", "de_inferno")
    expect(page.locator("#map")).to_have_value("de_inferno")
    expect(page.locator("#cutoff")).to_have_value("30")
    expect(page.locator("thead")).to_contain_text("t_mid_30s")
    page.click("#dataset-grenades")
    expect(page.locator("#fieldGuide")).to_be_hidden()
    expect(page.locator("#filter-place option[value=Banana]")).to_have_count(1)
    page.click("#dataset-rounds")
    expect(page.locator("#list button")).to_have_count(9)
    page.select_option("#map", "de_nuke")
    expect(page.locator("#list button")).to_have_count(8)
    expect(page.locator("#place")).to_have_value("Ramp")
    page.click("#en")
    expect(page.locator("#guideSnapshot")).to_contain_text("Outside")


def guide_checks(page):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    page.select_option("#map", "de_inferno")
    page.click("#fieldGuide summary")
    expect(page.locator("#fieldGuide > .steps:first-of-type h2")).to_have_text(
        ["1 · 选手快照", "2 · 公式 / 条件组合", "3 · 首杀后补枪"]
    )
    page.click("#tryFormula")
    expect(page.locator("#kind")).to_have_value("formula")
    expect(page.locator("#expr")).to_have_value(
        "ct_banana_20s >= 2 and t_banana_20s == 0"
    )
    expect(page.locator("#tryFormula")).to_be_disabled()
    page.click("#tryTrade")
    expect(page.locator("#kind")).to_have_value("trade")
    expect(page.locator("#window")).to_have_value("3")
    expect(page.locator("#tryTrade")).to_be_disabled()
    page.click("#tryAdd")
    page.fill("#cutoff", "30")
    page.click("#run")
    expect(page.locator("#errors")).to_be_empty()
    expect(page.locator("tbody tr:first-child td:nth-last-child(3)")).to_have_text("1")
    expect(page.locator("tbody tr:first-child td:nth-last-child(2)")).to_have_text("1")
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("2")
    page.click("#en")
    expect(page.locator("#fieldGuide > .steps:first-of-type h2")).to_have_text(
        ["1 · Player snapshot", "2 · Formula / rule", "3 · Opening trade"]
    )
    page.click("#dataset-kills")
    page.wait_for_selector("tbody tr")
    expect(page.locator("datalist,input[list]")).to_have_count(0)
    page.select_option("#filter-place", ":other:")
    expect(page.locator("#filter-place")).to_have_value("Test")
    page.select_option("#filter-place", "Banana")
    expect(page.locator("#filter-place")).to_have_value("Banana")
    page.select_option("#filter-place", "")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(10)


def coach_checks(page, directory):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    page.select_option("#map", "de_inferno")
    page.wait_for_selector("tbody tr")
    page.click("#fieldGuide summary")
    expect(page.locator("#coachGuide h2")).to_have_text(
        ["时间区间统计", "事件前后站位统计", "事件关联", "空间关系", "区域行为"]
    )
    page.click("#coachAdd")
    expect(page.locator("#cutoff")).to_have_value("30")
    expect(page.locator("#list button")).to_have_count(13)
    expect(page.locator("#coach-on-place")).to_have_value("Banana")
    expect(page.locator("#coach-on-place option[value=Kitchen]")).to_have_count(0)
    page.select_option("#coach-on-group", "Apartments")
    page.select_option("#coach-on-place", "Kitchen")
    page.select_option("#coach-on-group", "Banana")
    page.select_option("#coach-on-weapon", "fire")
    page.click("#reviewRun")
    expect(page.locator("#reviewGrid")).to_contain_text("提前结束")
    expect(page.locator("#errors")).to_be_empty()
    expect(page.locator("tbody tr:first-child td:nth-last-child(5)")).to_have_text("1")
    page.click("#list .trigger")
    expect(page.locator("#coach-on-location")).to_have_value("victim")
    page.fill("#coach-offset", "-1")
    page.select_option("#side", "T")
    page.select_option("#placeGroup", "Middle")
    page.click("#list .link")
    page.select_option("#coach-match", "same_pair")
    page.select_option("#coach-measure", "delay_s")
    page.fill("#coach-window", "2")
    page.click("#list .distance")
    page.select_option("#coach-measure", "duel")
    page.click("#list .region")
    page.select_option("#coach-measure", "person_s")
    page.click("#run")
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("44.5")
    expect(page.locator("tbody tr:first-child td:nth-last-child(3)")).to_have_text("1")
    page.click("#en")
    expect(page.locator("#reviewNote")).to_contain_text("0.25")
    page.fill("#cutoff", "20")
    page.click("#run")
    expect(page.locator("#reviewGrid")).to_contain_text("Known later")
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("—")
    page.select_option("#coach-region-group", "*")
    page.select_option("#coach-region-place", "#box")
    page.fill("#coach-region-axis0", "-800")
    page.click("#list .interval")
    page.select_option("#coach-on-group", "*")
    page.select_option("#coach-on-place", "#copy-12")
    expect(page.locator("#coach-on-axis0")).to_have_value("-800")
    page.select_option("#coach-on-event", "damage")
    page.select_option("#coach-measure", "damage_sum")
    page.select_option("#coach-on-event", "plant")
    expect(page.locator("#coach-measure")).to_have_value("count")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    with page.expect_download() as download:
        page.click("#share")
    path = directory / "coach.json"
    download.value.save_as(path)
    fields = json.loads(path.read_text(encoding="utf8"))["fields"]
    assert fields[-5]["on"]["box"][0] == -800
    assert fields[-4]["place"] == "Middle" and fields[-4]["offset"] == -1
    assert fields[-3]["match"] == "same_pair"
    page.set_input_files("#json", "examples/coach.json")
    expect(page.locator("#list button")).to_have_count(10)
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    page.set_input_files("#json", path)
    expect(page.locator("#list button")).to_have_count(13)
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(6)
    page.click("#add")
    for kind in ["trigger", "distance", "link", "region", "interval"]:
        page.select_option("#kind", kind)
        page.click("#run")
        expect(page.locator("tbody tr")).to_have_count(6)
        expect(page.locator("#errors")).to_be_empty()
    page.click("#fieldGuide summary")
    page.click("#try-trigger")
    expect(page.locator("#name")).to_have_value("ct_before_hit_2")


def zone_checks(page, directory):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.select_option("#map", "de_inferno")
    page.wait_for_selector("tbody tr")
    page.select_option("#placeGroup", "Middle")
    expect(page.locator("#ruleSummary")).to_contain_text("Middle")
    expect(page.locator("#calcQuestion")).not_to_contain_text("Banana")
    page.select_option("#placeGroup", "Banana")
    expect(page.locator("#calcQuestion")).to_contain_text("Banana")
    page.click("#focusZone")
    expect(page.locator("#focusZone")).to_have_attribute("aria-pressed", "true")
    canvas = page.locator("canvas")
    canvas.scroll_into_view_if_needed()
    rect = canvas.bounding_box()

    def move(x, y):
        page.mouse.move(
            rect["x"] + rect["width"] * x, rect["y"] + rect["height"] * y, steps=4
        )

    move(60 / 640, 405 / 460)
    expect(page.locator("#cursor")).to_contain_text("R1")
    expect(page.locator("#cursor")).to_contain_text("Z -400")
    move(0.04, 0.78)
    page.mouse.down()
    move(0.18, 0.96)
    page.mouse.up()
    expect(page.locator("#list button")).to_have_count(9)
    expect(page.locator("#area")).to_have_value("box")
    page.fill("#box_name", "自定义 A")
    custom_name(page, "ct_spot_20s")
    page.fill("#axis4", "-401")
    page.fill("#axis5", "-399")
    page.click("#run")
    expect(page.locator("tbody tr:first-child td:nth-child(4)")).to_have_text("2")
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("1")
    expect(page.locator("tbody tr:nth-child(3) td:last-child")).to_have_text("—")
    with page.expect_download() as download:
        page.click("#share")
    path = directory / "zone.json"
    download.value.save_as(path)
    fields = json.loads(path.read_text(encoding="utf-8"))["fields"]
    assert fields[0]["place"] == "Banana" and "box" not in fields[0]
    assert "place" not in fields[-1] and fields[-1]["box_name"] == "自定义 A"
    page.click("#example")
    expect(page.locator("#list button")).to_have_count(8)
    page.set_input_files("#json", path)
    expect(page.locator("#list button")).to_have_count(9)
    page.click("#add")
    page.select_option("#area", "copy-8")
    expect(page.locator("#box_name")).to_have_value("自定义 A")
    expect(page.locator("#axis4")).to_have_value("-401")
    page.fill("#axis4", "-400")
    page.locator("#list button").nth(8).click()
    expect(page.locator("#axis4")).to_have_value("-401")
    page.click("#dataset-visits")
    expect(page.locator("#filter-reuse")).to_contain_text("自定义 A")
    page.select_option("#filter-reuse", "0")
    expect(page.locator("#filter-axis5")).to_have_value("-399")
    page.select_option("#map", "de_mirage")
    expect(page.locator("#filter-reuse")).to_have_count(0)
    page.click("#dataset-rounds")
    expect(page.locator("#area optgroup")).to_have_count(0)


def option_values(page, selector):
    return page.locator(selector + " option").evaluate_all(
        "opts => opts.map(o => o.value)"
    )


def label_checks(page):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    assert option_values(page, "#place") == ["Ramp", "Trophy", "Vending"]
    page.select_option("#placeGroup", "*")
    expect(page.locator("tbody tr")).to_have_count(6)
    expect(page.locator("select#place option")).to_have_count(30)
    page.click("#placeCount")
    expect(page.locator("#placeGroups button")).to_have_count(29)
    page.locator("#placeGroups button").filter(has_text="Vending").click()
    expect(page.locator("#place")).to_have_value("Vending")
    page.select_option("#place", "Ramp")
    page.select_option("#placeGroup", "*")
    page.select_option("#place", ":other:")
    expect(page.locator("#place")).to_have_value("Test")
    page.select_option("#place", "Outside")
    expect(page.locator("#placeGroup")).to_have_value("Outside")
    assert option_values(page, "#place") == ["Outside", "Garage", "Silo"]
    page.click("#placeCount")
    expect(page.locator("#placeGroups button")).to_have_count(3)
    expect(page.locator("#placeGroups")).not_to_contain_text("Hut")
    page.select_option("#placeGroup", "*")
    expect(page.locator("#place option[value=Test]")).to_have_count(1)
    page.select_option("#place", "Ramp")
    page.click("#run")
    page.wait_for_selector("tbody tr")
    page.locator("#list button").nth(6).click()
    expect(page.locator("#ruleSummary")).to_contain_text("CT 全队装备总价值")
    expect(page.locator("#gearExample")).to_contain_text("17400 − 19000 = -1600")
    page.click("#en")
    expect(page.locator("#ruleSummary")).to_contain_text("Cash is excluded")
    page.locator("#list button").nth(4).click()
    page.select_option("#metric", "balance")
    page.locator("#list button").nth(6).click()
    expect(page.locator("#ruleSummary")).to_contain_text("Cash")
    expect(page.locator("#ruleSummary")).to_contain_text("Equipment value")
    expect(page.locator("#ruleSummary")).not_to_contain_text("Cash is excluded")
    expect(page.locator("#gearExample")).to_be_hidden()
    page.select_option("#map", "de_inferno")
    page.select_option("#placeGroup", "*")
    expect(page.locator("#place option")).to_have_count(23)
    expect(page.locator("#place option[value=Test]")).to_have_count(0)
    page.select_option("#place", "Kitchen")
    page.click("#placeCount")
    page.set_viewport_size({"width": 375, "height": 812})
    assert page.evaluate("document.body.scrollWidth<=window.innerWidth")
    page.set_viewport_size({"width": 1380, "height": 1000})


def preset_checks(page):
    from cs2_feature_builder.maps import PLACES

    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    for name, tags in PLACES.items():
        page.select_option("#map", name)
        page.select_option("#preset", "basic")
        expect(page.locator("#list button")).to_have_count(8)
        expect(page.locator("#place")).to_have_value(tags[0])
        page.select_option("#placeGroup", "*")
        expect(page.locator("#place option")).to_have_count(len(tags) + 1)
        expect(page.locator("#guideSnapshot")).to_contain_text(tags[1])
        expect(page.locator("#calcQuestion")).to_contain_text(tags[0])
        if name == "de_ancient":
            expect(page.locator("#place option[value=Ramp]")).not_to_contain_text(
                "铁板"
            )
        if name != "de_nuke":
            page.locator("#list button").nth(5).click()
            expect(page.locator("#formulaMeaning")).to_contain_text("存活人数差")
            expect(page.locator("#formulaMeaning")).to_contain_text(tags[0])
            expect(page.locator("#formulaExample")).to_contain_text("2 − 0 = 2 人")
        page.select_option("#preset", "coach")
        expect(page.locator("#list button")).to_have_count(10)
        expect(page.locator("#cutoff")).to_have_value("30")
        page.click("#list .interval")
        expect(page.locator("#coach-on-place")).to_have_value(tags[0])
        page.click("#list .formula")
        expect(page.locator("#formulaMeaning")).to_contain_text(tags[0])
        expect(page.locator("#formulaExample")).to_contain_text("→ 1")
        expect(page.locator("#errors")).to_be_empty()
    page.select_option("#map", "de_inferno")
    expect(page.locator("#preset")).to_have_value("coach")
    page.select_option("#preset", "basic")
    page.locator("thead th").filter(has_text="banana_diff_20s").click()
    expect(page.locator("#operandList")).to_contain_text("CT 存活人数")
    expect(page.locator("#formulaNote")).to_contain_text("正数表示 CT 更多")
    page.fill("#cutoff", "18")
    page.click("#run")
    expect(page.locator("#formulaExample")).to_contain_text("截止后")
    page.click("#en")
    expect(page.locator("#formulaExample")).to_contain_text("2 players")
    page.locator("#list button").first.click()
    custom_name(page, "arbitrary_label")
    page.locator("#list button").nth(5).click()
    expect(page.locator("#expr")).to_have_value("arbitrary_label - t_banana_20s")
    expect(page.locator("#formulaMeaning")).to_contain_text("Player count")
    page.select_option("#preset", "coach")
    expect(page.locator("#cutoff")).to_have_value("30")
    page.select_option("#preset", "basic")
    expect(page.locator("#cutoff")).to_have_value("18")
    expect(page.locator("#name")).to_have_value("arbitrary_label")
    page.set_input_files("#json", "examples/coach.json")
    expect(page.locator("#preset")).to_have_value("imported")
    page.select_option("#preset", "basic")
    expect(page.locator("#name")).to_have_value("arbitrary_label")
    page.select_option("#map", "*")
    expect(page.locator("#presetLabel")).to_be_hidden()
    expect(page.locator("#list button")).to_have_count(6)


def menu_checks(page, directory):
    from cs2_feature_builder.maps import PLACES

    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    expect(page.locator("select#name")).to_have_value("ct_ramp")
    page.click("#add")
    page.select_option("#name", "ct_outside_20s")
    expect(page.locator("#placeGroup")).to_have_value("Outside")
    expect(page.locator("#side")).to_have_value("CT")
    expect(page.locator("#at")).to_have_value("20")
    page.select_option("#place", "Garage")
    page.select_option("#name", "ct_garage_20s")
    expect(page.locator("#place")).to_have_value("Garage")
    page.select_option("#name", ":other:")
    page.fill("#customName", "other")
    page.press("#customName", "Escape")
    expect(page.locator("#name")).to_have_value("ct_garage_20s")
    page.click("#add")
    page.select_option("#kind", "formula")
    page.select_option("#insertField", "ct_garage_20s")
    expect(page.locator("#expr")).to_have_value("ct_garage_20s")
    page.fill("#expr", "ct_outside + ct_garage_20s + ct_outside")
    page.locator("#list button").nth(2).click()
    page.select_option("#name", "ct_outside_20s")
    page.locator("#list button").last.click()
    expect(page.locator("#expr")).to_have_value(
        "ct_outside_20s + ct_garage_20s + ct_outside_20s"
    )
    page.click("#run")
    expect(page.locator("tbody tr:first-child td:last-child")).to_have_text("2")
    with page.expect_download() as download:
        page.click("#share")
    path = directory / "menu.json"
    download.value.save_as(path)
    fields = json.loads(path.read_text(encoding="utf-8"))["fields"]
    assert fields[-2]["place"] == "Garage" and "group" not in fields[-2]
    assert "ct_outside_20s" in fields[3]["expr"]
    # A long rename must leave the field and every reference intact.
    page.fill("#expr", " + ".join(["ct_outside_20s"] * 8))
    page.locator("#list button").nth(2).click()
    page.select_option("#name", ":other:")
    page.fill("#customName", "x" * 40)
    page.click("#applyName")
    expect(page.locator("#nameIssue")).to_contain_text("256")
    page.click("#cancelName")
    expect(page.locator("#name")).to_have_value("ct_outside_20s")
    page.locator("#list button").nth(3).click()
    expect(page.locator("#expr")).to_have_value(fields[3]["expr"])
    page.locator("#list button").last.click()
    page.select_option("#name", "rule_match")
    expect(page.locator("#expr")).to_have_value("ct_ramp >= 2 and t_ramp == 0")
    page.select_option("#name", "trade_3s")
    expect(page.locator("#window")).to_have_value("3")
    page.select_option("#name", "t_outside_30s")
    expect(page.locator("#placeGroup")).to_have_value("Outside")
    expect(page.locator("#at")).to_have_value("30")
    expect(page.locator("#side")).to_have_value("T")
    page.click("#dataset-grenades")
    page.select_option("#filter-group", "Outside")
    assert option_values(page, "#filter-place") == ["", "Outside", "Garage", "Silo"]
    page.select_option("#filter-place", "Silo")
    page.select_option("#toggleColumn", "player_id")
    expect(page.locator("#col-player_id")).to_be_checked()
    page.select_option("#toggleColumn", "player_id")
    expect(page.locator("#col-player_id")).not_to_be_checked()
    with page.expect_download() as download:
        page.click("#share")
    path = directory / "filter.json"
    download.value.save_as(path)
    assert json.loads(path.read_text(encoding="utf-8"))["filters"] == {"place": "Silo"}
    page.click("#dataset-rounds")
    page.select_option("#preset", "coach")
    page.click("#list .link")
    page.click("#coach-on-zone summary")
    page.select_option("#coach-on-group", "Outside")
    page.click("#coach-then-zone summary")
    page.select_option("#coach-then-group", "BombsiteA")
    assert "Hut" in option_values(page, "#coach-then-place")
    assert "Hut" not in option_values(page, "#coach-on-place")
    page.click("#en")
    expect(page.locator("#coach-on-group")).to_have_value("Outside")
    for name, tags in PLACES.items():
        page.select_option("#map", name)
        page.select_option("#preset", "basic")
        found = []
        for group in option_values(page, "#placeGroup"):
            if group == "*":
                continue
            page.select_option("#placeGroup", group)
            selected = option_values(page, "#place")
            assert selected and page.input_value("#place") in selected
            found.extend(selected)
        assert sorted(found) == sorted(tags), name


def first_checks(page, directory):
    page.reload()
    page.wait_for_selector("tbody tr")
    page.click("#zh")
    page.select_option("#map", "de_inferno")
    page.wait_for_selector("tbody tr")
    page.click("#add")
    page.select_option("#kind", "firsts")
    expect(page.locator("#firstEvent")).to_have_value("hurt")
    expect(page.locator("#firstScope")).to_have_value("player")
    expect(page.locator("#roundEditor")).to_be_hidden()
    expect(page.locator("#filter-place, #filter-group")).to_have_count(0)
    expect(page.locator("tbody tr")).to_have_count(10)
    expect(page.locator("thead")).to_contain_text("受伤队员")
    first = page.locator("tbody tr").first
    expect(first.locator("td").nth(1)).to_have_text("8")
    expect(first.locator("td").nth(2)).to_have_text("Player 05")
    expect(first.locator("td").nth(4)).to_contain_text("香蕉道")
    expect(first.locator("td").nth(7)).to_have_text("Player 10")
    page.select_option("#firstScope", "round")
    expect(page.locator("tbody tr")).to_have_count(5)
    page.click("#eventEditor details:first-of-type summary")
    page.select_option("#filter-player_id", "P05")
    page.fill("#filter-to_s", "10")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(2)
    page.click("#eventEditor details:last-of-type summary")
    page.select_option("#toggleColumn", "other_side")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(2)
    with page.expect_download() as download:
        page.click("#share")
    path = directory / "first.json"
    download.value.save_as(path)
    doc = json.loads(path.read_text(encoding="utf8"))
    assert doc["filters"] == {
        "event": "hurt",
        "scope": "round",
        "to_s": 10,
        "player_id": "P05",
    }
    assert "other_side" in doc["columns"] and "Player 05" not in json.dumps(doc)
    page.click("#en")
    expect(page.locator("thead")).to_contain_text("Hurt player")
    for event in (
        "enemy_hurt",
        "dealt",
        "death",
        "kill",
        "throw",
        "fire_throw",
        "plant",
        "defuse",
    ):
        page.select_option("#firstEvent", event)
        page.wait_for_selector("tbody tr")
        expect(page.locator("#errors")).to_be_empty()
        if event in ("plant", "defuse"):
            expect(page.locator("#firstScope, #filter-side")).to_have_count(0)
        assert ("HP damage" in page.inner_text("thead")) == (
            event in ("enemy_hurt", "dealt")
        )
    page.set_viewport_size({"width": 375, "height": 812})
    assert page.evaluate("document.body.scrollWidth<=window.innerWidth")
    page.set_viewport_size({"width": 1380, "height": 1000})
    page.set_input_files("#json", path)
    expect(page.locator("#firstEvent")).to_have_value("hurt")
    page.click("#run")
    expect(page.locator("tbody tr")).to_have_count(2)
    page.click("#dataset-rounds")
    expect(page.locator("#list button")).to_have_count(8)
    page.click("#add")
    for k in ("trigger", "interval", "distance", "link"):
        page.select_option("#kind", k)
        expect(page.locator("#coach-on-place")).to_be_hidden()
        expect(page.locator("#coach-on-location")).to_have_count(0)
        if k == "trigger":
            expect(page.locator("#area")).to_have_value("all")
            expect(page.locator("#coach-offset")).to_have_value("0")
            page.click("#coach-on-zone summary")
            page.select_option("#coach-on-group", "Banana")
            page.select_option("#coach-on-location", "victim")
            page.click("#coach-on-zone button")
            expect(page.locator("#coach-on-place")).to_be_hidden()
        if k == "interval":
            expect(page.locator("#coach-on-weapon")).to_have_value("")
        page.click("#reviewRun")
        expect(page.locator("#reviewGrid .eventContext").first).to_contain_text(
            "First match"
        )
    expect(page.locator("#reviewGrid")).to_contain_text("Follow-up event")
    page.click("#viewFirst")
    expect(page.locator("#firstEvent")).to_have_value("enemy_hurt")
    for tab, event in (
        ("kills", "kill"),
        ("damage", "hurt"),
        ("grenades", "throw"),
        ("bomb", "plant"),
    ):
        page.click("#dataset-" + tab)
        page.wait_for_selector("tbody tr")
        if tab == "damage":
            expect(page.locator("thead")).to_contain_text("victim_place")
        if tab == "grenades":
            page.select_option("#filter-weapon", "fire")
            event = "fire_throw"
        page.click("#firstShortcut")
        expect(page.locator("#firstEvent")).to_have_value(event)
        page.wait_for_selector("tbody tr")
    page.click("#dataset-rounds")
    expect(page.locator("#list button")).to_have_count(9)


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
        data["place_names"] = ["FirstOnly" if data["demo"][0] == "a" else "SecondOnly"]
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
        page.click("#add")
        page.select_option("#area", "tag")
        page.select_option("#place", "SecondOnly")
        expect(page.locator("#place option[value=FirstOnly]")).to_have_count(1)
        page.click("#remove")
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
            page.goto(f"http://127.0.0.1:{server.server_port}/builder")
            with tempfile.TemporaryDirectory() as tmp:
                exercise(page, Path(tmp))
                event_checks(page, Path(tmp))
                tracking_checks(page, Path(tmp))
                map_checks(page)
                guide_checks(page)
                coach_checks(page, Path(tmp))
                zone_checks(page, Path(tmp))
                label_checks(page)
                preset_checks(page)
                menu_checks(page, Path(tmp))
                first_checks(page, Path(tmp))
                probe_checks(page)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
