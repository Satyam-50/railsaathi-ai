import { TrainStatus } from "./TrainStatus";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, CalendarDays, FlaskConical, MapPin, Search, TrainFront, UserRound } from "lucide-react";
import { api, clock, demo, Selection, Trip } from "../services/api";
import { locale } from "../services/locale";
import { Mobility } from "./Planner";

type Train = { number: string; name: string; stops: string[] };
type Index = { railradar: boolean; trains: Train[]; sources: string[]; edition: number };
type Field = "first" | "second" | "source" | "dest";
type Match = { code: string; name: string };
const initial = { source: "BBS", dest: "PNBE", first: "", second: "" };
const suggestions = new Map<string, { expires: number; matches: Promise<Match[]> }>();

function trainMatches(query: string) {
  const cached = suggestions.get(query);
  if (cached && cached.expires > Date.now()) return cached.matches;
  if (suggestions.size >= 30) suggestions.delete(suggestions.keys().next().value!);
  const matches = api<{trains: Train[]}>("/trains/search" + query)
    .then(data => data.trains.map(row => ({ code: row.number, name: row.name })))
    .catch(error => {
      if (suggestions.get(query)?.matches === matches) suggestions.delete(query);
      throw error;
    });
  suggestions.set(query, { expires: Date.now() + 60000, matches });
  return matches;
}

function Lookup({ label, hi, train, value, update }: {
  label: string; hi: boolean; train: boolean; value: string; update: (s:string) => void;
}) {
  const { t } = locale(hi);
  const [hits, setHits] = useState<Match[]>();
  const [error, warn] = useState(false);
  const [busy, wait] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const timer = useRef<number | undefined>(undefined);
  const version = useRef(0);
  useEffect(() => () => {
    window.clearTimeout(timer.current);
    version.current++;
  }, []);
  function dismiss() {
    window.clearTimeout(timer.current);
    version.current++;
    wait(false);
    setHits(undefined);
    warn(false);
  }
  async function search(text: string) {
    window.clearTimeout(timer.current);
    const id = ++version.current;
    wait(true);
    warn(false);
    setHits(undefined);
    const query = "?q=" + encodeURIComponent(text.trim()) + "&lang=" + (hi ? "hi" : "en");
    try {
      const rows = train ? await trainMatches(query)
        : (await api<{stations: Match[]}>("/stations/search" + query)).stations;
      if (version.current === id) setHits(rows);
    } catch {
      if (version.current === id) warn(true);
    } finally {
      if (version.current === id) wait(false);
    }
  }
  return <div className="lookupField"
    onBlur={e => { if (!e.currentTarget.contains(e.relatedTarget)) dismiss(); }}
    onKeyDown={e => {
      if (e.key === "Escape") {
        e.preventDefault();
        dismiss();
        input.current?.focus();
      }
      if (!hits?.length || !["ArrowDown","ArrowUp"].includes(e.key)) return;
      e.preventDefault();
      const items = Array.from(e.currentTarget.querySelectorAll<HTMLButtonElement>(".match"));
      const index = items.findIndex(item => item === e.target);
      const next = index + (e.key === "ArrowDown" ? 1 : -1);
      if (next < 0) input.current?.focus();
      else items[Math.min(next, items.length - 1)]?.focus();
    }}>
    <div className="lookup">
      <label>{label}
        <input ref={input} value={value} type="search" maxLength={40} autoComplete="off" required
          placeholder={train ? t("Name or number", "नाम या नंबर") : t("Name or code", "नाम या कोड")}
          onKeyDown={e => {
            if (e.key === "Enter") {
              e.preventDefault();
              if (value.trim().length >= 2 && !busy) void search(value);
            }
          }}
          onChange={e => {
            const text = e.target.value;
            dismiss();
            update(text);
            if (train && text.trim().length >= 2)
              timer.current = window.setTimeout(() => void search(text), 350);
          }} />
      </label>
      <button type="button" aria-label={t("Look up ", "खोजें · ") + label}
        disabled={value.trim().length < 2} onClick={() => { input.current?.focus(); if (!busy) void search(value); }}>{busy ? "…" : <Search/>}</button>
    </div>
    {error && <small role="alert">{t("Lookup failed. Check access or quota.", "खोज विफल। कुंजी और सीमा जाँचें।")}</small>}
    {hits?.length === 0 && <small role="status">{t("No matches", "नहीं मिला")}</small>}
    {!!hits?.length && <div className="lookupResults" aria-live="polite">
      {hits.map(m => <button key={m.code} type="button" className="match"
        onMouseDown={e => e.preventDefault()}
        onClick={() => { dismiss(); update(m.code); input.current?.focus(); }}>{m.code} · {m.name}</button>)}
    </div>}
  </div>;
}

