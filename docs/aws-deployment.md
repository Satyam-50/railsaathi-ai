# RailSaathi on AWS Mumbai

**Production status · 20 December 2026:** the AWS backend and Cloudflare Workers frontend are deployed. The local AWS SAM path remains a rehearsal and reuses the same Python handler. The records below document the current deployment and guarded setup. Pause any new account checks and sign-in until the account owner confirms readiness. Deployment, permission changes, spending and plan changes need separate explicit approval. Use no permanent keys and no root CLI session.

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

### Connectivity check

- The installed AWS CLI, SAM CLI, uvx, read-only Agent Toolkit configuration and offline identity guards have been checked. They do not prove access to a cloud account.
- The local check uses [SAM CLI in Docker](demo.md#reproduce-the-aws-portion). The desktop app does not need an AWS profile. Keep real credentials out of CI.

- **Verified 20 December 2026 read-only AWS facts.** The [new AWS experience service list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) includes API Gateway, CloudFormation, CloudWatch Logs, DynamoDB, EventBridge, IAM, Lambda, S3 and SNS for the Free Tier. A successful non-root session confirmed **FREE / ACTIVE**, **USD 100.00** in remaining credits, **10** regional Lambda concurrent executions and **10** unreserved executions. It also listed 87 foundation models and 50 inference profiles, plus zero DynamoDB tables and zero REST APIs. The previously verified credit expiry was **19 June 2027 at 17:30:34 UTC (23:00:34 IST)**. Availability on the Free Plan does not mean every feature or usage level is free. A model catalog result does not prove invocation rights. Keep Bedrock, monitoring, SSM, SNS subscriptions and Amplify disabled initially.

## Recovering developer access

Wait for the account owner's explicit confirmation before using the optional tools in this section. Never retry a failed password change repeatedly. Account-specific support correspondence and identifiers belong outside this repository.

The IAM reset page combines two causes. A [ChangePassword](https://docs.aws.amazon.com/IAM/latest/APIReference/API_ChangePassword.html) event with `PasswordPolicyViolation` means the submitted password broke a policy rule. `AccessDenied` means the request was denied. An explicit deny and a missing identity-based allow require different remedies. A missing event, an unreadable event history or the generic browser error cannot distinguish them. An administrator can review the effective `iam:ChangePassword` permission on the developer's own IAM user and `iam:GetAccountPasswordPolicy` separately. No grant is part of this procedure.

**Optional evidence check.** Only with an existing authorized non-root audit identity for this account, run `python -E -s -m infrastructure.aws_connection --login --diagnose`. Select the audit identity in the AWS browser. The helper does not link that session to the project profile. It refuses a root reference before STS. It reads [the account plan](https://docs.aws.amazon.com/cli/latest/reference/freetier/get-account-plan-state.html) and searches up to 50 recent ChangePassword events for the developer. These global services use us-east-1. It prints a classification and never prints event contents. This does not enable a trail, request IAM changes or provision resources. Without suitable audit access, use Support.

**Once developer sign-in works**, open Connect-RailSaathi-AWS.cmd and select only the developer. For an already linked non-root profile use `python -E -s -m infrastructure.aws_connection`. The profile reference is checked before a signed identity request. A length check on an ARN cannot identify root. The read-only inventory covers STS, Bedrock catalog and profiles, Lambda concurrency, DynamoDB and API Gateway inventories, and applied service quotas in ap-south-1. The [Free Tier endpoint](https://docs.aws.amazon.com/general/latest/gr/billing.html) reports account-wide credits. Unavailable data remains unverified. A catalog result does not establish model invocation rights.

**Deployment remains on hold.** The readiness check derives dedicated concurrency from the source template. The current template has no `ReservedConcurrentExecutions` entries, so both functions use the account's shared unreserved pool, not dedicated capacity. Shared availability is not a guarantee of immediate capacity and is not a deployment-cost ceiling. Do not change quotas. Obtain explicit approval of costs, roles, changes and cleanup only after authenticated review.

## Sign-in and Codex

1. Follow the [AWS setup guide](https://raw.githubusercontent.com/aws/agent-toolkit-for-aws/refs/heads/main/setup-instructions/setup.md). The helper selects the dedicated `railsaathi` profile. It checks for incompatible local credentials before login. Confirm whether social signup and project creation were used. For that experience, verify **AWS Settings → View all projects → Overview → Additional Info → Region** shows Mumbai before proceeding.
2. Sign in only through the official browser prompt with an existing non-root identity limited to the task. Decline new grants and upgrades. If the only option is root, cancel. Do not supply access keys, paste login codes into chat or share CLI output. The helper rejects ambient key variables and conflicting credential profiles. It never runs IAM commands. The owner must review the available identity's permissions. STS proves identity, not least privilege.
3. `aws login` uses temporary credentials. The [CLI guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html) gives a session maximum of 12 hours. The toolkit guide also describes renewal for up to 90 days without browser reauthentication. Follow the actual expiry and repeat browser login when prompted. Sign out with `aws logout --profile railsaathi` using the chosen name.
4. The interactive wizard targets Codex only. Select Codex, the AWS MCP connection and the default skills. Keep auto-updates off for review. The helper omits `--yes` because the [CLI reference](https://docs.aws.amazon.com/cli/latest/reference/configure/agent-toolkit.html) says it accepts all detected agents and automatic updates. Use **us-east-1** only for toolkit control and the AWS MCP endpoint. Workloads and identity verification stay in **ap-south-1**.
5. The helper adds the chosen profile through `AWS_MCP_PROXY_PROFILES` in the newly generated Codex TOML. Other servers and the generated command, arguments and timeout stay intact. The project also limits enabled tools to documentation, skill lookup and region information. It preserves an existing narrower list and stops on incompatible settings. Review its proposed AWS guidance before appending to AGENTS.md. The project guardrails always prevail. If the wizard cannot detect Codex, use the [AWS Core plugin](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/) or the manual reference below. Do not create duplicate registrations.
6. Restart Codex. Check the installed skills list for serverless, infrastructure as code, cost review, security and DynamoDB. Test only documentation search and regional availability. A remote catalog count alone cannot establish an installed skill or working MCP connection. Never run scripts, workload calls or access changes to prove connectivity. For another identity later, use its own browser login and review the space-separated profile list before restarting Codex.

### Partial setup and recovery

If an existing aws-mcp entry or environment is found, the helper stops for reconciliation. It can leave earlier successful steps in place. Inspect the existing local configuration privately, retain unrelated settings and merge only missing fields into that entry. Do not delete your config. For Codex, place `AWS_MCP_PROXY_PROFILES`, `AWS_REGION` and `AWS_DEFAULT_REGION` in its server environment. The sample [Codex TOML](../infrastructure/codex-aws.example.toml) is inactive. It shows an allowlist for documentation, regional information and skills only. Check the allowlist under the server heading before any authenticated MCP session. It restricts the client and cannot replace IAM. The sample's `--skip-auth` permits unsigned documentation access when credentials are absent. Available credentials can still be used by the proxy. Keep AWS CLI, MCP and login files outside this repository.

For a partial installation, use the [guarded checks](#recovering-developer-access). Do not paste credentials, login URLs or raw AWS responses into chat.

If a check fails, see [AWS troubleshooting](https://raw.githubusercontent.com/aws/agent-toolkit-for-aws/refs/heads/main/setup-instructions/setup-troubleshooting.md). Stop at any permission request and review the exact action, resource and duration with the owner.

## Mumbai deployment design

The [template](../infrastructure/template.yaml) describes proposed resources. The [local SAM rehearsal](demo.md) requires no AWS identity. A passing container test covers code and response shape. It cannot prove IAM enforcement or regional account eligibility.

| Component | Controls in source | Test after separate approval |
|---|---|---|
| Regional REST API | AWS_IAM on GET and POST below /api. Throttle 3 requests/s, burst 6. Data tracing off. JSON body capped at 16 KiB by the handler. | Deny unsigned calls. Check an approved SigV4 caller, invalid JSON, unexpected fields, oversize bodies and a small controlled throttle test. |
| API Lambda | Python 3.12, 256 MB, 20 s, shared unreserved concurrency. GetItem and PutItem on Journeys only. Optional Bedrock InvokeModel on one specified foundation model. | Leave Model blank. Shared capacity is not dedicated. |
| Monitor Lambda | 256 MB, 55 s, shared unreserved concurrency. Scan and PutItem on Journeys and Publish on Alerts only. EventBridge Scheduler defaults to DISABLED. | Confirm zero scheduled invocations. Five-minute polling would add 8,640 scheduled starts in 30 days, before retries. |
| DynamoDB and SNS | On demand, 10 read and 5 write request units/s maximum. Application expiry after 24 h plus delayed physical TTL deletion. No email subscription created. | Use synthetic trips. Check expiry, conflicting writes, replay and recovery. Obtain consent before subscribing an owner mailbox. |
| Parameters and CloudWatch | Optional paths for existing SSM SecureStrings under /railsaathi/. GetParameter on those paths only. Each role writes to its own seven-day log group. | Review logs for sensitive material. Check decryption requirements separately for customer-managed KMS keys. |
| Amplify | No hosting unless SignedProxyOrigin is provided. Optional static app, manual demo branch, automatic builds off. | Requires a separately supplied authenticated server-side relay with scoped execute-api:Invoke and SigV4 signing. A plain Amplify rewrite cannot sign a request. |

For this deployment a separate restricted relay stack is provided in [infrastructure/public-relay-stack.yaml](../infrastructure/public-relay-stack.yaml). The public Worker calls the relay server-side and keeps the browser on same-origin `/api`. Never put IAM credentials, owner tokens or railway keys in the static export. The relay blocks private journey and owner-alert routes; before adding authenticated journeys or alerts, add user authentication, ownership checks, CSRF review and stronger rate limits.

## AWS Mumbai backend deployment · 20 December 2026

The backend stack was deployed in `ap-south-1` after the owner approved cloud actions and provisioned the IAM roles, boundary policies and artifact bucket. The deployment used temporary non-root browser credentials for the `railsaathi` profile and no permanent access keys.

- **Stack:** `railsaathi-demo` — `CREATE_COMPLETE`, all 12 unconditional resources created. The conditional `Hosting` and `DemoBranch` Amplify resources were not created because `SignedProxyOrigin` is blank.
- **API:** `https://v9l3sueav1.execute-api.ap-south-1.amazonaws.com/Prod/api` (AWS_IAM on GET and POST).
- **Owner topic:** `arn:aws:sns:ap-south-1:687350478026:railsaathi-demo-alerts`.
- **Monitoring:** `MonitorState=DISABLED`. **Bedrock, SSM and Amplify:** not enabled. **Provider:** `gateway` with blank `RailUrl`, so `/health` returns `railConfigured: false`.
- **Signed smoke checks:** `GET /api/health` returned `200 {"ok": true, "railConfigured": false}`. `POST /api/simulate` for the Tatanagar → Howrah → New Jalpaiguri sample returned `200` with `risk: "High risk"`, `margin: -15`, `quality: "Fresh"` and later-train options. Unsigned `GET /api/health` returned `403`.
- **IAM finding:** The SAM-generated integration uses `credentials: arn:aws:iam::*:user/*`, so API Gateway signs the Lambda call with the caller's credentials. A signing identity therefore needs `lambda:InvokeFunction` on `railsaathi-demo-Application` in addition to `execute-api:Invoke`. The owner added a temporary inline policy `Railsaathi-CloudTesting-Invoke` to `RailSaathi-Developer` with that permission. `infrastructure/policies/cloud-testing.json` now records the required permission.
- **Public frontend:** current production URL is `https://railsaathi-ai.vishsatyam620.workers.dev/`, served by a Cloudflare Worker with the static Next.js export. The same-origin Worker proxies `/api/*` to the restricted relay function URL; no AWS credentials, Gemini key or railway secret is in the browser bundle. The Worker and relay allow only `GET/POST` to stateless planning, simulation, weather, train-search and explanation routes, cap request bodies at 16 KiB, and block `/api/journeys*` and `/api/alerts*` with `404`. The relay stack `railsaathi-public-relay` (`infrastructure/public-relay-stack.yaml`) owns the Lambda, its least-privilege role and the Function URL. Its role can call the IAM API and Application Lambda but cannot create resources or use SSM.
- **Public checks:** `GET /api/health` returned `200 {"ok": true, "railConfigured": false}`; `POST /api/simulate` returned `200` with `High risk` and `-15`; `GET /api/journeys/abc` returned `404`. Chromium checks at 1440px and 360px loaded the demo with status `Comfortable`, metrics `165 / 30 / +135 min`, no page errors and no mobile horizontal overflow.
- **Live railway provider update (20 December 2026, 03:24 IST):** enabled on the hosted Application Lambda through the AWS Console with owner authorization. `RAIL_PROVIDER` was changed from `gateway` to `railradar`, and the RailRadar key was added as `RAILRADAR_API_KEY`. Lambda encrypts these environment variables at rest with the default service key; the key is server-side only and never enters the frontend or Worker. No SSM parameter, boundary change or stack redeploy was needed. If the stack is updated from the template, re-apply these two environment variables or move them to an approved SSM SecureString path. Public checks passed: `/api/health` returned `railConfigured: true`, `/api/planner` returned `railradar: true`, `/api/stations/search?q=tatanagar&lang=en` returned `TATA`, `/api/trains/search?q=12301&lang=en` returned the Rajdhani, and `/api/trains/status?number=12301` returned live `running` status with delay `2` min.

### Locked initial deployment settings

- Stack `railsaathi-demo`, region `ap-south-1`, profile `railsaathi`.
- Python 3.12, two shared-pool Lambda functions, no reserved concurrency; the verified account has 10 shared regional executions.
- API Gateway REST API with AWS_IAM authorization, 3 requests/s, burst 6, tracing disabled.
- DynamoDB on-demand with existing 10 read / 5 write request-units-per-second caps and TTL.
- Schedule resource present but `DISABLED`; no automatic monitoring invocations.
- SNS topic only; no subscribers. No Bedrock, SSM parameters or Amplify resources.
- Gateway provider, empty external provider settings and synthetic test data only.
- Runtime roles and the CloudFormation service role are administrator-provisioned with required boundaries. The stack cannot create, update or attach IAM policies.

### Prepared IAM files

The policy JSON is in [infrastructure/policies/](../infrastructure/policies/). All policy documents use the locally verified account identifier in ARNs; it is intentionally not repeated in this report.

| File | Purpose / attachment |
|---|---|
| [runtime-boundary.json](../infrastructure/policies/runtime-boundary.json) | Required permissions boundary for the Application, Monitor and Scheduler roles. Allows only the two project log streams, the fixed DynamoDB table, the fixed SNS topic and invocation of the Monitor Lambda, plus the Application-only Mumbai model described below. SSM remains excluded. |
| [application-trust.json](../infrastructure/policies/application-trust.json), [monitor-trust.json](../infrastructure/policies/monitor-trust.json), [scheduler-trust.json](../infrastructure/policies/scheduler-trust.json) | Exact service principals for the administrator-created runtime roles. |
| [application-role-policy.json](../infrastructure/policies/application-role-policy.json), [monitor-role-policy.json](../infrastructure/policies/monitor-role-policy.json), [scheduler-role-policy.json](../infrastructure/policies/scheduler-role-policy.json) | Role-specific inline policies; app and monitor roles are trusted only by Lambda, scheduler role only by Scheduler. |
| [cloudformation-trust.json](../infrastructure/policies/cloudformation-trust.json) | Trust policy for the dedicated CloudFormation service role. |
| [cloudformation-execution-policy.json](../infrastructure/policies/cloudformation-execution-policy.json) | Attach to the CloudFormation service role and also set as its required boundary. Manages only named Lambda, DynamoDB, SNS, log, Scheduler, and S3 resources, plus API Gateway in Mumbai; passes only the exact runtime roles to their designated services. |
| [deployment-access.json](../infrastructure/policies/deployment-access.json) | Deployment identity: upload is separate; this policy creates/reviews only the named change set for the named stack and passes only the CloudFormation role. It does not execute or delete a stack. |
| [artifact-upload.json](../infrastructure/policies/artifact-upload.json) | SAM package read/upload limited to the dedicated bucket and `railsaathi-demo/artifacts/` prefix. |
| [change-set-execute.json](../infrastructure/policies/change-set-execute.json) | Separate, later approval to execute only the named change set. Do not attach before the change set is reviewed and execution is approved. |
| [rollback-cleanup.json](../infrastructure/policies/rollback-cleanup.json) | Separately approved permission to delete this stack or the named change set. |
| [cloud-testing.json](../infrastructure/policies/cloud-testing.json) | Optional read-only test access: API invocation routes, `lambda:InvokeFunction` on the Application function (required because SAM uses caller credentials for AWS_IAM integration), project logs, table reads and stack inspection. |
| [artifact-cleanup-admin.json](../infrastructure/policies/artifact-cleanup-admin.json) | Administrator-only cleanup of the artifact prefix and dedicated bucket. Never attach to the deployment identity. |

No deployment identity is permitted `iam:CreateRole`, `iam:PutRolePolicy`, `iam:AttachRolePolicy`, `iam:DetachRolePolicy`, `iam:UpdateAssumeRolePolicy`, or permission-boundary creation/modification. That removes the ability to create a differently trusted role or rewrite a role policy. `iam:PassRole` is split by principal: the deployment identity passes only the exact CloudFormation role to CloudFormation; the CloudFormation role passes only the two Lambda roles to Lambda and the Scheduler role to Scheduler. Each has an exact role ARN and `iam:PassedToService` condition.

**Wildcard review:** `apigateway:GET/POST/PUT/PATCH/DELETE` on `/restapis/*` is confined to `ap-south-1`, but API Gateway generates an opaque API ID after creation. The POST to `/restapis` is separately conditioned on `apigateway:Request/ApiName = railsaathi-demo`; regional subresource paths cannot be narrowed to the new API ID in a first-stack policy. The read-only inventory found no existing REST APIs, reducing—but not eliminating—the practical exposure. `logs:DescribeLogGroups` uses `Resource: "*"` because the API is account/region list-style; it is restricted by `aws:RequestedRegion = ap-south-1`. Log-stream ARNs use `log-stream:*` (and the log-group read ARN suffix `:*`) because AWS generates stream names; the group name remains exact. S3 object ARNs end in `railsaathi-demo/artifacts/*` because SAM uses content-derived object keys; the bucket and prefix are fixed and other prefixes are denied. `execute-api:Invoke` uses an unknown API-ID wildcard, restricted to this region, the `Prod` stage, GET/POST and `/api/*`. CloudFormation stack/change-set ARN suffixes represent generated IDs for the exact fixed stack and change-set names. The CloudFormation transform ARN contains `aws` as the account component by AWS design; it is an exact resource, not a wildcard. No action-name wildcards or broad service-wide `*` resources are used except the single regional `DescribeLogGroups` permission.

There are no ACL headers or `s3:x-amz-acl` permission conditions. The artifact bucket uses default SSE-S3 encryption, so package upload does not need to send an encryption header. No encryption condition is placed on object reads or multipart cleanup. The template does not enable Bedrock, SSM, monitoring or hosting; if optional integrations are considered later, review the runtime boundary and role grants before enabling them.

### Administrator-only setup (owner-run before deployment)

Use an existing, named, non-root administrator session—never root CLI credentials or permanent keys. Use the same project account. IAM is global, so do not apply a region condition to IAM operations. The owner ran these steps before deployment; the commands remain for audit and rebuild. Re-running them now still requires the owner's explicit approval. `<approved-admin-profile>` and `<approved-developer-principal>` are operator-supplied names, not profile credentials or policy wildcards.

1. Create customer-managed policies from the local JSON files: runtime boundary named `railsaathi-execution-boundary`; CloudFormation policy/boundary named `railsaathi-cloudformation-execution`; deployment access, artifact upload, execute, cleanup and testing policies with matching descriptive names. Create `artifact-cleanup-admin` for administrator-only use. Attach no policy to the deployment identity until separately approved.
2. Create `railsaathi-demo-ApplicationRole`, `railsaathi-demo-MonitorRole`, and `railsaathi-demo-SchedulerRole` with their matching trust JSON and `railsaathi-execution-boundary` as `--permissions-boundary`. Add each role's inline permissions from the corresponding `*-role-policy.json`. Do not add managed AWS policies.
3. Create `railsaathi-demo-CloudFormationRole` with `cloudformation-trust.json`, set `railsaathi-cloudformation-execution` as its boundary, and attach that same customer-managed policy as its only permissions policy. It must not be trusted by the developer identity.
4. Create the dedicated artifact bucket `railsaathi-demo-artifacts-<verified-account-id>-ap-south-1` in Mumbai. Enable all four Block Public Access settings, BucketOwnerEnforced ownership, and default SSE-S3. Do not set ACLs or public policies. The policy files use the exact locally verified account ID.
5. Before attachment, confirm the role trust, boundary ARNs and names in the template match. IAM does not expose a `iam:PermissionsBoundary` condition for `iam:PassRole`; therefore the administrator must verify the boundary values on all four roles before granting deployment access. The deployment identity should receive only `deployment-access` and `artifact-upload` for the approved window. Testing, execute, rollback, cleanup and artifact deletion are separate approvals. The administrator must remove the time-limited grants after use.

For clarity, the following commands show the exact administrator-side sequence. They provision resources and therefore remain unapproved. Run IAM commands only with the approved named non-root administrator profile. The account ID is captured into a variable and is not echoed:

```powershell
$admin = '<approved-admin-profile>'
$accountId = aws sts get-caller-identity --query Account --output text --profile $admin
$runtimeBoundary = "arn:aws:iam::${accountId}:policy/railsaathi-execution-boundary"
$cfnPolicy = "arn:aws:iam::${accountId}:policy/railsaathi-cloudformation-execution"

aws iam create-policy --policy-name railsaathi-execution-boundary `
  --policy-document file://infrastructure/policies/runtime-boundary.json --profile $admin
aws iam create-policy --policy-name railsaathi-cloudformation-execution `
  --policy-document file://infrastructure/policies/cloudformation-execution-policy.json --profile $admin

aws iam create-role --role-name railsaathi-demo-ApplicationRole `
  --assume-role-policy-document file://infrastructure/policies/application-trust.json `
  --permissions-boundary $runtimeBoundary --profile $admin
aws iam put-role-policy --role-name railsaathi-demo-ApplicationRole `
  --policy-name RailSaathiApplicationAccess `
  --policy-document file://infrastructure/policies/application-role-policy.json --profile $admin

aws iam create-role --role-name railsaathi-demo-MonitorRole `
  --assume-role-policy-document file://infrastructure/policies/monitor-trust.json `
  --permissions-boundary $runtimeBoundary --profile $admin
aws iam put-role-policy --role-name railsaathi-demo-MonitorRole `
  --policy-name RailSaathiMonitorAccess `
  --policy-document file://infrastructure/policies/monitor-role-policy.json --profile $admin

aws iam create-role --role-name railsaathi-demo-SchedulerRole `
  --assume-role-policy-document file://infrastructure/policies/scheduler-trust.json `
  --permissions-boundary $runtimeBoundary --profile $admin
aws iam put-role-policy --role-name railsaathi-demo-SchedulerRole `
  --policy-name RailSaathiSchedulerAccess `
  --policy-document file://infrastructure/policies/scheduler-role-policy.json --profile $admin

aws iam create-role --role-name railsaathi-demo-CloudFormationRole `
  --assume-role-policy-document file://infrastructure/policies/cloudformation-trust.json `
  --permissions-boundary $cfnPolicy --profile $admin
aws iam attach-role-policy --role-name railsaathi-demo-CloudFormationRole `
  --policy-arn $cfnPolicy --profile $admin

foreach ($role in @('railsaathi-demo-ApplicationRole', 'railsaathi-demo-MonitorRole', 'railsaathi-demo-SchedulerRole')) {
  $actualBoundary = aws iam get-role --role-name $role `
    --query 'Role.PermissionsBoundary.PermissionsBoundaryArn' --output text --profile $admin
  if ($actualBoundary -ne $runtimeBoundary) { throw "Required runtime boundary missing on $role" }
}
$actualCfnBoundary = aws iam get-role --role-name railsaathi-demo-CloudFormationRole `
  --query 'Role.PermissionsBoundary.PermissionsBoundaryArn' --output text --profile $admin
if ($actualCfnBoundary -ne $cfnPolicy) { throw 'Required CloudFormation boundary missing' }
```

Create the deployment, artifact, execute, rollback, testing and artifact-cleanup managed policies from their matching JSON files using `aws iam create-policy`. Attach `deployment-access` and `artifact-upload` only to the exact reviewed developer IAM user or role, using `aws iam attach-user-policy` or `aws iam attach-role-policy` as appropriate. Do not attach the other policies in advance. Attach `change-set-execute` only after the reviewed change set has explicit execution approval; attach `rollback-cleanup` only for approved teardown. Keep `cloud-testing` read-only and time-limited. Keep `artifact-cleanup-admin` restricted to the administrator.

Bucket provisioning commands, also administrator-only and prepared for the owner's deployment:

```powershell
$bucket = "railsaathi-demo-artifacts-${accountId}-ap-south-1"
aws s3api create-bucket --bucket $bucket --region ap-south-1 `
  --create-bucket-configuration LocationConstraint=ap-south-1 --profile $admin
aws s3api put-bucket-ownership-controls --bucket $bucket `
  --ownership-controls 'Rules=[{ObjectOwnership=BucketOwnerEnforced}]' `
  --region ap-south-1 --profile $admin
aws s3api put-bucket-public-access-block --bucket $bucket `
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true `
  --region ap-south-1 --profile $admin
aws s3api put-bucket-encryption --bucket $bucket `
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}' `
  --region ap-south-1 --profile $admin
```

If the exact bucket name is already owned, stop; do not reuse it. Select a new dedicated name, update the three relevant policy JSON files, and revalidate them before asking for approval.

The customer-managed policy limit is 6,144 non-whitespace characters per policy. The files are intentionally split by trust boundary and purpose; local validation records their compact sizes. AWS IAM Access Analyzer policy validation is a separate cloud check. It was not available to the developer identity, so local JSON/action/resource checks are not represented as AWS validation or deployment authorization.

### Exact local preparation and change-set flow

The installed SAM CLI help was checked: it has no `--change-set-name` option. Use `sam package`, then AWS CloudFormation `create-change-set`. `sam package` uploads artifacts, so it remains blocked until both the dedicated bucket and upload approval exist. No `sam deploy` command is used.

```powershell
$accountId = aws sts get-caller-identity --query Account --output text --profile railsaathi
$artifactBucket = "railsaathi-demo-artifacts-${accountId}-ap-south-1"
$applicationRoleArn = "arn:aws:iam::${accountId}:role/railsaathi-demo-ApplicationRole"
$monitorRoleArn = "arn:aws:iam::${accountId}:role/railsaathi-demo-MonitorRole"
$schedulerRoleArn = "arn:aws:iam::${accountId}:role/railsaathi-demo-SchedulerRole"
$cloudFormationRoleArn = "arn:aws:iam::${accountId}:role/railsaathi-demo-CloudFormationRole"

python infrastructure\stage.py
sam build --template-file infrastructure\template.yaml
sam package --template-file .aws-sam\build\template.yaml `
  --s3-bucket $artifactBucket `
  --s3-prefix railsaathi-demo/artifacts `
  --region ap-south-1 --profile railsaathi `
  --output-template-file .aws-sam\packaged-template.yaml

aws cloudformation create-change-set `
  --stack-name railsaathi-demo `
  --change-set-name railsaathi-deploy-20261220 `
  --change-set-type CREATE `
  --template-body file://.aws-sam/packaged-template.yaml `
  --role-arn $cloudFormationRoleArn `
  --parameters `
    ParameterKey=ApplicationRoleArn,ParameterValue=$applicationRoleArn `
    ParameterKey=MonitorRoleArn,ParameterValue=$monitorRoleArn `
    ParameterKey=SchedulerRoleArn,ParameterValue=$schedulerRoleArn `
    ParameterKey=RailProvider,ParameterValue=gateway `
    ParameterKey=RailUrl,ParameterValue= `
    ParameterKey=RailParameter,ParameterValue= `
    ParameterKey=MonitorParameter,ParameterValue= `
    ParameterKey=MonitorState,ParameterValue=DISABLED `
    ParameterKey=Model,ParameterValue= `
    ParameterKey=SignedProxyOrigin,ParameterValue= `
  --region ap-south-1 --profile railsaathi

aws cloudformation wait change-set-create-complete `
  --stack-name railsaathi-demo --change-set-name railsaathi-deploy-20261220 `
  --region ap-south-1 --profile railsaathi
aws cloudformation describe-change-set `
  --stack-name railsaathi-demo --change-set-name railsaathi-deploy-20261220 `
  --region ap-south-1 --profile railsaathi
```

The change set name is identical to the IAM change-set ARN and condition. The command intentionally omits `--capabilities`: the revised SAM template creates no IAM resources. Inspect every resource and replacement in `describe-change-set`. The separate execute permission is not included in the initial deployment attachment; request it only after this review and an explicit execution approval.

The installed SAM Translator 1.118.0 was run locally against the current source, with placeholder S3 code locations and no AWS calls. It expanded 14 resources: the 12 unconditional resources listed below plus conditional `Hosting` (`AWS::Amplify::App`) and `DemoBranch` (`AWS::Amplify::Branch`). With the blank `SignedProxyOrigin`, the condition is false, so the first stack should create exactly these 12: `Journeys` (`AWS::DynamoDB::Table`), `Alerts` (`AWS::SNS::Topic`), `ApplicationLogs` and `MonitorLogs` (`AWS::Logs::LogGroup`), `Application` and `Monitor` (`AWS::Lambda::Function`), `ApplicationReadPermissionProd` and `ApplicationAssessPermissionProd` (`AWS::Lambda::Permission`), `MonitorCheck` (`AWS::Scheduler::Schedule`), `Gateway` (`AWS::ApiGateway::RestApi`), `GatewayDeployment<hash>` (`AWS::ApiGateway::Deployment`) and `GatewayProdStage` (`AWS::ApiGateway::Stage`). API resources and methods are embedded in the imported REST API body; they are not separate CloudFormation resources. Runtime and CloudFormation IAM roles are administrator-managed outside the stack. No model invocation, parameter, alarm, subscription or hosted monitoring resource is created. The server-side change set remains the final authority before execution.

Using `sam package` with the explicit bucket and then direct `cloudformation create-change-set` does not invoke SAM's guided deployment workflow or create an additional SAM-managed artifact stack.

### Free Plan eligibility and costs

The official [Free Tier supported-services list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) includes every required service for this design: API Gateway, CloudFormation, CloudWatch Logs, DynamoDB, EventBridge/Scheduler, IAM, Lambda, S3 and SNS. IAM and CloudFormation have no per-resource runtime charge. The remaining services are still subject to usage pricing and Free Plan limits; service availability is not a promise of zero cost. No cross-region capability, SNS subscriber, Bedrock call or Amplify hosting is part of this deployment.

Indicative 30-day Mumbai estimate before credits, Free Tier allowances and tax:

| Service | Assumption and public rate basis | Estimate |
|---|---|---:|
| [API Gateway REST](https://aws.amazon.com/api-gateway/pricing/) | 10,000 requests at the published regional estimate of $3.50 per million | $0.0350 |
| [Lambda](https://aws.amazon.com/lambda/pricing/) | 10,000 requests, 0.25 GB × 0.2 s each, request charge plus compute | $0.0103 |
| [DynamoDB](https://aws.amazon.com/dynamodb/pricing/on-demand/) | 10,000 read units and 1,000 write units at $0.125 / million reads and $0.625 / million writes | $0.0019 |
| [CloudWatch Logs](https://aws.amazon.com/cloudwatch/pricing/) | 0.1 GB ingestion at an assumed $0.50 / GB; seven-day retention | $0.0500 |
| [S3](https://aws.amazon.com/s3/pricing/) | Small staged package, under 20 MB-month and a few requests | <$0.001 |
| IAM, CloudFormation, SNS topic, disabled Scheduler | No IAM/CloudFormation resource charge; no topic deliveries or schedule invocations | $0.0000 |
| **Estimated total** | **Low-volume gross scenario; before plan credits, allowances and tax** | **about $0.10–0.13** |

These are public AWS Mumbai price-index assumptions checked 20 December 2026; the AWS Pricing API was not authorized to the developer identity. This is not a live quote, usage cap or guarantee that Free Plan credits apply to every usage category. It excludes unexpected requests, log growth, retained artifacts, data transfer and future integrations. The monitor is disabled; if enabled at five-minute intervals it can start up to 8,640 times per 30 days before retries. Recheck the [AWS Pricing Calculator](https://calculator.aws/) at approval time.

The previously verified account state was FREE / ACTIVE with USD 100.00 credits expiring 19 June 2027 at 23:00:34 IST. Confirm the current balance and expiry in AWS Settings before any approved spend. Do not upgrade the plan or create permanent access keys.

### Test, rollback and cleanup

The owner's approved [cloud-testing.json](../infrastructure/policies/cloud-testing.json) permissions allow signed invocation of only GET/POST `/Prod/api/*`, the Application invocation required by the caller-credentials integration, reads of project log streams, read-only verification of the fixed table, and stack inspection. They do not allow data writes or broad service access. Test synthetic cases only.

**Temporary IAM cleanup.** After testing, an administrator should remove the inline policy `Railsaathi-CloudTesting-Invoke` from `RailSaathi-Developer` and detach the temporary managed policies `railsaathi-deployment-access`, `railsaathi-artifact-upload`, `railsaathi-change-set-execute` and `railsaathi-cloud-testing`. Remove the temporary `railsaathi-provisioner` role when IAM provisioning is finished. Keep `railsaathi-demo-ApplicationRole`, `railsaathi-demo-MonitorRole`, `railsaathi-demo-SchedulerRole` and `railsaathi-demo-CloudFormationRole` while the stack exists. Detach and delete temporary policies only after confirming they are unused. Do not delete the stack roles or bucket until teardown is approved.

For an approved failed stack cleanup, first stop test traffic and let CloudFormation complete its automatic rollback. To remove an unused failed change set:

```powershell
aws cloudformation delete-change-set --stack-name railsaathi-demo `
  --change-set-name railsaathi-deploy-20261220 --region ap-south-1 --profile railsaathi
```

After explicit teardown approval and attaching `rollback-cleanup.json`:

```powershell
aws cloudformation delete-stack --stack-name railsaathi-demo `
  --region ap-south-1 --profile railsaathi
aws cloudformation wait stack-delete-complete --stack-name railsaathi-demo `
  --region ap-south-1 --profile railsaathi
```

After the stack-delete waiter succeeds, an administrator separately removes the external roles and permissions, then empties the artifact prefix and deletes the dedicated bucket. Example role cleanup:

```powershell
$admin = '<approved-admin-profile>'
$accountId = aws sts get-caller-identity --query Account --output text --profile $admin
$runtimeBoundary = "arn:aws:iam::${accountId}:policy/railsaathi-execution-boundary"
$cfnPolicy = "arn:aws:iam::${accountId}:policy/railsaathi-cloudformation-execution"
$bucket = "railsaathi-demo-artifacts-${accountId}-ap-south-1"

aws iam delete-role-policy --role-name railsaathi-demo-ApplicationRole `
  --policy-name RailSaathiApplicationAccess --profile $admin
aws iam delete-role --role-name railsaathi-demo-ApplicationRole --profile $admin
aws iam delete-role-policy --role-name railsaathi-demo-MonitorRole `
  --policy-name RailSaathiMonitorAccess --profile $admin
aws iam delete-role --role-name railsaathi-demo-MonitorRole --profile $admin
aws iam delete-role-policy --role-name railsaathi-demo-SchedulerRole `
  --policy-name RailSaathiSchedulerAccess --profile $admin
aws iam delete-role --role-name railsaathi-demo-SchedulerRole --profile $admin
aws iam detach-role-policy --role-name railsaathi-demo-CloudFormationRole `
  --policy-arn $cfnPolicy --profile $admin
aws iam delete-role --role-name railsaathi-demo-CloudFormationRole --profile $admin
aws iam delete-policy --policy-arn $runtimeBoundary --profile $admin
aws iam delete-policy --policy-arn $cfnPolicy --profile $admin

aws s3 rm "s3://${bucket}/railsaathi-demo/artifacts/" --recursive `
  --region ap-south-1 --profile $admin
```

Before `delete-bucket`, inspect and abort any incomplete multipart uploads under the exact artifact prefix, verify the bucket is empty, then run `aws s3api delete-bucket --bucket $bucket --region ap-south-1 --profile $admin`. Also detach/delete the temporary deployment, artifact, testing, execute, cleanup and admin-cleanup policies only after confirming they are no longer attached or used. Do not delete shared or unrelated resources. Recheck billing after usage reporting catches up. Do not execute rollback, cleanup, uploads or any CloudFormation change without the relevant explicit approval.

### Hackathon submission readiness

The official [Winter Hacks event page](https://www.wemakedevs.org/aws/winter) lists the deadline as midnight IST on 20 December 2026. Its [submission rules](https://www.wemakedevs.org/aws/winter/rules) require a public repository, a short writeup explaining the problem/build/AWS role, and a YouTube demo under three minutes with a signed-out-accessible link, submitted through the event form. The local demo and submission materials remain the safe fallback; a cloud deployment is not a prerequisite to make unsupported hosting claims.

## Ask Saathi activation

The repository policy changes describe the intended state. Check the live configuration before applying them. Existing deployment records above describe the earlier baseline.

1. Use the non-root project session in Mumbai. Compare the live Application role and `railsaathi-execution-boundary` with the checked-in policy files. Preserve unrelated statements. Add only the `AskSaathiMumbaiOnly` statement from each corresponding file. The shared boundary restricts the principal to Application. No additional grant to the developer, monitor, scheduler or relay is needed for inference.
2. Update only the existing Application Lambda package, preserving its handler and other files. Keep the previous code and revision for rollback. Set only `BEDROCK_MODEL=mistral.ministral-3-3b-instruct` while retaining every other variable. Never replace the environment with a one-key map or print its values. A full stack redeploy could erase the out-of-band RailRadar settings. No frontend or relay deployment is needed.
3. Confirm public `/api/health` reports `railConfigured: true`. In the public demo ask about risk and wheelchair transfer in both languages. Verify the advice label, response source and model against a fresh Bedrock invocation metric, then compare the numbers with the calculator. Verify stale data suppresses advice. A healthy site or a mocked response alone cannot establish inference.
4. If access is unavailable, leave rules active. Do not change the account plan or add Marketplace permissions. To disable inference clear only the model setting and revert the two grants. Restore the previous Lambda code if needed.

[Ministral 3B](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-mistral-ai-ministral-3b.html) runs in-region. At [Mumbai pricing](https://aws.amazon.com/bedrock/pricing/) of USD 0.12 per million input and output tokens, 1,000 calls averaging 150 total tokens cost about USD 0.018 for inference alone. The 12-token output limit is per call. Public requests can accumulate charges, including calls whose output is rejected.

### Hosted verification on 20 December 2026

Application runs release 2da0610 with the model setting above. Both runtime policy changes are in place. The temporary developer permission for function reads and updates was removed. RailRadar remained configured. The relay and frontend were unchanged.

A minimal direct Converse request from the Application role returned `ValidationException: Operation not allowed`. The temporary diagnostic was removed and the release restored. English and Hindi demo answers showed rules with 165 minutes available, 30 required and 135 spare. The wheelchair scenario needed 50 minutes and left 115. These are simulated transfer calculations. No successful Bedrock inference was observed.

Ask AWS Support to review Mumbai Bedrock access on the existing plan. Once resolved, follow step 3 above without redeploying or widening IAM permissions.
