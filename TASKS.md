# RailSaathi AI delivery checklist

## Local prototype

- [x] Inspect workspace, document architecture, initialize main and build the no-login demonstration.
- [x] Implement transfer arithmetic, overnight dates, sensitivity trials, data age and ranked sample services.
- [x] Build the responsive planner, simulator, bookmarks, alerts and bilingual assistant.
- [x] Capture desktop and mobile views and prepare a silent local rehearsal.
- [x] Stage SAM source and unit-test the scheduled monitor and recovery logic.

## Integration and verification · 17 December 2026

- [x] Reproduce Windows loopback denial. Exercise the production export and real Python HTTP server on a Windows GitHub runner.
- [x] Test navigation, forms, assistant, saved journeys, alerts, theme, keyboard controls, simulations, mobile layout, unavailable live registration and manual fallback.
- [x] Translate app-controlled UI, validation, updates, weather and explanations into Hindi. Preserve train identifiers and user-entered text.
- [x] Fetch Open-Meteo model conditions and verify cache reuse. Test malformed responses, stale fallback and expiry separately.
- [x] Review NTES, TIES and RailRadar access options. Document the gateway contract and data limitations.
- [x] Compare seeded Monte Carlo counts with numerical integration over 18 input combinations. Check year rollover and short walking times.
- [x] Run 30 Python tests, lint, type checking, production build, SAM validation, SAM build and local Docker invocation.
- [x] Review source for credential patterns and tighten server logging, provider redirects, permissions, request validation and ignores.
- [x] Patch dependency findings and verify production and full npm audits.
- [x] Publish reviewed source and documentation to GitHub main via non-forced updates.

## AWS tooling and local startup · 18 December 2026

- [x] Review the official toolkit flow, example Mumbai settings, template exposure, permission boundaries, cleanup and estimated costs in docs/aws-deployment.md.
- [x] Add an opt-in Windows installer and interactive setup. Verify local preflight, the no-grant command sequence with stand-ins, TOML preservation, named profile checks and rule merging.
- [x] Add a double-click local launcher. Verify the Python listener and in-memory HTTP handler, with AWS and railway configuration isolated.
- [x] Fix Windows build directory creation. Run two consecutive clean exports, check eight linked assets, lint, type checking, 30 backend tests, nine setup tests and the staged Lambda smoke test.
- [x] Verify the published app in a fresh Windows CI rerun via HTTP and Chromium, including 360px and weather cache reuse. This run does not cover the new launcher files.
- [x] Check project files for common credential patterns and verify ignores for private AWS, MCP, environment and build outputs.
- [x] Recheck the initial WinError 10013 after reconnecting. The local browser now completes the delay, assistance, missing data, recovery, Hindi and reset flows on 8080.
- [x] Install uv, uvx and SAM CLI in an ignored project-local virtual environment. Verify versions, SAM lint and build.

## Phase 3 · 18 December

- [x] Test command-line probes, real 8080 requests, alternate port allocation and browser functionality on Windows.
- [x] Verify project settings, named profile handling and MCP read-only restrictions offline. Actual account access remains pending.
- [x] Validate IAM-protected routes, disabled-by-default scheduling, logging, throttling, quotas and conditional alert claims through SAM lint and offline tests. Hosted enforcement remains pending.
- [x] Add gateway and RailRadar adapters, per-leg ordering, scenario fixtures and timetable ranking.
- [x] Verify personal arrival deadlines, the sensitivity explanation and stale recovery in Chromium with English and Hindi flows.
- [x] Pass 39 backend and 13 setup tests, measure simulation and HTTP calls, test mobile and desktop layouts and invoke the five-state AWS SAM demonstration in Docker on CI.
- [x] Review public source and exclusions. Verify GitHub Actions for the five-state demonstration at f893804.
- [x] Prepare the writeup, revised diagram, short narration, shot list, cost estimates, rollback and remaining checks.

## External checks still open

- [ ] Link the original local Git metadata from a writable Windows session. The repository on GitHub already has the commits.
- [ ] With separate approval, verify hosted AWS, actual SNS email, Bedrock and Amplify. Local SAM is not a hosted deployment.
- [ ] Physical phone and screen-reader validation and Lighthouse review.

