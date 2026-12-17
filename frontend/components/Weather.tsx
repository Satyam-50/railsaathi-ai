import { useEffect, useState } from "react";
import { CloudSun } from "lucide-react";
import { api, Trip, clock } from "../services/api";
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

export function Weather({
  p,
  hi,
  tick,
}: {
  p: Trip;
  hi: boolean;
  tick: number;
}) {
  const { t, station } = locale(hi);
  const [reading, report] = useState<Reading>();
  const sim = p.mode === "Simulation";
  useEffect(() => {
    if (sim) return;
    let active = true;
    api<Reading>("/weather/" + p.via)
      .then((w) => {
        if (active) report(w);
      })
      .catch(() => {
        if (active) report({ status: "unavailable" });
      });
    return () => {
      active = false;
    };
  }, [sim, p.via, tick]);
  return (
    <section aria-label={t("Weather", "मौसम")}>
      <h2>
        <CloudSun />
        {station(p.via)} · {t("Weather", "मौसम")}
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
            <Conditions w={reading} hi={hi} />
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
