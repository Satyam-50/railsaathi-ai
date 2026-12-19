# RailSaathi AI · Demo and recording guide

The local cut runs **2 minutes 19.5 seconds**. It uses captures of the working Chromium app, visible control highlights, English captions and synthetic guide narration. For a personal recording, read the same lines in your own voice. Pause after the opening question and the loss of updates. Leave the log on screen long enough to read.

## Set up the recording

1. Use the ordinary **Start-RailSaathi.cmd**. The separate `--check` option verifies startup and then exits. Keep the regular launcher open, use its printed loopback address and disable desktop notifications.
2. Record at 1920 × 1080. Keep source labels in frame. Hide the address bar, private IDs, provider dashboards, terminal paths, accounts and all credentials. The published timetable works without a key. The demo scenario and weather inside it are fictional.
3. Open the [successful SAM job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274) in advance. The prepared cut reproduces the command and actual output excerpt from commit `8de51b2`. Its AWS evidence comes from the GitHub Actions runner. The web browser calls the local Python server separately.

## Shot list and voiceover

| Time | Screen action | Narration |
|---|---|---|
| 00:00–00:06 | Start on the winter railway illustration. Put the question on screen immediately. | Fifteen minutes between trains. Would you try to cross Howrah station in winter fog, or look for another train? |
| 00:06–00:13 | On the regular launcher, show **Timetable planner**. Select Bhubaneswar → Patna Junction on 19 December 2026 and enter 12074 and 12023. | I’m travelling from Bhubaneswar to Patna. RailSaathi lets me choose two trains from a published timetable. |
| 00:13–00:19 | Select **Find connections**. Pause on HWH, 12:40–14:05 and 85 min. | The planner finds Howrah as the interchange. Twelve forty to two oh five gives me eighty-five minutes. |
| 00:19–00:27 | Choose **Check transfer**. Highlight the 13:35 deadline and +55 min scheduled margin. | I need twenty-five minutes to walk and five to board. My deadline is one thirty-five. That leaves fifty-five minutes spare. |
| 00:27–00:34 | Choose **Enter delays**, enter 70 for train one and leave train two at 0. Select **Check connection**. | Timetables can’t tell me if I’m late. If the first train is seventy minutes behind, I can enter that myself. |
| 00:34–00:43 | Hold on −15 min, then the 19:15 departure of 13005, arriving at 03:33 the next day. Keep the timetable disclaimer visible. | Now I’m fifteen minutes short. Train 13005 is a later option, reaching Patna the next morning. I still need to check tickets. |
| 00:43–00:50 | Choose **Find trains → Try demo**. Show the simulation badge on Tatanagar → New Jalpaiguri via Howrah and +135 min. | Let’s stress test a different journey. These are simulated trains. On time, my connection looks comfortable. |
| 00:50–00:57 | Click **High risk**. Show +150 min inbound delay, 15 available, 30 required and −15 min. | I’ll delay the first train by two and a half hours. Now I have fifteen minutes to change, and I need thirty. |
| 00:57–01:04 | Set **Transfer needs → Wheelchair**. Point to the extra 20 min and −35 min. | If I need wheelchair assistance, I can allow twenty extra minutes. The same connection is now thirty-five minutes short. |
| 01:04–01:10 | Scroll to D301 at 20:30 and +10 min spare. Keep the sample label visible. | The first feasible sample departure is eight thirty tonight. Even with assistance, I have ten minutes to spare. |
| 01:10–01:17 | Select **Dense fog**. Show simulated 80 m visibility. The connection margin stays unchanged. | Visibility drops to eighty metres. I should check conditions, but fog alone can’t tell me how late a train will be. |
| 01:17–01:24 | Select **Stop updates**. Return to the outlook and show 35 min ago, Unknown, 50 min and Unknown. | Then the feed goes silent. After thirty-five minutes the margin is unknown. I still need fifty minutes to transfer. |
| 01:24–01:30 | Open **Ask Saathi → Next train?** and show the refresh request. Close with Escape. | Ask Saathi also withholds the next train. A stale recommendation could send me to the wrong platform. |
| 01:30–01:37 | Select **Restore feed** and wait for −35 min and the 20:30 sample departure. | When updates resume, the app checks again. The connection is still at risk, so the later train returns. |
| 01:37–01:43 | Open the bell. Trace High risk → Uncertain → High risk in chronological order, then close. | The history records changes in risk. Repeated readings at the same level don’t create repeated alerts. |
| 01:43–01:50 | Switch to Hindi. Show the 360 px outlook, assistance breakdown and later connections. | Passengers can follow that decision in Hindi on a small screen, with the transfer time broken down step by step. |
| 01:50–01:57 | Display [the local architecture](architecture.svg). Trace the two entry points into the same handler. | The browser calls a local Python handler. AWS SAM builds that same handler as a Lambda function and runs it in Docker. |
| 01:57–02:05 | Show the successful SAM command and seven outputs from the [recorded job](https://github.com/Satyam-50/railsaathi-ai/actions/runs/50488751260/job/155786518274). | Here’s the real GitHub Actions log. Seven events test the disruption sequence and the Howrah timetable, without a cloud deployment. |
| 02:05–02:14 | Highlight Wheelchair, Outage and Restored in the verified log excerpt. Let viewers read the matches. | Look at the match. Thirty-five minutes short, estimates withheld, then thirty-five minutes short again. Exactly what the passenger saw. |
| 02:14–02:19 | End on the project name and author. Leave the final line readable. | RailSaathi gives you a next step when you can act, and an honest warning when the information runs out. |

## If something fails during recording

- **Railway service or weather unavailable** — Keep the schedule, personal delay and sample outage sequence. If a genuine provider shot replaces a section, show two current observations, timestamps and mode. Only describe values visible at recording time. A historical check at Vijayawada cannot establish today's operation.
- **AWS account unavailable** — Keep the local SAM evidence. The [official brief](https://www.wemakedevs.org/aws/winter) explicitly permits local AWS tools. No sign-in, plan change or hosted resource is needed for this cut.
- **Docker unavailable** — Use the verified job excerpt above or the matching **sam** job from [Actions](https://github.com/Satyam-50/railsaathi-ai/actions/workflows/test.yml). Expand the validation and Docker steps. The simple staged Python run on its own does not demonstrate SAM.
- **Weak audio** — Retain the burned-in captions. Re-record the narration in a quiet room if needed. Confirm speech, titles, train numbers and Hindi text are legible at 720p.

## Reproduce the AWS portion

In a credential-free shell with Python 3.12, SAM CLI and Docker running Linux containers, from the repository root run

```powershell
$env:SAM_CLI_TELEMETRY = '0'
$env:AWS_EC2_METADATA_DISABLED = 'true'
python infrastructure/stage.py
sam validate --lint --template infrastructure/template.yaml --region ap-south-1
sam build --template infrastructure/template.yaml --region ap-south-1
python infrastructure/smoke.py --sam --sequence
```

The [driver](../infrastructure/smoke.py) invokes `sam local invoke Application` for each API Gateway event. A first run may need internet to pull public runtime images. Nothing here deploys a stack. The [submission checklist](submission.md) includes a ready-to-paste YouTube description.
