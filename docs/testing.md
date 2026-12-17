# Verification record · 17 December 2026

[Windows and SAM workflow](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50093180032) · [Windows log](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50093180032/job/154444595488)

## Reproduce

From the root run `python -m unittest discover backend/tests -v`. The 30 cases cover risk thresholds, calendar rollover, accessibility, stale and missing updates, duplicates, out-of-order events, malicious or invalid values, weather cache isolation, timeout recovery, persistence, HTTP handling, a mocked monitor with SNS and the numerical sensitivity check. They do not need cloud access.

After `npm ci`, lint, type checking and a production build in frontend, run these commands at the repository root. Use an isolated Python environment for Playwright.

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py
python -m tests.weather_smoke
```

The browser test starts serve.py on an OS-selected port on 127.0.0.1, sends HTTP GET and POST requests, then uses Chromium against that same server. It explicitly removes cloud and train credentials. The test never intercepts the browser API. This distinguishes a real missing-feed error from a simulated train.

| Area | Exercised |
|---|---|
| Navigation | All five menu entries, theme, language, bell, method link, close and Escape |
| Simulation | Five presets, both sliders by keyboard, reset, walking time, senior and wheelchair settings, luggage, children, fog, every feed-age setting, pause and restore |
| Planner | Demo entry, all three stations, duplicate train rejection, overnight datetimes, delay correction, 503 live fallback, unsuccessful registration |
| Passenger tools | All four assistant prompts, history and alerts toggle, save, reload, reopen and remove |
| Mobile | 360px viewport, Hindi status, planner and dialogs, stale restoration, English return and overflow check |
| Weather | Separate real Howrah API call and cached second read. Mocked invalid data and failure paths in the unit suite |

The Windows GitHub runner passed the browser cases. The local folder contains an optional Connect-Local.ps1 helper for this project’s initial, uncommitted main branch only. It checks for staged files, local history and an existing remote before fetching. Its command sequence and staged-file guard were tested with a stand-in for Git. The sandbox blocks changes to the real local .git directory. This computer's managed shell could bind a port, but Windows denied connecting to it with error 10013. The in-app browser also timed out. A runner with loopback access resolves the testing dependency without changing firewall settings. On an unrestricted Windows machine use the same commands above. If port 8080 is occupied, the interactive server supports `python serve.py 8081`.

For optional visual regression on Windows, `python visual_test.py` and `python check_planner.py` use Edge and the static export with offline fixtures from the API handler. README screenshots are from this mode. These fixtures are separate from the HTTP tests. Native browser date controls follow OS locale. Physical phone, screen reader and Lighthouse scores remain unverified.

## Cloud boundary

The Ubuntu job validated the template with SAM lint, built the staged Python package and invoked the API Lambda in Docker. Its simulation event yielded −15 minutes and the first alternative had 30 minutes spare. No hosted stack is required. The monitor unit test uses an SDK test double. It verifies a single publish across repeated high-risk observations. It does not demonstrate real DynamoDB, scheduler, email or Bedrock operation.

The weather network probe is a separate non-blocking CI step. Inspect the line containing the provider model time to distinguish an actual retrieval from a skipped or unavailable network. A green build alone is insufficient evidence for live weather.