## Phase 4 · Passenger journey planner

- [x] Check RailRadar documentation, unauthenticated response, licensing and published Indian Railways schedules.
- [x] Join real schedules by operating day, station order and time in IST. Rank later timetabled services.
- [x] Separate timetable planning, manual updates, measured live observations and Demo mode. Add guarded monitoring.
- [x] Integrate visibility guidance and grounded bilingual explanations.
- [x] Verify HTTP, desktop, mobile, 49 backend tests, 13 setup cases, production build and both browser suites. Check Open-Meteo and cache behavior.
- [x] Validate and build the SAM package locally. Exercise seven staged events and add them to the Docker job. See the matching GitHub Actions run for the container results.
- [x] Update the README, architecture, methodology, data terms, recording guide, verification and disclosure.
- [x] Compare two actual running trains with an authorized RailRadar account on 19 December 2026: 12616 and 12622 changing at Vijayawada (BZA), fresh live estimates, +131 minute comfortable margin and five real later trains.

## Private access and single-train status

- [x] Separate current-run reports from two-train risk. Require provider observation times and suppress stale delays.
- [x] Add a dedicated Windows live launcher. Keep the interactive key out of the inherited process environment.
- [x] Cover a single run, mismatched identifiers, service changes, missing observations and key rejection with synthetic tests.
- [x] Confirm authenticated train, station, schedule and alternative searches on Windows. Two live connections returned 503 on the previous launcher.
- [x] Configure Codex MCP read-only allowlist and confirm installed skills (18 December 2026).

## AWS connectivity and deployment preparation · 18 December 2026

- [x] Diagnose Windows Installer error 1601. The `msiserver` service was stopped; start it, verify the Amazon signature on `AWSCLIV2-User.msi`, and install AWS CLI 2.44.3 for the current user.
- [x] Update `Setup-AWS.ps1` to find the per-user AWS CLI and retry an installer once after trying to start `msiserver`. Validate the offline preflight and setup tests.
- [x] Configure the `railsaathi` profile for `ap-south-1` with JSON output and no stored keys.
- [x] Prepare Codex MCP: merge `aws-mcp` with the project-local `uvx.exe`, `railsaathi` proxy profile, read-only proxy flag and five-tool allowlist. Verify unsigned `initialize`, `tools/list`, catalog reachability and Codex-only skills.
- [x] Confirm public Free Plan service eligibility for Lambda, API Gateway, DynamoDB, EventBridge, Bedrock, SNS, CloudWatch, IAM, Systems Manager and Amplify. Confirm Nova Lite uses an APAC cross-Region profile in Mumbai.
- [x] Document the deployment readiness gaps, read-only commands and current blockers in `docs/aws-deployment.md`.
- [ ] Create approved SSM SecureStrings and SNS email subscription, choose an approved in-Region Bedrock model, and deploy only after explicit approval.

## Live provider verification · 18 December 2026

- [x] Verify authenticated RailRadar station search, train search, schedule details and the Howrah station board with the owner-supplied key in process memory only. The key was not written to the project or environment files.
- [x] Verify genuine running-train status: train 13072, origin 2026-12-18, was running at 23:20 IST with an observed delay and a current observation timestamp.
- [x] Read RailRadar quota headers: 500 requests per month and 30 per minute, with 475 monthly requests remaining at the check. No HTTP 401 or 429 occurred.
- [x] Diagnose the HTTP 503 on two-train tracking: 12074 and 12023 on 19 December 2026 had not started near midnight IST. The station board marked them not-started and supplied no interchange estimate. The adapter returned 503 with reason `inbound` and the UI asked the passenger to retry when running or enter delays manually. No delay was invented.
- [x] Confirm RailRadar timetable matching for 12074 and 12023 returns the Howrah connection with 85 scheduled minutes.
- [x] Update README and docs/data-sources.md to record the verified authenticated lookups, the pending two-train observation and the HTTP 503 reason behavior.
- [x] Verify a complete two-train live observation while both runs are active: 12616 and 12622 at Vijayawada (BZA) on 19 December 2026. Local HTTP returned Comfortable with +131 to +139 minute margins, fresh estimates and five real later trains. The monitoring worker recorded the live history without a duplicate SNS message. Found and fixed a predicted-departure adapter check, with a regression test; 56 backend tests pass.
- [x] Save the RailRadar key in Windows Credential Manager for this Windows user and verify the live adapter through the API handler on 19 December 2026: planner flag true, train search, station search, timetable connection 12074 to 12023 via HWH, and single-run status for 12023 (running, origin 2026-12-19, delay 24 min, age 0).

