import { motion, AnimatePresence } from "motion/react";
import {
  MapPin,
  CloudSun,
  ChevronDown,
  RefreshCw,
  Settings2,
  Zap,
  ArrowRight,
} from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";
import type { Config, Scenario } from "../types";
function NumberField({
  label,
  value,
  onChange,
  unit,
  min,
  max,
  step = 0.1,
}: {
  label: string;
  value: number;
  onChange: (n: number) => void;
  unit: string;
  min: number;
  max: number;
  step?: number;
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <div className="number-wrap">
        <input
          type="number"
          required
          min={min}
          max={max}
          step={step}
          value={Number.isNaN(value) ? "" : value}
          onChange={(e) => onChange(e.target.valueAsNumber)}
        />
        <span>{unit}</span>
      </div>
    </label>
  );
}
const numericFields = [
  ["pv_kwp", "PV capacity", "kWp", 0, 500, 0.1],
  ["daily_kwh", "Daily demand", "kWh", 0.1, 2000, 0.1],
  ["battery_kwh", "Battery capacity", "kWh", 0, 1000, 0.1],
  ["initial_soc_pct", "Initial battery charge", "%", 0, 100, 1],
] as const;
const advancedFields = [
  ["reserve_pct", "Battery reserve", "%", 0, 100, 1],
  ["max_charge_kw", "Max charge rate", "kW", 0, 500, 0.1],
  ["max_discharge_kw", "Max discharge rate", "kW", 0, 500, 0.1],
] as const;
export default function ScenarioForm({
  config,
  scenario,
  setScenario,
  predict,
  reset,
  loading,
}: {
  config: Config | null;
  scenario: Scenario;
  setScenario: (s: Scenario) => void;
  predict: () => void;
  reset: () => void;
  loading: boolean;
}) {
  const [advanced, setAdvanced] = useState(false);
  const update = <K extends keyof Scenario>(key: K, value: Scenario[K]) =>
    setScenario({ ...scenario, [key]: value });
  const profileChange = (id: string) => {
    const p = config?.profiles.find((p) => p.id === id);
    setScenario({
      ...scenario,
      profile: id,
      ...(p
        ? {
            daily_kwh: p.daily_kwh,
            pv_kwp: p.pv_kwp,
            battery_kwh: p.battery_kwh,
          }
        : {}),
    });
  };
  const submit = (e: FormEvent) => {
    e.preventDefault();
    predict();
  };
  return (
    <form className="panel scenario" onSubmit={submit}>
      <fieldset disabled={loading} className="grid min-w-0 gap-5">
        <div className="panel-heading compact">
          <span>24 hours · No grid backup</span>
          <button
            type="button"
            className="text-button"
            onClick={reset}
            disabled={loading}
          >
            <RefreshCw size={14} /> Reset
          </button>
        </div>
        <div className="input-grid">
          <label className="field">
            <span>Location</span>
            <div className="select-wrap">
              <MapPin size={16} />
              <select
                value={scenario.site}
                onChange={(e) => update("site", e.target.value)}
              >
                {(
                  config?.sites || [
                    { id: "antananarivo", name: "Antananarivo" },
                  ]
                ).map((s) => (
                  <option value={s.id} key={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
              <ChevronDown size={14} />
            </div>
          </label>
          <label className="field">
            <span>Demand profile</span>
            <div className="select-wrap">
              <select
                value={scenario.profile}
                onChange={(e) => profileChange(e.target.value)}
              >
                {(
                  config?.profiles || [{ id: "household", name: "Household" }]
                ).map((p) => (
                  <option value={p.id} key={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
              <ChevronDown size={14} />
            </div>
          </label>
          <label className="field">
            <span>Forecast date (local)</span>
            <div className="select-wrap">
              <input
                type="date"
                min="2024-01-01"
                max="2100-12-31"
                required
                value={scenario.date}
                onChange={(e) => update("date", e.target.value)}
              />
            </div>
          </label>
          <label className="field">
            <span>Weather scenario</span>
            <div className="select-wrap">
              <CloudSun size={16} />
              <select
                value={scenario.weather_mode}
                onChange={(e) => update("weather_mode", e.target.value)}
              >
                <option value="typical">Typical conditions</option>
                <option value="live">Live weather forecast</option>
                <option value="clear">Clear sky</option>
                <option value="cloudy">Heavy cloud</option>
              </select>
              <ChevronDown size={14} />
            </div>
          </label>
        </div>
        <div className="input-grid">
          {numericFields.map(([key, label, unit, min, max, step]) => (
            <NumberField
              key={key}
              label={label}
              value={scenario[key]}
              unit={unit}
              min={min}
              max={max}
              step={step}
              onChange={(v) => update(key, v)}
            />
          ))}
        </div>
        <AnimatePresence>
          {advanced && (
            <motion.div
              className="input-grid advanced"
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
            >
              {advancedFields.map(([key, label, unit, min, max, step]) => (
                <NumberField
                  key={key}
                  label={label}
                  value={scenario[key]}
                  unit={unit}
                  min={min}
                  max={max}
                  step={step}
                  onChange={(v) => update(key, v)}
                />
              ))}
              <NumberField
                label="One-way efficiency"
                value={Math.round(scenario.efficiency * 100)}
                onChange={(v) => update("efficiency", v / 100)}
                unit="%"
                min={50}
                max={100}
                step={1}
              />
            </motion.div>
          )}
        </AnimatePresence>
        <div className="scenario-footer">
          <button
            type="button"
            className="text-button"
            aria-expanded={advanced}
            onClick={() => setAdvanced((a) => !a)}
          >
            <Settings2 size={17} />{" "}
            {advanced ? "Hide advanced settings" : "Advanced settings"}
          </button>
          <button className="button primary" type="submit" disabled={loading}>
            {loading ? (
              <RefreshCw className="animate-spin" size={18} />
            ) : (
              <Zap size={17} />
            )}{" "}
            {loading ? "Calculating..." : "Run forecast"}{" "}
            <ArrowRight size={16} />
          </button>
        </div>
      </fieldset>
    </form>
  );
}
