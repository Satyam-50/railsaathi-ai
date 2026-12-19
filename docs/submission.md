# RailSaathi AI · Fog Mode

**One-line pitch** — RailSaathi helps passengers decide whether to change trains, check a later service or wait for a reliable update.

## Project description for the submission form

A delayed train leaves me 15 minutes to change platforms at Howrah. I need 30. If I need wheelchair assistance, that becomes 50. And if the last train update is 35 minutes old, should I trust the countdown at all?

I built RailSaathi AI to answer that question in English and Hindi. It matches two trains at an interchange, handles overnight connections and works backwards from departure to show my latest useful arrival. I can adjust the walk, assistance, luggage and time for children. When a transfer no longer fits, RailSaathi ranks later services and makes clear that seats still need checking.

The app records changes in risk. Missing, stale or conflicting updates suspend the verdict and later recommendations. A fresh observation triggers a new calculation. The video shows a published timetable, a manual delay and a separate simulation so anyone can reproduce the same disruption.

I used AWS SAM CLI to build and invoke the Python Lambda locally in Docker. Seven events exercise the same handler as the local app, including signal loss, recovery and a real timetable connection. I did not deploy a cloud stack.

I used OpenAI ChatGPT, Codex and Freebuff for development, design review, translation, testing and documentation. The prepared video uses synthetic English narration.

## YouTube

**Suggested title** — RailSaathi AI | Can I still catch my train? | AWS Winter Hacks 2026 · Fog Mode

**Suggested description**

Two trains. A delayed arrival. A platform change that takes longer than expected. Follow a passenger through Howrah and see how RailSaathi handles a connection at risk, finds a later service and stops giving advice when updates go silent.

The video uses a selected Indian Railways 2026 timetable, a manually entered delay and an explicitly simulated disruption. AWS SAM CLI runs the shared Python Lambda locally in Docker on a GitHub Actions runner. The final sequence shows an excerpt of that job. No hosted AWS services or ticket availability are claimed. This cut uses synthetic English narration.

- 00:00 Would you risk a 15-minute change?
- 00:13 Find the interchange and latest arrival
- 00:27 Enter a delay and check a later train
- 00:43 Try the disruption simulator
- 00:57 Allow time for wheelchair assistance
- 01:10 Fog, lost updates and recovery
- 01:43 Hindi on a small screen
- 01:50 Architecture and AWS SAM evidence

[Public repository](https://github.com/Satyam-50/railsaathi-ai) · [SAM run shown](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274) · [Data credits](data-sources.md) · [AI tools](ai-usage.md)

## Evidence against the official judging criteria

| Criterion | Where the judge can see it |
|---|---|
| Idea and impact | A winter passenger needs to know whether a 15-minute transfer works for their own mobility needs. |
| Built on AWS | At 01:50, the diagram distinguishes local HTTP from AWS SAM. The verified job excerpt shows seven invocations, including outage and recovery. |
| Design and usability | The transfer deadline, one-click demo, spare minutes, mobile Hindi and clear data labels are visible in the cut. |
| Execution | A published train pair, overnight alternative, assistance change, stale warning and restored service all run in the local app. See [tests](testing.md). |
| Demo video | The [timed recording guide](demo.md) follows the passenger’s decision and closes with the SAM results in under three minutes. |

## Local entry and fallback

The [official event brief](https://www.wemakedevs.org/aws/winter) explicitly lists SAM CLI under AWS open-source options and treats local and cloud builds equally. The [rules](https://www.wemakedevs.org/aws/winter/rules) require visible AWS use in the video. Agent Toolkit assisted development. The brief gives no explicit assurance that installing or using that toolkit alone qualifies. The working SAM invocation sequence is the AWS evidence for this entry.

If cloud access is unavailable, keep this exact local version. The timetable, manual delay, disruption, Hindi and recorded SAM output require no account sign-in. With no railway key or provider connection, skip live footage. A previous RailRadar observation cannot establish a current departure. No Bedrock responses, hosted monitoring or SNS delivery are claimed.

## Final checks for the entrant

1. Confirm WeMakeDevs tour registration and Winter Hacks check-in. Confirm the work began during the event, credit dependencies and check licences. The earliest commit in this repository is on 17 December 2026 after the 08:00 IST opening. Only the entrant can attest to when work began.
2. Student verification on AWS Builder Center is mandatory for the event and can be completed before or after submission. The separate Amazon fast-track provision for 2027 and 2028 students has an earlier verification condition. Review section 06 of the rules. Eligibility is determined by the organisers.
3. Review the narration, dates, attribution and personal details. If replacing the guide voice, update the narration disclosure. Upload a cut **under three minutes** to YouTube as public or unlisted. Play the link in a signed-out browser. Test the public repository link too.
4. Submit the repository, video URL and short writeup once through the event form. The event page lists **Sunday 20 December 2026, midnight IST**. Check the countdown on the form and submit early. Save the receipt. This repository does not submit an entry.

After submission, validate walking assumptions with passengers and station staff, test on physical devices with assistive technology and design individual alert consent and reliable delivery before any hosted pilot.
