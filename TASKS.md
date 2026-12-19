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
- [ ] Finish AWS CLI v2 installation on Windows. Both signed AWS installer attempts returned Windows Installer error 1601. Docker is needed for local containers.
- [ ] Confirm AWS experience for the railsaathi profile, complete temporary non-root login, verify STS, approved MCP setup, skills and project guidance. No IAM grants, plan changes or deployments.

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
- [ ] Test an authorized live railway provider. The desktop owner enters a current key at the private prompt. Never use a screenshot.
- [ ] With separate approval, verify hosted AWS, actual SNS email, Bedrock and Amplify. Local SAM is not a hosted deployment.
- [ ] Physical phone and screen-reader validation, Lighthouse and final narrated submission with genuine AWS evidence.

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
- [ ] Complete browser AWS sign-in with an existing non-root identity, verify STS and account-level permissions, quotas and credits.

## AWS connectivity and deployment preparation · 18 December 2026

- [x] Diagnose Windows Installer error 1601. The `msiserver` service was stopped; start it, verify the Amazon signature on `AWSCLIV2-User.msi`, and install AWS CLI 2.44.3 for the current user.
- [x] Update `Setup-AWS.ps1` to find the per-user AWS CLI and retry an installer once after trying to start `msiserver`. Validate the offline preflight and setup tests.
- [x] Configure the `railsaathi` profile for `ap-south-1` with JSON output and no stored keys.
- [x] Reject the root sign-in: confirm with one read-only STS query, log out, and remove the cached `login_session` metadata.
- [x] Prepare Codex MCP: merge `aws-mcp` with the project-local `uvx.exe`, `railsaathi` proxy profile, read-only proxy flag and five-tool allowlist. Verify unsigned `initialize`, `tools/list`, catalog reachability and Codex-only skills.
- [x] Confirm public Free Plan service eligibility for Lambda, API Gateway, DynamoDB, EventBridge, Bedrock, SNS, CloudWatch, IAM, Systems Manager and Amplify. Confirm Nova Lite uses an APAC cross-Region profile in Mumbai.
- [x] Document the deployment readiness gaps, read-only commands and current blockers in `docs/aws-deployment.md`.
- [ ] Complete browser sign-in with an existing non-root, least-privilege AWS identity. The first attempt returned root and was rejected.
- [ ] Verify STS, Bedrock model availability, service quotas and account credit or Free Plan status in `ap-south-1` with the non-root session.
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
- [ ] Rotate the key that was shared in chat, then enter the new key through the masked live launcher if the saved key should be replaced.

## Hackathon readiness · 19 December 2026

- [x] Reconfirm AWS CLI 2.44.3 runs from the per-user install and the `railsaathi` profile has no stored keys; error 1601 was resolved earlier by starting `msiserver`.
- [x] Confirm read-only Codex MCP entry with five allowed tools and the nine installed AWS skills.
- [x] Verify genuine live two-train risk over real local HTTP, monitoring worker and real later-train alternatives. Fix the predicted-departure adapter defect and add a regression test.
- [x] Pass 56 backend tests, 13 setup tests, frontend lint, type check and production export, SAM lint and build, and the seven-event staged smoke test.
- [x] Update README, data sources, testing, security, AI disclosure, architecture diagram, submission description, demo script and the AWS deployment plan with an exact cost estimate for approval in docs/aws-deployment.md.
- [ ] Complete the non-root AWS browser sign-in, then verify STS, Mumbai region, Bedrock model availability, quotas, Free Plan service eligibility and credits read-only. No deployment before explicit approval.
- [ ] Push the verified commit to GitHub main (waiting for GitHub credential prompt if needed).
- [ ] Rotate the RailRadar key shared in chat and save the replacement through the masked live launcher.

## Windows graphical sign-in and live checks

- [x] Reconcile local sources with the verified main revision, checking content hashes.
- [ ] Replace terminal entry with a native masked form, authenticated verification and per-user Windows credential storage.
- [ ] Check restart, credential changes, failures, browser launch and offline mode without real keys in tests.
- [ ] Check genuine running observations and transfer status independently after private sign-in.
