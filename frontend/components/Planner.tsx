import { locale } from "../services/locale";
import { names, Trip, demo, api } from "../services/api";
import { useState } from "react";
export function Planner({
  trip,
  hi,
  submit,
}: {
  hi: boolean;
  trip: Trip;
  submit: (t: Trip) => void;
}) {
  const { t, station } = locale(hi);
  const [p, set] = useState(
    trip.mode === "Simulation"
      ? {
          ...demo(),
          first: "",
          second: "",
          mode: "Manual",
          arrival: "",
          departure: "",
        }
      : trip,
  );
  const [error, warn] = useState(false);
  const [query, search] = useState("");
  const [found, add] = useState<Record<string, string>>({});
  const [message, report] = useState("");
  const [looking, busy] = useState(false);
  async function lookup() {
    busy(true);
    report("");
    try {
      const result = await api<{stations: {code: string; name: string}[]}>(
        "/stations/search?q=" + encodeURIComponent(query.trim()) + "&lang=" + (hi ? "hi" : "en"),
      );
      add((current) => ({...current, ...Object.fromEntries(result.stations.map(s => [s.code, s.name]))}));
      report(result.stations.length
        ? t("Choose a matching station below.", "नीचे सूची से स्टेशन चुनें।")
        : t("No matches. Check the station code.", "स्टेशन कोड जाँचें। कोई मिलान नहीं मिला।"));
    } catch {
      report(t("Station search unavailable. Use the built-in list.", "खोज उपलब्ध नहीं है। नीचे की सूची से चुनें।"));
    } finally {
      busy(false);
    }
  }
  const codes = Array.from(new Set([...Object.keys(names), ...Object.keys(found), p.source, p.via, p.dest]));
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (
          new Set([p.source, p.via, p.dest]).size < 3 ||
          p.first.trim().toLowerCase() === p.second.trim().toLowerCase() ||
          !p.first.trim() ||
          !p.second.trim() ||
          p.departure <= p.arrival ||
          Date.parse(p.departure + "+05:30") -
            Date.parse(p.arrival + "+05:30") >
            259200000
        )
          return warn(true);
        const next: Trip = { ...p, stamp: Date.now(), age: p.mode === "Live" ? null : 0 };
        if ((["source", "dest", "via", "first", "second", "arrival", "departure"] as const)
          .some(k => p[k] !== trip[k])) {
          delete next.catalog;
          delete next.boardDate;
        }
        submit(next);
      }}
    >
      <h2>{t("Plan a connection", "ट्रेन बदलने की योजना")}</h2>
      <p>
        {t(
          "Use scheduled interchange times in IST. Select the next day for overnight transfers.",
          "जहाँ ट्रेन बदलनी है वहाँ का निर्धारित भारतीय समय भरें। आधी रात के बाद की ट्रेन के लिए अगली तारीख चुनें।",
        )}
      </p>
      <label>
        {t("Source of estimates", "जानकारी का स्रोत")}
        <select
          value={p.mode}
          onChange={(e) =>
            set({ ...p, mode: e.target.value, delay: 0, onward: 0 })
          }
        >
          <option value="Manual">{t("Manual", "मैनुअल")}</option>
          <option value="Live">{t("Live", "लाइव")}</option>
        </select>
      </label>
      {p.mode === "Live" && (
        <>
          <p>{t(
            "Use train numbers and exact scheduled times. Live status requires an authorized provider.",
            "ट्रेन संख्या और निर्धारित समय भरें। लाइव स्थिति के लिए अधिकृत सेवा ज़रूरी है।",
          )}</p>
          <div className="lookup">
            <label>{t("Find a station on RailRadar", "RailRadar पर स्टेशन खोजें")}
              <input type="search" value={query} onChange={e => search(e.target.value.slice(0, 40))}
                onKeyDown={e => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    if (!looking && query.trim().length >= 2) void lookup();
                  }
                }} />
            </label>
            <button type="button" disabled={looking || query.trim().length < 2} onClick={lookup}>
              {looking ? t("Searching…", "खोज जारी…") : t("Find", "खोजें")}
            </button>
          </div>
          <small role="status">{message}</small>
        </>
      )}
      {p.mode === "Manual" && <details>
        <summary>{t("Add a station by code", "स्टेशन कोड जोड़ें")}</summary>
        <div className="lookup"><label>{t("Station code", "स्टेशन कोड")}
          <input value={query} onChange={e => search(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0,10))} />
        </label>
        <button type="button" disabled={!/^[A-Z0-9]{1,10}$/.test(query)} onClick={() => { add({...found, [query]:query}); search(""); }}>{t("Add to lists","सूची में जोड़ें")}</button></div>
      </details>}
      <div className="fields">
        {(["source", "via", "dest"] as const).map((k, i) => (
          <label key={k}>
            {
              (hi
                ? ["प्रस्थान स्टेशन", "ट्रेन बदलें", "गंतव्य"]
                : ["From", "Change at", "To"])[i]
            }
            <select
              value={p[k]}
              onChange={(e) => set({ ...p, [k]: e.target.value })}
            >
              {codes.map((c) => (
                <option key={c} value={c}>
                  {found[c] || station(c)} {station(c) === c && !found[c] ? "" : " · " + c}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      {(["arrival", "departure"] as const).map((k, i) => {
        const train = i ? "second" : "first",
          delay = i ? "onward" : "delay";
        return (
          <div className="fields" key={k}>
            <label>
              {i
                ? t("Connecting train", "अगली ट्रेन")
                : t("First train", "पहली ट्रेन")}
              <input
                required
                maxLength={60}
                value={p[train]}
                onChange={(e) => set({ ...p, [train]: e.target.value })}
              />
            </label>
            <label>
              {i
                ? t("Scheduled departure", "निर्धारित प्रस्थान")
                : t("Scheduled arrival", "निर्धारित आगमन")}
              <input
                type="datetime-local"
                required
                value={p[k]}
                onChange={(e) => set({ ...p, [k]: e.target.value })}
              />
            </label>
            {p.mode === "Manual" && (
              <label>
                {t("Delay (min)", "देरी (मिनट)")}
                <input
                  type="number"
                  min={0}
                  max={2880}
                  required
                  value={p[delay]}
                  onChange={(e) => set({ ...p, [delay]: +e.target.value })}
                />
              </label>
            )}
          </div>
        );
      })}
      <Mobility hi={hi} p={p} set={set} />
      {error && (
        <p role="alert">
          {t(
            "Choose distinct stations and trains. Departure must be within 72 hours after arrival.",
            "अलग-अलग स्टेशन और ट्रेन चुनें। प्रस्थान आगमन के बाद 72 घंटे के अंदर होना चाहिए।",
          )}
        </p>
      )}
      <button className="primary">{t("Check connection", "समय जाँचें")}</button>{" "}
      <button type="button" onClick={() => submit(demo())}>
        {t("Try demo journey", "उदाहरण यात्रा देखें")}
      </button>
    </form>
  );
}
export function Mobility({ p, set,hi }: { hi:boolean;p: Trip; set: (p: Trip) => void }) {
  const { t } = locale(hi);
  return (
    <>
      <div className="fields">
        <label>
          {t("Walking time (min)", "पैदल समय (मिनट)")}
          <input
            type="number"
            min="1"
            max="240"
            required
            value={p.walk || ""}
            onChange={(e) => set({ ...p, walk: +e.target.value })}
          />
        </label>
        <label>
          {t("Transfer needs", "सहायता की ज़रूरत")}
          <select
            value={p.pace}
            onChange={(e) => set({ ...p, pace: e.target.value })}
          >
            <option value="Standard">{t("Standard", "सामान्य")}</option>
            <option value="Senior">
              {t("Senior (+10 min)", "वरिष्ठ नागरिक (+10 मिनट)")}
            </option>
            <option value="Wheelchair">
              {t("Wheelchair (+20 min)", "व्हीलचेयर (+20 मिनट)")}
            </option>
          </select>
        </label>
      </div>
      <div className="row">
        {(["bags", "kids"] as const).map((k) => (
          <label key={k}>
            <input
              type="checkbox"
              checked={p[k]}
              onChange={(e) => set({ ...p, [k]: e.target.checked })}
            />
            {k === "bags"
              ? t("Heavy luggage", "भारी सामान")
              : t("With children", "बच्चों के साथ")}{" "}
            +5
          </label>
        ))}
      </div>
      <p>
        {t(
          "Includes 5 min safety buffer. Accessible routes and assistance are unverified.",
          "सुरक्षा के लिए 5 मिनट शामिल हैं। सुलभ रास्ते और सहायता की पुष्टि नहीं हुई है।",
        )}
      </p>
    </>
  );
}
