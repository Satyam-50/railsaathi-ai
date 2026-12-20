# AI tools disclosure

Satyam supplied the project concept, architecture diagrams, priorities and acceptance criteria. OpenAI ChatGPT and Codex assisted with planning, writing and reviewing code, localization, the SVG landscape, testing, documentation and the captioned demo. The initial offline install used compatible npm cache and lock metadata. Unrelated workspace entries were removed. No other application source was imported.

The product uses deterministic arithmetic for the risk label and a separate Monte Carlo sensitivity experiment. Ask Saathi has predefined questions and bilingual rule-based responses. If configured, Amazon Bedrock can select a relevant action from an approved list. Only calculated timing facts and approved choices go into that request. The model cannot set schedules, invent platform information or alter the calculated margin.

No railway model was trained, no predictive accuracy is claimed and no real Bedrock invocation or email delivery was used in this verification.

On 18 December 2026, Codex assisted with the Windows launcher, offline setup tests, review of the AWS instructions, optional setup scripts and a cost model using published rate examples. The setup preflight and local safeguards were tested without AWS access. No deployed infrastructure, cloud sign-in or credit balance was verified.

For Phase 3, ChatGPT and Codex helped implement RailRadar normalization, guard against stale updates and repeated alerts, refine the transfer deadline and bilingual interaction, review IAM scope, build SAM and browser acceptance checks, and draft the recording script and submission text. The README screenshots come from the real application running fictional scenarios in Chromium. Railway adapter unit tests use explicitly constructed fixtures. The weather smoke test contacts Open-Meteo independently. The developer is responsible for reviewing the final narration and attribution before submission.

For Phase 4, ChatGPT and Codex assisted with reading public railway tables and provider documentation, normalizing selected schedule facts, planning two-leg journeys, private key entry, accessibility adjustments, weather advisories and browser tests. The planner screenshots show the real UI with public timetable values. The isolated provider browser suite uses a synthetic upstream and is never presented as evidence of a real railway response. No authenticated railway data, model output or seat inventory was used to populate the offline timetable.

Codex assisted with the private Windows launcher, the current-run view, credential isolation, setup diagnostics and additional regression tests. The provider browser test uses a synthetic response. A successful automated build or simulated status check cannot demonstrate that an individual provider key works. No credential screenshot is part of the repository.

On 19 December 2026, work with AI assistance fixed a live adapter defect found with genuine RailRadar data: predicted future departure estimates are now accepted, and only a departed status invalidates a leg. The project also verified a real two-train connection, the monitoring worker and real alternatives with the owner's key in process memory, and updated the deployment approval plan, documentation and tests. All credential handling stayed outside the repository. No cloud resource was created and no AWS identity was verified in that session.


## Final preparation · 19 December 2026

OpenAI ChatGPT and Codex helped with the bilingual outage experience, local request protections, axe-core tests, browser captures, architecture graphic, verification and editorial work. Freebuff assisted with code review and fixes in the 19 December work, including the predicted-departure path. See the [recorded contribution](https://github.com/Satyam-50/railsaathi-ai/commit/d19593d).

The guide cut uses Microsoft Zira Desktop speech synthesis, automated Chromium captures of the local application and FFmpeg encoding. The SAM panel transcribes the command and outputs from [a real Docker job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274). It contains no hosted account footage. The [railway and weather credits](data-sources.md) identify the underlying data sources and restrictions.

The app uses [Next.js](https://github.com/vercel/next.js) and [React](https://github.com/facebook/react) under MIT licences, [Lucide icons](https://lucide.dev/license) under the project's ISC and MIT terms, and [AWS SAM CLI](https://github.com/aws/aws-sam-cli) under Apache 2.0. Verification uses [Playwright](https://github.com/microsoft/playwright) and [axe-core](https://github.com/dequelabs/axe-core). Third-party materials retain their own terms.

Codex assisted with the Ask Saathi review, bilingual phrasing, model selection, scoped policy changes, documentation and mocked tests. Bedrock selects an action only when explicitly enabled. The application supplies the facts and translated wording.

## Gemini developer preview · 20 December 2026

The public website does not call Gemini. Google's current [Gemini API terms](https://aistudio.google.com/docs/terms) state that the free tier may use prompts and responses to improve Google products and may send them to human reviewers; they also say the API is for developers building for professional or business purposes, not consumer use. The terms prohibit submitting personal, sensitive or confidential information. India is an [available region](https://aistudio.google.com/docs/available-regions), and Google's [pricing page](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite#pricing) lists `gemini-3.1-flash-lite` as free of charge on its Free tier. These terms and privacy conditions make the free tier unsuitable for public passenger inference.

The standalone [`private_saathi.py`](../private_saathi.py) desktop preview is for an eligible 18+ developer only. It displays the Google data-use notice and requires consent before a request. Gemini receives only the locally calculated risk category and a fixed set of action labels; station/train identifiers, times, provider data, passenger text and accessibility details stay local. The model can select a predefined action but cannot alter the deterministic risk or invent a schedule, delay or seat availability. Its output is restricted to that action vocabulary, with English, Hindi and Hinglish phrasing generated locally. A 4-second request timeout, 15-second cooldown and ten-call session cap apply. Missing key, invalid model output or provider errors use the rules answer.

No Gemini key was stored in the repository or deployment, and no live Gemini inference is claimed. Production Ask Saathi remains rules-only while Bedrock invocation is blocked.
