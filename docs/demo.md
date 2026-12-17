# Three-minute recording guide

The optional local walkthrough is a silent 72-second rehearsal assembled from screenshots. Video and build output are excluded from Git. Record the running app and actual AWS evidence for the final submission.

| Time | Screen and narration |
|---|---|
| 0:00–0:15 | “My first train is late. I need to know whether I can change trains at Howrah and what to do if I miss it.” |
| 0:15–0:35 | Show Plan journey, the interchange dates and mobility options. Choose Try demo journey. Point out the simulation label. |
| 0:35–0:50 | Explain the 25-minute walk and five-minute buffer. The on-time margin is 135 minutes. |
| 0:50–1:15 | Click High risk. Arrival moves to 19:30. Point to the 19:45 connection, the 15-minute shortfall and 20:30 sample service. |
| 1:15–1:35 | Choose Wheelchair. Required time becomes 50 minutes. The later train now has 10 minutes spare. |
| 1:35–2:00 | Stop updates. Explain why the app suspends the verdict. Restore feed and open the bell. |
| 2:00–2:15 | Show the Hindi summary. Explain why visibility never adds a fabricated delay. |
| 2:15–2:40 | Only after an authorized deployment, show an actual Lambda request, persisted risk event and CloudWatch execution. Redact account, trip and recipient details. |
| 2:40–2:50 | “A delay matters differently to every passenger. RailSaathi shows how much time you need and when to check another train.” |

If AWS evidence is unavailable, describe the local prototype honestly. Verify the event rules before submission.
