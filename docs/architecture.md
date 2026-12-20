# RailSaathi architecture

![Two local entry points feed one Python connection engine](architecture.svg)

The local server handles HTTP requests from the static Next.js planner. The [AWS SAM test driver](../infrastructure/smoke.py) independently submits API Gateway events to a Lambda runtime in Docker. Both paths use [the same Python entry point](../backend/handlers/api.py). The [recorded SAM job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274) covers five disruption steps and two timetable events.

The visible browser polls live observations on five-minute intervals, skips hidden tabs and pauses after one hour. Resuming visibility only checks when due. When data quality fails, the passenger still sees the personal time requirement, with scheduled times labelled separately. Available time, margin, deadline and later departures are withheld. An older assistant answer is cleared on a new result. History stores the initial risk and subsequent changes, never a new row for the same consecutive label.

## Proposed hosting and monitoring

The hosting path below requires separate approval and a signing relay. It has not been deployed.

```mermaid
flowchart TD
  User["Passenger in English or Hindi"] --> UI["Next.js static planner"]
  UI --> Local["Windows loopback server"]
  Local --> Handler["Shared Python handler"]
  UI -. "Optional Amplify" .-> Relay["External authenticated SigV4 relay"]
  Relay --> Gateway["API Gateway with IAM"]
  Gateway --> App["Application Lambda"]
  App --> Handler
  Handler --> Join["Join scheduled legs in IST"]
  Join --> Published["Selected TAG 2026 stops"]
  Join --> Data
  Handler --> Risk["Transfer calculation and ranking"]
  Handler --> Data["Rail adapters and Open-Meteo"]
  Data --> Radar["RailRadar live API with server-side key"]
  Data --> Weather["Open-Meteo model conditions"]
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

Locally serve.py serves frontend/out and calls the same API Gateway v1 handler. SQLite holds API-created journeys. Browser bookmarks use localStorage independently. API-created journeys expire after 24 hours. Their random URL IDs are bearer capabilities. Keep them private. Never enter passenger identity or ticket information. Deleting a browser bookmark does not delete a registered server copy. On 19 December 2026 the live RailRadar path was verified through the local HTTP server, the monitor worker and real timetable alternatives (see [verification](testing.md)).

## Passenger workflow

The landing page asks for the boarding station, destination and date. In the published catalogue, number and name filters narrow the results. With RailRadar, use explicit lookup buttons to avoid spending quota on every keystroke. The user selects two services and the planner computes the interchange. Search results are always timetable data. Choosing a pair sends the minimal identifiers and dates back to the server, which recomputes the match before calculating a margin. Changing the stations, trains or scheduled times in the editor drops the schedule association.

The schedule adapter maps passenger halts to ordered station codes, day offsets and local clock readings. For a leg boarded on day N, subtract N − 1 days before checking the origin weekday. Compare full IST datetimes at every shared halt, including after midnight. The engine considers the first possible onward departure that day or the next. Multiple usable interchanges remain separate choices. A repetitive stop code in a remote route is ambiguous and rejected. The planner does not connect different terminals in a city.

The risk engine receives already normalized data. Timetable calculations use the published gap and suppress Monte Carlo counts. Live checks use the older of the two observed updates. A conflict or failed refresh suspends recommendations until a valid pair returns. A missing initial reading offers manual recovery. Browser polling pauses on hidden tabs and ends after an hour. A saved browser trip resumes only when reopened. The optional EventBridge monitor has its own schedule and requires explicit registration and subscription.

## HTTP contract
All endpoints use the /api prefix and JSON. See BASE in backend/tests/test_core.py for an example request. Datetimes are IST without offsets at input. Journey search returns local IST datetimes. Risk calculations include offsets.

| Method | Route | Purpose |
|---|---|---|
| GET | /planner | Local train index, sources and RailRadar configuration flag. No credentials |
| GET | /trains/status?number=&date= | RailRadar single-run report. Optional date means origin date in IST. Omit it to request the current run |
| GET | /trains/search?q=&lang= | Explicit RailRadar train name or number lookup |
| POST | /connections | Ordered timetable pairs. Supply catalog, boardDate, source, dest and optionally first and second. Both numbers are required for railradar |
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

## How Ask Saathi answers

The existing public relay forwards `POST /api/assistant/explain` to Application. The handler resolves the journey and its services. The assistant calls the same pure risk engine as the dashboard, using wheelchair pace for that scenario only. Stale or missing observations stop the advice path. Cutoff and alternative lookups stay deterministic.

For risk and accessibility questions a single Mumbai Bedrock Converse request contains integer transfer minutes, whether an accessible route is needed and eligible action descriptions. It omits names, station codes, train numbers, timestamps, provider payloads and passenger text. The model sees the accessibility flag, so this is still travel context.

Only one complete, allowed action key is accepted. The server renders both languages and all numbers. It returns `source=bedrock` and the model ID only after accepting that key. Timeout, denied access, a disabled model or unexpected output returns `source=rules`. No retry is made. No model output enters the risk engine or the service list.
