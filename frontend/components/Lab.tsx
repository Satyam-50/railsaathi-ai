import { locale } from "../services/locale";
import { Trip } from "../services/api";
import { Mobility } from "./Planner";
import scenarios from "../../data/scenarios.json";
import { SlidersHorizontal, RotateCcw, CloudFog, Radio } from "lucide-react";
export function Lab({
  p,
  set,
  hi,
}: {
  hi: boolean;
  p: Trip;
  set: (p: Trip) => void;
}) {
  const { t, word, min } = locale(hi);
  const update = (part: Partial<Trip>) => set({ ...p, ...part });
  return (
    <section id="lab">
      <div className="row">
        <h2>
          <SlidersHorizontal />
          {t("Disruption simulator", "बाधा सिम्युलेटर")}
        </h2>
        <button
          title={t("Reset simulation", "सिम्युलेशन रीसेट करें")}
          onClick={() =>
            update({
              delay: 0,
              onward: 0,
              age: 0,
              walk: 25,
              pace: "Standard",
              bags: false,
              kids: false,
              fog: false,
            })
          }
        >
          <RotateCcw size={17} />
        </button>
      </div>
      {(["delay", "onward"] as const).map((k, i) => (
        <label className="slider" key={k}>
          <span className="row">
            {i
              ? t("Connecting train delay", "अगली ट्रेन की देरी")
              : t("First train delay", "पहली ट्रेन की देरी")}{" "}
            <b>
              +{p[k]} {min}
            </b>
          </span>
          <input
            type="range"
          aria-valuetext={p[k] + " " + min}
            min="0"
            max={i ? 120 : 240}
            value={p[k]}
            onChange={(e) => update({ [k]: +e.target.value })}
          />
        </label>
      ))}
      <div className="chips">
        {Object.entries(scenarios).map(([k, v]) => (
          <button
            key={k}
            aria-pressed={p.delay === v && !p.onward}
            className={p.delay === v && !p.onward ? "active" : ""}
            onClick={() => update({ delay: v, onward: 0 })}
          >
            {word(k)}
          </button>
        ))}
      </div>
      <hr />
      <Mobility hi={hi} p={p} set={set} />
      <div className="row">
        <button aria-pressed={p.fog} onClick={() => update({ fog: !p.fog })}>
          <CloudFog />
          {t("Dense fog", "घना कोहरा")}
        </button>
        <button onClick={() => update({ age: p.age === 0 ? 35 : 0 })}>
          <Radio />
          {p.age === 0
            ? t("Stop updates", "अपडेट रोकें")
            : t("Restore feed", "अपडेट फिर शुरू करें")}
        </button>
      </div>
      <label>
        {t("Update age", "आखिरी अपडेट")}
        <select
          value={p.age ?? -1}
          onChange={(e) =>
            update({ age: +e.target.value < 0 ? null : +e.target.value })
          }
        >
          {[0, 8, 24, 35, -1].map((v) => (
            <option key={v} value={v}>
              {v < 0
                ? t("No data", "डेटा नहीं")
                : v + t(" min ago", " मिनट पहले")}
            </option>
          ))}
        </select>
      </label>
    </section>
  );
}
