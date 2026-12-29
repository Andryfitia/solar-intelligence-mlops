import { useLanguage } from "@/i18n";
import { useState } from "react";
import {
  BatteryMedium,
  Sun,
  Zap,
  CloudSun,
  TriangleAlert,
  CheckCircle2,
  Info,
  ChevronDown,
} from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import type { Scenario, Forecast } from "../types";
import {
  Land,
  Count,
  MiniRing,
  Equaliser,
  Gauge,
  EXPO,
} from "./ui/corbel-sales-dashboard";
import Chart from "./Chart";

export default function Results({
  forecast,
  scenario,
  onCompare,
}: {
  forecast: Forecast;
  scenario: Scenario;
  onCompare: (next: Scenario) => void;
}) {
  const {
    t,
    number,
    fr,
    lang,
    fromApi,
    unit: localUnit,
    recommendation,
    energy,
  } = useLanguage();
  const fmt = (n: number) => number(n, 1);
  const { summary: s, hourly: rows } = forecast;
  const [expanded, setExpanded] = useState(-1);
  const series = (key: "pv_kwh" | "demand_kwh" | "irradiance_wm2") => {
    const v = rows.map((r) => r[key]),
      max = Math.max(...v) || 1;
    return v
      .filter((_, i) => i % 2 === 0)
      .map((x, i) => Math.max(x, v[i * 2 + 1]) / max);
  };
  const sunHours = rows.reduce(
    (total, r) => total + r.irradiance_wm2 / 1000,
    0,
  );
  const metrics = [
    {
      label: "Solar production",
      icon: Sun,
      tone: "sky",
      value: s.pv_kwh,
      unit: "kWh",
      detail:
        number(s.peak_solar_kw, 2) +
        (fr ? " kW au pic de production" : " kW peak output"),
      data: series("pv_kwh"),
    },
    {
      label: "Energy demand",
      icon: Zap,
      tone: "mint",
      value: s.demand_kwh,
      unit: "kWh",
      detail:
        number(s.peak_demand_kw, 2) +
        (fr ? " kW au pic de demande" : " kW peak load"),
      data: series("demand_kwh"),
    },
    {
      label: "Final charge",
      icon: BatteryMedium,
      tone: "lemon",
      value: s.final_soc_pct,
      unit: "%",
      detail: scenario.battery_kwh
        ? fmt(s.minimum_soc_pct) + (fr ? " % au minimum" : "% daily minimum")
        : t("No battery installed"),
    },
    {
      label: "Peak sun hours",
      icon: CloudSun,
      tone: "coral",
      value: sunHours,
      unit: "h",
      detail:
        Math.round(Math.max(...rows.map((r) => r.irradiance_wm2))) +
        (fr ? " W/m² au maximum" : " W/m² peak irradiance"),
      data: series("irradiance_wm2"),
    },
  ];
  return (
    <>
      {forecast.weather_warning && (
        <p className="notice">{fromApi(forecast.weather_warning)}</p>
      )}
      <div className="tiles">
        {metrics.map(
          ({ icon: Icon, tone, label, value, unit, detail, data }, i) => (
            <motion.article
              key={tone}
              className={"cb-tile cb-" + tone}
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, ease: EXPO, delay: i * 0.06 }}
              whileHover={{ y: -3, transition: { duration: 0.25 } }}
            >
              <h2>
                <Icon size={17} />
                {fromApi(label)}
              </h2>
              <div className="figure">
                <strong>
                  <Count key={lang} value={value} format={fmt} />
                  <small>{unit}</small>
                </strong>
                <div aria-hidden className="mini">
                  {data ? (
                    <Equaliser values={data} delay={0.18} />
                  ) : (
                    <MiniRing share={value / 100} delay={0.18} />
                  )}
                </div>
              </div>
              <p>{detail}</p>
            </motion.article>
          ),
        )}
      </div>
      <div className="analysis">
        <Land className="panel chart" i={2}>
          <Chart rows={rows} />
        </Land>
        <Land className="panel coverage" i={3}>
          <div className="panel-heading">
            <h3>{t("Energy coverage")}</h3>
            <span className="tag">
              {s.shortage_hours
                ? s.shortage_hours + (fr ? " h de déficit" : " h shortfall")
                : t("Fully covered")}
            </span>
          </div>
          <Gauge key={lang} score={s.coverage_pct} />
          <div className="balance">
            {(
              [
                ["Direct solar", s.direct_kwh],
                ["From battery", s.discharge_output_kwh],
                ["Unserved demand", s.unmet_kwh],
                ["Unused solar", s.curtailed_kwh],
                ["Storage losses", s.loss_kwh],
              ] as const
            ).map(([label, n]) => (
              <div key={fromApi(label)}>
                <span>{fromApi(label)}</span>
                <b>{energy(n)}</b>
              </div>
            ))}
          </div>
        </Land>
      </div>
      <div className="analysis lower">
        <Land className="panel" i={4}>
          <h3>{t("Recommendations")}</h3>
          {forecast.recommendations.map((r, i) => (
            <div key={i} className="rec">
              <button
                aria-expanded={expanded === i}
                onClick={() => setExpanded(i === expanded ? -1 : i)}
              >
                {r.level === "warning" ? (
                  <TriangleAlert size={17} />
                ) : r.level === "good" ? (
                  <CheckCircle2 size={17} />
                ) : (
                  <Info size={17} />
                )}
                {fromApi(r.title)}
                <ChevronDown className="ml-auto" size={16} />
              </button>
              <AnimatePresence>
                {expanded === i && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                  >
                    <p>{recommendation(r, s)}</p>
                    {r.storage && (
                      <button
                        type="button"
                        className="text-button"
                        onClick={() => {
                          if (!r.storage) return;
                          setExpanded(-1);
                          onCompare({
                            ...scenario,
                            battery_kwh: r.storage.capacity_kwh,
                            initial_soc_pct: r.storage.initial_soc_pct,
                          });
                        }}
                      >
                        {fr ? "Essayer cette capacité" : "Try this capacity"}
                      </button>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </Land>
        <Land i={5} className="panel">
          <h3>{t("Forecast inputs")}</h3>
          <div className="balance">
            {[
              ["PV capacity", number(scenario.pv_kwp) + " " + localUnit("kWp")],
              ["Battery capacity", number(scenario.battery_kwh) + " kWh"],
              [
                "Initial charge",
                number(scenario.initial_soc_pct) + (fr ? " %" : "%"),
              ],
              ["Reserve", number(scenario.reserve_pct) + (fr ? " %" : "%")],
            ].map(([k, v]) => (
              <div key={k}>
                {fromApi(k)}
                <b>{v}</b>
              </div>
            ))}
          </div>
          <p className="muted">{fromApi(forecast.weather_source)}</p>
        </Land>
      </div>
      <p className="muted">{fromApi(forecast.disclaimer)}</p>
    </>
  );
}