## Hackathon readiness · 19 December 2026

- [x] Reconfirm AWS CLI 2.44.3 runs from the per-user install and the `railsaathi` profile has no stored keys; error 1601 was resolved earlier by starting `msiserver`.
- [x] Confirm read-only Codex MCP entry with five allowed tools and the nine installed AWS skills.
- [x] Verify genuine live two-train risk over real local HTTP, monitoring worker and real later-train alternatives. Fix the predicted-departure adapter defect and add a regression test.
- [x] Pass 56 backend tests, 13 setup tests, frontend lint, type check and production export, SAM lint and build, and the seven-event staged smoke test.
- [x] Update README, data sources, testing, security, AI disclosure, architecture diagram, submission description, demo script and the AWS deployment plan with an exact cost estimate for approval in docs/aws-deployment.md.
- [x] Push the verified commit to GitHub main (`d19593d`).

## Additional checks on 19 December 2026

- [x] Add accessible names and pressed state to icon-only header and dialog controls; re-run frontend lint, strict TypeScript and static production build.
- [x] Re-run 56 backend tests, 13 setup tests, SAM staging and the seven-event staged smoke sequence locally without AWS access.
- [x] Use project-local Playwright and Chromium. Update the language selectors for the new accessible names and verify desktop, 360px and provider browser flows.

## Windows graphical sign-in and live checks

- [x] Reconcile local sources with the verified main revision, checking content hashes.
- [x] Replace terminal entry with a native masked form, authenticated verification and per-user Windows credential storage.
- [x] Check restart, credential changes, failures, browser launch and offline mode without real keys in tests.
- [x] Recorded in the 19 December verification above. Repeat on a fresh run after key rotation.


## Read-only connection follow-up

- [x] Verify the installed AWS CLI, SAM CLI, uvx and nine installed skills. Check the public toolkit catalog and unsigned MCP endpoint, including the five approved tools.
- [x] Add a browser sign-in launcher with isolated profile selection and identity checks. Test rejection of root, ambient access keys and account changes with fixtures.
- [x] Verify unsigned local MCP proxy initialization and tool discovery using the installed proxy with an isolated, credential-free Mumbai profile and a project-local socksio dependency for the managed runner. The five allowed tools were available. The direct public availability query returned all seven Mumbai resource types.
- [x] Verify GitHub revision 8de51b2 with 56 backend and 23 setup tests, both Chromium suites, dependency audit and Docker SAM invocation. The managed local run skipped one Windows Credential Manager test. The Windows runner passed all 23 checks.

## Final local AWS template repair · 20 December 2026

- [x] Remove reserved Lambda concurrency from both source functions and verify the source template has no `ReservedConcurrentExecutions` entries.
- [x] Fix the AWS readiness inventory syntax and derive dedicated concurrency from `infrastructure/template.yaml` instead of a hardcoded reservation requirement.
- [x] Clean staged runtime files, rebuild final SAM artifacts and run syntax, SAM lint/build, backend, setup, frontend, smoke and browser verification.
- [x] Complete a read-only AWS inventory with the temporary non-root `railsaathi` profile; do not deploy or change IAM permissions.
- [x] Inspect the SAM-transformed template and add an explicit SchedulerRole for the `ScheduleV2` event.
- [x] Replace optional in-stack role creation with exact administrator-provisioned Application, Monitor, Scheduler and CloudFormation roles. Require fixed role ARNs in the SAM parameters and keep permission boundaries outside developer control.

## Final least-privilege deployment preparation · 20 December 2026

