# RailSaathi AI

**When your train is late, know what to do next.**

A no-login Indian railway transfer planner for the **Fog Mode** challenge at AWS Winter Hacks 2026. Built by Satyam Vishwakarma · SoloSatyam.

![RailSaathi simulation showing a comfortable transfer at Howrah](docs/desktop.png)

[Run locally](#run-locally) · [How it works](#how-it-works) · [Verification](#verification) · [Demo script](docs/demo.md) · [हिन्दी में मोबाइल दृश्य](docs/mobile.png)

## Try the disruption demo

Start on the simulated Tatanagar → Howrah → New Jalpaiguri journey. Select **High risk**, choose **Wheelchair**, stop updates and restore them. The example trains and timetable are fictional.

| At Howrah | Available | Required | Margin | What the passenger sees |
|---|---:|---:|---:|---|
| On time | 165 min | 30 min | +135 min | Comfortable transfer |
| First train delayed 150 min | 15 min | 30 min | −15 min | High risk and later departures |
| Wheelchair assistance added | 15 min | 50 min | −35 min | The 20:30 example leaves 10 min spare |
| Feed silent for 35 min | Provisional | 50 min | Provisional | Uncertain, with recommendations withheld |
| Fresh update with unchanged delays | 15 min | 50 min | −35 min | The high-risk result returns |

![A delayed arrival at 19:30 leaves only 15 minutes before departure, with later options below](docs/delay.png)

## Run locally

Use Node.js 22, npm, Git and Python 3.10 or newer. CI runs Python 3.12. No cloud credentials are needed for the simulator or manual planner.

```sh
git clone https://github.com/Satyam-50/railsaathi-ai.git
cd railsaathi-ai/frontend
npm ci
npm run build
cd ..
python serve.py
```

Open [127.0.0.1:8080](http://127.0.0.1:8080). On Windows use `npm.cmd` if PowerShell blocks npm.ps1. Use `python serve.py 8081` if the port is occupied. Rebuild after changing the frontend. The Python server serves both the static Next export and the API. The Next dev server by itself cannot answer Python requests.

### Choose a data source

| Mode | Railway information | Weather | Alternatives |
|---|---|---|---|
| Simulation | Interactive sample delays, walking time, assistance and update age | Fixed clear or fog examples | Three direct HWH–NJP sample services, filtered by feasibility |
| Manual | Your scheduled interchange datetimes and delay corrections | Open-Meteo when reachable | No unverified services |
| Live | Authorized two-leg gateway with source timestamps, polled every minute while open | Open-Meteo when reachable | No unverified services |

Select **Plan journey** to enter two trains and use the local date at the interchange for each event. For an overnight change, set the second date to the next day. **हिंदी** switches the planner, simulator, risk explanation, assistant, alerts and weather to Hindi. Browser date controls follow device settings.

Saved snapshots stay in local browser storage. Reopen one to resume foreground monitoring. Optional server registration is separate and lasts 24 hours. A gateway outage without a prior observation offers manual entry. The app never turns a missing delay into an on-time report.

## How it works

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
  UI --> Gateway["Amplify rewrite and API Gateway"]
  Local --> API["Shared API handler"]
  Gateway --> API
  API --> Engine["Python risk engine"]
  API --> Feeds["Train gateway and Open-Meteo"]
  API --> DB["SQLite locally or DynamoDB on AWS"]
  API --> Advice["Rules or optional Bedrock"]
  Schedule["EventBridge Scheduler"] --> Worker["Monitoring Lambda"]
  Worker --> DB
  Worker --> Engine
  Worker --> Feeds
  Worker --> SNS["SNS owner email"]
```

The AWS path is a SAM reference implementation tested in a local Docker container. The repository workflow provisions no hosted resources. Amplify routing and notification subscriptions are separate configuration steps.

| Optional setting | Where to configure it |
|---|---|
| RAIL_URL and RAIL_TOKEN | Python process or API and monitor environments. Use an authorized gateway matching the [two-leg contract](docs/data-sources.md). |
| BEDROCK_MODEL | API Lambda or local process with the AWS SDK, region and model access |
| MONITOR_TOKEN | Private owner-side authorization for notification registration |
| TABLE and TOPIC | Set by SAM for DynamoDB and SNS |
| NEXT_PUBLIC_API_URL | Public API base only. Keep the default /api for same-origin use. |

No environment files or credentials are tracked. Never place secret values in NEXT_PUBLIC variables. See [API routes, deployment prerequisites and operational limits](docs/architecture.md).

## Verification

```sh
python -m unittest discover backend/tests -v
cd frontend
npm run lint
npm run check
npm run build
npm audit
cd ..
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py
python -m tests.weather_smoke
```

The [Windows browser and Linux SAM checks](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50093180032) covered 30 Python tests, a production build, real HTTP GET and POST requests, Chromium interactions at desktop and 360px widths, live Open-Meteo retrieval and cache reuse, and local Lambda execution. See [test coverage and limitations](docs/testing.md).

With AWS SAM CLI, Python 3.12 and a running Docker engine, run the following from the root without deploying.

```sh
python infrastructure/stage.py
sam validate --lint --region ap-south-1 --template infrastructure/template.yaml
sam build --template infrastructure/template.yaml
python infrastructure/smoke.py --sam
```

For a direct staged handler check without Docker, run `python infrastructure/smoke.py` after staging.

## Limitations and attribution

- No verified railway feed, real-time booking, platform accessibility guarantee, seat inventory or ticket validity check is included. Confirm travel decisions with the railway.
- Current conditions are model data near the interchange from [Open-Meteo](https://open-meteo.com/). They do not forecast the passenger's chosen journey date.
- Hosted AWS, real email delivery and Bedrock calls are unverified. The monitoring design targets a small private demo. See the [security review](docs/security.md) before any public deployment.
- OpenAI ChatGPT and Codex assisted with implementation, translation, visuals, tests and documentation. See [AI usage disclosure](docs/ai-usage.md) and [license](LICENSE).
