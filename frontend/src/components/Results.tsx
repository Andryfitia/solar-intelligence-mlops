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
const fmt = (n: number) => n.toFixed(1);
export default function Results({
  forecast,
  scenario,
}: {
  forecast: Forecast;
  scenario: Scenario;
}) {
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
      detail: s.peak_solar_kw.toFixed(2) + " kW peak output",
      data: series("pv_kwh"),
    },
    {
      label: "Energy demand",
      icon: Zap,
      tone: "mint",
      value: s.demand_kwh,
      unit: "kWh",
      detail: s.peak_demand_kw.toFixed(2) + " kW peak load",
      data: series("demand_kwh"),
    },
    {
      label: "Final charge",
      icon: BatteryMedium,
      tone: "lemon",
      value: s.final_soc_pct,
      unit: "%",
      detail: scenario.battery_kwh
        ? fmt(s.minimum_soc_pct) + "% daily minimum"
        : "No battery installed",
    },
    {
      label: "Peak sun hours",
      icon: CloudSun,
      tone: "coral",
      value: sunHours,
      unit: "h",
      detail:
        Math.round(Math.max(...rows.map((r) => r.irradiance_wm2))) +
        " W/m² peak irradiance",
      data: series("irradiance_wm2"),
    },
  ];
  return (
    <>
      {forecast.weather_warning && (
        <p className="notice">{forecast.weather_warning}</p>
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
                {label}
              </h2>
              <div className="figure">
                <strong>
                  <Count value={value} format={fmt} />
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
            <h3>Energy coverage</h3>
            <span className="tag">
              {s.shortage_hours
                ? s.shortage_hours + " h shortfall"
                : "Fully covered"}
            </span>
          </div>
          <Gauge score={s.coverage_pct} />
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
              <div key={label}>
                <span>{label}</span>
                <b>{n.toFixed(2)} kWh</b>
              </div>
            ))}
          </div>
        </Land>
      </div>
      <div className="analysis lower">
        <Land className="panel" i={4}>
          <h3>Recommendations</h3>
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
                {r.title}
                <ChevronDown className="ml-auto" size={16} />
              </button>
              <AnimatePresence>
                {expanded === i && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                  >
                    <p>{r.detail}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </Land>
        <Land i={5} className="panel">
          <h3>Forecast inputs</h3>
          <div className="balance">
            {[
              ["PV capacity", scenario.pv_kwp + " kWp"],
              ["Battery capacity", scenario.battery_kwh + " kWh"],
              ["Initial charge", scenario.initial_soc_pct + "%"],
              ["Reserve", scenario.reserve_pct + "%"],
            ].map(([k, v]) => (
              <div key={k}>
                {k}
                <b>{v}</b>
              </div>
            ))}
          </div>
          <p className="muted">{forecast.weather_source}</p>
        </Land>
      </div>
      <p className="muted">{forecast.disclaimer}</p>
    </>
  );
}
