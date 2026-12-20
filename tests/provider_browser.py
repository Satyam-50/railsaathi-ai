"""Optional-path browser acceptance with a synthetic upstream and real loopback HTTP."""
import os
import sys
import threading
import time
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.providers import feeds
from start_local import listen, local_environment


class Fixture:
    name = "RailRadar"

    def __init__(self):
        self.delay = 0
        self.stamp = int(time.time()*1000) - 1000
        self.checks = 0

    def search(self, q, lang):
        return [dict(code="AAA", name="Test source")]

    def trains(self, q, lang):
        return [dict(number="00001", name="Test inbound", source="AAA", dest="BBB")]

    def schedule(self, number):
        first = number == "00001"
        a, b = ("AAA", "BBB") if first else ("BBB", "CCC")
        return dict(number=number, name="Test service", days={1,2,3,4,5,6,7}, stops={
            a: dict(name=a, departure=("06:00" if first else "11:00", 1)),
            b: dict(name=b, arrival=("10:00" if first else "17:30", 1))})

    def status(self, number, origin):
        from datetime import datetime, timezone
        stamp = datetime.now(timezone.utc)
        return dict(provider="RailRadar", number=number, origin=stamp.date().isoformat(),
                    stamp=stamp.isoformat(), state="running", delay=11, nextHalt="BBB")

    def observe(self, trip):
        self.checks += 1
        if self.delay is None:
            raise TimeoutError
        return dict(stamp=self.stamp, delay=self.delay, onward=0)

    def timetable(self, trip):
        return []


def exercise(page, url, source):
    def click(label):
        page.get_by_role("button", name=label, exact=True).click()

    page.clock.install()
    page.goto(url)
    inputs = page.locator(".searchFields input")
    expect(inputs).to_have_count(4)
    inputs.nth(0).fill("Test source")
    click("Look up From")
    click("AAA · Test source")
    inputs.nth(1).fill("CCC")
    inputs.nth(2).fill("T")
    page.clock.fast_forward(400)
    expect(page.locator(".lookupResults")).to_have_count(0)
    inputs.nth(2).fill("Te")
    page.clock.fast_forward(400)
    expect(page.locator(".match")).to_contain_text("00001")
    inputs.nth(2).press("ArrowDown")
    page.keyboard.press("Enter")
    expect(inputs.nth(2)).to_have_value("00001")
    inputs.nth(3).fill("00")
    page.clock.fast_forward(400)
    expect(page.locator(".match")).to_contain_text("Test inbound")
    inputs.nth(3).press("Escape")
    expect(page.locator(".lookupResults")).to_have_count(0)
    click("Track 00001")
    expect(page.get_by_text("Reported delay", exact=False)).to_contain_text("11 min")
    expect(page.get_by_text("Next stop", exact=False)).to_contain_text("BBB")
    inputs.nth(3).fill("00002")
    click("Find connections")
    click("Check transfer")
    expect(page.locator(".tag")).to_contain_text("Timetable only")
    assert source.checks == 0
    click("Check live status")
    status = page.locator(".status h3")
    expect(status).to_have_text("Comfortable")
    assert source.checks == 1
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.clock.fast_forward(1000)
    assert source.checks == 1
    click("Pause monitoring")
    page.clock.fast_forward(310000)
    assert source.checks == 1
    click("Resume monitoring")
    expect(status).to_have_text("Comfortable")

    def poll():
        for key, entry in list(feeds.cache.items()):
            if isinstance(entry, dict) and "fetched" in entry:
                entry["fetched"] -= 301
        page.clock.fast_forward(301000)

    source.delay = 45
    source.stamp += 1
    poll()
    expect(status).to_have_text("High risk")
    click("Ask Saathi")
    click("Time remaining?")
    expect(page.locator("dialog p[aria-live]")).to_contain_text("IST")
    source.delay = 0
    poll()
    expect(status).to_have_text("Uncertain")
    expect(page.locator("dialog p[aria-live]")).to_be_empty()
    page.keyboard.press("Escape")
    expect(page.locator(".metrics strong").last).to_have_text("Unknown")
    expect(page.locator(".status")).to_contain_text("Conflicting")
    source.stamp += 1
    poll()
    expect(status).to_have_text("Comfortable")
    source.delay = None
    poll()
    expect(status).to_have_text("Uncertain")
    page.clock.fast_forward(3601000)
    expect(page.get_by_role("button", name="Resume monitoring")).to_be_visible()
    print("Synthetic upstream browser checks passed: lookup, single-train status, schedule, pause, polling, conflict, recovery, outage, auto-pause.")


if __name__ == "__main__":
    local_environment()
    fixture = Fixture()
    with listen(0) as server, patch.dict(os.environ, RAIL_PROVIDER="railradar", RAIL_PARAMETER="fixture"), \
            patch.object(feeds, "provider", return_value=fixture), patch.object(feeds, "fetch", side_effect=TimeoutError):
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page()
                page.set_default_timeout(6000)
                exercise(page, f"http://127.0.0.1:{server.server_port}", fixture)
                browser.close()
        finally:
            server.shutdown()
