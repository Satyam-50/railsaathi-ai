import os

from backend.risk_engine.core import calculate

MODEL_ID = "mistral.ministral-3-3b-instruct"


def explain(data, services=()):
    j, q, hi = data["trip"], data["q"], data.get("hi")
    if q == "Wheelchair transfer?":
        j = dict(j,pace="Wheelchair")
    r = calculate(j, services)
    if r["risk"] == "Uncertain":
        return dict(source="rules", answer=(
            "ताज़ा जानकारी नहीं है। पहले दोनों ट्रेनों का समय फिर से जाँचें।" if hi else
            "I don’t have a recent update. Refresh both train times before deciding."))
    scope = {
        "Timetable": ("समय सारणी", "Timetable"),
        "Manual": ("दर्ज अनुमान", "Your estimates"),
        "Simulation": ("उदाहरण", "Simulation"),
        "Live": ("रेल अपडेट", "Railway update"),
    }[j["mode"]][0 if hi else 1]
    if q == "Time remaining?":
        when = r["cutoff"][:16].replace("T", " ")
        return dict(source="rules", answer=(f"{scope} · {j['via']} में {when} IST तक पहुँचें। अंतर {r['margin']} मिनट है।" if hi else
                            f"{scope} · Reach {j['via']} by {when} IST for {j['second']}. Margin {r['margin']} min."))
    if q == "Next train?":
        answer = ("मुझे इस जानकारी में कोई बाद की ट्रेन नहीं मिली। रेलवे से फिर जाँचें।" if hi else "I can’t find a later connection in these results. Check the railway timetable.")
        if r["options"]:
            o = r["options"][0]
            if j["mode"] != "Simulation":
                prefix = "समय सारणी · " if hi else "Timetable only · "
                label = o["name"].split(" · ")[0] if hi else o["name"]
                return dict(source="rules", answer=prefix + label + " · " + o["departure"][:16].replace("T", " ")
                            + " → " + o["arrival"][:16].replace("T", " ")
                            + (" IST · सीट की पुष्टि नहीं।" if hi else " IST · Seats unverified."))
            answer = ("उदाहरण " + o["name"].split()[0] if hi else "Sample " + o["name"]) + " · " + o["departure"][:16].replace("T", " ") + " IST"
        return dict(source="rules", answer=answer)
    a,n,m = r["available"],r["needed"],r["margin"]
    wheelchair = j.get("pace") == "Wheelchair"
    if a < 0:
        gap = (f"दूसरी ट्रेन आपके पहुँचने से {-a} मिनट पहले निकलने वाली है।" if hi else
               f"The onward train is due to leave {-a} min before you arrive.")
    else:
        gap = (f"ट्रेन बदलने के लिए आपके पास {a} मिनट हैं।" if hi else
               f"You have {a} min to change trains.")
    need = (f"व्हीलचेयर सहायता के साथ {n} मिनट चाहिए।" if hi else
            f"Allow {n} min including wheelchair assistance.") if wheelchair else (
            f"बफ़र मिलाकर आपको {n} मिनट चाहिए।" if hi else f"You need {n} min including the buffer.")
    reason = (
        (f"आपको {-m} मिनट और चाहिए।", f"You’re {-m} min short.") if m < 0 else
        ("एक भी मिनट अतिरिक्त नहीं है।", "That leaves no time to spare.") if m == 0 else
        (f"सिर्फ़ {m} मिनट बचेंगे।", f"That leaves just {m} min to spare.") if r["risk"] in ("Tight", "Critical") else
        (f"इसके बाद भी {m} मिनट बचेंगे।", f"That leaves {m} min to spare.")
    )[0 if hi else 1]
    facts = f"{gap} {need}"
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
    if wheelchair:
        actions.pop("PLATFORM", None)
        actions["ACCESS"] = ("स्टेशन पर व्हीलचेयर सहायता और लिफ़्ट की पुष्टि करें।",
                             "Confirm wheelchair assistance and lift access with station staff.")
        if m >= 0:
            default = "ACCESS"
    model = os.getenv("BEDROCK_MODEL")
    selected = _advice(model, a, n, m, wheelchair, actions) if model == MODEL_ID else None
    source = ("Bedrock की सलाह" if hi else "Bedrock advice") if selected else ("गणना" if hi else "Rules")
    tip = actions[selected or default][0 if hi else 1]
    answer = f"{scope} · {j['via']} · {facts} {reason} {tip} · {source}"
    if selected:
        return dict(answer=answer, source="bedrock", model=model)
    return dict(answer=answer, source="rules")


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
