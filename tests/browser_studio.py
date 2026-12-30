"""End-to-end workspace checks with only the built-in synthetic demo."""

import csv
import io
import json
import tempfile
import threading
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder.web import Request


def exercise(p, url, folder):
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.goto(url)
    p.wait_for_selector("#review-csv")
    p.click("#zh")

    def save(selector):
        with p.expect_download(timeout=20000) as dl:
            p.click(selector)
        path = folder / dl.value.suggested_filename
        dl.value.save_as(path)
        return path

    def study_ask(key):
        p.click("#ask-" + key)
        p.wait_for_selector("#review-csv")
        expect(p.locator("#errors")).to_be_empty()

    expect(p.locator("#studioOutput")).to_contain_text("移动到")
    p.select_option("#review-player", "0/P01")
    expect(p.locator("#studioOutput tbody")).not_to_contain_text("Player 02")
    p.check("#review-anon")
    assert "Player" not in save("#review-csv").read_text("utf-8-sig")
    study_ask("utility")
    expect(p.locator("#studioOutput tbody tr")).to_have_count(6)
    p.select_option("#review-round", "3")
    expect(p.locator("#studioOutput tbody")).to_contain_text("7.1875 s")
    p.click("#review-convert")
    p.wait_for_selector("#ml-export")
    expect(p.locator("#ml-cutoff")).to_have_value("20")
    expect(p.locator("#table-events")).to_contain_text("5")
    for key in ("features", "players", "positions", "transitions", "grid"):
        p.check("#include-" + key)
    p.select_option("#ml-step", "0.5")
    p.check("#ml-normalize")
    p.locator(".stDetails summary").click()
    p.click("#ml-add-spread")
    p.click("#ml-add-health")
    p.click("#ml-add-damage")
    p.click("#ml-add-economy")
    p.click("#ml-add-utility")
    p.click("#ml-preview")
    p.wait_for_selector("#ml-export")
    p.click("#table-dictionary")
    expect(p.locator("#studioOutput")).to_contain_text("总体标准差")
    p.click("#table-positions")
    expect(p.locator("#studioOutput thead")).to_contain_text("x_scaled")
    p.select_option("#ml-format", "csv")
    archive = save("#ml-export")
    with zipfile.ZipFile(archive) as z:

        def rows(name):
            return list(
                csv.DictReader(io.StringIO(z.read(name + ".csv").decode("utf-8-sig")))
            )

        assert len(rows("labels")) == 5 and len(rows("events")) == 5
        assert not any("Player " in str(r) for r in rows("events"))
        assert "ct_gear" in rows("features")[0]
        assert max(float(r["time_s"]) for r in rows("positions")) <= 20
        assert any(r["column"] == "ct_hp_std" for r in rows("data_dictionary"))
        template = z.read("template.json")
        assert json.loads(template)["step"] == 0.5
    p.fill("#ml-cutoff", "10")
    expect(p.locator("#ml-export")).to_have_count(0)
    p.set_input_files(
        "#ml-file",
        {"name": "template.json", "mimeType": "application/json", "buffer": template},
    )
    p.wait_for_selector("#ml-export")
    expect(p.locator("#ml-cutoff")).to_have_value("20")
    p.locator(".stDetails summary").click()
    p.click("#ml-edit")
    p.wait_for_selector("#list button")
    expect(p.locator("#list")).to_contain_text("ct_hp_std")
    p.click("#openData")
    p.wait_for_selector("#ml-export")
    expect(p.locator("#include-positions")).to_be_checked()
    p.select_option("#ml-format", "parquet")
    with zipfile.ZipFile(save("#ml-export")) as z:
        assert z.read("features.parquet").startswith(b"PAR1")
    p.click("#openReview")
    for name in ("moves", "combat", "bomb", "presence", "gear", "link", "trade"):
        study_ask(name)
    expect(p.locator(".stStats")).to_contain_text("3/5")
    study_ask("rule")
    p.select_option("#map", "de_nuke")
    p.wait_for_selector("#review-csv")
    expect(p.locator("#condition-0-place")).to_have_value("Ramp")
    expect(p.locator("#condition-1-place")).to_have_value("Outside")
    expect(p.locator("#studioOutput tbody")).to_contain_text("已提前结束")
    p.select_option("#review-matches", "yes")
    expect(p.locator("#studioOutput tbody tr")).to_have_count(3)
    p.click("#review-convert")
    expect(p.locator("#table-features")).to_contain_text("5")
    p.click("#table-timing")
    p.click("#en")
    expect(p.locator("#studioOutput")).to_contain_text("Do not train")
    p.set_viewport_size({"width": 390, "height": 850})
    assert p.evaluate("document.documentElement.scrollWidth") <= 390
    p.click("#openReview")
    p.wait_for_selector("#review-csv")
    assert p.evaluate("document.documentElement.scrollWidth") <= 390
    p.fill("#condition-0-value", "-1")
    p.click("#ask-run")
    expect(p.locator("#errors")).to_contain_text("integer")
    assert not errors, errors


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
        sync_playwright() as pw,
        tempfile.TemporaryDirectory() as tmp,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        b = pw.chromium.launch(channel="msedge")
        try:
            exercise(
                b.new_page(viewport={"width": 1400, "height": 1000}),
                f"http://127.0.0.1:{server.server_port}/",
                Path(tmp),
            )
            print("Workspace checks passed")
        finally:
            b.close()
            server.shutdown()
