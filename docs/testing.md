# Verification record · 18 December 2026

[Windows browser job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099/job/155115431078) · [SAM and Docker job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099/job/155115430928) · [Dependency audit](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099/job/155115430679)

## Windows startup

1. From File Explorer open **Start-RailSaathi.cmd**. When the export is missing the launcher installs missing frontend packages and builds the app. Rebuild after editing the frontend. Keep the terminal open. Ctrl+C stops that instance. There is no service after a reboot.
2. The launcher binds only to 127.0.0.1. If the preferred port is occupied or excluded it asks Windows to allocate a free one. It probes the homepage, health and simulation before asking the default browser to open the resulting address. Run `.\Start-RailSaathi.cmd --check` for a one-shot test with no browser. Use `python start_local.py --port 0` for automatic allocation from the start.
3. If the browser reports connection refused, check the printed address. Try `curl.exe --noproxy "*" http://127.0.0.1:8080/api/health` with that port. Check `Get-NetTCPConnection -LocalPort 8080 -State Listen` before assuming the listener is RailSaathi. Do not stop an unknown program.
4. A 10013 error during bind can mean a blocked port. A 10013 on an outgoing loopback connection can occur even with a valid listener. Try a normal Windows terminal outside the managed shell. Changing ports alone cannot resolve a blanket denial. Keep Windows security and firewall protections enabled.

### Evidence

- Windows initially denied loopback connections. After reconnection, the rebuilt app served GET /, GET /api/health and POST /api/simulate on 8080. The browser showed −15 after delay, −35 with wheelchair assistance, no recommendations during the outage, then +10 spare on the first alternative. Hindi rendering and reset were checked on the same server. A second launcher check with 8080 busy succeeded on 50432. Error 10013 on bind and default browser dispatch were also exercised with test doubles.
- The Windows webpack hook prepares nested build directories to handle earlier EPERM failures. ESLint, strict TypeScript and the Next.js production export passed locally. The latest local suite passed 39 backend and 13 launcher/setup cases, including conflicting observations, non-live flags, fractional timestamps restricted MCP configuration and client disconnects. The local Chromium suite also passed over real HTTP at 1440 × 1000 and 360 × 800.
- Commit f893804 passed 38 backend and 11 setup cases on Windows, Chromium acceptance, production and full npm audits with zero reported vulnerabilities, SAM lint, build and five Lambda invocations in Docker. The three subsequent guard tests are included in the local count above. Check the [latest workflow](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml) for the current revision.
- Open-Meteo timed out on one desktop request. Later the local weather endpoint returned fresh Howrah observations for 17:15 IST and then a cached response with the same fetch timestamp. The independent Python probe and the Windows job above also obtained fresh and cached responses. External weather is a non-blocking CI step. Inspect its own output before claiming availability.

### Measurements

These are single-machine observations with fictional input. They do not measure throughput, production latency, or predictive quality.

| Measurement | Result | Reproduce |
|---|---:|---|
| Local warm simulation handler, 100 calls | Median 3.03 ms, p95 3.38 ms | `python -m tests.benchmark` |
| Local Windows health GET and simulation POST together | 24.3 ms | `network(base)` in tests/browser.py |
| Windows CI, same two requests | 13.8 ms | Linked Windows browser job |
| Windows CI Chromium navigation to first rendered verdict | 557.9 ms | Same job, 1440 × 1000 viewport |

## Reproduce

Run the [README verification commands](../README.md#verification). Use a virtual environment for Playwright. The browser suite starts a new isolated launcher on an OS-selected port. It sends real HTTP requests and runs Chromium without intercepting API traffic. The workflow retains its sample screenshots for three days. The screenshots show fictional data from real Chromium tests. The [earlier Chromium run](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50243774693) predates a minor dark-theme hover change and movement of alert history below the simulator.

| Area | Exercised |
|---|---|
| Navigation | All five menu entries, theme, language, bell, method link, close and Escape |
| Simulation | Five presets, both sliders by keyboard, reset, walking time, senior and wheelchair settings, luggage, children, fog, every feed-age setting, pause and restore |
| Planner | Demo entry, all three stations, duplicate train rejection, overnight datetimes, delay correction, station lookup failure, live retry and 503 fallback, unsuccessful registration |
| Passenger tools | All four assistant prompts, history and alerts toggle, save, reload, reopen and remove |
| Mobile | 360px viewport, Hindi status, planner and dialogs, stale restoration, English return and overflow check |
| Weather | Separate real Howrah API call and cached second read. Mocked invalid data and failure paths in the unit suite |

The backend suite covers cache timeouts, malformed and out-of-order updates, year rollover, risk boundaries, the numerical sensitivity check, journey expiry, mocked SNS publication and rejected DynamoDB claims. See [methodology](methodology.md) and [the SAM recording steps](demo.md). The optional Edge fixture scripts serve a separate visual regression purpose.

## Limits

No live railway entitlement, AWS identity, hosted resources, actual SMS/email delivery, physical phone, screen reader or Lighthouse score has been verified. On this PC, isolated SAM CLI 1.175.0 passed both lint and build. The global installer requires a normal Windows session for AWS CLI v2. Docker invocation was exercised on the GitHub runner. CI uses local SAM containers without cloud credentials. IAM enforcement and service quotas require separate authorized testing.

The first desktop folder has an empty Git index protected by the managed environment. The optional `.\Connect-Local.ps1` checks for an empty main branch and expected origin, fetches main and sets the baseline without checking out or replacing local files. Run it once in regular PowerShell only for that original folder. A normal clone is already linked.
