# Security review · 18 December 2026

## Local request review · 19 December 2026

The local API now requires exactly one loopback Host on the bound port. When sent, the browser Origin must match that host and port. Same-site requests from other origins and cross-site requests are rejected. The browser suite confirms real HTTP 403 responses for foreign hosts, null and mismatched origins and inappropriate Fetch Metadata headers. It also checks normal same-origin access and the frame restriction. Unit tests cover absent and duplicate Host headers. The server also blocks framing, object embeds and changes to the base URL.

Loopback filtering does not authenticate local software. Use the app on a trusted computer and never expose this development server on a public interface. The dependency and source checks are scoped tests, not a penetration test.

## Scope and findings

The review covered the files selected for publication, dependency manifest and lock, local server, provider boundaries, AWS permissions, data retention and the CI workflow. Pattern checks found no embedded credentials in the reviewed source. They are not a proof that every possible secret is absent. The RailRadar key entered by the owner is stored only in Windows Credential Manager for that Windows user and is read into server memory by the live launcher. It is not written to project files, environment variables, build output or the browser.

The first Windows install reported 15 npm findings, including two critical. The review removed unrelated workspace entries, updated Next.js and its ESLint configuration to 16.5.3, and refreshed affected transitive versions. The [clean lockfile audit](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50093180032/job/154444595124) reported zero findings for both production and full dependencies. Rerun the audit regularly. Advisory data changes over time.

## Controls

- The CI token has read-only repository access. The jobs run tests and SAM locally, without cloud credentials or deployment. Unit and browser checks do not require passenger data.
- Local HTTP binds to loopback only. POST requests require JSON, body size is capped, directory listings are disabled, and local request logs omit the request path. Private journey IDs must never appear in screenshots or shared logs.
- The railway adapter takes its endpoint only from server configuration. It requires HTTPS, refuses redirects and embedded credentials, validates timestamps and delays, and rejects older observations. User input cannot set an outbound URL. An owner bearer token protects the monitor registration endpoint.
- The API Lambda can read and write journey records. The monitor can scan and write records and publish to the owner topic. Bedrock permissions are conditional on a configured model. Never put secrets in frontend environment variables, SAM source, CLI history or saved deployment parameters.
- Explicit exclusions cover .env files, private keys, local databases, node_modules, build output, deployment staging, logs and generated video. README images are sanitized simulation screenshots.
- Hosted GET and POST use IAM signing. The template does not grant any user invocation rights. Throttles and concurrency limit load without guaranteeing a spend ceiling. Monitoring defaults off. Lambda roles have separate seven-day log groups, conditional SSM access to specific parameters and no blanket service privileges.
- Setup requires a temporary browser identity, checks the configured profile and STS principal, and limits the generated MCP entry to documentation, skills and region queries. Inspect the actual settings before restarting the client. No AWS identity was authenticated during this review; the earlier root sign-in was rejected and signed out. AWS CLI 2.44.3 is installed for the current user, the `railsaathi` profile has no stored keys, and MCP is configured read-only pending a non-root sign-in.

## Remaining risks before public hosting

The public repository contains a prototype. Keep any deployed backend private pending review. The local server is a development tool. Journey links are bearer capabilities, browser storage is device-local and unencrypted, and opening a bookmark can reveal trip information to other users of that browser. Do not enter passenger names, PNRs or identity documents. Expired records are rejected on read. Physical TTL cleanup can occur later.

Before production use, introduce user authorization for journey access and notifications, individual subscription consent, cost and request quotas, secret rotation, access-log redaction, retention and deletion controls, and monitoring of provider failures. Use a managed secret store for production. Validate external service terms and accessibility claims independently. The worker conditionally claims a change before SNS publication. This blocks stale writers, but a crash can lose a notification and SNS may redeliver. A durable outbox and recipient-side deduplication remain future work. No penetration testing, paid service or external passenger data was used.
