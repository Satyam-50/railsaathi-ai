# RailSaathi on AWS Mumbai

**Decision on 19 December 2026 — keep the demo local until approval.** No stack, IAM grant, hosting, model invocation or plan change is approved. The project owner reports a Free Plan with $100 in credits. The current balance, expiry, service eligibility and account identity have not been checked. This document sets out the proposed deployment and the exact approval request below.

## Local Windows setup

The app and toolkit have separate launch paths. Double-click **Start-RailSaathi.cmd** for the app. The simulator and the manual planner work without AWS. Keep the window open. Weather and remote railway lookups need internet. The launcher's simulation check never calls Open-Meteo, AWS or a railway provider.

For optional AWS tools use 64-bit PowerShell in the project folder. The preflight also looks for existing tools under the ignored .aws-toolkit/Scripts folder for this session. Prefer system installs where available. Run each step separately.

| Command | Effect |
|---|---|
| `.\Setup-AWS.ps1` | Checks for commands locally. No network calls or configuration writes. |
| `.\Setup-AWS.ps1 -Install` | Prompts before installing missing tools. Tests the AWS download host, uses WinGet for uv and verifies Amazon signatures before running either MSI. No AWS sign-in. |
| `.\Setup-AWS.ps1 -Configure` | Interactive profile setup, browser sign-in, read-only STS check, toolkit wizard, MCP profile configuration, catalog check and a reviewed project guidance block. Requires user input and network access. |

