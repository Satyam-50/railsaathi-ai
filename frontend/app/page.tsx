"use client";
import { useEffect, useEffectEvent, useState, useRef } from "react";
import {
  TrainFront,
  Bookmark,
  Plus,
  Moon,
  Sun,
  Bell,
  ArrowRight,
  ArrowLeft,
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
import { JourneySearch } from "../components/JourneySearch";
import { Planner } from "../components/Planner";
import { TransferWindow } from "../components/TransferWindow";
import { Lab } from "../components/Lab";

import { locale } from "../services/locale";
import { Weather } from "../components/Weather";
import { TrainStatus } from "../components/TrainStatus";

type Snapshot = {
  p: Trip;
  r: Risk;
  age: number | null;
  stamp: number;
  cached: boolean;
};
type RiskChange = {
  time: string;
  from: string;
  to: string;
  margin: number | null;
};
export default function Home() {
  const [p, set] = useState<Trip>(demo),
    [snapshot, show] = useState<Snapshot>(),
    [error, warn] = useState("");
  const [dialog, open] = useState(""),
    [dark, theme] = useState(false),
    [hi, language] = useState(false);
  const [saved, save] = useState<Trip[]>([]),
    [history, log] = useState<RiskChange[]>([]),
    [alerts, subscribe] = useState(true);
  const [receipt, confirmSave] = useState("");
  const [answer, say] = useState(""),
    [tick, refresh] = useState(0);
  const requestId = useRef(0);
  const modal = useRef<HTMLDialogElement>(null),
    previous = useRef("");
  const feed = useRef<Trip | null>(null);
  const { t, word, station, date, min, ist } = locale(hi);
  useEffect(() => {
    document.documentElement.lang = hi ? "hi" : "en";
    document.title = hi
      ? "RailSaathi AI | रेल यात्रा योजना"
      : "RailSaathi AI | Connection planner";
  }, [hi]);
  const [manualFallback, forceManual] = useState(false);
  const [planning, plan] = useState(true);
  const [paused, pause] = useState(false);
  const sim = p.mode === "Simulation";
  const scheduled = p.mode === "Timetable";
  const r = snapshot?.r;
  function clearDemoUrl() {
    const url = new URL(location.href);
    url.searchParams.delete("demo");
    window.history.replaceState({ railDemo: false }, "", url);
  }
  const [desktop, setDesktop] = useState("off");
  const enabled = useRef(false);
  const currentNotice = useRef<Notification | null>(null);
  const unavailable = useRef(false);

  function stopDesktop(reason: string) {
    enabled.current = false;
    currentNotice.current?.close();
    currentNotice.current = null;
    setDesktop(reason);
  }

  function sendNotice(title: string, body: string) {
    try {
      const notice = new Notification(title, { body, lang: hi ? "hi" : "en" });
      const old = currentNotice.current;
      currentNotice.current = notice;
      old?.close();
      notice.onclick = () => { window.focus(); notice.close(); };
      notice.onerror = () => {
        if (currentNotice.current === notice) stopDesktop("failed");
      };
    } catch {
      stopDesktop("failed");
    }
  }

  async function toggleDesktop() {
    if (enabled.current) return stopDesktop("off");
    if (!window.isSecureContext || !("Notification" in window)) return stopDesktop("failed");
    setDesktop("pending");
    try {
      const permission = await Notification.requestPermission();
      if (permission !== "granted") return stopDesktop("blocked");
      enabled.current = true;
      setDesktop("on");
      sendNotice("RailSaathi", t("Desktop alerts enabled for this tab.", "इस टैब के लिए डेस्कटॉप सूचनाएँ चालू हैं।"));
    } catch {
      stopDesktop("failed");
    }
  }

  const notifyRisk = useEffectEvent((risk: string, margin: number | null) => {
    if (!enabled.current || scheduled) return;
    const title = "RailSaathi · " + (sim ? t("Demo", "डेमो") : word(p.mode));
    const body = risk === "Uncertain" || margin === null
      ? t("Updates unreliable. Check both trains before changing platforms.", "अपडेट भरोसेमंद नहीं हैं। प्लेटफ़ॉर्म बदलने से पहले दोनों ट्रेनें जाँचें।")
      : word(risk) + " · " + (margin < 0
        ? t(`${-margin} min short. Check later trains.`, `${-margin} मिनट कम हैं। अगली ट्रेनें देखें।`)
        : t(`${margin} min spare after transfer.`, `ट्रेन बदलने के बाद ${margin} मिनट बचेंगे।`));
    sendNotice(title, body);
  });
  useEffect(() => () => { currentNotice.current?.close(); }, []);
  function returnToPlanner() {
    window.scrollTo(0, 0);
    plan(true); show(undefined); open(""); log([]); warn("");
    requestAnimationFrame(() => document.querySelector<HTMLElement>("main h1")?.focus({ preventScroll: true }));
  }
  function change(next: Trip) {
    if (next.mode === "Simulation" && (planning || !sim)) {
      const url = new URL(location.href);
      url.searchParams.set("demo", "1");
      window.history.pushState({ railDemo: true }, "", url);
    } else if (next.mode !== "Simulation" && sim && !planning) {
      clearDemoUrl();
    }
    loadTrip(next);
  }
  function loadTrip(next: Trip) {
    plan(false);
    forceManual(false);
    pause(false);
    feed.current = null;
    warn("");
    confirmSave("");
    unavailable.current = false;
    previous.current = "";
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
  const syncDemo = useEffectEvent(() => {
    if (new URLSearchParams(location.search).has("demo")) {
      loadTrip(demo());
    } else if (!planning && sim) {
      returnToPlanner();
    }
  });
  useEffect(() => {
    const onPop = () => syncDemo();
    window.addEventListener("popstate", onPop);
    const timer = setTimeout(() => {
      syncDemo();
      try {
        const entries: unknown = JSON.parse(localStorage.getItem("trips") || "[]");
        if (Array.isArray(entries)) save(entries.filter((s) =>
          s && typeof s.arrival === "string" && typeof s.departure === "string"
          && typeof s.first === "string" && typeof s.second === "string"
          && ["Simulation", "Live", "Manual", "Timetable"].includes(s.mode)
          && Number.isFinite(s.stamp)).slice(0, 15));
      } catch {
        warn("Browser storage unavailable");
      }
    });
    return () => {
      clearTimeout(timer);
      window.removeEventListener("popstate", onPop);
    };
  }, []);
  useEffect(() => {
    if (planning || sim || paused || scheduled) return;
    const deadline = Date.now() + 3600000;
    const frequency = p.mode === "Manual" ? 60000 : 300000;
    let due = Date.now() + frequency;
    let poll: ReturnType<typeof setTimeout>;
    const update = () => {
      if (document.hidden && !(p.mode === "Live" && enabled.current && Notification.permission === "granted")) return;
      clearTimeout(poll);
      if (Date.now() < due) {
        poll = setTimeout(update, due - Date.now());
        return;
      }
      if (p.mode === "Live" && Date.now() >= deadline) {
        pause(true);
        show(undefined);
        open((d) => d === "Assistant" ? "" : d);
        return;
      }
      refresh(n => n+1);
      due = Date.now() + frequency;
      if (p.mode === "Live") due = Math.min(due, deadline);
      poll = setTimeout(update, Math.max(0, due - Date.now()));
    };
    poll = setTimeout(update, frequency);
    document.addEventListener("visibilitychange", update);
    return () => {
      clearTimeout(poll);
      document.removeEventListener("visibilitychange", update);
    };
  }, [planning, sim, scheduled, paused, p]);
  useEffect(() => {
    if (planning || paused) return;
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
        // A reply belongs to the previous set of estimates until it is recomputed.
        requestId.current++;
        say("");
        show({
          p,
          r: result,
          cached: result.latest?.cached ?? false,
          age: result.latest ? result.latest.age : query.age,
          stamp: sim
            ? Date.now() - (p.age || 0) * 60000
            : result.latest?.stamp || p.stamp,
        });
        if (unavailable.current || (previous.current !== result.risk &&
            (previous.current || result.risk !== "Comfortable"))) {
          notifyRisk(result.risk, result.margin);
        }
        unavailable.current = false;
        if (previous.current !== result.risk) {
          const entry = {
            time: new Date().toLocaleTimeString("en-GB", {timeZone: "Asia/Kolkata"}),
            from: previous.current,
            to: result.risk,
            margin: result.risk === "Uncertain" ? null : result.margin,
          };
          log((h) => [entry, ...h].slice(0, 20));
          previous.current = result.risk;
        }
      } catch (e) {
        if (active) {
          if (p.mode === "Live" && !unavailable.current) {
            unavailable.current = true;
            notifyRisk("Uncertain", null);
          }
          show(undefined);
          open((d) => d === "Assistant" ? "" : d);
          warn((e as Error).message);
        }
      }
    }, 90);
    return () => {
      clearTimeout(timer);
      active = false;
    };
  }, [p, tick, sim, planning, paused]);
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
  const liveErrors = new Map([
    ["inbound", t("No verified arrival for " + p.first + ". Check again when it is running and within eight hours of the interchange.",
      p.first + " के आने की पुष्टि नहीं हुई। ट्रेन चलने के बाद, स्टेशन पहुँचने से आठ घंटे के अंदर फिर जाँचें।")],
    ["onward", t("No verified departure for " + p.second + ". Check the second train before relying on the connection.",
      p.second + " के प्रस्थान की पुष्टि नहीं हुई। दूसरी ट्रेन की स्थिति जाँचें।")],
    ["changed", t("A service changed or already departed. Confirm with the railway before changing trains.",
      "ट्रेन जा चुकी है या सेवा में बदलाव हुआ है। रेलवे से पुष्टि करें।")],
    ["mismatch", t("The station and train reports could not be matched. Confirm the run date and stop on NTES.",
      "स्टेशन और ट्रेन की जानकारी मेल नहीं खाती। NTES पर तारीख और स्टेशन जाँचें।")],
    ["access", t("RailRadar denied access. Check the key and plan in the setup window.",
      "RailRadar की अनुमति नहीं मिली। अपनी कुंजी और योजना जाँचें।")],
    ["quota", t("RailRadar request limit reached. Use the timetable or enter delays manually.",
      "RailRadar की सीमा पूरी हुई। समय सारणी देखें या देरी खुद भरें।")],
  ]);
  const failure = liveErrors.get(error) ?? (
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
            ));
  const safe = r?.risk === "Comfortable",
    unknown = r?.risk === "Uncertain";
  const next = r?.options[0];
  const action = scheduled
    ? t("Based on scheduled times only. Check both trains before travelling.", "केवल निर्धारित समय के आधार पर। यात्रा से पहले दोनों ट्रेनें जाँचें।")
    : r?.issue === "conflict"
    ? t("Conflicting railway updates. Confirm both times at the station.", "रेल अपडेट मेल नहीं खाते। दोनों समय की पुष्टि स्टेशन पर करें।")
    : unknown
    ? t(
        "Confirm both trains with station staff before changing platforms.",
        "प्लेटफ़ॉर्म बदलने से पहले स्टेशन कर्मियों से दोनों ट्रेनों की पुष्टि करें।",
      )
    : safe
      ? t(
          "You have time to change trains at " + station(p.via) + ".",
          station(p.via) + " में ट्रेन बदलने के लिए पर्याप्त समय है।",
        )
      : r && r.margin < 0
        ? next ? t(
            "Check the " + clock(next.departure) + " departure on " + date(next.departure) + ". Confirm the platform and seats first.",
            date(next.departure) + " को " + clock(next.departure) + " वाली ट्रेन देखें। पहले प्लेटफ़ॉर्म और सीट की पुष्टि करें।",
          ) : t(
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
  function goHome() {
    if (sim && window.history.state?.railDemo) {
      window.history.back();
      return;
    }
    clearDemoUrl();
    returnToPlanner();
  }
  function navigate(m: string) {
    if (planning && m === "Simulator") return change(demo());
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
            : r?.alternativesUnavailable ? t("Later services could not be checked. Verify with the railway.", "अगली ट्रेनें नहीं जाँच सके। रेलवे से पुष्टि करें।")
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
            ? t("Timetable only. Running status and seats are unverified. ",
                "केवल समय सारणी। स्थिति और सीट की पुष्टि नहीं हुई है। ")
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
            {menu.map((m, i) => planning && m === "Alternatives" ? null : (
              <button
                className={(dialog ? m === dialog : i === 0) ? "selected" : ""}
                key={m}
                onClick={() => navigate(m)}
              >
                {planning && m === "Simulator" ? t("Demo mode", "डेमो मोड") : hi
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
            <button
              aria-label={hi ? "Switch to English" : "हिंदी में बदलें"}
              onClick={() => language(!hi)}
            >
              {hi ? "EN" : "हिंदी"}
            </button>
            <button
              title={t("Toggle theme", "थीम बदलें")}
              aria-label={t("Toggle theme", "थीम बदलें")}
              aria-pressed={dark}
              onClick={() => theme(!dark)}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
            <button
              title={t("Alert history", "पुरानी सूचनाएँ")}
              aria-label={t("Alert history", "पुरानी सूचनाएँ")}
              onClick={() => open("Alerts")}
            >
              <Bell />
              {alerts && history.length > 1 && <em />}
            </button>
          </div>
        </nav>
      </header>
      <main>
        {planning ? <JourneySearch hi={hi} choose={change} manual={() => {forceManual(true); open("Plan");}} /> : <>
        <div className="hero">
          <div className="tag">
            {sim ? <FlaskConical /> : <Radio />}
            {sim
              ? t("Simulation mode · Sample data", "सिम्युलेशन · उदाहरण डेटा")
              : scheduled
                ? t("Timetable only · No running updates", "समय सारणी · लाइव अपडेट नहीं")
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
              <span suppressHydrationWarning>{date(p.boardDate || p.arrival)}</span>
            </span>
          </div>
          <div className="actions">
            <button type="button" onClick={goHome}>
              {sim ? <ArrowLeft aria-hidden="true" /> : <TrainFront aria-hidden="true" />}
              {sim ? t("Back to planner", "योजना पर वापस जाएँ") : t("Find trains","ट्रेन खोजें")}
            </button>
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
            {paused ? <section role="status">{t("Monitoring paused. Resume for a new reading.", "निगरानी रुकी है। नया अपडेट पाने के लिए शुरू करें।")}</section> : error ? (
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
                {p.mode === "Live" && p.catalog && <>
                  <button onClick={() => change({...p, mode:"Timetable", age:null, delay:0, onward:0})}>
                    {t("View timetable", "समय सारणी देखें")}
                  </button>
                  {p.catalog === "railradar" && <TrainStatus first={p.first} second={p.second} hi={hi}/>}
                </>}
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
                  {!scheduled && r.quality !== "Fresh" && (
                    <p role="alert">
                      {unknown ? t(
                        "Data quality · " + r.quality.toLowerCase() + ". Arrival and spare time are unknown.",
                        "डेटा की स्थिति · " + word(r.quality) + "। आगमन और बचे समय की पुष्टि नहीं है।",
                      ) : t(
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
                        <strong className={unknown && i !== 1 ? "withheld" : undefined}>
                          {unknown && i !== 1 ? t("Unknown", "अज्ञात") : <>
                            {i === 2 && n > 0 ? "+" : ""}
                            {n} <span>{min}</span>
                          </>}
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
                {(!safe || !!p.catalog) && !unknown && <section>{options}</section>}
                <section>
                  <h2>
                    <Clock3 />
                    {t("Journey timeline", "यात्रा का समय")} · {ist}
                  </h2>
                  {(unknown ? [p.arrival, p.departure] : [r.arrival, r.departure]).map((s, i) => (
                    <div className="leg" key={s + i}>
                      <TrainFront />
                      <div>
                        <strong>
                          {r.selection
                            ? (i ? p.second : p.first) + " · " + word(i ? r.selection.secondName : r.selection.firstName)
                            : sim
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
                          {unknown ? t("Scheduled", "निर्धारित") :
                            i ? t("Departs", "प्रस्थान") : t("Arrives", "आगमन")}{" "}
                          · {date(s)}
                        </p>
                      </div>
                    </div>
                  ))}
                  <p>
                    {r.selection && <>{p.source} {date(r.selection.start)} {clock(r.selection.start)} → {p.dest} {date(r.selection.end)} {clock(r.selection.end)} · {t("Timetable","समय सारणी")}<br/></>}
                    {t("Scheduled at", "निर्धारित समय ·")} {station(p.via)} ·{" "}
                    {clock(p.arrival)} → {clock(p.departure)} ·{" "}
                    {sim
                      ? t("Simulated", "सिम्युलेशन")
                      : p.mode === "Manual"
                        ? t("Entered", "दर्ज")
                        : scheduled ? t("No observation","लाइव समय नहीं") : t("Observed", "अवलोकन")}{" "}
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
                  {p.catalog && <strong>{p.catalog === "tag" ? "Indian Railways · TAG 2026" : "RailRadar"}<br/></strong>}
                  {p.mode === "Live" ? t("Both trains need current updates. Checks run every 5 minutes for one hour. Keep visible or enable desktop alerts.", "दोनों ट्रेनों के ताज़ा अपडेट ज़रूरी हैं। एक घंटे तक हर 5 मिनट में जाँच होगी। पेज सामने रखें या डेस्कटॉप सूचनाएँ चालू करें।")
                    : t("Check both trains on NTES and enter the latest delays. Seat availability is unknown.", "NTES पर दोनों ट्रेनें जाँचकर देरी भरें। सीट की जानकारी उपलब्ध नहीं है।")}
                  {" "}<a href="https://enquiry.indianrail.gov.in/ntes/" target="_blank" rel="noreferrer">NTES ↗</a>
                </p>
                <button
                  onClick={() => {
                    forceManual(false);
                    open("Plan");
                  }}
                >
                  {scheduled ? t("Enter delays", "देरी भरें") : t("Update estimates", "अनुमान बदलें")}
                </button>{" "}
                {p.mode === "Live" && <button onClick={() => { show(undefined); pause(!paused); }}>
                  {paused ? t("Resume monitoring","निगरानी शुरू करें") : t("Pause monitoring","निगरानी रोकें")}
                </button>}
                {p.catalog === "railradar" && p.mode !== "Live" &&
                  <button onClick={() => change({...p, mode:"Live", age:null})}>{t("Check live status","लाइव स्थिति जाँचें")}</button>}
                {p.catalog && !scheduled && <button onClick={() => change({...p, mode:"Timetable", age:null, delay:0, onward:0})}>{t("View timetable","समय सारणी देखें")}</button>}
                {!p.catalog && <button onClick={() => change(demo())}>
                  {t("Try demo journey", "उदाहरण यात्रा देखें")}
                </button>}
              </section>
            )}
            {alerts && history.length > 1 && (
              <button className="notice" onClick={() => open("Alerts")}>
                <Bell />
                {paused ? t("Paused", "रुका हुआ") : error ? t("Update failed", "अपडेट विफल") :
                  r ? word(r.risk) : t("Checking", "जाँच जारी")}
                {r && !unknown && ` · ${r.margin} ${min}`} · {t("History", "इतिहास")}
              </button>
            )}
            <Weather p={p} risk={r} key={p.mode + p.via + p.source + p.dest} tick={tick} hi={hi} />
          </div>
        </div>
        </>}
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
          aria-label={t("Close", "बंद करें")}
          onClick={() => open("")}
        >
          <X />
        </button>
        {dialog === "Plan" && (
          <Planner
            hi={hi}
            trip={
              planning ? demo() : manualFallback
                ? { ...p, mode:"Manual", catalog:undefined, boardDate:undefined }
                : scheduled ? { ...p, mode:"Manual" } : p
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
            {!planning && p.mode === "Live" && (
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
            <button type="button" disabled={desktop === "pending"} onClick={toggleDesktop}>
              {desktop === "on" ? t("Turn off desktop alerts", "डेस्कटॉप सूचनाएँ बंद करें")
                : t("Enable desktop alerts", "डेस्कटॉप सूचनाएँ चालू करें")}
            </button>
            <div role="status">
              {desktop === "blocked" ? t("Permission not granted. Check browser site settings.", "अनुमति नहीं मिली। ब्राउज़र की साइट सेटिंग देखें।")
                : desktop === "failed" ? t("Desktop alerts unavailable. Use in-app alerts.", "डेस्कटॉप सूचनाएँ उपलब्ध नहीं हैं। ऐप की सूचनाएँ देखें।")
                : t("Keep this tab open. Live checks run every 5 minutes for up to an hour and may be delayed in background tabs. Timetable mode has no alerts.",
                    "यह टैब खुला रखें। लाइव जाँच एक घंटे तक हर 5 मिनट में होती है। बैकग्राउंड में देर हो सकती है। समय सारणी में सूचनाएँ नहीं आतीं।")}
            </div>
            {!history.length && <p>{t("No changes yet.", "अभी कोई बदलाव नहीं है।")}</p>}
            {history.map((h, i) => (
              <p key={i}>
                  <small>{h.time} {ist}</small>{" "}
                  {h.from && <>{word(h.from)} → </>}<strong>{word(h.to)}</strong>
                  {h.margin !== null && ` · ${h.margin > 0 ? "+" : ""}${h.margin} ${min}`}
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
                "Timetable uses selected published stops or RailRadar schedules. Simulation uses fictional trains and times. Manual uses your entries. Live needs an authorized provider. Weather outside simulation is supplied by ",
                "समय सारणी में प्रकाशित स्टेशन या RailRadar का समय है। सिम्युलेशन की ट्रेनें और समय काल्पनिक हैं। मैनुअल में आपके आँकड़े और लाइव में अधिकृत सेवा के आँकड़े दिखते हैं। सिम्युलेशन के बाहर मौसम का स्रोत ",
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
