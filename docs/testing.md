# Verification record

## Hosted release · 20 December 2026

[Release checks](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50590731268) passed on `2da0610`, including Chromium, AWS SAM and dependency checks. Public testing confirmed RailRadar configuration and bilingual rules fallback. [Deployment details](aws-deployment.md#hosted-verification-on-20-december-2026).

### Current production check · 20 December 2026

The Cloudflare Worker production URL served the planner and demo. Public `/api/health`, `/api/planner`, live Howrah station search and train search for 12301 each returned HTTP 200; health and planner reported RailRadar configured. In the demo, the 150-minute simulated delay recalculated to **High risk**, 15 minutes available, 30 required and **−15 minutes**. Ask Saathi returned the calculated explanation with `Rules`; it did not claim live model inference. At a 360 px viewport the document had no horizontal overflow (345 px viewport content and scroll width after scrollbar), and Escape closed the assistant dialog.

## Release checks for Fog Mode

[Actions run 50512477443](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50512477443) passed on code revision `b2bee49`. The AWS evidence in the prepared video is from the [earlier verified job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274). Both Docker runs produced the same seven results.

| Scope | Result on 19 December 2026 |
|---|---|
| Windows CI | 58 backend tests and 29 launcher, setup and live-window tests passed. The local managed session passed 28 of the latter and skipped one Windows credential-store test. |
| Frontend | ESLint, TypeScript and Next production export passed. The full and production npm audits each reported zero known vulnerabilities at check time. |
| Real loopback HTTP | The launcher verified the homepage, health and simulation. One local sample took 46.9 ms for health plus simulation and 225.3 ms from navigation to first verdict. These observations are machine-specific. |
| Chromium | The desktop and 360 px English and Hindi workflows passed, including overnight changes, keyboard input, dialog focus, manual delays, unknown margins, recovery, alert history, saved trips and provider failure. |
| Provider fixture | The second Chromium suite used a synthetic provider behind real HTTP. It exercised two-train checks, conflict, recovery, one-hour pause and clearing a superseded assistant answer. No personal railway quota is needed. |
| Weather | Open-Meteo returned a model time of 18:30 IST locally and 22:00 IST on the Windows runner. Both second calls used the cache. Weather is optional. |
| AWS SAM | The [Docker job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50512477443/job/155859610314) validated and built the template, then invoked the local Lambda runtime for all seven events. The independent staged Python rehearsal also passed. No AWS sign-in was used for these checks. |
| Security | The local API refused unexpected Host, Origin and Fetch Metadata headers. Reviewed source and publication paths for common credential patterns, private account references and generated outputs. |

### Local accessibility check

After the production export and Playwright Chromium installation, from the repository root run

```sh
npm install --prefix test-results/a11y --no-save --ignore-scripts --no-audit --no-fund axe-core@4.11.0
python -m tests.accessibility
```

The standalone scan reported **zero detected violations across ten states** using axe-core WCAG A and AA tags through 2.2. It covers the planner, comfortable and delayed journeys, outage, assistant dialog, entry form, night view, Hindi mobile day and night and Hindi mobile planner. It also checks horizontal overflow and keyboard focus restoration after Escape. The script is separate from the standard GitHub workflow. Automated checks cannot establish full WCAG conformance. Test with a screen reader and a physical phone before making broader claims.

## Current-run checks

The single-run suite checks identifiers, start date, freshness at cache read time, service exceptions, missing delays, masked key handling and HTTP 401 diagnostics. The isolated browser test uses synthetic numbers and a short fake report to exercise **Track** and the separate connection workflow. See the commit's [Actions jobs](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml) for results.

An authenticated check must be run on a trusted machine. Start the live launcher, check the lookup confirmation, enter a number for an active train and select **Track**. Confirm the source date and timestamp against RailRadar, then verify notices with NTES. For a connection use two active trains, confirm both stops and dates, and compare the margin with manual arithmetic. Pause monitoring after the check. Record only service numbers, times and observations. Never paste the terminal, key, dashboard or headers into a public issue.

## Genuine live provider verification · 19 December 2026

- The owner key was verified and stored in Windows Credential Manager for this Windows user only. It is not in the repository, environment files or frontend export. Planner endpoints report live mode on. Train and station searches returned real results.
- At 15:38 IST, local HTTP `POST /api/risk/calculate` returned HTTP 200 for Nagpur (NGP) to Chennai Central (MAS) on 19 December 2026 with 12616 Grand Trunk Express and 12622 Tamil Nadu Express changing at Vijayawada (BZA). Both runs had live origin date 2026-12-18 and fresh predicted estimates. The result was **Comfortable**, with arrival delay -4 minutes (4 minutes early), departure delay +60 minutes and margin +139 minutes for a 25-minute walk and 5-minute buffer. A second read at 15:39 IST returned onward delay +52 and margin +131, which shows genuine updates.
- The same calculation returned five real later trains from Vijayawada to Chennai Central: 12968 at 01:10, 12711 at 06:10, 22612 at 07:10, 12841 at 10:20 and 12270 at 14:30. The stored journey alternatives endpoint returned the same five options.
- The monitoring worker processed the stored live journey twice with genuine data. It recorded one Comfortable history entry with margin 139 and sent no duplicate SNS message. The SNS publish path remains tested with a local fake because no topic exists.
- A real adapter defect was found and fixed: RailRadar returns a predicted `actualDeparture` for future halts, and the old check treated that as a departure. The adapter now rejects only a `departed` status. All 56 backend tests pass, including a new regression test.
- Quota headers after these checks showed the free sandbox limit of 500 requests per month and 30 per minute. No HTTP 401 or 429 occurred. The key was shared in chat earlier and still needs rotation through the masked launcher.

## Phase 4 evidence

- On the Windows development PC, 49 backend tests and 13 setup tests passed. Lint, TypeScript, production export, launcher probes, SAM lint and SAM build passed. A second instance selected a free port when 8080 was busy.
- Chromium ran the static export and Python API on loopback at 1440 × 1000 and 360 × 800. Tests included English and Hindi, operating days, a Tatanagar overnight route with two shared stations, name and number filters, a date beyond the edition, manual delays, later trains, Ask Saathi, theme, saved journeys, simulator and keyboard controls.
- A second browser suite used a deliberately synthetic upstream behind the real HTTP handler. It checked explicit train and station lookups, schedule-only isolation, switching to monitoring, pause, recovery, conflicting updates, timed refresh and the one-hour limit. No provider credential was used. Masked launcher input was tested with mocks.
- One local HTTP sample returned the BBS–PNBE search in 15.5 ms and the selected schedule calculation in 1.6 ms. The 70-minute manual delay returned −15 minutes. A 100-minute delay returned −45. Setting age to 31 minutes withheld alternatives. These are individual observations on a development PC.
- The Open-Meteo smoke test observed the 21:15 IST model update and a cache hit. Real HTTP weather calls for HWH, BBS and PNBE succeeded in about 4.1–5.0 seconds after an HWH timeout. Some separate network attempts timed out. The app labels unavailable or stale readings, and permits a retry.
- All seven staged handler events passed. For actual Docker invocation, inspect the sam job under [the current commit](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml). The local Windows machine has no Docker engine. The two new events check the 85-minute transfer and the +55 minute scheduled margin. No live data, IAM grants, AWS resources or Bedrock access are needed.

### Earlier Phase 3 evidence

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

Run the [README verification commands](../README.md#verification). Use a virtual environment for Playwright. The browser suite starts a new isolated launcher on an OS-selected port. It sends real HTTP requests and runs Chromium without intercepting API traffic. The workflow retains its sample screenshots for three days. Screenshots show published timetables, manual inputs or clearly labeled fictional demo data. The [earlier Chromium run](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50243774693) predates a minor dark-theme hover change and movement of alert history below the simulator.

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

Live RailRadar lookups, a two-train connection, the production Worker, public API routes, simulated risk and rules fallback have been verified. No successful Gemini or Bedrock inference, actual SMS/email delivery, physical phone, screen reader or Lighthouse score is claimed. AWS CLI 2.44.3 is installed for the current user. Isolated SAM CLI 1.175.0 passed lint and build locally. Docker invocation was exercised on the GitHub runner. CI uses local SAM containers without cloud credentials. IAM enforcement and service quotas require separate authorized testing after a non-root AWS sign-in.

The original managed desktop folder may display an older Git baseline. Use a separate fresh clone for a clean reproduction. Protect any local work before reconciling Git metadata.
