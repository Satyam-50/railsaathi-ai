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
- [ ] Compare two actual running trains with an authorized RailRadar account. The user supplies the key privately on their own machine.

## Private access and single-train status

- [x] Separate current-run reports from two-train risk. Require provider observation times and suppress stale delays.
- [x] Add a dedicated Windows live launcher. Keep the interactive key out of the inherited process environment.
- [x] Cover a single run, mismatched identifiers, service changes, missing observations and key rejection with synthetic tests.
- [ ] Confirm the actual key and current running observations on the owner's desktop.
- [ ] Complete browser AWS sign-in with existing permissions, verify STS, configure Codex MCP and confirm installed skills.