- [x] Remove deployment-identity IAM role creation and policy mutation. Prepare service-specific trust documents, bounded runtime permissions, and a separate CloudFormation execution policy/boundary.
- [x] Prepare distinct deployment, artifact-upload, change-set-execution, rollback/cleanup, cloud-testing and administrator-only artifact-cleanup IAM policy JSON files.
- [x] Restrict the artifact policy to the dedicated encrypted bucket and project prefix; separate bucket-location reads from prefix-constrained listing and omit ACL/encryption-header conditions.
- [x] Replace the unsupported SAM change-set option with explicit `sam package` and named CloudFormation change-set commands. Keep package upload and execution gated on separate explicit approval.
- [x] Validate all IAM JSON documents and compact sizes against the 6,144-character customer-managed policy limit. Confirm SAM lint/build, setup tests and offline translation of 14 resources (12 unconditional; two hosting resources conditional).
- [x] Update `docs/aws-deployment.md` with administrator-only role/bucket setup, policy attachments, exact package/change-set commands, regional wildcards, costs, Free Plan eligibility, credit expiry, and rollback/cleanup.
- [x] Preserve the existing dirty worktree. No IAM policy, S3 bucket, artifact, change set, AWS resource, commit or push was created.

## Final Fog Mode checks · 19 December 2026

- [x] [GitHub Actions](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50512477443) passed on b2bee49. The Windows runner completed all 29 setup and desktop checks. The SAM job reproduced the seven results in the recording.

- [x] Remove stale times from active transfer advice, alerts and new monitor history. Show the first feasible departure with ticket checks. Test loss, conflict and recovery.
- [x] Lock local API requests to the bound port, loopback host and matching browser origin. Test malformed requests, headers and valid same-origin calls.
- [x] Check 58 backend tests, 28 local setup checks plus one environment skip, production build, lint, strict types, dependency audits, browser suites, 10 automated accessibility states and weather cache reuse.
- [x] Verify the seven-event staged sequence. Check the Docker SAM evidence in GitHub Actions. Separate those checks from hosted services.
- [x] Prepare the captioned local guide cut, [shot list](docs/demo.md), [submission copy](docs/submission.md), [architecture diagram](docs/architecture.svg) and AI attribution.
- [x] Entrant reports YouTube upload and student verification complete.
- [ ] Check the video signed out and submit the hackathon form manually; do not submit on the entrant's behalf.
- [ ] After owner confirmation only, resume temporary non-root verification and read-only checks. Keep grants, costs and any deployment subject to explicit approval.

## AWS Mumbai backend deployment · 20 December 2026

- [x] Owner approved and provisioned the bounded IAM roles, policies and artifact bucket. Created the named change set from the existing uploaded artifact and executed it in the AWS Console because the developer role lacks `ExecuteChangeSet`, `DescribeChangeSet` and `DeleteChangeSet`.
- [x] Confirm stack `railsaathi-demo` is `CREATE_COMPLETE` in `ap-south-1` with 12 unconditional resources; monitor disabled, Bedrock/SSM/Amplify not enabled.
- [x] Verify signed `GET /api/health` (`200`, `railConfigured: false`), signed `POST /api/simulate` (`200`, `High risk`, margin `-15`), and unsigned denial (`403`).
- [x] Diagnose the earlier `500`: the SAM AWS_IAM integration uses caller credentials (`arn:aws:iam::*:user/*`), so the signing identity also needs `lambda:InvokeFunction` on the Application function. The owner added the temporary inline policy `Railsaathi-CloudTesting-Invoke`; updated `infrastructure/policies/cloud-testing.json` to record the permission.
- [x] Re-run local checks after the deployment/documentation changes: 58 backend tests, 23 setup tests, frontend lint, strict type checking and static build.
- [x] Update README and `docs/aws-deployment.md` with the backend deployment record, IAM requirement, temporary IAM cleanup steps and remaining hosting/live-provider limits.
- [x] At this checkpoint the public frontend deployment was blocked; resolved by the restricted relay and public Worker recorded below.
- [x] At this checkpoint the hosted railway provider was not configured; later enabled with owner approval and verified below.

## Public frontend deployment · 20 December 2026

