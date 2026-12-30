"""Verify both full-period choices with the synthetic Inferno sample only."""

import csv
import io
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def exercise(p, url):
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.goto(url)
    p.wait_for_selector("#review-csv")
    p.click("#zh")

    def download(selector):
        with p.expect_download() as file:
            p.click(selector)
        return Path(file.value.path()).read_bytes()

    def preview():
        p.click("#run")
        expect(p.locator("#run")).to_be_enabled()
        expect(p.locator("#errors")).to_be_empty()

    p.click("#ask-utility")
    p.wait_for_selector("#review-csv")
    p.select_option("#ask-period", "round")
    p.select_option("#ask-round", "3")
    p.click("#ask-run")
    expect(p.locator("#studioOutput tbody tr")).to_have_count(2)
    expect(p.locator("#review-round")).to_have_value("3")
    p.select_option("#ask-period", "match")
    p.click("#ask-run")
    expect(p.locator("#studioOutput tbody tr")).to_have_count(12)
    p.click("#review-map")
    expect(p.locator("#tm-list button")).to_have_count(12)
    p.click("#tm-fullRound")
    p.select_option("#tm-round", "3")
    expect(p.locator("#tm-list button")).to_have_count(2)
    p.click("#tm-fullMatch")
    expect(p.locator("#tm-list button")).to_have_count(12)
    p.click("#tm-draw")
    r = p.locator("#tm-canvas").bounding_box()

    def move(x, y):
        p.mouse.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y, steps=4)

    move(0.02, 0.02)
    p.mouse.down()
    move(0.98, 0.98)
    p.mouse.up()
    p.select_option("#tm-period", "match")
    expect(p.locator("#tm-measure")).to_have_value("eventCount")
    p.click("#tm-toTag")
    expect(p.locator("#coach-period")).to_have_value("match")
    expect(p.locator("#reviewGrid strong")).to_have_text("12")
    p.click("#add-round")
    p.select_option("#coach-on-weapon", "fire")
    expect(p.locator("#coach-from_s")).to_have_count(0)
    preview()
    expect(p.locator("#preview tbody tr")).to_have_count(7)
    p.click("#add-match")
    p.select_option("#coach-on-weapon", "fire")
    p.select_option("#coach-measure", "players")
    preview()
    expect(p.locator("#reviewGrid strong")).to_have_text("2")
    expect(p.locator("#tabs button[aria-pressed=true]")).to_have_text("时段汇总")
    p.select_option("#format", "csv")
    rows = list(csv.DictReader(io.StringIO(download("#download").decode("utf-8-sig"))))
    assert [v["value"] for v in rows if v["period"] == "round"] == ["2"] * 6
    assert [v["value"] for v in rows if v["period"] == "match"] == ["12", "2"]
    p.select_option("#summary-scope", "3")
    expect(p.locator("#preview tbody tr")).to_have_count(1)
    rows = list(csv.DictReader(io.StringIO(download("#download").decode("utf-8-sig"))))
    assert len(rows) == 1 and rows[0]["round"] == "3" and rows[0]["value"] == "2"
    p.select_option("#summary-scope", "match")
    expect(p.locator("#preview tbody tr")).to_have_count(2)
    p.select_option("#summary-scope", "")
    for fmt, magic in (("parquet", b"PAR1"), ("xlsx", b"PK")):
        p.select_option("#format", fmt)
        assert download("#download").startswith(magic)
    doc = json.loads(download("#share"))
    assert doc["fields"][-1]["period"] == "match" and "to_s" not in doc["fields"][-1]
    p.select_option("#coach-period", "custom")
    p.fill("#coach-to_s", "45")
    p.select_option("#coach-period", "round")
    p.select_option("#coach-period", "custom")
    expect(p.locator("#coach-to_s")).to_have_value("45")
    p.select_option("#coach-period", "match")
    p.click("#openData")
    p.wait_for_selector("#ml-export")
    expect(p.locator("#studioOutput thead")).not_to_contain_text("zone_1")
    p.click("#openEditor")
    p.click("#dataset-grenades")
    p.select_option("#filter-weapon", "fire")
    p.click("#range-0-15")
    p.click("#range-round")
    p.select_option("#filter-round", "3")
    expect(p.locator("#range-note")).to_contain_text("R3")
    preview()
    expect(p.locator("#preview tbody tr")).to_have_count(2)
    p.click("#range-match")
    expect(p.locator("#filter-round")).to_have_value("")
    expect(p.locator("#filter-from_s")).to_have_value("")
    expect(p.locator("#filter-to_s")).to_have_value("")
    preview()
    expect(p.locator("#preview tbody tr")).to_have_count(12)
    p.click("#en")
    expect(p.locator("#range-note")).to_contain_text("Full match")
    assert not errors, errors


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            exercise(
                browser.new_page(viewport={"width": 1400, "height": 1100}),
                f"http://127.0.0.1:{server.server_port}/",
            )
            print("Full round and full match passed")
        finally:
            browser.close()
            server.shutdown()
