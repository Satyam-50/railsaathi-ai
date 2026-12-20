"""Private developer preview. Never imported by the website or Lambda."""
import json
import time
from http.client import HTTPSConnection
from pathlib import Path
from backend.risk_engine.core import calculate

MODEL = "gemini-3.1-flash-lite"
DEMO = dict(source="TATA", via="HWH", dest="NJP", first="D101", second="D202",
            mode="Simulation", arrival="2026-12-20T17:00", departure="2026-12-20T19:45",
            delay=150, onward=0, walk=25, bags=False, kids=False, pace="Standard", age=0)
TIPS = {
    "CHECK": ("Check both trains again.", "दोनों ट्रेनों का समय फिर देखें।", "Dono trains ka time phir check karo."),
    "LATER": ("Check later trains and confirm seats separately.", "अगली ट्रेन देखें और सीट अलग से जाँचें।",
              "Agli train dekho aur seats alag se check karo."),
    "ROUTE": ("Check your platform and walking route.", "प्लैटफ़ॉर्म और रास्ता देख लें।",
              "Platform aur walking route check kar lo.")
}


class Gemini:
    def __init__(self):
        self.next_call = 0
        self.remaining = 10

    def choose(self, key, risk, choices):
        now = time.monotonic()
        if not key or now < self.next_call or not self.remaining:
            return None
        self.next_call = now + 15
        self.remaining -= 1
        # Only an abstract risk class and fixed vocabulary leave the device.
        prompt = (f"Rail connection risk: {risk}. Pick one next action. CHECK means refresh "
                  "times, LATER means look for alternatives, ROUTE means check platforms. "
                  "Reply with exactly one of: " + ", ".join(choices))
        payload = {"contents": [{"parts": [{"text": prompt}]}],
                   "generationConfig": {"temperature": 0, "maxOutputTokens": 128,
                                        "thinkingConfig": {"thinkingLevel": "minimal"}}}
        conn = HTTPSConnection("generativelanguage.googleapis.com", timeout=4)
        try:
            conn.request("POST", f"/v1beta/models/{MODEL}:generateContent", json.dumps(payload),
                         {"Content-Type": "application/json", "x-goog-api-key": key})
            response = conn.getresponse()
            if response.status != 200:
                return None
            candidate, = json.loads(response.read(16384))["candidates"]
            part, = candidate["content"]["parts"]
            code = part["text"].strip()
            if candidate["finishReason"] == "STOP" and code in choices:
                return code
        except Exception:
            return None
        finally:
            conn.close()


def explain(trip, lang, provider, key):
    result = calculate(trip)
    risk = result["risk"]
    if risk == "Uncertain":
        return "Rules", ("Refresh both train times before deciding.",
                         "पहले दोनों ट्रेनों का ताज़ा समय देखें।",
                         "Pehle dono trains ka fresh update lo.")[lang]
    a, n, m = (result[k] for k in ("available", "needed", "margin"))
    gap = abs(m)
    reason = (("short", "कम", "kam") if m < 0 else ("to spare", "अतिरिक्त", "extra"))[lang]
    facts = (f"You need {n} min. That leaves you {gap} min {reason}.",
             f"आपको {n} मिनट चाहिए। आपके पास {gap} मिनट {reason} हैं।",
             f"Aapko {n} min chahiye. Aapke paas {gap} min {reason} hain.")[lang]
    window = ((f"You have {a} min to change.", f"ट्रेन बदलने के लिए {a} मिनट हैं।",
               f"Train badalne ke liye {a} min hain.") if a >= 0 else
              (f"The connection leaves {-a} min before arrival.", f"अगली ट्रेन {-a} मिनट पहले निकलती है।",
               f"Connection {-a} min pehle nikalti hai."))[lang]
    choices = ("LATER" if m < 0 else "ROUTE", "CHECK")
    code = provider.choose(key, risk, choices)
    tip = TIPS[code or choices[0]][lang]
    return ("Gemini" if code else "Rules"), f"{trip['mode']} · {risk}\n{window} {facts}\n{tip}"


def main():
    import tkinter as tk
    from tkinter import ttk, filedialog
    root = tk.Tk()
    root.title("Ask Saathi | Private developer preview")
    root.attributes("-topmost", True)
    root.after(1500, lambda: root.attributes("-topmost", False))
    provider = Gemini()
    trip = DEMO.copy()
    ttk.Label(root, text="Private developer test only · 18+ · supported region\n"
              "Free-tier prompts/responses may be reviewed and used to improve Google products.\n"
              "Only a generic risk category and fixed actions are sent. Never enter passenger details.\n"
              "Use a free-tier key with billing disabled; leave blank for rules.",
              padding=12).pack()
    secret = ttk.Entry(root, show="*", width=48, exportselection=False)
    secret.pack()
    secret.focus_set()
    language = ttk.Combobox(root, values=("English", "हिन्दी", "Hinglish"), state="readonly")
    language.current(0)
    language.pack(pady=10)
    output = tk.StringVar(value="Simulation · TATA → HWH → NJP")
    consent = tk.BooleanVar()
    ttk.Checkbutton(root, text="I am 18+ in a supported region and accept free-tier data use",
                    variable=consent).pack()

    def load():
        path = filedialog.askopenfilename(filetypes=[("Journey JSON", "*.json")])
        if path:
            try:
                data = json.loads(Path(path).read_text("utf8"))
                calculate(data)
                trip.clear()
                trip.update(data)
                output.set("Journey loaded. Select Why this risk?")
            except Exception:
                output.set("Invalid journey. Previous journey retained.")

    def ask():
        source, answer = explain(trip, language.current(), provider, secret.get().strip() if consent.get() else "")
        output.set(source + " · " + answer)

    ttk.Button(root, text="Open local trip JSON", command=load).pack(pady=5)
    ttk.Button(root, text="Why this risk?", command=ask).pack()
    ttk.Label(root, textvariable=output, padding=12, wraplength=440).pack()
    root.mainloop()


if __name__ == "__main__":
    main()
