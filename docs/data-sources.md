# Data provenance and railway access

## Train information

The supplied scenario uses Tatanagar, Howrah and New Jalpaiguri. Its train identifiers, times, delays, alternatives and example weather are fictional. The station coordinates in data/stations.json are approximate and intended for area forecasts. The project has no affiliation with Indian Railways, CRIS or IRCTC.

| Source investigated | What it provides | Decision |
|---|---|---|
| [NTES](https://enquiry.indianrail.gov.in/ntes/) and [Indian Railways guidance](https://wcr.indianrailways.gov.in/ministry/our-department/preview/482) | Passenger enquiries about running status | Use it to check times manually. No general-purpose public API permission was verified. Do not scrape it. |
| [IRCTC TIES policy, section 2](https://contents.irctc.co.in/en/TIES_Policy.pdf) | Registered enquiry services including schedules, availability and PNR | The enumerated services do not establish running-status access. Verify scope with IRCTC before committing to a contract. |
| [RailRadar developer API](https://railradar.in/docs/live-train-status) and [provider background](https://railradar.in/about) | Independent tracking service combining crowdsourced GPS and compiled data. Its documented live route accepts a train number, run start date and a bearer token. | A direct adapter is included and tested with synthetic fixtures. Authenticated station, train, schedule, timetable and single-run checks were verified on 18 December 2026, under the free sandbox quota. A genuine two-train live check was verified on 19 December 2026 for 12616 Grand Trunk Express and 12622 Tamil Nadu Express changing at Vijayawada (BZA): fresh estimates, a +131 minute comfortable margin and five real later trains. Confirm attribution, permissible caching and redistribution before operating publicly. |

### Published timetable

[Indian Railways Trains at a Glance 2026](https://rb.indianrailways.gov.in/show-directorate/preview/228) supplies the small offline index. The [Jan Shatabdi table](https://rb.indianrailways.gov.in/uploads/directorate/coaching/TAG_2026/Janshatabdi_Exp.pdf) covers 12021–12024 and 12073–12074. [Table 12](https://rb.indianrailways.gov.in/uploads/directorate/coaching/TAG_2026/12.pdf) covers selected stops of 13005, 13009, 12331 and 18103. The file data/timetable.json contains normalized schedule facts. Each service lists number, name, ISO weekdays at origin and selected stops with arrival, departure and optional day index starting at one. A null event is outside the selected segment. Only 2026 boarding and originating dates are accepted for this edition.

This is a dated extract covering eight stations. It omits many intermediate stops and does not reflect special services, diversions, cancellations or later revisions. Absence from this index cannot rule out another service. Recheck the source edition, operation days, times and publication rights before expanding or refreshing the data. Use NTES or railway staff to check the actual journey.

### Access and terms reviewed on 18 December 2026

[RailRadar plans](https://railradar.in/pricing) list a non-commercial sandbox at ₹0 with 500 requests per month and 30 per minute. Monthly Developer, Growth and Scale prices are ₹999, ₹2,999 and ₹6,999, with 30,000, 100,000 and 250,000 requests. Confirm the current price and whether your use qualifies before signing up. [Terms](https://railradar.in/terms) cover display in your own application and restrict bulk redistribution, resale, credential sharing and competing data services. This independent provider is not an official Indian Railways feed. No general right to republish the provider dataset is assumed.

IRCTC TIES requires formal onboarding. Its general website category lists ₹10 lakh integration and ₹5 lakh annual commitment plus taxes, with other conditions and categories. There is no basis to assume access to live tracking from that policy. [IndianRailAPI](https://app.indianrailapi.com/info/disclaimer) describes educational use. Neither service has been activated. No railway site was scraped.

### Connecting RailRadar

Request a server-side bearer API key from [RailRadar](https://railradar.in/docs/authentication) with permission for [train search](https://railradar.in/docs/search-trains), [route details](https://railradar.in/docs/get-train-details), the [station board](https://railradar.in/docs/station-live-board), [two live train lookups](https://railradar.in/docs/live-train-status), [station search](https://railradar.in/docs/search-stations) and [trains between stations](https://railradar.in/docs/trains-between-stations). Confirm rights for display, caching and polling, plus quota and price, before sending requests. An IRCTC passenger login is unnecessary. No subscription has been purchased.

Double-click **Start-RailSaathi-Live.cmd** from Windows File Explorer. In the local window, use **Ctrl+V** to paste the key from the [developer dashboard](https://railradar.in/developers) and click **Save and Verify**. The launcher makes a fresh lookup for 12074 before writing the key to the current user's Windows Credential Manager under `RailSaathiAI/RailRadar`. A rejected replacement leaves the previous entry intact. A restricted session can run without persistence. No key is accepted by the local HTTP server, stored in project files or exported to child processes.

A saved key is verified again at launch. Select **Stop and change key** to replace it or **Forget saved key** to remove the local copy. Revoke any exposed key on the provider dashboard. Closing the setup window stops the local server. The regular offline launcher ignores the saved credential.

An unauthenticated train lookup returns HTTP 401. Authenticated station, train, schedule, timetable and single-run lookups were verified on 18 December 2026 with the free sandbox quota of 500 requests per month and 30 per minute. On 19 December 2026, a genuine two-train live check for 12616 and 12622 at Vijayawada (BZA) returned a fresh observation, a +131 minute comfortable margin and five real later trains. For a step-by-step example, plan Nagpur (NGP) to Chennai Central (MAS) on 19 December 2026 with those two numbers and choose the Vijayawada change. Live checks return HTTP 503 with a specific reason when the provider has no valid interchange estimate yet, for example before a run starts.

With verified lookup access, enter station codes and select two trains by name or number with the search buttons. Choose the boarding date, **Find connections**, **Check transfer**, then **Check live status**. Check both start dates, halt times and the age of both reports against the provider. Record only redacted differences. Use **Pause monitoring** or close the live setup window to stop checks. On a separately configured server the configuration flag alone does not prove access.

In **Running now**, select **Track** next to a number to query the [current train run](https://railradar.in/docs/live-train-status) without relying on another train. This costs one request on a cache miss before retries. The server reuses a result for up to 60 seconds. Check the origin date because an overnight service may have departed yesterday. The last reported station, next stop and delay appear only when supplied. Cancellations, scheduled-only runs, mismatched identifiers and stale reports cannot establish a current delay. The two-train assessment separately validates both estimates at the interchange.

1. The adapter requests the eight-hour board. It requires a unique match at the interchange, a halt, a valid run start date plus stop day offset, and an upcoming or at-station event for each leg.
2. It verifies origin dates, ordered stops, sequences and scheduled times against both running train records. Each must be live. It accepts provider estimates marked as predicted, including a future predicted departure, but rejects a deprecated status or a recorded departure from the interchange for the second leg. It rejects exceptions, schedule-only runs and missing timestamps. This deliberately excludes many future trips, including trains that have not started.
3. Delay comes from the interchange estimate or observed arrival. Round arrival delay up and departure delay down to whole minutes. Age uses the older provider timestamp. A fresher update for just one leg can change the margin without making the other observation younger.
4. Selected pairs query direct alternatives for the scheduled onward date and the following day. Standalone live entry checks only the scheduled day. A next-day arrival uses station day offsets. No seat inventory, ticket validity or live status is inferred for any alternative.

The [quota rules](https://railradar.in/docs/rate-limits) count even unsuccessful requests with valid credentials. Allow for two route calls, two alternative-service calls and three calls per uncached live observation, plus lookups and retries. At five-minute intervals, twelve observations alone can use 36 requests. Browser monitoring pauses when hidden and stops after one hour. Station searches cache for five minutes, train names ten minutes, selected alternatives fifteen minutes, schedule details an hour and validated observations thirty seconds. The adapter retries transport errors and HTTP 502–504 once after 100 ms. The per-attempt RailRadar socket timeout is 2.5 seconds. Redirects are refused. The local rolling limit counts retries, respects exhaustion headers and backs off on HTTP 429. It is per process. A monthly exhaustion signal pauses requests for a day. A multi-worker deployment needs a shared quota counter and a per-user budget.

### Live gateway contract

Set RAIL_URL to an authorized HTTPS endpoint and RAIL_TOKEN to its server-side bearer token. This is a two-leg normalization endpoint. A raw single-train API URL will not work. The request includes source, via, dest, first, second, arrival and departure. Arrival and departure are scheduled local interchange datetimes. Return an object with these keys.

| Field | Meaning |
|---|---|
| stamp | UTC epoch milliseconds of the older of the two underlying observations |
| delay | Integer minutes late for arrival at the interchange, 0–2880 |
| onward | Integer minutes late for departure from the interchange, 0–2880 |

Send an explicit cancelled flag or exceptions array to invalidate a run. A new provider can implement observe, search and optional timetable methods behind the same boundary. The gateway does not supply timetable or station search results. Use the built-in station list.

Duplicate readings retain their original age. Failed, regressing or conflicting readings leave the old times provisional and suppress recommendations. Cancellation or an explicit run exception drops the cached verdict. A monitor can also use its previous valid snapshot. The UI withholds alternatives after 30 completed minutes of silence and offers manual correction on HTTP 503. No samples enter Manual or Live mode.

## Weather

[Open-Meteo](https://open-meteo.com/en/docs) supplies model conditions near the selected station via its forecast endpoint. The app requests Asia/Kolkata time, temperature, relative humidity, visibility, weather code and an hourly outlook. It displays both model and fetch timestamps. These are conditions around the present time, even when the entered journey is on another date. Check [usage terms](https://open-meteo.com/en/terms) before operating publicly.

A separate per-station lock suppresses duplicate concurrent fetches. A successful response is cached for ten minutes. On refresh failure a clearly marked stale value is allowed for up to 30 minutes from retrieval. After that the display switches to unavailable. Simulation never calls the weather provider. For nearby transfer times, forecast visibility below 1,000 metres or a fog code prompts a platform check and, for a tight or uncertain change, a later-service check. This is a precautionary UI threshold. No weather field changes a railway delay or risk margin. Unknown stops require coordinates from a recently loaded provider route in the same process.
