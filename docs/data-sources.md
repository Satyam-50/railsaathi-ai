# Data provenance and railway access

## Train information

The supplied scenario uses Tatanagar, Howrah and New Jalpaiguri. Its train identifiers, times, delays, alternatives and example weather are fictional. The ten station coordinates in data/stations.json are approximate and intended for area forecasts. The project has no affiliation with Indian Railways, CRIS or IRCTC.

| Source investigated | What it provides | Decision |
|---|---|---|
| [NTES](https://enquiry.indianrail.gov.in/ntes/) and [Indian Railways guidance](https://wcr.indianrailways.gov.in/ministry/our-department/preview/482) | Passenger enquiries about running status | Use it to check times manually. No general-purpose public API permission was verified. Do not scrape it. |
| [IRCTC TIES policy, section 2](https://contents.irctc.co.in/en/TIES_Policy.pdf) | Registered enquiry services including schedules, availability and PNR | The enumerated services do not establish running-status access. Verify scope with IRCTC before committing to a contract. |
| [RailRadar developer API](https://railradar.in/docs/live-train-status) and [provider background](https://railradar.in/about) | Independent tracking service combining crowdsourced GPS and compiled data. Its documented live route accepts a train number, run start date and bearer authentication. | A direct adapter is included and tested with synthetic fixtures. Confirm quotas, attribution, permissible caching and redistribution first. No provider account or key was used. |

### Connecting RailRadar

Request a server-side bearer API key from [RailRadar](https://railradar.in/docs/authentication) with permission for the [station board](https://railradar.in/docs/station-live-board), [two live train lookups](https://railradar.in/docs/live-train-status), [station search](https://railradar.in/docs/search-stations) and [trains between stations](https://railradar.in/docs/trains-between-stations). Confirm rights for display, caching and polling, plus quota and price, before sending requests. An IRCTC passenger login is unnecessary. No subscription has been purchased.

After building the app, use a clean Windows PowerShell session with no cloud configuration. The desktop launcher intentionally strips all provider settings. For an authorized test only, run the following from the project root. Enter the token privately at the masked prompt. It lives in the process environment while the server runs. Never paste it into a command, issue or chat.

```powershell
$env:RAIL_PROVIDER = 'railradar'
try {
    $env:RAILRADAR_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'RailRadar key' -AsSecureString)).Password
    python serve.py 8081
} finally {
    Remove-Item Env:RAILRADAR_API_KEY, Env:RAIL_PROVIDER -ErrorAction SilentlyContinue
}
```

Open [the provider test server](http://127.0.0.1:8081), select **Plan journey → Live**, find the stations and enter both train numbers and exact scheduled interchange dates and times. Compare the results with the provider and railway. Record only redacted timing differences. Use Ctrl+C to stop. Health reports configuration presence only.

1. The adapter requests the eight-hour board. It requires a unique match at the interchange, a halt, a valid run start date plus stop day offset, and an upcoming or at-station event for each leg.
2. It verifies origin dates, ordered stops, sequences and scheduled times against both running train records. Each must be live. It rejects early estimates, exceptions, schedule-only runs and missing timestamps. This deliberately excludes many future trips, including trains that have not started.
3. Delay comes from the interchange estimate or observed arrival. Round arrival delay up and departure delay down to whole minutes. Age uses the older provider timestamp. A fresher update for just one leg can change the margin without making the other observation younger.
4. The separate timetable query uses the interchange departure date. Up to five feasible direct alternatives can appear. A next-day arrival uses the provider's stop day offsets. No following-day departure search, confirmed running status for alternatives, ticket eligibility or seat availability is implied.

An uncached calculation can use four requests before retries. Station search is separate. Live mode refreshes in the browser every minute. The adapter caches validated observations for 30 seconds and station searches for five minutes. It allows one retry after 100 ms on transport failures or HTTP 502–504, with a 1.25 s socket timeout per attempt. It never follows a redirect with a bearer token. Caches are bounded and process-local.

### Live gateway contract

Set RAIL_URL to an authorized HTTPS endpoint and RAIL_TOKEN to its server-side bearer token. This is a two-leg normalization endpoint. A raw single-train API URL will not work. The request includes source, via, dest, first, second, arrival and departure. Arrival and departure are scheduled local interchange datetimes. Return an object with these keys.

| Field | Meaning |
|---|---|
| stamp | UTC epoch milliseconds of the older of the two underlying observations |
| delay | Integer minutes late for arrival at the interchange, 0–2880 |
| onward | Integer minutes late for departure from the interchange, 0–2880 |

Send an explicit cancelled flag or exceptions array to invalidate a run. A new provider can implement observe, search and optional timetable methods behind the same boundary. The gateway does not supply timetable or station search results. Use the built-in station list.

A duplicate, late, malformed or timed-out update can reuse a validated reading with its original observation time. Cancellation or an explicit run exception drops the cached verdict. A monitor can also use its previous valid snapshot. The UI withholds alternatives after 30 completed minutes of silence and offers manual correction on HTTP 503. No samples enter Manual or Live mode.

## Weather

[Open-Meteo](https://open-meteo.com/en/docs) supplies model conditions around the interchange via its forecast endpoint. The app requests Asia/Kolkata time, temperature, relative humidity, visibility, weather code and an hourly outlook. It displays both model and fetch timestamps. These are conditions around the present time, even when the entered journey is on another date. Check [usage terms](https://open-meteo.com/en/terms) before operating publicly.

A separate per-station lock suppresses duplicate concurrent fetches. A successful response is cached for ten minutes. On refresh failure a clearly marked stale value is allowed for up to 30 minutes from retrieval. After that the display switches to unavailable. Simulation never calls the weather provider. No weather field changes a railway delay or risk margin.
