import { useEffect, useRef, useState } from "react";
import { Radio } from "lucide-react";
import { api, clock } from "../services/api";
import { locale } from "../services/locale";

type Report = {
  provider: string; number: string; origin: string; stamp?: string; age?: number;
  state: "running" | "stale" | "unobserved" | "exception";
  currentLocation?: string; nextHalt?: string; delay?: number;
};

export function TrainStatus({ first, second, hi }: { first:string; second:string; hi:boolean }) {
  const { t, station, date, ist, min } = locale(hi);
  const [report, show] = useState<Report>();
  const [busy, wait] = useState(false);
  const [failed, warn] = useState(false);
  const [elapsed, advance] = useState(0);
  const requested = useRef(0);
  useEffect(() => {
    if (!report?.stamp) return;
    const timer = setInterval(() => advance(Math.floor((Date.now() - requested.current) / 60000)), 15000);
    return () => clearInterval(timer);
  }, [report]);
  const age = (report?.age ?? 0) + elapsed;
  const stale = report?.state === "stale" || age > 30;
  async function check(number:string) {
    wait(true); show(undefined); warn(false);
    try {
      const data = await api<Report>("/trains/status?number=" + encodeURIComponent(number));
      requested.current = Date.now();
      advance(0);
      show(data);
    } catch {
      warn(true);
    } finally {
      wait(false);
    }
  }
  const numbers = Array.from(new Set([first.trim(), second.trim()].filter(n => /^[0-9]{3,10}$/.test(n))));
  return <section className="coverage">
    <h2><Radio/>{t("Running now", "वर्तमान स्थिति")}</h2>
    <p>{t("Enter either train number to check its current run. Your selected journey may be on another date.",
          "किसी एक ट्रेन का नंबर भरकर उसकी वर्तमान स्थिति जाँचें। आपकी यात्रा की तारीख अलग हो सकती है।")}</p>
    <div className="chips">
      {numbers.map(n => <button type="button" key={n} disabled={busy} onClick={() => check(n)}>
        {t("Track ", "स्थिति देखें ")}{n}
      </button>)}
    </div>
    <div role="status">
      {busy && <p>{t("Checking RailRadar…","RailRadar पर जाँच जारी…")}</p>}
      {failed && <p>{t("Status unavailable. Check the number, connection or quota. Verify with NTES.",
        "स्थिति उपलब्ध नहीं है। नंबर, इंटरनेट और सेवा सीमा जाँचें। NTES से पुष्टि करें।")}</p>}
      {report && numbers.includes(report.number) && <>
        <p><strong>{report.number} · {report.provider}</strong><br/>
          {t("Origin date", "प्रारंभ तिथि")} · {date(report.origin)}</p>
        {stale ? <p>{t("Old report. Check NTES before relying on this train.", "पुरानी जानकारी। पहले NTES से जाँचें।")}</p>
          : report.state === "exception" ? <p>{t("Service change reported. Confirm with the railway.", "सेवा में बदलाव की सूचना है। रेलवे से पुष्टि करें।")}</p>
          : report.state !== "running" ? <p>{t("No verified running observation for this service.", "इस ट्रेन की वर्तमान स्थिति की पुष्टि नहीं हुई।")}</p>
          : <>
            <strong>{t("Running", "चल रही है")}</strong>
            {report.delay != null && <p>{report.delay < 0 ? t("Running early","समय से पहले") : t("Reported delay","दर्ज देरी")} · {Math.abs(report.delay)} {min}</p>}
            {report.currentLocation && <p>{t("Last reported near","पिछली सूचना")} · {station(report.currentLocation)}</p>}
            {report.nextHalt && <p>{t("Next stop","अगला स्टेशन")} · {station(report.nextHalt)}</p>}
          </>}
        {report.stamp && <small>{date(report.stamp)} · {clock(report.stamp)} {ist} · {age} {t("min ago","मिनट पहले")}</small>}
        <small>{t("One train’s delay cannot establish a transfer margin.", "एक ट्रेन की देरी से कनेक्शन का समय तय नहीं किया जा सकता।")}</small>
      </>}
    </div>
  </section>;
}
