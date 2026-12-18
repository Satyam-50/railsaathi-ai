# Record RailSaathi AI in 2 minutes 40 seconds

Use a 16:9 window, turn off notifications and enlarge the browser enough for the margin to be legible. Start with the English demo. Keep the **Simulation** label visible. Rehearse the five AWS events first and have the results open in another tab. Hide usernames, terminal paths, secrets and account details. Leave 20 seconds of headroom for pauses.

## Shot list and narration

| Time | What to show | Say this |
|---|---|---|
| 0:00–0:15 | Open the Howrah journey. Point to the two stations and the Simulation label. | “Imagine going home in winter. Your first train is late. You need to know whether you can actually change trains at Howrah. I built RailSaathi to answer that question.” |
| 0:15–0:32 | Open **Plan journey**. Show both train fields and dates. Choose **Try demo journey**. | “I enter both trains and the dates at the interchange, even across midnight. For this demonstration I’m using a fictional journey from Tatanagar to New Jalpaiguri.” |
| 0:32–0:48 | Highlight +135, then **Arrive by 19:15**. | “There are 165 minutes between trains. I need 25 minutes to walk and five to board. I have 135 minutes spare. My arrival deadline is 7:15.” |
| 0:48–1:06 | Click **High risk**. Show −15, then the 20:30 service and its next-day arrival. | “Now add a 150-minute delay. I arrive at 7:30, fifteen minutes too late for my transfer. The first feasible sample train leaves at 8:30, with thirty minutes spare.” |
| 1:06–1:24 | Under **Transfer needs**, choose **Wheelchair**. Point to 50 required, −35 and +10. | “With wheelchair assistance I allow twenty extra minutes. The original transfer is now thirty-five minutes short. The later train still works on paper, with just ten minutes left. Assistance needs confirmation.” |
| 1:24–1:45 | Click **Dense fog**, **Stop updates**, then **Restore feed**. Show the warning and the returning options. Open the bell, then close. | “Fog alone doesn’t tell me how late a train is. After thirty-five minutes of silence, RailSaathi withholds recommendations. When updates return, it recalculates. The bell shows what changed.” |
| 1:45–2:02 | Expand the sensitivity explanation. Switch to **हिंदी**. Open **साथी से पूछें** and choose the first question. | “I can explore how timing errors affect the result across five thousand trials. The trials use assumptions and can’t predict my actual odds. I can also read the reasoning in Hindi.” |
| 2:02–2:30 | Show the SAM job below. Zoom into the command and the five output lines, especially Outage and Restored. | “Here’s the same calculation running through AWS SAM CLI. It builds my Python Lambda and invokes it locally in Docker with API Gateway events. The five cases match the interface, including the outage. Scheduled monitoring and SNS are defined in the template and remain off.” |
| 2:30–2:40 | Return to RailSaathi. Close the dialog, switch to **EN** and point to the later train. | “Now I know when to ask for help, which service to check next, and when the information is too old to trust.” |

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

If Docker is unavailable, show the [actual SAM job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50289397099/job/155115430928). Expand **Stage and validate** and **Run Lambda in Docker without deployment**. Search the log for “first alternative”. Show the SAM invocation command, then scroll through the five verdicts. Say that this ran on the GitHub Actions runner. Do not show a direct Python invocation as evidence of SAM. No hosted cloud claim is needed.

For a last rehearsal, play the exported video once muted to check text size, then with audio to check pacing. Verify the duration is under three minutes. Use the [submission checklist](submission.md).
