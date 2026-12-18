import { names } from "./api";

const stations: Record<string, string> = {
  TATA: "टाटानगर",
  HWH: "हावड़ा",
  NJP: "न्यू जलपाईगुड़ी",
  NDLS: "नई दिल्ली",
  CNB: "कानपुर सेंट्रल",
  PRYJ: "प्रयागराज जंक्शन",
  PNBE: "पटना जंक्शन",
  BSB: "वाराणसी जंक्शन",
  RNC: "राँची",
  LKO: "लखनऊ",
};
const words: Record<string, string> = {
  Comfortable: "पर्याप्त समय",
  Tight: "कम समय",
  Critical: "बहुत कम समय",
  "High risk": "अधिक जोखिम",
  Uncertain: "अनिश्चित",
  Normal: "सामान्य",
  Missed: "ट्रेन छूटी",
  Fresh: "ताज़ा",
  Reduced: "कम भरोसा",
  Unreliable: "अनिश्चित जानकारी",
  Stale: "पुरानी जानकारी",
  Missing: "जानकारी नहीं",
  Simulation: "सिम्युलेशन",
  Live: "लाइव",
  Manual: "मैनुअल",
  Journey: "यात्रा",
  Alternatives: "विकल्प",
  Simulator: "सिम्युलेटर",
  "Saved journeys": "सहेजी यात्राएँ",
  "How it works": "यह कैसे काम करता है",
  Alerts: "सूचनाएँ",
  Plan: "यात्रा बनाएँ",
  Assistant: "साथी से पूछें",
  "Why this risk?": "यह जोखिम क्यों है?",
  "Next train?": "अगली ट्रेन कौन सी है?",
  "Wheelchair transfer?": "व्हीलचेयर के साथ कितना समय लगेगा?",
  "Time remaining?": "कितना समय है?",
  "D101 · Steel Express": "D101 · स्टील एक्सप्रेस",
  "D202 · Darjeeling Mail": "D202 · दार्जिलिंग मेल",
  "D301 • North Bengal": "D301 • उत्तर बंगाल",
  "D302 • Teesta Night": "D302 • तीस्ता नाइट",
  "D303 • Himalayan Mail": "D303 • हिमालयन मेल",
};

export function locale(hi: boolean) {
  const t = (en: string, h: string) => (hi ? h : en);
  const word = (s: string) => (hi ? (words[s] ?? s) : s);
  const station = (s: string) => (hi ? stations[s] : names[s]) || s;
  const date = (s: string) =>
    new Date(s.slice(0, 10) + "T12:00").toLocaleDateString(
      hi ? "hi-IN" : "en-GB",
      { day: "numeric", month: "short", year: "numeric" },
    );
  return {
    t,
    word,
    station,
    date,
    min: t("min", "मिनट"),
    ist: t("IST", "भारतीय समय"),
  };
}