- [x] Create separate CloudFormation stack `railsaathi-public-relay` with a minimal Lambda relay role, Python 3.12 relay Lambda and public Function URL in `ap-south-1`; no permanent keys, no Free Plan upgrade.
- [x] Relay signs requests to the IAM API with its role credentials; it allows only stateless GET/POST planning routes, caps bodies at 16 KiB, blocks `/api/journeys*` and `/api/alerts*`, and returns `404` for blocked paths.
- [x] Original public static export deployed on Freebuff Sites (`railsaathi-ai-r5nvhb`) with a server-side Worker proxy `/api/*` to the relay. The current production URL is the Cloudflare Worker listed in Final hackathon preparation below.
- [x] Publish and test the public site at `https://railsaathi-ai-r5nvhb.freebuff.site`: homepage `200`, `/api/health` `200` with `railConfigured: false`, `/api/simulate` `200` `High risk` `-15`, `/api/journeys/abc` `404`. Chromium at 1440px and 360px showed `Comfortable`, metrics `165 / 30 / +135 min`, zero page errors and no mobile overflow.
- [x] Update README, deployment documentation and this checklist; push the verified changes to GitHub main.
- [x] Enable live RailRadar on the hosted Application Lambda with owner authorization: set `RAIL_PROVIDER=railradar` and add the server-side `RAILRADAR_API_KEY` environment variable through the AWS Console; Lambda encrypts environment variables at rest. No frontend, Worker or browser secret is present.
- [x] Verify live data through the public site: `/api/health` `200` `railConfigured: true`, `/api/planner` `railradar: true`, station search `TATA`, train search `12301` Rajdhani, and train status `12301` live `running` with delay `2` min.
- [x] Update README, deployment record and this checklist with the hosted live-provider configuration and verification.

## Ask Saathi integration — 20 December 2026

- [x] Reviewed both branch commits and passed 59 original backend tests. Added bilingual transfer guidance, a Mumbai-only model allowlist and scoped IAM policy changes.
- [x] Verified 60 backend tests including mocked Converse success and failure, 23 setup tests, frontend lint, strict checks and static export. Public health confirmed RailRadar configured. Local browser acceptance encountered Windows socket error 10013. Check CI separately.
- [x] CI run 50590731268 passed. Applied owner-approved, model-scoped IAM permissions using the explicit IAM-only exception. Removed temporary Lambda read/update access after deploying release 2da0610 through the developer console.
- [x] Confirmed six other environment variables unchanged and public railConfigured true. Verified public English and Hindi rules fallback for HWH.
- [ ] Resolve AWS ValidationException (Operation not allowed) with AWS Support, then verify fresh public Bedrock answers in both languages.

## Submission navigation · 20 December 2026

- [x] Added a bilingual return button, browser history handling and navigation regression tests. Local frontend lint, type check, export and 60 backend tests passed. Codex assisted with navigation, tests and submission documentation.

## Train suggestions
- [x] Added two-character train autocomplete to both RailRadar train fields with a 350 ms delay, a shared one-minute cache and keyboard selection. Codex assisted with the UI and provider fixture tests. Local lint, type checking, export and 60 backend tests passed.

## Submission video
- [x] Exported and decoded the 2:45.20 Full HD submission cut with 49 caption cues. Codex used the local project video, AI narration, illustrated search, Ask Saathi and navigation examples, and a dated RailRadar capture. No live model inference is claimed.

## Final hackathon preparation · 20 December 2026

- [x] Fast-forwarded local `main` to fetched `origin/main` without overwriting local work; retained the independent local preview and task notes.
- [x] Confirmed Google's current terms and the free tier for `gemini-3.1-flash-lite`. Kept Gemini in a masked, consent-gated local developer preview; only a computed risk class and fixed actions leave the device. Public passenger inference remains disabled because free-tier data may be reviewed/used to improve products and the terms do not allow consumer use.
- [x] Preserve deterministic risk, local English/Hindi/Hinglish phrasing, rules fallback, 4-second timeout and session request limits. No live Gemini call or key activation was performed.
- [x] Update README, production architecture, deployment status, submission copy and AI disclosure with the current Cloudflare URL, YouTube demo and verified feature status.
- [x] Verify the live Worker homepage, health/planner APIs, RailRadar station/train search, −15-minute simulated risk, public Ask Saathi rules response, 360 px mobile overflow and Escape keyboard close.
- [x] Pass 62 backend tests, frontend lint, strict TypeScript check and static production build. No production frontend or infrastructure change required; the already-live Worker was not redeployed.
- [ ] Owner to verify signed-out YouTube access and submit the hackathon form before deadline.
