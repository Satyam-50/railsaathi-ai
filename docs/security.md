# Security review · 17 December 2026

## Scope and findings

The review covered the files selected for publication, dependency manifest and lock, local server, provider boundaries, AWS permissions, data retention and the CI workflow. Pattern checks found no embedded credentials in the reviewed source. They are not a proof that every possible secret is absent.

The first Windows install reported 15 npm findings, including two critical. The review removed unrelated workspace entries, updated Next.js and its ESLint configuration to 16.5.3, and refreshed affected transitive versions. The [clean lockfile audit](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50093180032/job/154444595124) reported zero findings for both production and full dependencies. Rerun the audit regularly. Advisory data changes over time.

## Controls

- The CI token has read-only repository access. The jobs run tests and SAM locally, without cloud credentials or deployment. Unit and browser checks do not require passenger data.
- Local HTTP binds to loopback only. POST requests require JSON, body size is capped, directory listings are disabled, and local request logs omit the request path. Private journey IDs must never appear in screenshots or shared logs.
- The railway adapter takes its endpoint only from server configuration. It requires HTTPS, refuses redirects and embedded credentials, validates timestamps and delays, and rejects older observations. User input cannot set an outbound URL. An owner bearer token protects the monitor registration endpoint.
- The API Lambda can read and write journey records. The monitor can scan and write records and publish to the owner topic. Bedrock permissions are conditional on a configured model. Never put secrets in frontend environment variables, SAM source, CLI history or saved deployment parameters.
- Explicit exclusions cover .env files, private keys, local databases, node_modules, build output, deployment staging, logs and generated video. README images are sanitized simulation screenshots.

## Remaining risks before public hosting

The public repository contains a prototype. Keep any deployed backend private pending review. The local server is a development tool. Journey links are bearer capabilities, browser storage is device-local and unencrypted, and opening a bookmark can reveal trip information to other users of that browser. Do not enter passenger names, PNRs or identity documents. Expired records are rejected on read. Physical TTL cleanup can occur later.

Before production use, introduce user authorization for journey access and notifications, individual subscription consent, cost and request quotas, secret rotation, access-log redaction, retention and deletion controls, and monitoring of provider failures. Use a managed secret store for production. Validate external service terms and accessibility claims independently. The scheduled demo's read-modify-write path is not transactional and a retry can duplicate email after an interrupted publish. No penetration testing, paid service or external passenger data was used.
