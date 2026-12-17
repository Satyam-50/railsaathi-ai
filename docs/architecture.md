# Architecture and setup

```mermaid
flowchart TD
  A[Next static export] --> B[Amplify rewrite]
  B --> C[API Gateway]
  C --> D[API Lambda]
  D --> E[Python risk engine]
  D --> F[DynamoDB]
  D --> G[Rail and weather adapters]
  D --> H[Optional Bedrock]
  I[EventBridge Scheduler] --> J[Monitor Lambda]
  J --> E
  J --> F
  J --> K[Rail adapter]
  J --> L[SNS owner topic]
  L --> M[Confirmed email]
  J --> N[CloudWatch logs]
  D --> N
```

Locally serve.py serves frontend/out and calls the same API Gateway v1 handler. SQLite holds API-created journeys. Browser bookmarks use localStorage independently. API-created journeys expire after 24 hours. Their random URL IDs are bearer capabilities. Keep them private. Never enter passenger identity or ticket information. Deleting a browser bookmark does not delete a registered server copy.

## HTTP contract
All endpoints use the /api prefix and JSON. See BASE in backend/tests/test_core.py for an example request. Datetimes are IST without offsets at input. Responses include offsets.

| Method | Route | Purpose |
|---|---|---|
| GET | /health | Process health and rail configuration flag |
| GET | /stations?q=, /trains?q= | Station lookup and sample recovery catalogue |
| POST | /simulate, /risk/calculate | Validate a trip and return margin, risk, freshness and options |
| POST | /journeys | Create a 24-hour trip with initial risk event |
| GET | /journeys/{id}, /journeys/{id}/history, /journeys/{id}/alternatives | Stored snapshot, change log and options |
| GET | /weather/{code} | Cached Open-Meteo context |
| POST | /assistant/explain | Send trip, q and hi boolean for preset guidance |
| POST | /alerts/subscribe | Owner bearer token and JSON containing id and enabled boolean |

## AWS rehearsal after authorization only
The CI workflow only runs validation and local containers. Hosted AWS resources can incur charges. No stack has been created. Use a private test account with budget alerts, supported Python 3.12, SAM CLI and configured access. Keep this prototype private until authentication, abuse controls, privacy review and alert isolation are in place.

1. Run `python infrastructure/stage.py` to copy runtime Python and data only, then `sam validate --lint -t infrastructure/template.yaml` and `sam build -t infrastructure/template.yaml`. Check generated permissions and regions. CI also checks a simulated event with Docker. Run `python infrastructure/smoke.py --sam` after the build. For an offline staging check use `python infrastructure/smoke.py` without Docker.
2. With deployment permission run `sam deploy --guided` from the root. Provide RailUrl, RailToken and a random MonitorToken through protected inputs. Leave Model blank unless authorized to invoke the chosen regional foundation model. Use a secret manager before operating beyond a private demo. Never save secrets in samconfig.toml.
3. In Amplify Hosting serve frontend/out as a static build. Use a same-origin reverse proxy rewrite from `/api/<*>` to the Backend output followed by `/<*>` with HTTP 200. Keep NEXT_PUBLIC_API_URL at /api. Test POST bodies, headers and the health route through the rewrite. Direct cross-origin requests are not configured.
4. Configure a single private SNS email subscription on OwnerTopic and confirm it. In Live mode save the trip, select registration and copy its private ID. From an authorized server-side client POST /api/alerts/subscribe with Authorization Bearer MONITOR_TOKEN and JSON {"id":"PRIVATE_ID","enabled":true}. Send false to disable. Never embed this token in the frontend.
5. Verify a new DynamoDB item and real CloudWatch invocations. Every five minutes the monitor scans unexpired subscriptions, polls the provider, recalculates and publishes on transitions. Verify recovery and duplicate prevention with controlled provider events. Redact identifiers in recordings. Delete the test stack and hosting when finished with authorization.

The monitor targets a handful of demo journeys. It scans the table serially and retains 50 changes. SNS can redeliver. A crash after publish but before persistence can duplicate delivery. Production needs conditional writes, per-user delivery, retries with an outbox, indexed scheduling, encryption and access review, alarms and load tests. The API and monitor use warm-process caches independently. Monitor snapshots also persist in DynamoDB.
