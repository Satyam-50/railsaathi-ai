"""Check WCAG rules on the production export in isolated Chromium."""
import sys
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from start_local import listen, local_environment

AXE = Path("test-results/a11y/node_modules/axe-core/axe.min.js")


def check(base):
    failures = {}
    with sync_playwright() as runner:
        browser = runner.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 920})
        page.set_default_timeout(9500)

        def scan(state):
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            results = page.evaluate("""async () => (await axe.run(document, {
                runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}
            })).violations.map(v => [v.id,v.nodes.map(n=>[n.target,n.failureSummary])])""")
            print(state, len(results), "violations", flush=True)
            for rule, nodes in results:
                for target, detail in nodes:
                    failures.setdefault((rule, str(target), detail), []).append(state)

        def click(label):
            page.get_by_role("button", name=label, exact=True).click()

        def verdict(label):
            expect(page.locator(".status h3")).to_have_text(label)

        page.goto(base)
        page.add_script_tag(path=str(AXE))
        expect(page.locator('input[type=date]')).to_be_visible()
        scan("planner")
        click("Try demo")
        verdict("Comfortable")
        scan("normal")
        click("High risk")
        verdict("High risk")
        scan("delayed")
        click("Stop updates")
        verdict("Uncertain")
        scan("outage")
        click("Restore feed")
        verdict("High risk")
        click("Ask Saathi")
        scan("assistant")
        page.keyboard.press("Escape")
        expect(page.locator(".foot button").last).to_be_focused()
        click("Plan journey")
        scan("form")
        page.keyboard.press("Escape")
        click("Toggle theme")
        scan("night")
        page.set_viewport_size({"width": 360, "height": 800})
        click("हिंदी में बदलें")
        expect(page.locator("html")).to_have_attribute("lang", "hi")
        scan("mobile Hindi night")
        click("थीम बदलें")
        scan("mobile Hindi")
        click("ट्रेन खोजें")
        scan("mobile planner")
        browser.close()
    if failures:
        for (rule, target, detail), states in failures.items():
            print(rule, target, states[0], detail)
        sys.exit(1)


if __name__ == "__main__":
    local_environment()
    with listen(0) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
