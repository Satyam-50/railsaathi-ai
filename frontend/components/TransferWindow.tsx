import { clock, Risk, Trip } from "../services/api";
import { locale } from "../services/locale";

export function TransferWindow({ trip, risk, hi }: { trip: Trip; risk: Risk; hi: boolean }) {
  const { t, date, min, ist } = locale(hi);
  if (risk.risk === "Uncertain") {
    return (
      <div className="window paused">
        {t("Later trains and the arrival deadline are hidden until updates resume.",
           "अपडेट मिलने तक अगली ट्रेनों और पहुँचने की समय सीमा को छिपाया गया है।")}
      </div>
    );
  }
  const cutoff = clock(risk.cutoff);
  const overnight = risk.cutoff.slice(0, 10) !== risk.arrival.slice(0, 10);
  const label = risk.margin < 0
    ? t("min too late", "मिनट की कमी")
    : t("min spare", "मिनट शेष");
  const detail = [
    t("Walk", "पैदल") + " " + trip.walk,
    risk.assistance ? t("assistance", "सहायता") + " " + risk.assistance : "",
    trip.bags ? t("bags 5", "सामान 5") : "",
    trip.kids ? t("children 5", "बच्चे 5") : "",
    t("buffer 5", "सुरक्षा 5"),
  ].filter(Boolean).join(" + ");
  return (
    <div className="window">
      <div className="row">
        <strong>{t("Arrive by", "यहाँ पहुँचें")} {cutoff} {overnight && date(risk.cutoff)} {ist}</strong>
        <span className={risk.margin < 0 ? "shortfall" : ""}>{Math.abs(risk.margin)} {label}</span>
      </div>
      <small>{detail} = {risk.needed} {min}</small>
      {risk.catches != null && <details>
        <summary>{t("How sensitive is this connection?", "समय बदलने का क्या असर होगा?")}</summary>
        <p>
          {risk.catches.toLocaleString(hi ? "hi-IN" : "en-IN")}
          {t(" of 5,000 trial transfers fit. Assumed timing spread (σ) is ",
             " / 5,000 उदाहरणों में समय मिला। समय का अनुमानित मानक विचलन (σ) ")}
          {risk.spread} {min}{t(". This illustrates uncertainty and cannot predict your train.",
                                " है। यह केवल उदाहरण है, ट्रेन की भविष्यवाणी नहीं।")}
        </p>
      </details>}
    </div>
  );
}
