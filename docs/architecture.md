# RailSaathi architecture

The Next.js export and Python API share one origin locally. The same API Gateway v1 handler runs in the SAM container. The hosting path below requires separate approval and a signing relay.

```mermaid
flowchart TD
  User["Passenger in English or Hindi"] --> UI["Next.js static planner"]
  UI --> Local["Windows loopback server"]
  Local --> Handler["Shared Python handler"]
  UI -. "Optional Amplify" .-> Relay["External authenticated SigV4 relay"]
  Relay --> Gateway["API Gateway with IAM"]
  Gateway --> App["Application Lambda"]
  App --> Handler
  Handler --> Risk["Transfer calculation and ranking"]
  Handler --> Data["Rail adapters and Open-Meteo"]
  Handler --> Store["SQLite locally or DynamoDB"]
  Handler --> Assist["Rules or optional Bedrock"]
  Timer["EventBridge disabled by default"] --> Worker["Monitor Lambda"]
  Worker --> Risk
  Worker --> Data
  Worker --> Store
  Store --> Claim{"New status and claim won?"}
  Claim -->|Yes| Topic["SNS owner topic"]
  Topic -. "Requires consent" .-> Mail["Confirmed email"]
  App --> Logs["CloudWatch with seven-day retention"]
  Worker --> Logs
```

Locally serve.py serves frontend/out and calls the same API Gateway v1 handler. SQLite holds API-created journeys. Browser bookmarks use localStorage independently. API-created journeys expire after 24 hours. Their random URL IDs are bearer capabilities. Keep them private. Never enter passenger identity or ticket information. Deleting a browser bookmark does not delete a registered server copy.

## HTTP contract
All endpoints use the /api prefix and JSON. See BASE in backend/tests/test_core.py for an example request. Datetimes are IST without offsets at input. Responses include offsets.

| Method | Route | Purpose |
|---|---|---|
| GET | /health | Process health and rail configuration flag |
| GET | /stations?q=, /trains?q= | Station lookup and sample recovery catalogue |
| GET | /stations/search?q=&lang= | Optional RailRadar station lookup |
| POST | /simulate, /risk/calculate | Validate a trip and return margin, risk, freshness and options |
| POST | /journeys | Create a 24-hour trip with initial risk event |
| GET | /journeys/{id}, /journeys/{id}/history, /journeys/{id}/alternatives | Stored snapshot, change log and options |
| GET | /weather/{code} | Cached Open-Meteo context |
| POST | /assistant/explain | Send trip, q and hi boolean for preset guidance |
| POST | /alerts/subscribe | Private owner header and JSON containing id and enabled boolean |

## Monitor and delivery

Only a registered live trip can opt in. From a trusted backend, supply the owner secret in the X-RailSaathi-Monitor header using the Bearer scheme. Leave Authorization for API Gateway SigV4. A local owner client may use Authorization instead. The browser never needs either credential.

The disabled-by-default monitor scans in pages of 20. It skips expired and inactive trips, refreshes the two railway observations and stores up to 50 changes. Repeated statuses do not trigger a notification. Returning to the same status within ten minutes is suppressed. A DynamoDB conditional write verifies the previous serialized record and unexpired TTL before SNS publication. Only the worker that wins this comparison can publish. A crash after claiming can lose delivery, and SNS can redeliver. For a larger deployment use an indexed due queue, transactional outbox and idempotent consumers.

The API and monitor have separate warm caches. Monitor snapshots survive cold starts in DynamoDB. A manual plan or a browser bookmark never activates scheduled polling by itself. The rule-based assistant works offline. The optional model can choose only a predefined action.

See the [Mumbai plan and rollback](aws-deployment.md), [data contracts](data-sources.md), [risk model](methodology.md) and [local SAM demonstration](demo.md).
