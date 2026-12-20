# RailSaathi AI

**Can I still catch my next train at Howrah?**

A late train leaves you 15 minutes to change platforms. You need 30. RailSaathi shows the shortfall, finds a later departure when a timetable is available and tells you when the updates are too old to rely on.

[![RailSaathi checks](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml/badge.svg)](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml)

A no-login Indian railway transfer planner for the **Fog Mode** challenge at AWS Winter Hacks 2026. Built by Satyam Vishwakarma · SoloSatyam.

**[Open the production planner](https://railsaathi-ai.vishsatyam620.workers.dev/)** · [Start the no-login demo](https://railsaathi-ai.vishsatyam620.workers.dev/?demo=1) · [Watch the YouTube demo](https://youtu.be/p8ybGlYBsZs) · [Submission overview](docs/submission.md) · [Architecture](docs/architecture.md) · [Test evidence](docs/testing.md)

## Try Fog Mode in one minute

On the simulated **Tatanagar → Howrah → New Jalpaiguri** journey, try these actions in order.

| Action | What to look for at Howrah |
|---|---|
| Choose **High risk** | You have 15 minutes to change trains and need 30. Check the 20:30 sample departure. |
| Select **Wheelchair** | You now need 50 minutes. The original connection falls short by 35 minutes. |
| Choose **Stop updates** | The verdict changes to **Uncertain**. Required time stays visible while the margin and alternatives disappear. |
| Choose **Restore feed** | The app recalculates the risk. Use **Back to planner** to leave the demo. |

The planner labels timetable, manual, simulated and live RailRadar data separately. A later departure does not confirm seat availability. The production frontend is hosted on Cloudflare Workers; an AWS Lambda in Mumbai calculates risk. Public Ask Saathi uses English/Hindi rules because Bedrock inference is blocked. Gemini is an isolated, local developer preview only and is not called by the public site.

![RailSaathi railway connection planner with station, train, boarding date and mobility controls](docs/planner.jpg)

[Run locally](#run-locally) · [How it works](#how-it-works) · [Demo script](docs/demo.md) · [Hindi planner](docs/planner-hi.jpg) · [AI tools](docs/ai-usage.md)

## Plan a connection

1. Choose **Bhubaneswar → Patna Junction**, boarding on **19 December 2026**. Leave both train filters empty or enter **12074** and **12023**. Use **Find connections** and select **Check transfer**.
2. The 2026 timetable gives 12:40 arrival and 14:05 departure at Howrah. With 25 minutes to walk and a five-minute buffer, the latest arrival is **13:35 IST**. The scheduled margin is **+55 minutes**.
3. Use **Enter delays** to apply your own updates. For a walkthrough, entering 70 minutes late for the first train and zero for the second reduces the margin to **−15 minutes**. The first later option in this extract is 13005 at 19:15, arriving in Patna at 03:33 the next day. Check operating changes and tickets with the railway before travelling.

The included [Indian Railways timetable extract](docs/data-sources.md#published-timetable) covers **10 trains and 8 stations**. It supports offline planning for selected 2026 dates. It cannot establish current operation or seats. Use **Enter times manually** for other routes. Authorized RailRadar access enables broader searches through a separate adapter. See the [provider setup guide](docs/data-sources.md#connecting-railradar).

## Try the disruption demo

Choose **Try demo** or open [Demo mode](http://127.0.0.1:8080/?demo=1) on the default local port. Start on the simulated Tatanagar → Howrah → New Jalpaiguri journey. Select **High risk**, choose **Wheelchair**, stop updates and restore them. The example trains and timetable are fictional.

| At Howrah | Available | Required | Margin | What the passenger sees |
|---|---:|---:|---:|---|
| On time | 165 min | 30 min | +135 min | Comfortable transfer |
| First train delayed 150 min | 15 min | 30 min | −15 min | High risk and later departures |
| Wheelchair assistance added | 15 min | 50 min | −35 min | The 20:30 example leaves 10 min spare |
| Feed silent for 35 min | Unknown | 50 min | Unknown | Uncertain, with recommendations withheld |
| Fresh update with unchanged delays | 15 min | 50 min | −35 min | The high-risk result returns |

![A delayed arrival at 19:30 leaves only 15 minutes before departure, with later options below](docs/delay.jpg)

## Run locally

**On Windows**, double-click **Start-RailSaathi.cmd** in the project folder and leave the terminal open. By default the launcher uses the local database and rule-based assistant, ignores cloud and railway credentials, and checks the homepage, health route and a simulated transfer before opening the browser. Stop with Ctrl+C. If 8080 is busy or excluded, the launcher reserves a free loopback port and prints the new address. Run `.\Start-RailSaathi.cmd --check` to verify and exit. See the [Windows troubleshooting steps](docs/testing.md#windows-startup).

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
| Timetable | Selected Indian Railways 2026 schedules or RailRadar routes | Open-Meteo where coordinates are known | Direct services on the onward date and next day |
| Simulation | Interactive sample delays, walking time, assistance and update age | Fixed clear or fog examples | Three direct HWH–NJP sample services, filtered by feasibility |
| Manual | Your scheduled interchange datetimes and delay corrections | Open-Meteo when reachable | Scheduled options for an unchanged selected pair |
| Live | Requires an authorized RailRadar key or two-leg gateway. Polls every five minutes while visible for up to an hour | Open-Meteo at known stations | RailRadar timetable candidates only, no availability guarantee |

**Connect RailRadar on Windows**

1. Double-click **Start-RailSaathi-Live.cmd**. The setup window requires Python with Tk. Keep the regular launcher for offline use.
2. Copy a fresh key from the [RailRadar dashboard](https://railradar.in/developers). Press **Ctrl+V** in the masked field and choose **Save and Verify**. Use **Show** and **Hide** only in private.
3. The app verifies train search before saving in Windows Credential Manager, checks the local server, then opens your browser. Leave the setup window open. Later launches recheck the saved key automatically.

To rotate a saved key, choose **Stop and change key**. You can also choose **Forget saved key**. If Credential Manager is blocked, **Verify for this session** runs without saving. Rotate any key that has appeared in a screenshot or chat.

In the RailRadar planner, enter either train number and choose **Track** for the provider's current run. Check its origin date before using it. A single train report never fills in the other train's delay. The timetable and live status remain separate. Live mode requires two valid observations. Authenticated RailRadar train, station, schedule, timetable and single-run lookups were verified on 18 December 2026. On 19 December 2026, a genuine two-train live check for 12616 and 12622 at Vijayawada (BZA) returned a fresh observation, a +131 minute comfortable margin and five real later trains. The automated railway tests use fixtures.

Select **Enter times manually** to enter two trains and use the local date at the interchange for each event. For an overnight change, set the second date to the next day. **हिंदी** switches the planner, simulator, risk explanation, assistant, alerts and weather to Hindi. Browser date controls follow device settings.

Saved snapshots stay in local browser storage. Reopen one to resume foreground monitoring. Optional server registration is separate and lasts 24 hours. A gateway outage without a prior observation offers manual entry. The app never turns a missing delay into an on-time report.

### Connect a non-root AWS session

This optional path is separate from the hackathon demo. After the account owner confirms readiness, run **Connect-RailSaathi-AWS.cmd** after the developer can sign in. Select the intended non-root IAM identity in the AWS browser prompt. The launcher requests temporary credentials and refuses root, a different account, ambient keys and conflicting credential sources. It checks STS before linking the `railsaathi` profile in Mumbai. It leaves stored credentials to the AWS CLI, prints no identity values, and makes read-only Bedrock inventory and service-quota catalog checks. A successful listing does not establish permission to invoke a model. This launcher does not grant access, provision resources or change billing.

Use `python -m infrastructure.aws_connection` to check an existing browser profile without changing it. If AWS requires a password reset, complete that step privately with your administrator before retrying. A profile or installed toolkit alone cannot prove account access.

## How it works

**Arrive by** is your estimated onward departure minus your personal transfer time. For example, a 19:45 departure and a 30-minute transfer mean you should reach Howrah by 19:15.

**Margin = estimated departure − estimated arrival − time needed to transfer.** The last term includes walking, assistance, luggage, children and a five-minute safety buffer.

- At least 20 minutes is comfortable, 5–19 is tight, 0–4 is critical and a negative margin is high risk.
- Missing or stale observations override the verdict. Age also changes a separate 5,000-trial sensitivity experiment. Its count is illustrative, with no measured prediction accuracy.
- Weather is independent context. Fog never adds an invented delay.
- The assistant explains calculated facts. Optional Bedrock selects among pre-approved actions. The risk engine alone determines the classification.

[Calculation and Monte Carlo assumptions](docs/methodology.md) · [Railway providers and weather contract](docs/data-sources.md)

## Architecture

The deployed Next.js static export is served by a Cloudflare Worker. Its same-origin `/api` proxy forwards only allow-listed stateless requests through a restricted AWS Lambda relay to the IAM-protected API Gateway and the shared Python application Lambda in Mumbai. Live RailRadar credentials remain server-side on Lambda. The local HTTP app and SAM rehearsal use the same Python handler. See the [architecture notes](docs/architecture.md).

**AWS deployment** · The Mumbai backend stack `railsaathi-demo` is deployed and AWS_IAM protected. Endpoint: `https://v9l3sueav1.execute-api.ap-south-1.amazonaws.com/Prod/api`. A separate relay stack, `railsaathi-public-relay`, exposes a restricted server-side Lambda Function URL that signs requests to that API; the public site uses it through a server-side proxy. The relay allows only stateless planning, simulation, weather, train-search and explanation routes and blocks `/api/journeys*` and `/api/alerts*`. Live RailRadar lookup is configured on the hosted Application Lambda with server-side environment variables encrypted at rest. Monitoring is disabled. Mumbai Ministral 3B is configured, but AWS rejected inference on 20 December 2026. Public Ask Saathi answers used rules. See the [deployment record](docs/aws-deployment.md#aws-mumbai-backend-deployment--20-december-2026). The [CI workflow](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml) still runs local SAM checks without deploying. Public Worker and API status is described in the deployment record below; no production AI inference is claimed.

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
python -m unittest tests.test_setup tests.test_live_setup
python -m pip install playwright==1.66.0
python -m playwright install chromium
python tests/browser.py
python tests/provider_browser.py
python -m tests.weather_smoke
```

**19 December 2026** · 58 backend tests passed. [Windows CI](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50512477443) passed all 29 setup and desktop checks. The managed local session skipped one vault check. Both Chromium suites, ten axe-core states, lint, type checking, production export, both npm audits and the Open-Meteo cache check passed. See [reproduction steps, historical railway evidence and limits](docs/testing.md). The [Actions workflow](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml) runs a separate Windows job and the Docker SAM invocation sequence.

**20 December 2026** · 60 backend tests, 23 setup tests, frontend lint, strict type checking and the static export passed locally. Before RailRadar activation the deployed backend passed signed `GET /api/health` (`200`, `railConfigured: false`) and signed `POST /api/simulate` (`200`, `High risk`, margin `-15`). Unsigned access returned `403`. The public site passed desktop and 360px browser checks: demo status `Comfortable`, metrics `165 / 30 / +135 min`, no page errors and no mobile horizontal overflow. `/api/journeys/...` is blocked with `404` by the relay and proxy. Live RailRadar checks also passed through the public site: `/api/health` returned `railConfigured: true`, `/api/planner` returned `railradar: true`, and live station search, train search and train status returned RailRadar data (`12301` status: running, delay 2 min). See the [deployment record](docs/aws-deployment.md#aws-mumbai-backend-deployment--20-december-2026).

With AWS SAM CLI, Python 3.12 and a running Docker engine, run the following from the root without deploying.

```sh
python infrastructure/stage.py
sam validate --lint --region ap-south-1 --template infrastructure/template.yaml
sam build --template infrastructure/template.yaml --region ap-south-1
python infrastructure/smoke.py --sam --sequence
```

For a direct staged handler check without Docker, run `python infrastructure/smoke.py --sequence` after staging.

## Limitations and attribution

- Live RailRadar tracking works only with an authorized key or gateway. It is not an official Indian Railways feed. The offline timetable cannot establish current operation, and no booking, platform accessibility guarantee, seat inventory or ticket validity check is included. Confirm travel decisions with the railway.
- Current conditions are model data near the selected station from [Open-Meteo](https://open-meteo.com/). They do not forecast the passenger's chosen journey date.
- The AWS Mumbai backend, Cloudflare Workers frontend and hosted RailRadar lookup are deployed. Real email delivery is disabled. Public Bedrock inference remains blocked, and Gemini is private/local only. Saved journeys and owner alerts are blocked on the public relay. See the [security review](docs/security.md) for the remaining production limits.
- OpenAI ChatGPT, Codex and Freebuff assisted with implementation, translation, visuals, tests and documentation. See [AI usage disclosure](docs/ai-usage.md) and [license](LICENSE).

## Ask Saathi in English and Hindi

Choose **Why this risk?** or **Wheelchair transfer?** for a transfer explanation. The app calculates the time you have, the time you need and the difference. On the public site, Ask Saathi currently uses rules; Bedrock inference is blocked. Run `python private_saathi.py` locally to open the separate [private Gemini preview](private_saathi.py) with its masked key prompt. It sends only a calculated risk category and fixed actions, and falls back to rules. Google's free-tier terms allow prompt review and product improvement, so Gemini is not enabled for public passenger inference.

**Time remaining?** uses the calculated arrival deadline in IST. **Next train?** checks the supplied services. A timetable entry never confirms a seat. Missing or stale updates suppress the verdict. See [activation and verification](docs/aws-deployment.md#ask-saathi-activation).
