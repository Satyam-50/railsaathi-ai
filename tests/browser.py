"""Browser acceptance tests on a real loopback server. No UI or API interception."""
import re
import json
import os
import subprocess
import time
import sys
from pathlib import Path
from http.client import HTTPConnection
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, ProxyHandler

ROOT = Path(__file__).resolve().parents[1]


def network(base):
    client = build_opener(ProxyHandler({}))
    started = time.perf_counter()
    with client.open(base + "/api/health", timeout=5) as response:
        assert json.load(response)["ok"]
    event = json.loads((ROOT / "infrastructure/event.json").read_text())
    request = Request(base + event["path"], event["body"].encode(), event["headers"])
    with client.open(request, timeout=5) as response:
        assert json.load(response)["margin"] == -15
    print(f"HTTP health + simulation {1000*(time.perf_counter()-started):.1f} ms",flush=True)
    print("HTTP GET health and POST simulation passed", flush=True)
    target = urlsplit(base)
    for headers, status in [
        ({"Host": "other.invalid"}, 403),
        ({"Origin": "null"}, 403),
        ({"Origin": "http://localhost:9999"}, 403),
        ({"Sec-Fetch-Site": "same-site"}, 403),
        ({"Sec-Fetch-Site": "cross-site"}, 403),
        ({"Origin": base, "Sec-Fetch-Site": "same-origin"}, 200),
    ]:
        conn = HTTPConnection(target.hostname, target.port, timeout=5)
        try:
            conn.request("GET", "/api/health", headers=headers)
            result = conn.getresponse()
            assert result.status == status, result.status
            assert result.getheader("X-Frame-Options") == "DENY"
        finally:
            conn.close()
    print("Loopback Host, Origin and Fetch Metadata checks passed", flush=True)


