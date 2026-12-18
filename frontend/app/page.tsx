"use client";
import { useEffect, useState, useRef } from "react";
import {
  TrainFront,
  Bookmark,
  Plus,
  Moon,
  Sun,
  Bell,
  ArrowRight,
  CalendarDays,
  ShieldCheck,
  TriangleAlert,
  Radio,
  MessagesSquare,
  X,
  FlaskConical,
  MapPin,
  Info,
  Clock3,
} from "lucide-react";
import { demo, Trip, Risk, api, clock } from "../services/api";
import { Planner } from "../components/Planner";
import { TransferWindow } from "../components/TransferWindow";
import { Lab } from "../components/Lab";

import { locale } from "../services/locale";
import { Weather } from "../components/Weather";

type Snapshot = {
  p: Trip;
  r: Risk;
  age: number | null;
  stamp: number;
  cached: boolean;
};
export default function Home() {
  const [p, set] = useState(demo),
    [snapshot, show] = useState<Snapshot>(),
    [error, warn] = useState("");
  const [dialog, open] = useState(""),
    [dark, theme] = useState(false),
    [hi, language] = useState(false);
  const [saved, save] = useState<Trip[]>([]),
    [history, log] = useState<string[]>([]),
    [alerts, subscribe] = useState(true);
  const [receipt, confirmSave] = useState("");
  const [answer, say] = useState(""),
    [tick, refresh] = useState(0);
  const requestId = useRef(0);
  const modal = useRef<HTMLDialogElement>(null),
    previous = useRef(""),
    last = useRef<Record<string, number>>({});
  const feed = useRef<Trip | null>(null);
  const { t, word, station, date, min, ist } = locale(hi);
  useEffect(() => {
    document.documentElement.lang = hi ? "hi" : "en";
    document.title = hi
      ? "RailSaathi AI | रेल यात्रा योजना"
      : "RailSaathi AI | Connection planner";
  }, [hi]);
  const [manualFallback, forceManual] = useState(false);
  const sim = p.mode === "Simulation";
  const r = snapshot?.r;
  function change(next: Trip) {
    feed.current = null;
    warn("");
    confirmSave("");
    previous.current = "";
    last.current = {};
    log([]);
    show(undefined);
    set({ ...next });
    open("");
    window.scrollTo(0, 0);
  }
  useEffect(() => {
    requestId.current++;
    if (dialog) modal.current?.showModal();
    else modal.current?.close();
  }, [dialog]);
  useEffect(() => {
    const timer = setTimeout(() => {
      try {
        const entries: unknown = JSON.parse(localStorage.getItem("trips") || "[]");
        if (Array.isArray(entries)) save(entries.filter((s) =>
          s && typeof s.arrival === "string" && typeof s.departure === "string"
          && typeof s.first === "string" && typeof s.second === "string"
          && ["Simulation", "Live", "Manual"].includes(s.mode)
          && Number.isFinite(s.stamp)).slice(0, 15));
      } catch {
        warn("Browser storage unavailable");
      }
    });
    const poll = setInterval(() => refresh((n) => n + 1), 60000);
    return () => {
      clearTimeout(timer);
      clearInterval(poll);
    };
  }, []);
  useEffect(() => {
    let active = true;
    const timer = setTimeout(async () => {
      warn("");
      try {
        const query =
          p.mode === "Manual"
            ? { ...p, age: Math.floor((Date.now() - p.stamp) / 60000) }
            : feed.current || p;
        const result = await api<
          Risk & { latest?: Trip & { cached?: boolean } }
        >(sim ? "/simulate" : "/risk/calculate", query);
        if (!active) return;
        if (result.latest) {
          if (feed.current && result.latest.stamp < feed.current.stamp)
            throw Error("503");
          feed.current = result.latest;
        }
        show({
          p,
          r: result,
          cached: result.latest?.cached ?? false,
          age: result.latest ? result.latest.age : query.age,
          stamp: sim
            ? Date.now() - (p.age || 0) * 60000
            : result.latest?.stamp || p.stamp,
        });
        if (previous.current !== result.risk) {
          const now = Date.now();
          if (
            !previous.current ||
            previous.current === "Uncertain" ||
            result.risk === "Comfortable" ||
            now - (last.current[result.risk] || 0) > 30000
          ) {
            log((h) =>
              [
                new Date().toLocaleTimeString("en-GB", {
                  timeZone: "Asia/Kolkata",
                }) +
                  " IST · " +
                  result.risk +
                  " · " +
                  result.margin +
                  " min",
                ...h,
              ].slice(0, 20),
            );
            last.current[result.risk] = now;
          }
          previous.current = result.risk;
        }
      } catch (e) {
        if (active) {
          show(undefined);
          warn((e as Error).message);
        }
      }
    }, 90);
    return () => {
      clearTimeout(timer);
      active = false;
    };
  }, [p, tick, sim]);
  function persist(list: Trip[]) {
    try {
      localStorage.setItem("trips", JSON.stringify(list));
      save(list);
      confirmSave("");
      open("Saved journeys");
    } catch {
      warn("Cannot save. Allow local storage.");
    }
  }
  const failure =
    error === "503"
      ? t(
          "Railway feed unavailable. Enter delays manually.",
          "रेल डेटा नहीं मिला। देरी मैनुअल रूप से भरें।",
        )
      : error === "400"
        ? t(
            "Check train IDs, dates and walking time (1–240 min).",
            "ट्रेन संख्या, तारीख और पैदल समय (1–240 मिनट) जाँचें।",
          )
        : error.includes("storage")
          ? t(
              "Browser storage unavailable.",
              "ब्राउज़र में सहेजना संभव नहीं है।",
            )
          : t(
              "Service unavailable. Check your connection.",
              "सेवा उपलब्ध नहीं है। इंटरनेट कनेक्शन जाँचें।",
            );
  const safe = r?.risk === "Comfortable",
    unknown = r?.risk === "Uncertain";
  const action = unknown
    ? t(
        "Refresh your estimates before relying on this transfer.",
        "समय की फिर से जाँच करें।",
      )
    : safe
      ? t(
          "You have time to change trains at " + station(p.via) + ".",
          station(p.via) + " में ट्रेन बदलने के लिए पर्याप्त समय है।",
        )
      : r && r.margin < 0
        ? t(
            "Check later services before changing your plans.",
            "अगली ट्रेनों की जाँच करें।",
          )
        : t(
            "Head directly to your next train. Confirm the platform.",
            "अगली ट्रेन का प्लेटफ़ॉर्म जाँचें।",
          );
  const age = snapshot?.age;
  const menu = [
    "Journey",
    "Alternatives",
    "Simulator",
    "Saved journeys",
    "How it works",
  ];
  function navigate(m: string) {
    if (m === "Journey") window.scrollTo(0, 0);
    else if (m === "Simulator" && sim)
      document.getElementById("lab")?.scrollIntoView();
    else open(m);
  }
  const options = (
    <>
      <h2>
        <TrainFront /> {t("Later connections", "अगली ट्रेनें")}
      </h2>
      {r?.options.length ? (
        r.options.map((o, i) => (
          <div key={o.departure + o.name} className="option">
            {i === 0 && <span className="earliest">{t("Earliest feasible departure", "समय के अनुसार पहला विकल्प")}</span>}
            <strong>{word(o.name)}</strong>
            <div>
              {clock(o.departure)} · {date(o.departure)} → {clock(o.arrival)} · {date(o.arrival)}
            </div>
            <b>
              +{o.margin} {t("min spare", "मिनट शेष")}
            </b>
          </div>
        ))
      ) : (
        <p>
          {unknown
            ? t("Refresh railway data first.", "पहले रेल डेटा ताज़ा करें।")
            : sim
              ? t(
                  "No feasible later sample trains.",
                  "बाद की कोई उपयुक्त उदाहरण ट्रेन नहीं है।",
                )
              : t(
                  "No verified alternatives available for this journey.",
                  "कोई सत्यापित विकल्प नहीं मिला।",
                )}
        </p>
      )}
      <p>
        {sim
          ? t(
              "Illustrative direct services only. ",
              "सीधी ट्रेनें केवल उदाहरण हैं। ",
            )
          : r?.options.length
            ? t("RailRadar timetable only. Running status of these trains is unverified. ",
                "केवल RailRadar की समय सारणी। इन ट्रेनों की मौजूदा स्थिति की पुष्टि नहीं हुई है। ")
            : ""}
        {t(
          "Confirm timetable, ticket validity and seats with the railway.",
          "समय, टिकट की वैधता और सीटों की पुष्टि रेलवे से करें।",
        )}
      </p>
    </>
  );
  return (
    <div className={dark ? "dark shell" : "shell"}>
      <header>
        <nav>
          <strong className="brand">
            <i>
              <TrainFront />
            </i>
            RailSaathi <b>AI</b>
          </strong>
          <div className="links">
            {menu.map((m, i) => (
              <button
                className={(dialog ? m === dialog : i === 0) ? "selected" : ""}
                key={m}
                onClick={() => navigate(m)}
              >
                {hi
                  ? [
                      "यात्रा",
                      "विकल्प",
                      "सिम्युलेटर",
                      "सहेजी यात्राएँ",
                      "विधि",
                    ][i]
                  : m}
              </button>
            ))}
          </div>
          <div className="tools">
            <button onClick={() => language(!hi)}>{hi ? "EN" : "हिंदी"}</button>
            <button
              title={t("Toggle theme", "थीम बदलें")}
              onClick={() => theme(!dark)}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
            <button
              title={t("Alert history", "पुरानी सूचनाएँ")}
              onClick={() => open("Alerts")}
            >
              <Bell />
              {alerts && history.length > 1 && <em />}
            </button>
          </div>
        </nav>
      </header>
      <main>
        <div className="hero">
          <div className="tag">
            {sim ? <FlaskConical /> : <Radio />}
            {sim
              ? t("Simulation mode · Sample data", "सिम्युलेशन · उदाहरण डेटा")
              : p.mode === "Manual"
                ? t("Manual · Your estimates", "मैनुअल · आपका अनुमान")
                : !r
                  ? t("Live · No verified update", "लाइव · सत्यापित अपडेट नहीं")
                  : snapshot?.cached
                    ? t("Live · Last known update", "लाइव · पिछला अपडेट")
                    : t("Live · " + (r.provider || "Railway provider"), "लाइव · " + (r.provider === "RailRadar" ? "RailRadar" : "रेल डेटा सेवा"))}
          </div>
          <h1>
            {station(p.source)} <ArrowRight /> {station(p.dest)}
          </h1>
          <div className="meta">
            <span>
              <MapPin />
              {t("Via", "बदलें")} {station(p.via)}
            </span>
            <span>
              <CalendarDays />
              <span suppressHydrationWarning>{date(p.arrival)}</span>
            </span>
          </div>
          <div className="actions">
            <button
              className="primary"
              onClick={() => {
                forceManual(false);
                open("Plan");
              }}
            >
              <Plus />
              {t("Plan journey", "यात्रा बनाएँ")}
            </button>
            <button
              onClick={() =>
                persist(
                  [p, ...saved.filter((s) => s.stamp !== p.stamp)].slice(0, 15),
                )
              }
            >
              <Bookmark />
              {t("Save journey", "सहेजें")}
            </button>
          </div>
        </div>
        <div className="grid">
          <div>
            {error ? (
              <section role="alert">
                {failure}{" "}
                <button
                  onClick={() => {
                    forceManual(true);
                    open("Plan");
                  }}
                >
                  {t("Edit manually", "मैनुअल बदलाव करें")}
                </button>{" "}
                <button onClick={() => refresh((n) => n + 1)}>
                  {t("Retry", "फिर प्रयास करें")}
                </button>
              </section>
            ) : !r ? (
              <section className="loading" role="status">
                {t("Calculating transfer…", "समय की गणना जारी…")}
              </section>
            ) : (
              <>
                <section aria-live="polite" aria-busy={snapshot?.p !== p}>
                  <div className="row">
                    <h2>{t("Connection outlook", "कनेक्शन की स्थिति")}</h2>
                    <small className="freshness">
                      <Radio />
                      {snapshot?.p !== p
                        ? t("Updating…", "अपडेट जारी…")
                        : word(r.quality)}{" "}
                      ·{" "}
                      {age == null
                        ? t("No update", "अपडेट नहीं")
                        : age + t(" min ago", " मिनट पहले")}
                    </small>
                  </div>
                  <div
                    className={
                      "status " +
                      (safe
                        ? "green"
                        : unknown
                          ? "grey"
                          : r.margin < 0
                            ? "red"
                            : "amber")
                    }
                  >
                    {safe ? <ShieldCheck /> : <TriangleAlert />}
                    <div>
                      <h3>{word(r.risk)}</h3>
                      {action}
                    </div>
                  </div>
                  {r.quality !== "Fresh" && (
                    <p role="alert">
                      {t(
                        "Data quality · " +
                          r.quality.toLowerCase() +
                          ". Times and margin are provisional. Verify with the station.",
                        "डेटा की स्थिति · " +
                          word(r.quality) +
                          "। समय अनुमानित है। स्टेशन से पुष्टि करें।",
                      )}
                    </p>
                  )}
                  <div className="metrics">
                    {[r.available, r.needed, r.margin].map((n, i) => (
                      <div key={i}>
                        {
                          (hi
                            ? ["उपलब्ध", "ज़रूरी", "अतिरिक्त"]
                            : [
                                "Available time",
                                "Required time",
                                "Transfer margin",
                              ])[i]
                        }
                        <strong>
                          {i === 2 && n > 0 ? "+" : ""}
                          {n} <span>{min}</span>
                        </strong>
                      </div>
                    ))}
                  </div>
                  <TransferWindow trip={snapshot?.p || p} risk={r} hi={hi} />
                  <div className="row foot">
                    <button
                      className="plain"
                      onClick={() => open("How it works")}
                    >
                      <Info />
                      {t("How is this calculated?", "गणना कैसे होती है?")}
                    </button>
                    <button
                      className="plain"
                      onClick={() => {
                        say("");
                        open("Assistant");
                      }}
                    >
                      <MessagesSquare />
                      {t("Ask Saathi", "साथी से पूछें")}
                    </button>
                  </div>
                </section>
                {!safe && !unknown && <section>{options}</section>}
                <section>
                  <h2>
                    <Clock3 />
                    {t("Journey timeline", "यात्रा का समय")} · {ist}
                  </h2>
                  {[r.arrival, r.departure].map((s, i) => (
                    <div className="leg" key={s + i}>
                      <TrainFront />
                      <div>
                        <strong>
                          {sim
                            ? word(i ? p.second : p.first)
                            : i
                              ? p.second
                              : p.first}
                        </strong>
                        <p>
                          {station(i ? p.via : p.source)} →{" "}
                          {station(i ? p.dest : p.via)}
                        </p>
                      </div>
                      <div>
                        <strong>{clock(s)}</strong>
                        <p>
                          {i ? t("Departs", "प्रस्थान") : t("Arrives", "आगमन")}{" "}
                          · {date(s)}
                        </p>
                      </div>
                    </div>
                  ))}
                  <p>
                    {t("Scheduled at", "निर्धारित समय ·")} {station(p.via)} ·{" "}
                    {clock(p.arrival)} → {clock(p.departure)} ·{" "}
                    {sim
                      ? t("Simulated", "सिम्युलेशन")
                      : p.mode === "Manual"
                        ? t("Entered", "दर्ज")
                        : t("Observed", "अवलोकन")}{" "}
                    {age == null
                      ? "—"
                      : new Date(snapshot?.stamp || p.stamp).toLocaleString(
                          hi ? "hi-IN" : "en-GB",
                          { timeZone: "Asia/Kolkata" },
                        )}{" "}
                    {ist}
                  </p>
                </section>
              </>
            )}
          </div>
          <div>
            {sim ? (
              <Lab hi={hi} p={p} set={set} />
            ) : (
              <section>
                <h2>
                  {word(p.mode)} {t("estimates", "अनुमान")}
                </h2>
                <p>
                  {t(
                    "Confirm times with the railway. Live journeys refresh every minute while open.",
                    "समय की पुष्टि रेलवे से करें। पेज खुला रहने पर लाइव यात्रा हर मिनट अपडेट होती है।",
                  )}
                </p>
                <button
                  onClick={() => {
                    forceManual(false);
                    open("Plan");
                  }}
                >
                  {t("Update estimates", "अनुमान बदलें")}
                </button>{" "}
                <button onClick={() => change(demo())}>
                  {t("Try demo journey", "उदाहरण यात्रा देखें")}
                </button>
              </section>
            )}
            {alerts && history.length > 1 && (
              <button className="notice" onClick={() => open("Alerts")}>
                <Bell />
                {r ? word(r.risk) : t("Checking", "जाँच जारी")} · {r?.margin ?? "–"}{" "}
                {min} · {t("History", "इतिहास")}
              </button>
            )}
            <Weather p={p} key={p.mode + p.via} tick={tick} hi={hi} />
          </div>
        </div>
        <footer>
          RailSaathi AI · {t("Fog Mode", "कोहरा मोड")}{" "}
          <button onClick={() => open("How it works")}>
            {t("Method & sources", "विधि और स्रोत")}
          </button>
        </footer>
      </main>
      <dialog ref={modal} onCancel={() => open("")} aria-label={word(dialog)}>
        <button
          className="close"
          title={t("Close", "बंद करें")}
          onClick={() => open("")}
        >
          <X />
        </button>
        {dialog === "Plan" && (
          <Planner
            hi={hi}
            trip={
              manualFallback && p.mode === "Live" ? { ...p, mode: "Manual" } : p
            }
            submit={change}
          />
        )}
        {dialog === "Simulator" && (
          <button onClick={() => change(demo())}>
            {t("Start a simulated journey", "उदाहरण यात्रा शुरू करें")}
          </button>
        )}
        {dialog === "Alternatives" && options}
        {dialog === "Saved journeys" && (
          <>
            <h2>{word("Saved journeys")}</h2>
            <p>
              {t(
                "Stored on this device. Open a journey to resume monitoring.",
                "इस डिवाइस पर सहेजी गई हैं। निगरानी के लिए यात्रा खोलें।",
              )}
            </p>
            {p.mode === "Live" && (
              <>
                <button
                  onClick={async () => {
                    try {
                      const result = await api<{ id: string }>("/journeys", p);
                      confirmSave(result.id);
                    } catch {
                      confirmSave("failed");
                    }
                  }}
                >
                  {t(
                    "Register current live trip with server for 24 h",
                    "लाइव यात्रा को सर्वर पर 24 घंटे के लिए दर्ज करें",
                  )}
                </button>
                <p>
                  {receipt === "failed"
                    ? t(
                        "Unable to register. Check provider settings.",
                        "पंजीकरण नहीं हुआ। डेटा सेवा जाँचें।",
                      )
                    : receipt &&
                      t(
                        "Private journey ID (24 h) ",
                        "निजी यात्रा आईडी (24 घंटे) ",
                      ) + receipt}
                </p>
              </>
            )}
            {saved.length === 0 &&
              t("No saved journeys yet.", "कोई यात्रा नहीं सहेजी गई।")}
            {saved.map((s, i) => (
              <div key={i} className="row">
                <button onClick={() => change(s)}>
                  {s.source} → {s.dest} · {date(s.arrival)} · {word(s.mode)}
                </button>
                <button onClick={() => persist(saved.filter((x) => x !== s))}>
                  {t("Remove", "हटाएँ")}
                </button>
              </div>
            ))}
          </>
        )}
        {dialog === "Alerts" && (
          <>
            <h2>{t("Risk history", "जोखिम का इतिहास")}</h2>
            <label>
              <input
                type="checkbox"
                checked={alerts}
                onChange={() => subscribe(!alerts)}
              />
              {t(
                "Show in-app changes while open",
                "पेज खुला रहने पर बदलाव दिखाएँ",
              )}
            </label>
            {!history.length && <p>{t("No changes yet.", "अभी कोई बदलाव नहीं है।")}</p>}
            {history.map((h, i) => (
              <p key={i}>
                {hi
                  ? h
                      .replace(
                        /Comfortable|Tight|Critical|High risk|Uncertain/g,
                        word,
                      )
                      .replace("IST", ist)
                      .replace("min", min)
                  : h}
              </p>
            ))}
            <p>
              {t(
                "Email requires a configured AWS monitor.",
                "ईमेल के लिए AWS निगरानी चालू होनी चाहिए।",
              )}
            </p>
          </>
        )}
        {dialog === "How it works" && (
          <>
            <h2>{word("How it works")}</h2>
            <p>
              {t(
                "Departure − arrival − transfer requirement = spare minutes. Walking, assistance, luggage, children and a 5 minute safety buffer count toward the requirement.",
                "प्रस्थान − आगमन − ट्रेन बदलने का समय = बचे हुए मिनट। पैदल समय, सहायता, सामान, बच्चों और सुरक्षा के लिए 5 अतिरिक्त मिनट का ध्यान रखा जाता है।",
              )}
            </p>
            <p>
              {t(
                "Comfortable ≥20 · Tight 5–19 · Critical 0–4 · High risk below 0. Uncertainty increases at 5 and 15 minutes. Missing updates or more than 30 minutes without one suspend the verdict.",
                "पर्याप्त समय ≥20 · कम समय 5–19 · बहुत कम समय 0–4 · 0 से कम पर अधिक जोखिम। 5 और 15 मिनट पर अनिश्चितता बढ़ती है। डेटा न हो या 30 मिनट से अधिक पुराना हो तो निर्णय रोक दिया जाता है।",
              )}
            </p>
            {r?.catches != null && (
              <p>
                {r.catches}
                {t(
                  " of 5,000 illustrative scenarios fit the transfer. Delay spread is 5, 10 or 20 minutes with freshness. Walking varies by −3 to +6 minutes with a one-minute minimum. This is not a validated probability.",
                  " / 5,000 उदाहरणों में ट्रेन पकड़ने का समय है। डेटा की उम्र के अनुसार देरी का मानक विचलन 5, 10 या 20 मिनट है। पैदल समय में −3 से +6 मिनट का बदलाव है और न्यूनतम समय एक मिनट है। यह प्रमाणित संभावना नहीं है।",
                )}
              </p>
            )}
            <p>
              {t(
                "Simulation uses fictional trains and times. Manual uses your entries. Live needs an authorized provider. Weather outside simulation is supplied by ",
                "सिम्युलेशन की ट्रेनें और समय काल्पनिक हैं। मैनुअल में आपके आँकड़े और लाइव में अधिकृत सेवा के आँकड़े दिखते हैं। सिम्युलेशन के बाहर मौसम का स्रोत ",
              )}
              <a
                href="https://open-meteo.com/"
                target="_blank"
                rel="noreferrer"
              >
                Open-Meteo
              </a>
              .
            </p>
          </>
        )}
        {dialog === "Assistant" && (
          <>
            <h2>{t("Ask Saathi", "साथी से पूछें")}</h2>
            <p>
              {t(
                "Calculated journey facts · English / हिन्दी",
                "यात्रा के आँकड़ों के आधार पर जवाब",
              )}
            </p>
            {[
              "Why this risk?",
              "Next train?",
              "Wheelchair transfer?",
              "Time remaining?",
            ].map((q) => (
              <button
                key={word(q)}
                onClick={async () => {
                  const id = ++requestId.current;
                  say(t("Checking the transfer…", "समय जाँच रहे हैं…"));
                  try {
                    const response = await api<{ answer: string }>("/assistant/explain", {
                      trip: feed.current || { ...p, age }, q, hi,
                    });
                    if (id === requestId.current) say(response.answer);
                  } catch {
                    if (id === requestId.current) say(
                      t(
                        "Unable to explain this result.",
                        "इस परिणाम को समझाना संभव नहीं है।",
                      ),
                    );
                  }
                }}
              >
                {word(q)}
              </button>
            ))}
            <p aria-live="polite">{answer}</p>
          </>
        )}
      </dialog>
    </div>
  );
}
