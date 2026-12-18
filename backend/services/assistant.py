import os
from backend.risk_engine.core import calculate


def explain(data, services=()):
    j, q, hi = data["trip"], data["q"], data.get("hi")
    if q == "Wheelchair transfer?":
        j = dict(j,pace="Wheelchair")
    r = calculate(j, services)
    if r["risk"] == "Uncertain":
        return {"answer":"पहले समय की पुष्टि करें।" if hi else "Refresh railway estimates first."}
    if q == "Next train?":
        answer = ("कोई सत्यापित विकल्प नहीं।" if hi else "No confirmed alternative.")
        if r["options"]:
            o = r["options"][0]
            if j["mode"] == "Live":
                prefix = "समय सारणी · " if hi else "Timetable only · "
                return dict(answer=prefix + o["name"] + " · " + o["departure"][:16].replace("T", " "))
            answer = ("उदाहरण " + o["name"].split()[0] if hi else "Sample " + o["name"])+" · "+o["departure"][11:16]
        return dict(answer=answer)
    a,n,m = r["available"],r["needed"],r["margin"]
    facts = (f"{a} मिनट उपलब्ध हैं। {n} मिनट चाहिए। अंतर {m} मिनट है।" if hi else
             f"You have {a} min and need {n} min including the buffer. Margin {m} min.")
    choices = (["समय की पुष्टि करें।","अगली ट्रेनें जाँचें।","प्लेटफ़ॉर्म जाँचें।"] if hi else
               ["Confirm timings.","Check later trains.","Confirm your platform."])
    index = 1 if m<0 else 2
    source = "गणना" if hi else "Rules"
    if os.getenv("BEDROCK_MODEL"):
        try:
            import boto3
            prompt = f"{facts} Select one relevant advice index for this transfer from {choices}. Reply only 0, 1 or 2."
            reply = boto3.client("bedrock-runtime").converse(modelId=os.environ["BEDROCK_MODEL"],
                messages=[{"role":"user","content":[{"text":prompt}]}],
                inferenceConfig={"maxTokens":5,"temperature":0})
            choice = int(reply["output"]["message"]["content"][0]["text"])
            if choice in (0,index):
                index,source = choice,"Bedrock"
        except Exception:
            pass
    return dict(answer=f"{facts} {choices[index]} · {source}")
