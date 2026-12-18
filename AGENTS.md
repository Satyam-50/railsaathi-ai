# RailSaathi AI • Fog Mode
Build for solo Winter Hacks. Preserve the no-login Tatanagar → Howrah → New Jalpaiguri demonstration. Prioritize passenger decisions, accessibility, stale data, recovery and honest provenance. Read TASKS.md before editing and update it after verification.
Use strict TypeScript and accessible semantic controls in frontend. Export Next statically. Share Python logic between local HTTP and Lambda. Keep provider I/O outside pure risk calculations. Use IST dates, integer minutes and explicit observation timestamps. Reject older events. Never infer delays from weather or invent availability. Keep samples isolated from manual and authorized feeds.
Run python -m unittest discover backend/tests and frontend npm run lint, npm run check, npm run build. Check desktop and 360px mobile, keyboard, risk boundaries and offline providers. Document AI assistance and assumptions. Keep secrets server-side. No deployment, external publication or GitHub push without explicit authorization.

## AWS guardrails

Use ap-south-1 for RailSaathi. Only toolkit setup, its catalog and the MCP service endpoint use us-east-1. Local use must work without AWS. Use an existing least-privilege, non-root browser session under a dedicated named profile. Never request or store permanent keys. Keep the Free Plan and preserve credits. Ask before granting permissions, spending credits, creating resources, deploying or changing the plan. Limit verification to read-only identity and documentation checks. Never print private identity or token data.

Read docs/aws-deployment.md before changing infrastructure. Run python -m unittest tests.test_setup after exporting the frontend when changing the launcher or AWS setup. AWS guidance added below must preserve these constraints.
