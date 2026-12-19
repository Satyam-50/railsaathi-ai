# RailSaathi AI · Fog Mode

## Project description

A winter delay at Howrah leaves me with fifteen minutes between trains. Is that enough if I need help changing platforms? What if the last update is half an hour old?

I built RailSaathi AI to answer those questions in English and Hindi. A passenger selects two trains by name or number and supplies a personal transfer time. The planner checks operating days and finds shared stops, including changes after midnight. The included 2026 timetable extract covers ten real services across eight stations. The planner shows the latest arrival that still works, explains the minutes needed for walking, assistance, luggage and boarding, and ranks feasible later departures when a timetable is available. If updates go stale, RailSaathi pauses recommendations. When a fresh observation arrives, it recalculates and records the change.

The interactive demo uses a fictional Tatanagar–Howrah–New Jalpaiguri journey. Manual planning works without cloud credentials. A live RailRadar adapter separates individual current runs from two-train observations. On 19 December 2026, a genuine check of 12616 and 12622 changing at Vijayawada returned fresh estimates, a +131 minute comfortable margin and five real later trains. The same live observation ran through the local HTTP server and the monitoring worker. Automated tests use fixtures. Published schedules and clearly labeled sample disruptions stay separate from live data. Weather comes from Open-Meteo when available. A seeded simulation illustrates uncertainty without claiming predictive accuracy.

I used AWS SAM CLI to build and invoke the same Python Lambda locally in Docker. The test sequence covers normal travel, delay, wheelchair assistance, lost updates and recovery, then checks a published Howrah connection and its scheduled margin. The template defines optional monitoring with EventBridge, DynamoDB and SNS. No cloud stack was deployed, and no hosted AWS resource, email delivery or Bedrock call was verified.

I used OpenAI ChatGPT and Codex for implementation, translation, design review, testing and documentation.

## Review against the judging criteria

| Criterion | Evidence to show | Remaining gap |
|---|---|---|
| Idea and impact | A 15-minute connection turns into a 35-minute shortfall with assistance. | Validate walking assumptions with passengers and station staff. |
| Built on AWS | Show the matching successful SAM build and local Lambda invocations in Actions. Show the matching UI and terminal results. | Scheduled monitoring and email are proposed hosted integrations. Do not claim observed delivery. |
| Design and usability | One-click demo, deadline, Hindi, high-contrast states and keyboard controls. | Rehearse on a physical phone and verify with a screen reader. |
| Execution | Browser requests, overnight rollover, stale recovery, provider failure, numerical checks and CI. Genuine RailRadar two-train check, local HTTP response, monitoring worker and real alternatives were verified on 19 December 2026. | The provider key is a personal sandbox quota of 500 requests per month. Hosted AWS and email delivery remain unverified. |
| Demo video | [Timed script and shot list](demo.md) includes real AWS tooling. | Record, narrate and verify the final cut. |

## Priorities before submission

1. Check registration, event check-in, Builder Center profile and required student verification. Check the [current rules](https://www.wemakedevs.org/aws/winter/rules), including event dates, originality and attribution. Student fast-track eligibility has additional timing conditions.
2. Record the [2:40 demo](demo.md). Include the actual SAM job. Add captions if possible. Keep the final video below three minutes.
3. Upload to YouTube as public or unlisted. Verify playback and [repository access](https://github.com/Satyam-50/railsaathi-ai) in a signed-out browser. Review the writeup and [AI disclosure](ai-usage.md). Submit once using the event form before the [20 December midnight IST cutoff](https://www.wemakedevs.org/aws/winter). Save the receipt. Nothing here submits an entry.
4. If time permits, test on a small phone with a screen reader. Continue field validation of mobility assumptions and a delivery outbox with individual consent before a hosted pilot. A genuine two-train comparison is now verified. Never delay the local demo for a paid subscription.
