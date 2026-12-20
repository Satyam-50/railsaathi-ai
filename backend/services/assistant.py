import os
from backend.risk_engine.core import calculate


def explain(data, services=()):
    j, q, hi = data["trip"], data["q"], data.get("hi")
    if q == "Wheelchair transfer?":
        j = dict(j,pace="Wheelchair")
    r = calculate(j, services)
    if r["risk"] == "Uncertain":
        return {"answer":"पहले समय की पुष्टि करें।" if hi else "Refresh railway estimates first."}
    scope = {
        "Timetable": ("समय सारणी", "Timetable"),
        "Manual": ("दर्ज अनुमान", "Your estimates"),
        "Simulation": ("उदाहरण", "Simulation"),
        "Live": ("रेल अपडेट", "Railway update"),
    }[j["mode"]][0 if hi else 1]
    if q == "Time remaining?":
        when = r["cutoff"][:16].replace("T", " ")
        return dict(answer=(f"{scope} · {j['via']} में {when} IST तक पहुँचें। अंतर {r['margin']} मिनट है।" if hi else
                            f"{scope} · Reach {j['via']} by {when} IST for {j['second']}. Margin {r['margin']} min."))
    if q == "Next train?":
        answer = ("कोई सत्यापित विकल्प नहीं।" if hi else "No confirmed alternative.")
        if r["options"]:
            o = r["options"][0]
            if j["mode"] != "Simulation":
                prefix = "समय सारणी · " if hi else "Timetable only · "
                label = o["name"].split(" · ")[0] if hi else o["name"]
                return dict(answer=prefix + label + " · " + o["departure"][:16].replace("T", " ")
                            + " → " + o["arrival"][:16].replace("T", " ")
                            + (" IST · सीट की पुष्टि नहीं।" if hi else " IST · Seats unverified."))
            answer = ("उदाहरण " + o["name"].split()[0] if hi else "Sample " + o["name"])+" · "+o["departure"][11:16]
        return dict(answer=answer)
    a,n,m = r["available"],r["needed"],r["margin"]
    facts = (f"{a} मिनट उपलब्ध हैं। {n} मिनट चाहिए। अंतर {m} मिनट है।" if hi else
             f"You have {a} min and need {n} min including the buffer. Margin {m} min.")
    # Only approved advice can reach the UI. The model never supplies journey facts.
    reason = (
        ("बदलने के लिए समय कम है।", "The transfer needs more time than you have.") if m < 0 else
        ("अतिरिक्त समय नहीं है।", "There is no spare time.") if m == 0 else
        ("ज़रूरी समय के बाद भी कुछ समय बचता है।", "The estimate leaves some spare time.")
    )[0 if hi else 1]
    actions = {
        "CHECK": ("दोनों ट्रेनों का समय फिर जाँचें।", "Recheck both train timings."),
        "PLATFORM": ("प्लेटफ़ॉर्म और वहाँ तक का रास्ता जाँचें।", "Check the platform and walking route."),
    }
    default = "PLATFORM"
    if m < 0:
        default = "LATER"
        actions.pop("PLATFORM")
        actions["LATER"] = ("बाद की ट्रेनें और सीट की उपलब्धता जाँचें।",
                            "Check later departures and seat availability.")
    wheelchair = j.get("pace") == "Wheelchair"
    if wheelchair:
        actions.pop("PLATFORM", None)
        actions["ACCESS"] = ("स्टेशन पर व्हीलचेयर सहायता और लिफ़्ट की पुष्टि करें।",
                             "Confirm wheelchair assistance and lift access with station staff.")
        if m >= 0:
            default = "ACCESS"
    model = os.getenv("BEDROCK_MODEL")
    selected = _advice(model, a, n, m, wheelchair, actions) if model else None
    source = "Bedrock" if selected else ("गणना" if hi else "Rules")
    tip = actions[selected or default][0 if hi else 1]
    return dict(answer=f"{scope} · {j['via']} · {facts} {reason} {tip} · {source}",
                source="bedrock" if selected else "rules")


def _advice(model, available, needed, margin, wheelchair, actions):
    try:
        import boto3
        from botocore.config import Config
        options = "\n".join(f"{key}: {pair[1]}" for key, pair in actions.items())
        prompt = (
            f"Rail transfer in minutes: available {available}, required {needed}, margin {margin}. "
            f"Accessible route needed: {wheelchair}. Choose the most useful next action. "
            f"Return only its uppercase key.\n{options}"
        )
        client = boto3.client("bedrock-runtime", region_name="ap-south-1",
                              config=Config(connect_timeout=1, read_timeout=2, retries={"max_attempts": 0}))
        reply = client.converse(modelId=model,
                                messages=[{"role": "user", "content": [{"text": prompt}]}],
                                inferenceConfig={"maxTokens": 12, "temperature": 0})
        blocks = reply["output"]["message"]["content"]
        if len(blocks) == 1 and reply.get("stopReason") == "end_turn":
            key = blocks[0]["text"].strip()
            if key in actions:
                return key
    except Exception:
        # Never log prompts, provider messages or request identifiers.
        import logging
        logging.getLogger(__name__).warning("Bedrock advice unavailable, using rules")
    return None
