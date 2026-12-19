# Record RailSaathi AI in 2 minutes 40 seconds

Open the production build at the printed localhost address. Use a 16:9 window with notifications hidden. Prepare the matching green GitHub Actions SAM job in a second tab, already expanded. Keep account information, terminal paths and credentials off screen. Use a readable zoom and leave 20 seconds for pauses.

## Genuine live shot · verified on 19 December 2026

The whole script stays under three minutes; this shot replaces part of the schedule explanation, so the total does not grow. Use it only when two active trains have a valid live observation on recording day. Start the live launcher and check that the screen does not show the key prompt. In the planner choose a source and destination that share a junction with two running trains; on 19 December 2026 the verified example was Nagpur (NGP) to Chennai Central (MAS) on 19 December 2026 with 12616 and 12622, change at Vijayawada (BZA). Choose **Find connections**, **Check transfer**, then **Check live status**. Show the two provider estimates, the margin and the later trains. Say “These are real RailRadar estimates for both trains. The arrival was four minutes early and the next train was sixty minutes late, so my margin is comfortable. The later trains are candidates only. I still check tickets and operation with the railway.” Never record the key prompt, dashboard, terminal headers or a private journey ID. If no valid pair is live, keep the offline sequence below and say the adapter was verified separately on 19 December 2026.

## Shot list and narration

| Time | Show | Narrate |
|---|---|---|
| 0:00–0:16 | Open the planner. Show the timetable source, Bhubaneswar to Patna and 19 Dec 2026. | “When fog delays my train, a platform change becomes a decision. How late can I arrive and still catch the next train? I built RailSaathi to help answer that in English and Hindi.” |
| 0:16–0:34 | Enter 12074 and 12023, choose **Find connections**, then **Check transfer**. | “These services are from the published 2026 timetable. RailSaathi finds their shared stop at Howrah. The times are scheduled. I still need current railway updates.” |
| 0:34–0:51 | Point to 85, 30, +55, then **Arrive by 13:35**. | “I have eighty-five minutes on paper. With my walking time and a boarding buffer, I need thirty. For a two-oh-five departure, my latest arrival is one thirty-five.” |
| 0:51–1:10 | Click **Enter delays**. Enter 70 for train one. Leave the second delay at zero. Submit and point to 13005. | “Here I enter a hypothetical seventy-minute delay manually. Now I am fifteen minutes short. A later scheduled train reaches Patna the next morning. I still have to confirm that it runs and that I can board.” |
| 1:10–1:27 | Open **Ask Saathi → Time remaining?**, close, then **Find trains → Try demo**. Select **High risk** and **Wheelchair**. | “The assistant uses the same deadline. Now I am switching into a separate, fictional demo. Wheelchair assistance adds twenty minutes to the transfer budget.” |
| 1:27–1:50 | Click **Dense fog**, **Stop updates**, then **Restore feed**. Switch to **हिंदी**. | “Fog alone cannot tell us how late a train will be. When reports go stale the app withdraws recommendations. Fresh information restores them. A separate sensitivity check runs five thousand illustrative trials. It cannot predict my actual odds.” |
| 1:50–2:25 | Switch to the SAM log. Zoom in on the invocation and the two timetable lines. Point to Outage and Restored. | “The same Python handler runs through AWS SAM CLI in local Docker containers on GitHub Actions. Here are the eighty-five minutes at Howrah and the fifty-five-minute margin. These other events test disruption and recovery. DynamoDB, scheduled monitoring and SNS are prepared in the template. I have not deployed them.” |
| 2:25–2:40 | Return to RailSaathi. Switch to EN and show the alternatives and their warning. | “The passenger gets a deadline, a later service to investigate, and a clear warning when the data is too old. That is the decision I want to make easier.” |

## Show AWS without deploying

The [official brief](https://www.wemakedevs.org/aws/winter) includes local AWS SAM CLI. On a machine with Python 3.12, SAM CLI and Docker running Linux containers, use the project root. Use a clean shell without cloud credentials.

```powershell
$env:SAM_CLI_TELEMETRY = '0'
$env:AWS_EC2_METADATA_DISABLED = 'true'
python infrastructure/stage.py
sam validate --lint --template infrastructure/template.yaml --region ap-south-1
sam build --template infrastructure/template.yaml --region ap-south-1
python infrastructure/smoke.py --sam --sequence
```

If Docker is unavailable, show the [latest successful checks](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml) for the Phase 4 commit and select **sam**. Expand **Stage and validate** and **Run Lambda in Docker without deployment**. Search the log for “first alternative”. Show the SAM invocation command, then scroll through five demo verdicts and two timetable assertions. Say that this ran on the GitHub Actions runner. Do not show a direct Python invocation as evidence of SAM. No hosted cloud claim is needed.

For a last rehearsal, play the exported video once muted to check text size, then with audio to check pacing. Verify the duration is under three minutes. Use the [submission checklist](submission.md).
