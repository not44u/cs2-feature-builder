"""Exercise progress before a simulated parser returns. Run python -m tests.browser_progress."""

import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from cs2_feature_builder import web
from cs2_feature_builder.exports import sample


def exercise(page, server):
    gates = [threading.Event(), threading.Event()]

    def simulated(doc, path, **kwargs):
        progress = kwargs.get("progress", lambda *args: None)
        if path.read_bytes() == b"wrong":
            raise ValueError("Invalid test demo")
        progress("timeline")
        gates[0].wait(12)
        progress("snapshots", 27)
        gates[1].wait(12)
        return sample(doc), {"ticks": 27}

    def file(name, data):
        return {
            "name": name + ".dem",
            "mimeType": "application/octet-stream",
            "buffer": data,
        }

    with patch.object(web, "source", simulated):
        page.goto(f"http://127.0.0.1:{server.server_port}/builder")
        page.wait_for_selector("tbody tr")
        page.click("#zh")
        bar = page.locator("#parseProgress")
        panel = page.locator("#parsePanel")
        try:
            page.set_input_files(
                "#files", [file("demo-01", b"test"), file("demo-02", b"wrong")]
            )
            expect(bar).to_be_in_viewport(timeout=3000)
            expect(panel).to_contain_text("demo-01.dem")
            expect(panel).to_contain_text("1 / 2")
            expect(panel).to_contain_text("识别正式回合")
            expect(page.locator("#elapsed")).not_to_have_text("00:00", timeout=3000)
            first = bar.evaluate("e => e.value")
            assert page.locator("#run").is_disabled()
            gates[0].set()
            expect(panel).to_contain_text("27")
            assert bar.evaluate("e => e.value") > first
            page.click("#en")
            expect(panel).to_contain_text("snapshots")
            page.set_viewport_size({"width": 375, "height": 667})
            page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
            expect(bar).to_be_in_viewport()
            assert page.evaluate("document.body.scrollWidth <= window.innerWidth")
        finally:
            for gate in gates:
                gate.set()
        expect(panel).to_contain_text("1 failed")
        expect(page.locator("#errors")).to_contain_text("demo-02.dem")
        expect(page.locator("#run")).to_be_enabled()
        expect(page.locator("tbody tr")).to_have_count(6)
        assert bar.evaluate("e => e.value===e.max")
        page.set_input_files("#files", file("bad", b"wrong"))
        expect(panel).to_contain_text("bad.dem")
        expect(panel).to_contain_text("Invalid test demo")
        expect(page.locator("#run")).to_be_enabled()
        expect(page.locator("#download")).to_be_disabled()
        page.set_input_files("#files", file("ok", b"test"))
        expect(panel).to_contain_text("Complete")
        expect(page.locator("tbody tr")).to_have_count(6)
        expect(page.locator("#download")).to_be_enabled()
        page.click("#hideProgress")
        expect(panel).to_be_hidden()


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), web.Request) as local,
        sync_playwright() as pw,
    ):
        threading.Thread(target=local.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge")
        try:
            page = browser.new_page(
                viewport={"width": 1366, "height": 690}, locale="zh-CN"
            )
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            exercise(page, local)
            assert not errors, errors
            print("Browser progress OK")
        finally:
            browser.close()
            local.shutdown()
