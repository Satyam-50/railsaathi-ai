# RailSaathi AI

**Can I still catch my next train at Howrah?**

A late train leaves you 15 minutes to change platforms. You need 30. RailSaathi shows the shortfall, finds a later departure when a timetable is available and tells you when the updates are too old to rely on.

[![RailSaathi checks](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml/badge.svg)](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml)

A no-login Indian railway transfer planner for the **Fog Mode** challenge at AWS Winter Hacks 2026. Built by Satyam Vishwakarma · SoloSatyam.

![RailSaathi simulation showing a comfortable transfer at Howrah](docs/connection.jpg)

[Run locally](#run-locally) · [How it works](#how-it-works) · [Verification](#verification) · [Demo script](docs/demo.md) · [Submission writeup](docs/submission.md) · [हिन्दी में मोबाइल दृश्य](docs/mobile.jpg)

## Try the disruption demo

Start on the simulated Tatanagar → Howrah → New Jalpaiguri journey. Select **High risk**, choose **Wheelchair**, stop updates and restore them. The example trains and timetable are fictional.

| At Howrah | Available | Required | Margin | What the passenger sees |
|---|---:|---:|---:|---|
| On time | 165 min | 30 min | +135 min | Comfortable transfer |
| First train delayed 150 min | 15 min | 30 min | −15 min | High risk and later departures |
| Wheelchair assistance added | 15 min | 50 min | −35 min | The 20:30 example leaves 10 min spare |
| Feed silent for 35 min | Provisional | 50 min | Provisional | Uncertain, with recommendations withheld |
| Fresh update with unchanged delays | 15 min | 50 min | −35 min | The high-risk result returns |

![A delayed arrival at 19:30 leaves only 15 minutes before departure, with later options below](docs/delay.jpg)

## Run locally

**On Windows**, double-click **Start-RailSaathi.cmd** in the project folder and leave the terminal open. The launcher uses the local database and rule-based assistant, ignores cloud and railway credentials, and checks the homepage, health route and a simulated transfer before opening the browser. Stop with Ctrl+C. If 8080 is busy or excluded, the launcher reserves a free loopback port and prints the new address. Run `.\Start-RailSaathi.cmd --check` to verify and exit. See the [Windows troubleshooting steps](docs/testing.md#windows-startup).

Use Node.js 22, npm, Git and Python 3.10 or newer. CI runs Python 3.12. No cloud credentials are needed for the simulator or manual planner.

```sh
git clone https://github.com/Satyam-50/railsaathi-ai.git
cd railsaathi-ai/frontend
npm ci
npm run build
cd ..
python start_local.py
```

Open [127.0.0.1:8080](http://127.0.0.1:8080). On Windows use `npm.cmd` if PowerShell blocks npm.ps1. If the launcher prints a different port, use its address. Rebuild after changing the frontend. The Python server serves both the static Next export and the API. The Next dev server by itself cannot answer Python requests.

### Choose a data source

| Mode | Railway information | Weather | Alternatives |
|---|---|---|---|
| Simulation | Interactive sample delays, walking time, assistance and update age | Fixed clear or fog examples | Three direct HWH–NJP sample services, filtered by feasibility |
| Manual | Your scheduled interchange datetimes and delay corrections | Open-Meteo when reachable | No unverified services |
| Live | Requires an authorized RailRadar key or two-leg gateway. The open page polls every minute | Open-Meteo at known stations | RailRadar timetable candidates only, no availability guarantee |

The launcher isolates the demo from provider credentials. See the [provider setup guide](docs/data-sources.md) to run a separately configured server with `python serve.py 8081`. The live adapter has been tested with fixtures only.

Select **Plan journey** to enter two trains and use the local date at the interchange for each event. For an overnight change, set the second date to the next day. **हिंदी** switches the planner, simulator, risk explanation, assistant, alerts and weather to Hindi. Browser date controls follow device settings.

Saved snapshots stay in local browser storage. Reopen one to resume foreground monitoring. Optional server registration is separate and lasts 24 hours. A gateway outage without a prior observation offers manual entry. The app never turns a missing delay into an on-time report.

## How it works

**Arrive by** is your estimated onward departure minus your personal transfer time. For example, a 19:45 departure and a 30-minute transfer mean you should reach Howrah by 19:15.

**Margin = estimated departure − estimated arrival − time needed to transfer.** The last term includes walking, assistance, luggage, children and a five-minute safety buffer.

- At least 20 minutes is comfortable, 5–19 is tight, 0–4 is critical and a negative margin is high risk.
- Missing or stale observations override the verdict. Age also changes a separate 5,000-trial sensitivity experiment. Its count is illustrative, with no measured prediction accuracy.
- Weather is independent context. Fog never adds an invented delay.
- The assistant explains calculated facts. Optional Bedrock selects among pre-approved actions. The risk engine alone determines the classification.

[Calculation and Monte Carlo assumptions](docs/methodology.md) · [Railway providers and weather contract](docs/data-sources.md)

## Architecture

```mermaid
flowchart TD
  UI["Next.js static frontend"] --> Local["Local Python HTTP"]
  UI -. "Optional hosting" .-> Host["Amplify and external signing relay"]
  Host --> Gateway["API Gateway with AWS IAM"]
  Local --> API["Shared Python handler"]
  Gateway --> App["Application Lambda"]
  App --> API
  API --> Engine["Transfer risk engine"]
  API --> Feeds["Rail adapters and Open-Meteo"]
  API --> DB["SQLite locally or DynamoDB"]
  API --> Advice["Rules or optional Bedrock"]
  Schedule["EventBridge disabled by default"] --> Worker["Monitoring Lambda"]
  Worker --> DB
  Worker --> Engine
  Worker --> Feeds
  Worker --> SNS["SNS owner topic"]
```

**AWS demonstration** · [Watch the five SAM results in the job log](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099/job/155115430928). The workflow builds the application and invokes the Lambda in local Docker containers. It never deploys. The optional hosted design requires a separate authenticated SigV4 relay for the browser. An owner must authorize infrastructure, paid calls and any grants separately.

| Setting | Purpose |
|---|---|
| RAIL_PROVIDER and RAILRADAR_API_KEY | Select railradar and supply its server-side bearer key for licensed use |
| RAIL_URL and RAIL_TOKEN | Alternative authorized two-leg gateway |
| BEDROCK_MODEL | Optional approved model for selecting a preset action |
| MONITOR_TOKEN | Private owner-side authorization for a registered live journey |
| RailParameter and MonitorParameter | SAM parameters naming existing SSM SecureStrings for railway and owner secrets |
| NEXT_PUBLIC_API_URL | Non-secret same-origin API base, default /api |

No environment files or credentials are tracked. Never place secret values in NEXT_PUBLIC variables. See [API routes, deployment prerequisites and operational limits](docs/architecture.md).

For optional Windows tooling, run `.\Setup-AWS.ps1` in PowerShell for a read-only preflight. See the [Mumbai setup, deployment review and sample budget](docs/aws-deployment.md) before connecting any AWS identity. The local demo needs no AWS setup.

## Verification

```sh
python -m unittest discover backend/tests -v
cd frontend
npm run lint
npm run check
npm run build
npm audit
cd ..
python -m unittest tests.test_setup
python -m pip install playwright==1.66.0
python -m playwright install chromium
python tests/browser.py
python -m tests.weather_smoke
```

On 18 December, 39 backend and 13 startup and setup tests passed locally. The [Windows Chromium and Linux SAM jobs](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099) exercised desktop and 360px mobile flows, real GET and POST requests, Hindi, manual overnight planning, missing-provider handling, Open-Meteo cache reuse and the five Lambda scenarios. See [measurements, coverage and limits](docs/testing.md).

With AWS SAM CLI, Python 3.12 and a running Docker engine, run the following from the root without deploying.

```sh
python infrastructure/stage.py
sam validate --lint --region ap-south-1 --template infrastructure/template.yaml
sam build --template infrastructure/template.yaml --region ap-south-1
python infrastructure/smoke.py --sam --sequence
```

For a direct staged handler check without Docker, run `python infrastructure/smoke.py --sequence` after staging.

## Limitations and attribution

- No verified railway feed, real-time booking, platform accessibility guarantee, seat inventory or ticket validity check is included. Confirm travel decisions with the railway.
- Current conditions are model data near the interchange from [Open-Meteo](https://open-meteo.com/). They do not forecast the passenger's chosen journey date.
- Hosted AWS, real email delivery and Bedrock calls are unverified. The monitoring design targets a small private demo. See the [security review](docs/security.md) before any public deployment.
- OpenAI ChatGPT and Codex assisted with implementation, translation, visuals, tests and documentation. See [AI usage disclosure](docs/ai-usage.md) and [license](LICENSE).
