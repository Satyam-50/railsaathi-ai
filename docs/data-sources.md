# Data provenance and railway access

## Train information

The supplied scenario uses Tatanagar, Howrah and New Jalpaiguri. Its train identifiers, times, delays, alternatives and example weather are fictional. The ten station coordinates in data/stations.json are approximate and intended for area forecasts. The project has no affiliation with Indian Railways, CRIS or IRCTC.

| Source investigated | What it provides | Decision |
|---|---|---|
| [NTES](https://enquiry.indianrail.gov.in/ntes/) and [Indian Railways guidance](https://wcr.indianrailways.gov.in/ministry/our-department/preview/482) | Passenger enquiries about running status | Use it to check times manually. No general-purpose public API permission was verified. Do not scrape it. |
| [IRCTC TIES policy, section 2](https://contents.irctc.co.in/en/TIES_Policy.pdf) | Registered enquiry services including schedules, availability and PNR | The enumerated services do not establish running-status access. Verify scope with IRCTC before committing to a contract. |
| [RailRadar developer API](https://railradar.in/docs/live-train-status) and [provider background](https://railradar.in/about) | Independent tracking service combining crowdsourced GPS and compiled data. Its documented live route accepts a train number, run start date and bearer authentication. | Candidate for a licensed gateway. Confirm quotas, attribution, permissible caching and redistribution first. No provider account or key was used. |

### Live gateway contract

Set RAIL_URL to an authorized HTTPS endpoint and RAIL_TOKEN to its server-side bearer token. This is a two-leg normalization endpoint. A raw single-train API URL will not work. The request includes source, via, dest, first, second, arrival and departure. Arrival and departure are scheduled local interchange datetimes. Return an object with these keys.

| Field | Meaning |
|---|---|
| stamp | UTC epoch milliseconds of the older of the two underlying observations |
| delay | Integer minutes late for arrival at the interchange, 0–2880 |
| onward | Integer minutes late for departure from the interchange, 0–2880 |

For RailRadar, resolve both trains' actual origin dates before making two requests. The interchange date can differ from the origin date. Validate each train, run date, station order, halt, schedule, exceptions and timestamp. Require a station-specific arrival or departure estimate. A train's current delay elsewhere cannot establish its future departure from the interchange. Reject incomplete, early, cancelled, diverted or ambiguous journeys. A provider failure must never become a zero-minute delay. Never substitute the HTTP retrieval time for the underlying observation time.

The adapter rejects future updates and retains the newest validated reading on late, duplicate or malformed responses. The last-known value can be reused within the same warm process. Scheduled monitors have a stored fallback. A cold API process without a reading returns HTTP 503 and the UI offers manual entry. The browser refuses a response older than its last live reading. No verified alternative service or seat inventory is available in manual or live mode.

## Weather

[Open-Meteo](https://open-meteo.com/en/docs) supplies model conditions around the interchange via its forecast endpoint. The app requests Asia/Kolkata time, temperature, relative humidity, visibility, weather code and an hourly outlook. It displays both model and fetch timestamps. These are conditions around the present time, even when the entered journey is on another date. Check [usage terms](https://open-meteo.com/en/terms) before operating publicly.

A separate per-station lock suppresses duplicate concurrent fetches. A successful response is cached for ten minutes. On refresh failure a clearly marked stale value is allowed for up to 30 minutes from retrieval. After that the display switches to unavailable. Simulation never calls the weather provider. No weather field changes a railway delay or risk margin.
