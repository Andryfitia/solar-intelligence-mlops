import { useLanguage } from "@/i18n";
import { useState } from "react";
import { motion } from "motion/react";
import type { Hour } from "../types";
import { Segmented, EXPO } from "./ui/corbel-sales-dashboard";
const modes = [
  { id: "energy", label: "Energy" },
  { id: "battery", label: "Battery" },
] as const;
const time = (n: number) => String(n).padStart(2, "0") + ":00";
export default function Chart({ rows }: { rows: Hour[] }) {
  const { t, number, fr } = useLanguage();
  const [mode, setMode] = useState("energy");
  const [hour, setHour] = useState(12);
  const [hover, setHover] = useState<number | null>(null);
  const active = hover ?? hour;
  const battery = mode === "battery";
  const max = battery
    ? 100
    : Math.max(
        1,
        Math.ceil(
          Math.max(...rows.flatMap((r) => [r.pv_kwh, r.demand_kwh])) * 2,
        ) / 2,
      );
  const keys = battery
    ? (["battery_pct"] as const)
    : (["pv_kwh", "demand_kwh", "unmet_kwh"] as const);
  const names = [t("Solar"), t("Demand"), t("Unserved")];
  const describe = (r: Hour) =>
    keys
      .map(
        (k, j) =>
          (battery ? "Charge" : names[j]) +
          " " +
          number(r[k], 2) +
          (battery ? "%" : " kWh"),
      )
      .join(", ");
  return (
    <>
      <div className="panel-heading">
        <h3>{battery ? t("Battery charge") : t("Production & demand")}</h3>
        <Segmented
          label={t("Chart view")}
          items={modes.map((x) => ({ ...x, label: t(x.label) }))}
          value={mode}
          onChange={setMode}
          small
        />
      </div>
      <div className="legend">
        {keys.map((k, j) => (
          <span key={k}>
            <i className={"series" + j} />
            {battery ? "Charge" : names[j]}
          </span>
        ))}
        <span className="ml-auto">
          {battery ? "%" : "kWh"} · {fr ? "UTC+3" : "EAT"}
        </span>
      </div>
      <div className="plot">
        {[0, 1, 2, 3, 4].map((i) => (
          <div className="gridline" key={i} style={{ bottom: i * 25 + "%" }}>
            <span>{number(Number(((i * max) / 4).toFixed(2)))}</span>
          </div>
        ))}
        <div className="columns" onPointerLeave={() => setHover(null)}>
          <motion.div
            className="lens"
            initial={false}
            animate={{ x: active * 100 + "%" }}
            transition={{ duration: 0.34, ease: EXPO }}
          />
          {rows.map((r, i) => (
            <button
              key={i}
              aria-label={time(i) + " " + describe(r)}
              aria-pressed={i === hour}
              tabIndex={i === hour ? 0 : -1}
              onPointerEnter={(e) => {
                if (e.pointerType === "mouse") setHover(i);
              }}
              onClick={() => setHour(i)}
              onKeyDown={(e) => {
                if (!["ArrowRight", "ArrowLeft"].includes(e.key)) return;
                e.preventDefault();
                const next = (i + (e.key === "ArrowRight" ? 1 : 23)) % 24;
                setHour(next);
                setHover(null);
                e.currentTarget.parentElement
                  ?.querySelectorAll("button")
                  [next]?.focus();
              }}
            >
              {keys.map((k, j) => (
                <motion.i
                  key={k}
                  className={"series" + j}
                  initial={{ scaleY: 0 }}
                  animate={{ scaleY: r[k] / max }}
                  transition={{ duration: 0.8, ease: EXPO, delay: i * 0.016 }}
                />
              ))}
              {i % 3 === 0 && <small>{time(i)}</small>}
            </button>
          ))}
        </div>
      </div>
      <div className="readout">
        <strong>{time(active)}</strong>
        {keys.map((k, j) => (
          <span key={k}>
            <i className={"series" + j} />
            {number(rows[active][k], 2)} {battery ? "%" : "kWh"}
          </span>
        ))}
      </div>
    </>
  );
}