The installation path uses the [AWS CLI v2 current-user MSI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), [AWS SAM CLI Windows MSI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html) and [Astral's WinGet package](https://docs.astral.sh/uv/getting-started/installation/). If WinGet is unavailable, an installer needs administrator help or a signature fails, stop and use the vendor instructions. Never disable signature checks, firewall or execution policy. Reopen PowerShell after a PATH change. Docker is needed only to run SAM containers. Python 3.11+ provides TOML support. For Python 3.10 use a current pip with vendored tomli or install tomli in a virtual environment.

### This Windows workspace

The managed desktop could not launch WinGet. Both official MSI downloads passed the Amazon signature gate, then Windows Installer returned 1601. Do not weaken Windows Installer policies. Retry from a normal, interactive PowerShell session in the project folder. If error 1601 persists, use the system administrator's supported installation process.

The local .aws-toolkit virtual environment is ignored by Git. The official PyPI distributions supplied uv and uvx 0.14.0 and AWS SAM CLI 1.175.0. Local SAM lint and build passed. Docker runs in CI. After the Windows Installer service was started, the per-user AWS CLI v2 installed normally (see the connectivity check below). In this folder only, prepend its trusted Scripts directory for the current session before running preflight. Use a globally available installation of uvx for a Codex client launched separately from that shell.

```powershell
if (Test-Path .\.aws-toolkit\Scripts\uvx.exe) {
    $env:Path = "$PWD\.aws-toolkit\Scripts;$env:Path"
}
.\Setup-AWS.ps1
.\Setup-AWS.ps1 -Install
```

If this folder moves, use the standard installers. Virtual environments are machine-specific. If a new session is needed, reopen PowerShell, restore the optional path line, then run `.\Setup-AWS.ps1 -Configure` only when the existing limited identity is ready. Answer the AWS experience question locally. Stop at any request to grant permissions or change the plan.

### Connectivity check · 18 December 2026

- **AWS CLI fixed.** The Windows Installer service (`msiserver`) was stopped, so `msiexec` returned error 1601 even though the signed installers were valid. Starting that service allowed the official per-user `AWSCLIV2-User.msi` to install after its Amazon signature check passed. AWS CLI **2.44.3** is now at `%LOCALAPPDATA%\Programs\Amazon\AWSCLIV2\aws.exe`. `Setup-AWS.ps1` now finds that per-user path and retries an installer once after trying to start `msiserver`. This needed no administrator change to Windows Installer policy.
- **Profile prepared, but sign-in returned root.** The `railsaathi` profile is set to `ap-south-1` and JSON output with no stored keys. The browser sign-in completed, and the CLI reported that the profile received **root** credentials. The project rules require a non-root identity, so one read-only STS caller-identity query classified the session as root, then `aws logout --profile railsaathi` removed the cached login and the `login_session` line was cleared. No account data from that session was used. Account-level STS, Bedrock listing, quotas and Free Plan eligibility remain **unchecked** until an existing non-root identity signs in.
- **MCP and toolkit prepared.** The `aws-mcp` server was merged into `%USERPROFILE%\.codex\config.toml` without changing the existing `node_repl` entry. It uses the project-local `uvx.exe`, the `railsaathi` proxy profile and the read-only proxy flag. Only these tools are allowed: `aws___search_documentation`, `aws___read_documentation`, `aws___retrieve_skill`, `aws___list_regions`, `aws___get_regional_availability`. The MCP proxy completed an unsigned `initialize` and `tools/list` handshake to `us-east-1`, and the toolkit catalog was reachable unsigned. Skills installed for Codex only: `amazon-bedrock`, `amazon-dynamodb`, `amazon-eventbridge-event-bus`, `aws-billing-and-cost-management`, `aws-cloudformation`, `aws-security`, `aws-serverless`, `connecting-lambda-to-api-gateway`, `connecting-lambda-to-dynamodb`.
- **Status on 19 December 2026.** AWS CLI 2.44.3 runs from the per-user install. The `railsaathi` profile still has no stored keys. The browser sign-in flow was started again and was waiting for a non-root owner session at the time of this check; STS and account verification did not run. MCP remains configured read-only with the five-tool allowlist. The owner still needs to finish browser sign-in with a non-root identity and then run the read-only checks below.
- **Free Plan and Bedrock facts from public documentation.** The [new AWS experience service list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) includes API Gateway, Bedrock, CloudWatch Logs, DynamoDB, EventBridge, IAM, Lambda, SNS, Systems Manager and Amplify for the Free Tier, and excludes multi-Region and cross-Region features. The [Nova Lite model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html) shows in-Region inference in `us-east-1` but only APAC cross-Region inference profiles for Mumbai, so Nova Lite would route outside `ap-south-1`. The template currently grants `bedrock:InvokeModel` only for an in-Region foundation-model ARN when `Model` is set. Leave `Model` blank (rules-only advice) until a non-root session confirms an in-Region on-demand model with `aws bedrock list-foundation-models --region ap-south-1 --profile railsaathi`. The account's credit balance, expiry and service eligibility were not queried and are not confirmed.
- **Read-only checks for the next session.** Never paste the output into chat or commit it.

```powershell
aws sts get-caller-identity --profile railsaathi --region ap-south-1 --query "length(Arn)" --output text
aws bedrock list-foundation-models --profile railsaathi --region ap-south-1 --query "length(modelSummaries)" --output text
aws bedrock list-inference-profiles --profile railsaathi --region ap-south-1 --query "length(inferenceProfileSummaries)" --output text
aws agent-toolkit list-available-skills --region us-east-1 --profile railsaathi --query "length(skills)" --output text
```

  The identity command must return an ARN that does not end in `:root`. Sign out of any root session before continuing. `python -m unittest tests.test_setup` reruns the offline toolkit checks, and `sam validate --lint`, `sam build` and the staged smoke test cover the template.

## Sign-in and Codex

1. Follow the [AWS setup guide](https://raw.githubusercontent.com/aws/agent-toolkit-for-aws/refs/heads/main/setup-instructions/setup.md). The helper selects the dedicated `railsaathi` profile. It checks for incompatible local credentials before login. Confirm whether social signup and project creation were used. For that experience, verify **AWS Settings → View all projects → Overview → Additional Info → Region** shows Mumbai before proceeding.
2. Sign in only through the official browser prompt with an existing non-root identity limited to the task. Decline new grants and upgrades. If the only option is root, cancel. Do not supply access keys, paste login codes into chat or share CLI output. The helper rejects ambient key variables and conflicting credential profiles. It never runs IAM commands. The owner must review the available identity's permissions. STS proves identity, not least privilege.
3. `aws login` uses temporary credentials. The [CLI guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html) gives a session maximum of 12 hours. The toolkit guide also describes renewal for up to 90 days without browser reauthentication. Follow the actual expiry and repeat browser login when prompted. Sign out with `aws logout --profile railsaathi` using the chosen name.
4. The interactive wizard targets Codex only. Select Codex, the AWS MCP connection and the default skills. Keep auto-updates off for review. The helper omits `--yes` because the [CLI reference](https://docs.aws.amazon.com/cli/latest/reference/configure/agent-toolkit.html) says it accepts all detected agents and automatic updates. Use **us-east-1** only for toolkit control and the AWS MCP endpoint. Workloads and identity verification stay in **ap-south-1**.
5. The helper adds the chosen profile through `AWS_MCP_PROXY_PROFILES` in the newly generated Codex TOML. Other servers and the generated command, arguments and timeout stay intact. The project also limits enabled tools to documentation, skill lookup and region information. It preserves an existing narrower list and stops on incompatible settings. Review its proposed AWS guidance before appending to AGENTS.md. The project guardrails always prevail. If the wizard cannot detect Codex, use the [AWS Core plugin](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/) or the manual reference below. Do not create duplicate registrations.
6. Restart Codex. Check the installed skills list for serverless, infrastructure as code, cost review, security and DynamoDB. Test only documentation search and regional availability. A remote catalog count alone cannot establish an installed skill or working MCP connection. Never run scripts, workload calls or access changes to prove connectivity. For another identity later, use its own browser login and review the space-separated profile list before restarting Codex.

### Partial setup and recovery

If an existing aws-mcp entry or environment is found, the helper stops for reconciliation. It can leave earlier successful steps in place. Inspect the existing local configuration privately, retain unrelated settings and merge only missing fields into that entry. Do not delete your config. For Codex, place `AWS_MCP_PROXY_PROFILES`, `AWS_REGION` and `AWS_DEFAULT_REGION` in its server environment. The sample [Codex TOML](../infrastructure/codex-aws.example.toml) is inactive. It shows an allowlist for documentation, regional information and skills only. Check the allowlist under the server heading before any authenticated MCP session. It restricts the client and cannot replace IAM. The sample's `--skip-auth` permits unsigned documentation access when credentials are absent. Available credentials can still be used by the proxy. Keep AWS CLI, MCP and login files outside this repository.

For a partial installation, use these independent checks with the actual named profile. Do not paste the results into chat. They avoid printing account identifiers.

```powershell
aws sts get-caller-identity --region ap-south-1 --profile railsaathi --query "length(Arn)" --output text
aws agent-toolkit list-available-skills --region us-east-1 --profile railsaathi --query "skills[].name"
```

If a check fails, see [AWS troubleshooting](https://raw.githubusercontent.com/aws/agent-toolkit-for-aws/refs/heads/main/setup-instructions/setup-troubleshooting.md). Stop at any permission request and review the exact action, resource and duration with the owner.

## Mumbai deployment design

The [template](../infrastructure/template.yaml) describes proposed resources. The [local SAM rehearsal](demo.md) requires no AWS identity. A passing container test covers code and response shape. It cannot prove IAM enforcement or regional account eligibility.

| Component | Controls in source | Test after separate approval |
|---|---|---|
| Regional REST API | AWS_IAM on GET and POST below /api. Throttle 3 requests/s, burst 6. Data tracing off. JSON body capped at 16 KiB by the handler. | Deny unsigned calls. Check an approved SigV4 caller, invalid JSON, unexpected fields, oversize bodies and a small controlled throttle test. |
| API Lambda | Python 3.12, 256 MB, 20 s, concurrency 3. GetItem and PutItem on Journeys only. Optional Bedrock InvokeModel on one specified foundation model. | Verify reserved concurrency quota first. Leave Model blank. |
| Monitor Lambda | 256 MB, 55 s, concurrency 1. Scan and PutItem on Journeys and Publish on Alerts only. EventBridge Scheduler defaults to DISABLED. | Confirm zero scheduled invocations. Five-minute polling would add 8,640 scheduled starts in 30 days, before retries. |
| DynamoDB and SNS | On demand, 10 read and 5 write request units/s maximum. Application expiry after 24 h plus delayed physical TTL deletion. No email subscription created. | Use synthetic trips. Check expiry, conflicting writes, replay and recovery. Obtain consent before subscribing an owner mailbox. |
| Parameters and CloudWatch | Optional paths for existing SSM SecureStrings under /railsaathi/. GetParameter on those paths only. Each role writes to its own seven-day log group. | Review logs for sensitive material. Check decryption requirements separately for customer-managed KMS keys. |
| Amplify | No hosting unless SignedProxyOrigin is provided. Optional static app, manual demo branch, automatic builds off. | Requires a separately supplied authenticated server-side relay with scoped execute-api:Invoke and SigV4 signing. A plain Amplify rewrite cannot sign a request. |

The relay is outside this project. Keep the browser on same-origin /api. Never put IAM credentials, owner tokens or railway keys in the static export. The relay must authenticate users, enforce ownership and restrict routes, including blocking browser access to the owner subscription operation. Review cookies, CSRF, rate limits and POST forwarding before enabling it.

## Deployment plan for approval · 19 December 2026

This is the exact plan to approve. Nothing in this section has run yet.

### Preconditions (read-only, before any change)

1. Complete the browser sign-in with an existing non-root identity using `aws login --profile railsaathi --region ap-south-1`, then verify the caller ARN does not end in `:root`. Sign out of any root session.
2. Run the read-only checks in the connectivity section: STS, Bedrock model list, inference profiles and toolkit skill count. Also check service quotas (Lambda concurrent executions, API Gateway throttles), Free Plan service eligibility and the $100 credit balance and expiry in the AWS console. Record results without account identifiers in chat or commits.
3. Confirm the identity has permission to create CloudFormation stacks, IAM roles and policies, Lambda functions, an API Gateway REST API, a DynamoDB table, an SNS topic, EventBridge Scheduler schedules, CloudWatch log groups and an S3 artifact bucket. Do not grant new permissions; stop if approval is needed.

### Stack to deploy

Region `ap-south-1`, stack name `railsaathi-demo`, template `infrastructure/template.yaml` after `python infrastructure/stage.py` and `sam build`.

| Resource | Proposed setting | Monthly cost estimate |
|---|---|---|
| API Gateway REST API `Gateway` | Regional, AWS_IAM on GET and POST, throttle 3/s, burst 6, tracing off | $0.035 for 10,000 requests |
| Application Lambda `Application` | Python 3.12, 256 MB, 20 s timeout, 3 reserved executions | $0.010 for 10,000 short calls |
| Monitor Lambda `Monitor` | Python 3.12, 256 MB, 55 s timeout, 1 reserved execution; schedule DISABLED | $0 with the schedule disabled |
| DynamoDB `Journeys` | On-demand, max 10 read and 5 write units/s, TTL on `expires` | $0.002 for 10,000 reads and 1,000 writes |
| SNS topic `Alerts` | No email subscription until approved separately | $0 (no email delivery) |
| CloudWatch log groups | Two groups with seven-day retention | $0.05 for 0.1 GB |
| Amplify hosting `Hosting` and `DemoBranch` | Omitted unless `SignedProxyOrigin` is supplied; the relay is outside this project | $0.25 if enabled |
| Bedrock | `Model` left blank; no model invocation | $0 |
| S3 SAM artifacts | Small staged package, lifecycle not set yet | About $0.01 or less |

**Estimated monthly total:** about **$0.10** for the private API without hosting, or about **$0.35** with Amplify, before Free Plan allowances, credits and tax. This assumes the monitor schedule stays disabled, 10,000 test requests per month, small logs and no Bedrock calls. It is not a cap. The $100 credit balance and eligibility are not confirmed. The existing illustrative table below has the rate sources and assumptions.

### Approval request

Approve or reject each step separately:

1. **Artifact upload:** `sam deploy --guided` creates an S3 bucket or reuses one for the staged Lambda package.
2. **Stack creation:** `sam deploy --guided --stack-name railsaathi-demo --region ap-south-1 --capabilities CAPABILITY_IAM --parameter-overrides RailProvider=railradar RailUrl='' RailParameter='' MonitorParameter='' MonitorState=DISABLED Model='' SignedProxyOrigin=''`. Keep monitoring disabled, hosting omitted and parameters empty for the first deploy. The RailRadar key is supplied later through an approved SSM SecureString parameter, never in a parameter value, chat or commit.
3. **Post-deploy verification:** signed request with the approved identity, health endpoint, five synthetic transfer cases, year rollover, IAM denial for unsigned calls, oversize body rejection and throttle check. No real passenger data.
4. **Optional later steps, each with separate approval:** create SSM SecureString `/railsaathi/railradar` and `/railsaathi/monitor`, confirm one SNS email subscription, enable the monitor schedule, choose an in-Region Bedrock model, enable Amplify with an authenticated SigV4 relay, and set a billing alarm.
5. **Teardown after the demo:** disable the schedule and remove the stack and test subscriptions with owner confirmation. Verify no pending schedule, subscription or billable storage remains.

Stop immediately if the plan requires an upgrade, creating permissions the identity lacks, IAM grants beyond stack roles, or spending above this estimate.

## Approval and rollout

1. Run the local rehearsal. Inspect the transformed roles, permissions, resources, dependency versions and artifact contents. Keep the prior passing commit, template, parameter **names** and web export for rollback.
2. With the owner, check the actual plan, expiry, [supported services](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html), quotas and current Mumbai rates. Agree on the spend threshold, alert recipients and teardown time. Stop if an upgrade is required.
3. Obtain explicit approval for permissions, costs, artifact uploads, change set creation and deployment. Review generated IAM and replacements before execution. No deployment command runs in setup or CI.
4. First test a time-limited backend with synthetic data in ap-south-1. Keep MonitorState DISABLED and RailParameter, MonitorParameter, Model and SignedProxyOrigin empty. Verify the signed health request, five transfer cases and year rollover. Review errors, latency and throttles.
5. Add integrations only under separate approvals. Use a licensed rail provider and an existing named parameter. For owner alerts add a different MonitorParameter, confirm the SNS destination, opt in a single test trip and review the expected polling volume before enabling the schedule. Test the authenticated relay before publishing frontend/out. Keep Bedrock optional.

## Rollback and cleanup

- On unexpected traffic, errors or cost, stop new test traffic and disable scheduling within the approved scope. Record the failed revision and check for in-flight retries. Do not loosen IAM to work around a failure.
- Allow CloudFormation rollback. If a completed change regresses, obtain approval for a change set using the last passing artifact and parameter names. Inspect replacements and preserve required records before execution. Restore the matching hosting artifact, then repeat the signed smoke tests.
- For teardown, confirm scope and backups with the owner. Disable monitoring and revoke test access. Remove approved test subscriptions and stack resources, including optional hosting. Review failed deletions, artifact buckets and object versions, residual log groups, alarms, relay resources and parameter ownership. Preserve unrelated, shared and externally managed resources. Verify no pending schedule, subscriptions or metered storage remain and revisit billing after reporting catches up.

## Illustrative 30-day estimate

Local RailSaathi costs **$0 in AWS usage**. For a future restricted demonstration, this example uses public USD rate examples before free allowances, credits or tax. Rates vary by region. Reprice in the [AWS Pricing Calculator](https://calculator.aws/) for Mumbai at approval time.

| Service | Example volume and rate | USD |
|---|---|---:|
| [API Gateway REST](https://aws.amazon.com/api-gateway/pricing/) | 10,000 requests at $3.50 per million | 0.0350 |
| [Lambda](https://aws.amazon.com/lambda/pricing/) | 10,000 × 0.25 GB × 0.2 s at $0.0000166667 per GB-second, plus $0.20 per million requests | 0.0103 |
| [DynamoDB](https://aws.amazon.com/dynamodb/pricing/on-demand/) | 10,000 read units and 1,000 write units at $0.125 and $0.625 per million | 0.0019 |
| [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) | 0.1 GB of logs at an assumed $0.50/GB | 0.0500 |
| [Amplify static hosting](https://aws.amazon.com/amplify/pricing/) | 10 standard build minutes at $0.01, 1 GB served at $0.15 and 0.1 GB-month at $0.023 | 0.2523 |
| **Illustrative subtotal** | **About $0.10 without Amplify, $0.35 with it** | **0.3495** |

The example assumes the monitor is disabled. It excludes artifact storage, retained data, extra transfer, the signing relay, authentication, secret storage, notifications, external providers, Bedrock and unexpected traffic. The subtotal is an estimate, never a cap or a guarantee of Free Plan eligibility. No balance or credits were queried.