export function JourneySearch({ hi, choose, manual }: {
  hi: boolean; choose: (p: Trip) => void; manual: () => void;
}) {
  const { t, station, word, date, min, ist } = locale(hi);
  const [index, loaded] = useState<Index>();
  const [remote, select] = useState(false);
  const [fields, edit] = useState(initial);
  const [day, board] = useState("");
  const [profile, adjust] = useState<Trip>(demo);
  const [options, show] = useState<Selection[]>();
  const [busy, wait] = useState(false);
  const [error, fail] = useState("");
  const results = useRef<HTMLElement>(null);
  const version = useRef(0);
  useEffect(() => {
    let active = true;
    api<Index>("/planner").then(data => {
      if (!active) return;
      loaded(data);
      select(data.railradar);
      const tomorrow = new Date(Date.now() + 19800000 + 86400000).toISOString().slice(0,10);
      board(tomorrow);
    }).catch(() => { if (active) fail("offline"); });
    return () => { active = false; };
  }, []);
  function reset() {
    version.current++;
    fail(""); wait(false); show(undefined);
  }
  function update(key: Field, s: string) {
    reset();
    edit(current => ({...current, [key]:s}));
  }
  async function find() {
    reset();
    const id = version.current;
    const normalized = Object.fromEntries(Object.entries(fields).map(([k,v]) => [k,v.trim().toUpperCase()]));
    if (!remote) {
      for (const k of ["first","second"]) {
        if (!normalized[k]) continue;
        const hits = index?.trains.filter(s => [s.number, s.name, word(s.name)].some(v => v.toUpperCase().includes(normalized[k])));
        if (!hits || hits.length !== 1) return fail("invalid");
        normalized[k] = hits[0].number;
      }
    }
    if ((normalized.first && normalized.first === normalized.second) || normalized.source === normalized.dest || (remote &&
      (["source","dest"].some(k => !/^[A-Z0-9]{1,10}$/.test(normalized[k])) ||
       ["first","second"].some(k => !/^[0-9]{3,10}$/.test(normalized[k])))))
      return fail("invalid");
    wait(true);
    try {
      const result = await api<{connections:Selection[]}>("/connections", {
        ...normalized, boardDate: day, catalog: remote ? "railradar" : "tag",
      });
      if (version.current === id) {
        show(result.connections);
        requestAnimationFrame(() => results.current?.focus());
      }
    } catch (e) {
      if (version.current === id) fail((e as Error).message === "400" ? "invalid" : "provider");
    } finally {
      if (version.current === id) wait(false);
    }
  }
  function start(row: Selection) {
    const { source, via, dest, first, second, catalog, boardDate, arrival, departure } = row;
    choose({...profile, mode:"Timetable", age:null,
      source, via, dest, first, second, catalog, boardDate, arrival, departure});
  }
  const stations = Array.from(new Set(index?.trains.flatMap(s => s.stops))).sort();
  const labels = {source:t("From", "प्रस्थान"), dest:t("To", "गंतव्य"), first:t("First train", "पहली ट्रेन"), second:t("Connecting train", "अगली ट्रेन")};
  const outside = !!day && !!index && !remote && Number(day.slice(0,4)) !== index.edition;
  return <>
    <div className="hero searchHero">
      <div className="tag"><CalendarDays/>{t("Timetable planner", "समय सारणी से योजना")}</div>
      <h1 tabIndex={-1}>{t("Plan a train connection", "ट्रेन बदलने की योजना")}</h1>
      <div className="meta">{t("Find the interchange and check your time between trains.", "साझा स्टेशन और ट्रेन बदलने का समय जाँचें।")}</div>
      <div className="actions">
        <button onClick={manual}>{t("Enter times manually", "समय खुद भरें")}</button>
        <button onClick={() => choose(demo())}><FlaskConical/>{t("Try demo", "डेमो देखें")}</button>
      </div>
    </div>
    {!index ? <section role="status">{error ? <>{t("Planner unavailable. Check the local server.", "सर्वर जाँचें। योजना उपलब्ध नहीं है।")}{" "}
        <button onClick={() => location.reload()}>{t("Retry", "फिर प्रयास करें")}</button></> : t("Loading timetable…","समय सारणी खुल रही है…")}</section> :
    <form className="grid searchGrid" onSubmit={e => { e.preventDefault(); void find(); }}>
      <div>
        <section>
          <div className="row"><h2><MapPin/>{t("Your route", "आपका रास्ता")}</h2>
            <b>{remote ? "RailRadar" : "TAG " + index.edition}</b>
          </div>
          {index.railradar && <label>{t("Schedule source", "समय सारणी का स्रोत")}
            <select value={remote ? "railradar" : "tag"} onChange={e => { reset(); edit(initial); select(e.target.value === "railradar"); }}>
              <option value="railradar">RailRadar</option><option value="tag">TAG {index.edition}</option>
            </select>
          </label>}
          <p>{remote ? t("Use the magnifier for stations. Type 2 letters or digits for train suggestions.", "स्टेशन के लिए खोज बटन दबाएँ। ट्रेन के सुझाव के लिए 2 अक्षर या अंक लिखें।")
            : t("Selected stops from Indian Railways’ 2026 timetable. Leave the train fields blank to see all pairs.", "भारतीय रेल की 2026 समय सारणी के चुनिंदा स्टेशन। सभी जोड़ों के लिए ट्रेन के खाने खाली रखें।")}</p>
          <div className="searchFields">
            {(["source","dest","first","second"] as const).map(k => {
              const train = k === "first" || k === "second";
              if (remote) return <Lookup key={k} hi={hi} train={train} label={labels[k]} value={fields[k]} update={s => update(k,s)} />;
              if (!train) return <label key={k}>{labels[k]}
                <select value={fields[k]} onChange={e => update(k,e.target.value)}>
                  {stations.map(code => <option key={code} value={code}>{station(code)} · {code}</option>)}
                </select></label>;
              return <label key={k}>{labels[k]}
                <input type="search" list={k+"list"} value={fields[k]} maxLength={100}
                  placeholder={t("Name or number", "नाम या नंबर")}
                  onChange={e => update(k,e.target.value)} />
                <datalist id={k+"list"}>{index.trains.map(s => <option key={s.number} value={s.number}>{word(s.name)}</option>)}</datalist>
              </label>;
            })}
          </div>
          <label>{t("Boarding date", "यात्रा की तारीख")} · {ist}
            <input type="date" required value={day} onChange={e => {reset(); board(e.target.value);}} />
          </label>
          {outside && <p role="alert">{t("This edition only covers 2026. Choose a covered date or enter times manually.", "इस समय सारणी में केवल 2026 है। तारीख बदलें या समय खुद भरें।")}</p>}
          {error && <p role="alert">{error === "invalid" ?
            t("Check the stations, two different trains and date. Choose a matching number from the list.", "स्टेशन, दो अलग ट्रेनें और तारीख जाँचें। सूची से ट्रेन नंबर चुनें।") :
            t("Schedule unavailable. Check the connection and provider quota, or enter times manually.", "समय सारणी नहीं मिली। इंटरनेट और सेवा सीमा जाँचें या समय खुद भरें।")}</p>}
          <button className="primary" disabled={busy || outside}><Search/>{busy ? t("Finding connections…","खोज जारी…") : t("Find connections","कनेक्शन खोजें")}</button>
        </section>
      </div>
      <div>
        <section><h2><UserRound/>{t("Transfer preferences", "ट्रेन बदलने की ज़रूरतें")}</h2>
          <Mobility hi={hi} p={profile} set={adjust} />
        </section>
        {remote && <TrainStatus hi={hi} first={fields.first} second={fields.second} />}
        <section className="coverage">
          <h2><TrainFront/>{t("Schedule coverage", "समय सारणी की जानकारी")}</h2>
          <p>{remote ? t("Running updates require a separate check after you select a pair.", "ट्रेनें चुनने के बाद लाइव जानकारी अलग से जाँचें।")
            : t(index.trains.length+" trains · "+stations.length+" stations. Check for cancellations, diversions and revised times before travel.", index.trains.length+" ट्रेनें · "+stations.length+" स्टेशन। यात्रा से पहले रद्द ट्रेनें, बदले रास्ते और समय जाँचें।")}</p>
          {!remote && <p><a href={index.sources[0]} target="_blank" rel="noreferrer">{t("Jan Shatabdi", "जन शताब्दी")}</a> · <a href={index.sources[1]} target="_blank" rel="noreferrer">{t("Table 12", "तालिका 12")}</a></p>}
          <a href="https://enquiry.indianrail.gov.in/ntes/" target="_blank" rel="noreferrer">{t("Check running status on NTES", "NTES पर स्थिति जाँचें")} ↗</a>
        </section>
      </div>
      {options && <section className="pairs" ref={results} tabIndex={-1}>
        <h2>{t("Scheduled connections", "निर्धारित कनेक्शन")} · {options.length}</h2>
        <p>{!options.length ? t("No matching pair in this timetable. Try another date, clear train filters or enter your times manually.", "इस सूची में जोड़ी नहीं मिली। तारीख बदलें, ट्रेन फ़िल्टर हटाएँ या समय खुद भरें।") :
          t("Ordered by scheduled arrival. Running status and seats are unverified. All times in IST.", "निर्धारित आगमन के क्रम में। स्थिति और सीट की पुष्टि नहीं हुई है। सभी समय भारतीय समय में।")}</p>
        {options.map(row => <article key={[row.first,row.second,row.via].join("-")}>
          <div><b>{row.first} · {word(row.firstName)}</b>
            <p>{row.source} {clock(row.start)} · {date(row.start)} → {row.via} {clock(row.arrival)} · {date(row.arrival)}</p>
            <strong>{station(row.via) === row.via ? row.interchange : station(row.via)} · {row.available < 120 ? row.available + " " + min :
              Math.floor(row.available/60) + t(" h ", " घंटे ") + row.available%60 + " " + min}
              {row.arrival.slice(0,10) !== row.departure.slice(0,10) && t(" · Next day", " · अगला दिन")}</strong>
            <p>{row.via} {clock(row.departure)} · {date(row.departure)} → {row.dest} {clock(row.end)} · {date(row.end)}</p>
            <b>{row.second} · {word(row.secondName)}</b>
          </div>
          <button type="button" disabled={profile.walk < 1 || profile.walk > 240 || !Number.isInteger(profile.walk)}
            onClick={() => start(row)}>{t("Check transfer","समय जाँचें")} <ArrowRight/></button>
        </article>)}
      </section>}
    </form>}
  </>;
}