def browser_test(base):
    from playwright.sync_api import sync_playwright, expect

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width":1440,"height":1000})
        page.set_default_timeout(8000)
        errors, requests = [], []
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("response",lambda r: requests.append((r.url.removeprefix(base),r.status)))
        started = time.perf_counter()
        page.goto(base)
        loc = page.locator
        status = loc(".status h3")
        metrics = loc(".metrics strong")
        dialog = loc("dialog")
        lab = loc("#lab")

        def button(name):
            return page.get_by_role("button",name=name,exact=True)

        def click(name):
            button(name).click()

        def close():
            loc(".close").click()
            expect(dialog).not_to_be_visible()

        def risk(name):
            expect(status).to_have_text(name)
            expect(loc("section[aria-busy]")).to_have_attribute("aria-busy","false")

        def capture(name, target=None):
            # Only the isolated browser, with public schedules and fictional demonstrations.
            folder = ROOT / "test-results"
            folder.mkdir(exist_ok=True)
            filename = folder / (name + ".jpg")
            options = {"path": str(filename), "type": "jpeg", "quality": 64, "animations": "disabled"}
            if target is None:
                page.screenshot(full_page=True, **options)
            else:
                target.screenshot(**options)

        def fits():
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

        day = loc('input[type="date"]')
        expect(day).to_be_visible()
        day.fill("2026-12-19")
        fits()
        capture("planner")
        loc(".searchFields input").first.fill("12074")
        loc(".searchFields input").last.fill("Howrah – Patna")
        click("Find connections")
        expect(loc(".pairs article")).to_have_count(1)
        expect(loc(".pairs")).to_contain_text("85 min")
        click("Check transfer")
        risk("Comfortable")
        expect(metrics.nth(2)).to_have_text("+55 min")
        expect(loc(".window")).to_contain_text("Arrive by 13:35")
        expect(loc(".window summary")).to_have_count(0)
        expect(loc("main .option").first).to_contain_text("13005")
        expect(loc("main .option").first).to_contain_text("03:33")
        capture("scheduled")
        click("BBS")
        expect(loc("section[aria-label=Weather] h2")).to_contain_text("Bhubaneswar")
        click("HWH")
        click("Ask Saathi")
        click("Time remaining?")
        expect(dialog.locator("p[aria-live]")).to_contain_text("13:35")
        click("Next train?")
        expect(dialog.locator("p[aria-live]")).to_contain_text("Seats unverified")
        close()
        click("Enter delays")
        dialog.locator('input[type="number"]').first.fill("70")
        click("Check connection")
        risk("High risk")
        expect(metrics.nth(2)).to_have_text("-15 min")
        expect(loc("main .option").first).to_contain_text("13005")
        click("View timetable")
        risk("Comfortable")
        click("Find trains")
        page.set_viewport_size({"width":360,"height":800})
        click("हिंदी में बदलें")
        expect(day).to_be_visible()
        day.fill("2026-12-21")
        loc(".searchFields select").first.select_option("TATA")
        loc(".searchFields select").last.select_option("LKO")
        loc(".searchFields input").first.fill("18103")
        loc(".searchFields input").last.fill("13005")
        fits()
        capture("planner-hi")
        click("कनेक्शन खोजें")
        expect(loc(".pairs article")).to_have_count(2)
        fits()
        loc(".pairs article button").first.click()
        expect(loc(".tag")).to_contain_text("समय सारणी")
        expect(metrics.first).to_be_visible()
        fits()
        click("Switch to English")
        click("Find trains")
        expect(day).to_have_value(re.compile(".+"))
        day.fill("2027-01-01")
        expect(button("Find connections")).to_be_disabled()
        day.fill("2026-12-20")
        loc(".searchFields input").last.fill("12023")
        click("Find connections")
        expect(loc(".pairs")).to_contain_text("21 Dec 2026")
        loc(".searchFields input").first.fill("12073")
        click("Find connections")
        expect(loc(".pairs")).to_contain_text("No matching pair")
        click("Enter times manually")
        expect(dialog).to_be_visible()
        close()
        click("Try demo")
        risk("Comfortable")
        fits()
        button("Back to planner").press("Enter")
        expect(button("Try demo")).to_be_visible()
        expect(loc("main h1")).to_be_focused()
        click("Demo mode")
        risk("Comfortable")
        page.go_back()
        expect(button("Try demo")).to_be_visible()
        page.go_forward()
        risk("Comfortable")
        click("हिंदी में बदलें")
        click("योजना पर वापस जाएँ")
        expect(button("डेमो देखें")).to_be_visible()
        fits()
        click("Switch to English")
        print("Timetable, manual delay, scheduled alternatives, Hindi overnight journey and demo switch passed", flush=True)
        page.set_viewport_size({"width":1440,"height":1000})
        started = time.perf_counter()
        page.goto(base+'/?demo=1')
        risk("Comfortable")
        click("Back to planner")
        expect(button("Try demo")).to_be_visible()
        click("Try demo")
        risk("Comfortable")
        print(f"Navigation to first verdict {1000*(time.perf_counter()-started):.1f} ms", flush=True)
        fits()
        expect(metrics.nth(2)).to_have_text("+135 min")
        expect(loc(".window")).to_contain_text("Arrive by 19:15")
        loc("summary").press("Enter")
        expect(loc(".window details p")).to_be_visible()
        loc("summary").click()
        capture("connection")
        click("Journey")
        click("Alternatives")
        expect(dialog.locator(".option")).to_have_count(3)
        capture("alternatives", dialog)
        page.keyboard.press("Escape")
        expect(dialog).not_to_be_visible()
        click("Saved journeys")
        expect(dialog).to_contain_text("No saved journeys")
        close()
        for name in ["How it works","Method & sources","How is this calculated?"]:
            click(name)
            expect(dialog).to_contain_text("5,000")
            expect(dialog.locator("a")).to_have_attribute("href","https://open-meteo.com/")
            close()
        loc('[title="Toggle theme"]').click()
        expect(loc(".shell")).to_have_class("dark shell")
        capture("night")
        loc('[title="Toggle theme"]').click()
        click("Simulator")
        for preset,expected in [("Tight","Tight"),("Critical","Critical"),("Missed","High risk"),
                                ("Normal","Comfortable"),("High risk","High risk")]:
            click(preset)
            risk(expected)
        expect(metrics.nth(2)).to_have_text("-15 min")
        expect(loc("main .option").first).to_contain_text("20:30")
        expect(loc(".status")).to_contain_text("20:30")
        capture("delay")
        sliders = lab.locator('input[type="range"]')
        sliders.first.press("ArrowRight")
        expect(metrics.nth(2)).to_have_text("-16 min")
        sliders.last.press("ArrowRight")
        expect(metrics.nth(2)).to_have_text("-15 min")
        pace = lab.locator("select").first
        pace.select_option("Senior")
        expect(metrics.nth(1)).to_have_text("40 min")
        pace.select_option("Wheelchair")
        expect(metrics.nth(1)).to_have_text("50 min")
        expect(loc(".window")).to_contain_text("18:56")
        expect(loc("main .option").first).to_contain_text("+9 min spare")
        for box in lab.locator('[type="checkbox"]').all():
            box.check()
        expect(metrics.nth(1)).to_have_text("60 min")
        lab.locator('[type="number"]').fill("30")
        expect(metrics.nth(1)).to_have_text("65 min")
        click("Dense fog")
        expect(loc('section[aria-label="Weather"]')).to_contain_text("80 m")
        expect(metrics.nth(1)).to_have_text("65 min")
        click("Dense fog")
        click("Stop updates")
        risk("Uncertain")
        expect(loc("main .option")).to_have_count(0)
        expect(loc(".window")).to_have_class("window paused")
        expect(metrics).to_have_text(["Unknown", "65 min", "Unknown"])
        expect(loc(".notice")).not_to_contain_text("min")
        expect(loc(".leg").first).to_contain_text("Scheduled")
        expect(loc(".leg").first).to_contain_text("17:00")
        capture("outage")
        click("Ask Saathi")
        click("Next train?")
        expect(dialog.locator("p[aria-live]")).to_contain_text("Refresh")
        close()
        click("Restore feed")
        risk("High risk")
        click("Alert history")
        changes = dialog.locator("p")
        expect(changes.first).to_contain_text("Uncertain → High risk")
        expect(changes.nth(1)).to_contain_text("High risk → Uncertain")
        expect(changes.nth(1)).not_to_contain_text("min")
        close()
        for value,label in [("8","Reduced"),("24","Unreliable"),("-1","Missing"),("35","Stale")]:
            lab.locator("select").last.select_option(value)
            expect(loc("section[aria-busy] .freshness")).to_contain_text(label)
        loc('[title="Reset simulation"]').click()
        risk("Comfortable")
        loc(".notice").click()
        expect(dialog).to_contain_text("High risk")
        capture("alerts", dialog)
        dialog.locator("input").uncheck()
        close()
        expect(loc(".notice")).not_to_be_visible()
        loc('[title="Alert history"]').click()
        dialog.locator("input").check()
        close()
        print("Navigation, alerts, keyboard sliders, all presets, mobility, fog and feed loss passed", flush=True)

        def assistant():
            loc(".foot button").last.click()
            for control in dialog.locator("button:not(.close)").all():
                with page.expect_response("**/api/assistant/explain") as info:
                    control.click()
                assert info.value.status == 200
                expect(dialog.locator("p[aria-live]")).to_have_text(info.value.json()["answer"])
            capture("assistant-" + str(page.viewport_size["width"]), dialog)
            close()

        assistant()
        click("Save journey")
        capture("saved", dialog)
        close()
        page.reload()
        risk("Comfortable")
        click("Saved journeys")
        dialog.locator(".row button").first.click()
        risk("Comfortable")
        click("Saved journeys")
        click("Remove")
        expect(dialog).to_contain_text("No saved journeys")
        close()
        click("Plan journey")
        click("Try demo journey")
        risk("Comfortable")
        click("Plan journey")
        form = loc("form")
        for index,value in enumerate(["RNC","PNBE","NDLS"]):
            form.locator("select").nth(index+1).select_option(value)
        names = form.locator("input[maxlength]")
        names.first.fill("TEST-A")
        names.last.fill("TEST-A")
        dates = form.locator('input[type="datetime-local"]')
        dates.first.fill("2026-12-31T23:55")
        dates.last.fill("2027-01-01T00:30")
        click("Check connection")
        expect(form.locator('[role="alert"]')).to_be_visible()
        names.last.fill("TEST-B")
        click("Check connection")
        risk("Tight")
        expect(metrics.nth(2)).to_have_text("+5 min")
        expect(loc(".tag")).to_contain_text("Manual")
        expect(loc(".window")).to_contain_text("00:00")
        capture("overnight")
        click("Update estimates")
        form.locator('input[type="number"]').first.fill("25")
        form.locator('input[type="number"]').nth(1).fill("5")
        click("Check connection")
        risk("High risk")
        expect(metrics.nth(2)).to_have_text("-15 min")
        expect(loc("main .option")).to_have_count(0)
        click("Plan journey")
        form.locator("select").first.select_option("Live")
        form.locator('input[type="search"]').fill("Howrah")
        click("Find")
        expect(form).to_contain_text("Station search unavailable")
        capture("manual-form", dialog)
        click("Check connection")
        expect(loc("main")).to_contain_text("Railway feed unavailable")
        with page.expect_response("**/api/risk/calculate") as retry:
            click("Retry")
        assert retry.value.status == 503
        expect(loc("main")).to_contain_text("Railway feed unavailable")
        click("Save journey")
        click("Register current live trip with server for 24 h")
        expect(dialog).to_contain_text("Unable to register")
        dialog.locator(".row").first.locator("button").last.click()
        close()
        click("Edit manually")
        expect(form.locator("select").first).to_have_value("Manual")
        click("Check connection")
        risk("Tight")
        click("Try demo journey")
        risk("Comfortable")
        click("Plan journey")
        form.locator("input[maxlength]").first.fill("TEST-A")
        form.locator("input[maxlength]").last.fill("TEST-B")
        form.locator('input[type="datetime-local"]').first.fill("2026-12-31T23:55")
        form.locator('input[type="datetime-local"]').last.fill("2027-01-01T00:30")
        click("Check connection")
        risk("Tight")
        click("Simulator")
        click("Start a simulated journey")
        risk("Comfortable")
        print("Assistant, bookmarks, validation, overnight journey, manual correction and live failure passed",flush=True)

        page.set_viewport_size({"width":360,"height":800})
        fits()
        button("हिंदी में बदलें").press("Enter")
        risk("पर्याप्त समय")
        fits()
        capture("mobile")
        click("अधिक जोखिम")
        risk("अधिक जोखिम")
        assistant()
        capture("mobile-risk")
        click("यात्रा बनाएँ")
        expect(form).to_contain_text("निर्धारित आगमन")
        expect(form).to_contain_text("हावड़ा")
        capture("mobile-form")
        close()
        for title in ["विकल्प","सहेजी यात्राएँ","विधि"]:
            click(title)
            expect(dialog).to_be_visible()
            if title == "विधि":
                capture("method", dialog)
            close()
        click("अपडेट रोकें")
        risk("अनिश्चित")
        click("अपडेट फिर शुरू करें")
        risk("अधिक जोखिम")
        fits()
        click("Switch to English")
        risk("High risk")
        capture("mobile-english")
        assert not errors, errors
        for path,code in [("/api/simulate",200),("/api/risk/calculate",200),
                          ("/api/risk/calculate",503),("/api/assistant/explain",200)]:
            assert (path,code) in requests, (path,code)
        print("360px Hindi and English, navigation, assistant, keyboard and requests passed",flush=True)
        browser.close()


if __name__ == "__main__":
    # Do not use a developer's live credentials or make paid calls in acceptance tests.
    env = {k:v for k,v in os.environ.items() if k not in
           ("RAIL_URL","RAIL_TOKEN","RAIL_PROVIDER","RAILRADAR_API_KEY","RAIL_PARAMETER",
            "MONITOR_PARAMETER","BEDROCK_MODEL","MONITOR_TOKEN","TABLE")}
    proc = subprocess.Popen([sys.executable,"-u","start_local.py","--port","0","--no-browser"],cwd=ROOT,env=env,
                            stdout=subprocess.PIPE,text=True)
    try:
        url = proc.stdout.readline().strip().split()[-1]
        network(url)
        browser_test(url)
    finally:
        proc.terminate()
        proc.wait(timeout=10)
