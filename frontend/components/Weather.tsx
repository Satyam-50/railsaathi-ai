import { useEffect, useState } from "react";
import { CloudSun } from "lucide-react";
import { api, Trip, clock, Risk } from "../services/api";
import { locale } from "../services/locale";

type Forecast = {
  status: "fresh" | "cached" | "stale";
  observed: string;
  fetched: string;
  temperature: number;
  humidity: number;
  visibility: number;
  code: number;
  hours: { time: string; temperature: number; visibility: number }[];
};
type Reading = Forecast | { status: "unavailable" };

function Conditions({ w, hi }: { w: Reading; hi: boolean }) {
  const { t, date, ist } = locale(hi);
  if (w.status === "unavailable")
    return (
      <p role="status">
        {t(
          "Weather unavailable. Check local conditions.",
          "मौसम की जानकारी उपलब्ध नहीं है। स्थानीय स्थिति जाँचें।",
        )}
      </p>
    );
  const code = w.code;
  const condition =
    code < 2
      ? t("Clear", "साफ़")
      : code <= 3
        ? t("Cloudy", "बादल")
        : [45, 48].includes(code)
          ? t("Fog", "कोहरा")
          : code >= 95
            ? t("Thunderstorm", "गरज के साथ बारिश")
            : (code >= 71 && code <= 77) || code === 85 || code === 86
              ? t("Snow", "बर्फ़")
              : t("Precipitation", "वर्षा");
  return (
    <>
      <p>
        <strong>
          {w.status === "fresh"
            ? t("Latest forecast", "ताज़ा पूर्वानुमान")
            : w.status === "cached"
              ? t("Cached forecast", "सहेजा हुआ पूर्वानुमान")
              : t(
                  "Old forecast · refresh failed",
                  "पुराना पूर्वानुमान · नई जानकारी नहीं मिली",
                )}
        </strong>
      </p>
      <p>
        {condition} · {w.temperature}°C · {w.humidity}% {t("humidity", "नमी")} ·{" "}
        {w.visibility} {t("m visibility", "मीटर दृश्यता")}
      </p>
      <small>
        {t("Model time", "मॉडल का समय")} · {date(w.observed)}{" "}
        {clock(w.observed)} {ist}
      </small>
      <small>
        {t("Fetched", "प्राप्त")} · {date(w.fetched)} {clock(w.fetched)} {ist}
      </small>
      <p>{t("Hourly outlook", "प्रति घंटे का पूर्वानुमान")}</p>
      {w.hours.map((h) => (
        <small key={h.time}>
          {date(h.time)} · {clock(h.time)} · {h.temperature}°C · {h.visibility}{" "}
          {t("m", "मीटर")}
        </small>
      ))}
    </>
  );
}

function WeatherAdvice({reading, risk, hi}: {reading: Reading; risk?: Risk; hi: boolean}) {
  const {t} = locale(hi);
  if (reading.status === "unavailable" || reading.status === "stale" || !risk)
    return <p>{t("Check visibility and platform access locally.", "स्थानीय दृश्यता और प्लेटफ़ॉर्म का रास्ता जाँचें।")}</p>;
  const transfer = Date.parse(risk.arrival);
  const nearby = [reading, ...reading.hours].filter(h =>
    Math.abs(Date.parse(("observed" in h ? h.observed : h.time) + "+05:30") - transfer) <= 3600000);
  if (!nearby.length)
    return <p>{t("The transfer falls outside this short forecast. Check again closer to arrival.", "इस पूर्वानुमान में यात्रा का समय शामिल नहीं है। पहुँचने से पहले दोबारा जाँचें।")}</p>;
  if (!nearby.some(h => h.visibility < 1000 || ("code" in h && [45,48].includes(h.code)))) return null;
  return <p role="status"><strong>{t("Low visibility around your transfer.", "ट्रेन बदलते समय कम दृश्यता की संभावना।")}</strong>{" "}
    {risk.risk === "Uncertain" || risk.margin < 20 ?
      t("Check both trains and ask station staff about a later option.", "दोनों ट्रेनें जाँचें और स्टेशन कर्मियों से अगले विकल्प के बारे में पूछें।") :
      t("Recheck the platform and leave extra walking time.", "प्लेटफ़ॉर्म फिर से जाँचें और पैदल चलने के लिए समय रखें।")}</p>;
}

export function Weather({
  p,
  risk,
  hi,
  tick,
}: {
  p: Trip;
  risk?: Risk;
  hi: boolean;
  tick: number;
}) {
  const { t, station } = locale(hi);
  const [reading, report] = useState<Reading>();
  const [retry, refresh] = useState(0);
  const [code, change] = useState(p.via);
  const sim = p.mode === "Simulation";
  useEffect(() => {
    if (sim) return;
    let active = true;
    const load = () => api<Reading>("/weather/" + code)
      .then((w) => {
        if (active) report(w);
      })
      .catch(() => {
        if (active) report({ status: "unavailable" });
      });
    void load();
    const timer = setInterval(() => { if (!document.hidden) void load(); }, 600000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [sim, code, tick, retry]);
  return (
    <section aria-label={t("Weather", "मौसम")}>
      <h2>
        <CloudSun />
        {station(code)} · {t("Weather", "मौसम")}
      </h2>
      {sim ? (
        <p>
          {p.fog
            ? t(
                "Simulated dense fog · 80 m visibility · 10°C · 98% humidity",
                "सिम्युलेशन में घना कोहरा · 80 मीटर दृश्यता · 10°C · 98% नमी",
              )
            : t(
                "Simulated clear skies · 8 km visibility · 16°C · 62% humidity",
                "सिम्युलेशन में साफ़ आसमान · 8 किमी दृश्यता · 16°C · 62% नमी",
              )}
        </p>
      ) : (
        <>
          <div className="chips">{[p.source,p.via,p.dest].map(s =>
            <button type="button" key={s} aria-pressed={code === s}
              onClick={() => {if (s !== code) {report(undefined); change(s);}}}>{s}</button>)}</div>
          {code === p.via && reading && <WeatherAdvice reading={reading} risk={risk} hi={hi} />}
          <p>
            <a href="https://open-meteo.com/" target="_blank" rel="noreferrer">
              Open-Meteo
            </a>{" "}
            ·{" "}
            {t(
              "Current conditions, independent of train data",
              "वर्तमान मौसम, रेल डेटा से स्वतंत्र",
            )}
          </p>
          {reading ? (
            <>
              <Conditions w={reading} hi={hi} />
              {(reading.status === "unavailable" || reading.status === "stale") &&
                <button onClick={() => { report(undefined); refresh(n => n+1); }}>{t("Retry weather", "मौसम फिर से जाँचें")}</button>}
            </>
          ) : (
            <p>{t("Checking weather…", "मौसम की जाँच हो रही है…")}</p>
          )}
        </>
      )}
      <small>
        {t(
          "Context only. No automatic delay added.",
          "केवल जानकारी के लिए। मौसम के कारण देरी नहीं जोड़ी जाती।",
        )}
      </small>
    </section>
  );
}
