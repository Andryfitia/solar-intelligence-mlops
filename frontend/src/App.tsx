import { useCallback, useEffect, useState, useRef } from "react";
import {
  Activity,
  ArrowUpRight,
  BookOpen,
  CalendarDays,
  Check,
  Code2,
  Download,
  GitBranch,
  LayoutGrid,
  MapPin,
  Moon,
  Palette,
  RefreshCw,
  SlidersHorizontal,
  Sun,
} from "lucide-react";
import { AnimatePresence, MotionConfig, motion } from "motion/react";
import {
  Sheet,
  PalettePicker,
  Segmented,
  EXPO,
  type CorbelPalette,
} from "@/components/ui/corbel-sales-dashboard";
import { api, apiUrl } from "./api";
import type { Config, Scenario, Forecast, Model, Drift } from "./types";
import Results from "./components/Results";
import ModelPanel, { PipelinePanel } from "./components/ModelPanel";
import ScenarioForm from "./components/ScenarioForm";
const tomorrow = () => {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Indian/Antananarivo",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date(Date.now() + 86400000));
  return ["year", "month", "day"]
    .map((t) => parts.find((p) => p.type === t)?.value)
    .join("-");
};
const defaults: Scenario = {
  site: "antananarivo",
  profile: "household",
  date: tomorrow(),
  weather_mode: "typical",
  pv_kwp: 4,
  battery_kwh: 8,
  daily_kwh: 8,
  initial_soc_pct: 55,
  reserve_pct: 15,
  efficiency: 0.95,
  max_charge_kw: 5,
  max_discharge_kw: 5,
};

const dateText = (d: string) =>
  new Intl.DateTimeFormat("en-GB", {
    weekday: "short",
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(d + "T12:00:00Z"));
const nav = [
  { id: "overview", title: "Energy overview", icon: LayoutGrid },
  { id: "models", title: "Models & monitoring", icon: Activity },
  { id: "pipeline", title: "MLOps pipeline", icon: GitBranch },
] as const;
type Page = (typeof nav)[number]["id"];

const repo = "https://github.com/Andryfitia/solar-intelligence-mlops";
function App() {
  const [theme, setTheme] = useState(
    () => localStorage.getItem("helio-theme") || "light",
  );
  const [palette, setPalette] = useState<CorbelPalette>(
    () => (localStorage.getItem("helio-palette") as CorbelPalette) || "mono",
  );
  const [page, setPage] = useState<Page>("overview");
  const [sheet, setSheet] = useState<"scenario" | "appearance" | null>(null);
  const [applied, setApplied] = useState(defaults);
  const [exported, setExported] = useState(false);
  const [reportsError, setReportsError] = useState(false);
  const [config, setConfig] = useState<Config | null>(null);
  const [scenario, setScenario] = useState<Scenario>(defaults);
  const [forecast, setForecast] = useState<Forecast | null>(null);
  const [model, setModel] = useState<Model | null>(null);
  const [drift, setDrift] = useState<Drift | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [connected, setConnected] = useState(false);
  const wasLoaded = useRef(false);

  useEffect(() => {
    localStorage.setItem("helio-theme", theme);
    localStorage.setItem("helio-palette", palette);
  }, [theme, palette]);
  const close = useCallback(() => setSheet(null), []);
  async function predict(input: Scenario) {
    setLoading(true);
    setError("");
    try {
      const result = await api<Forecast>("/api/v1/forecast", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(input),
      });
      setForecast(result);
      setApplied(input);
      setConnected(true);
      close();
      window.scrollTo(0, 0);
    } catch (e) {
      setConnected(false);
      setError(e instanceof Error ? e.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  }
  function reports() {
    setReportsError(false);
    Promise.all([
      api<Config>("/api/v1/config").then(setConfig),
      api<Model>("/api/v1/model").then(setModel),
      api<Drift>("/api/v1/monitoring").then(setDrift),
    ]).catch(() => setReportsError(true));
  }
  useEffect(() => {
    if (wasLoaded.current) return;
    wasLoaded.current = true;
    reports();
    void predict(defaults);
  }, []);
  const exportCsv = () => {
    if (!forecast) return;
    const keys = [
      "timestamp",
      "pv_kwh",
      "demand_kwh",
      "unmet_kwh",
      "battery_pct",
      "curtailed_kwh",
      "temperature_c",
      "irradiance_wm2",
    ] as const;
    const csv = [
      keys.join(","),
      ...forecast.hourly.map((r) => keys.map((k) => r[k]).join(",")),
    ].join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = "helio-" + forecast.site.id + "-" + forecast.date + ".csv";
    a.click();
    setExported(true);
    window.setTimeout(() => {
      URL.revokeObjectURL(a.href);
      setExported(false);
    }, 1600);
  };

  const change = (id: Page) => {
    setPage(id);
    window.scrollTo(0, 0);
  };
  const edit = () => {
    setScenario(applied);
    setSheet("scenario");
  };
  const failure = error && (
    <div role="alert" className="notice">
      {error}
      <button
        className="cb-btn"
        disabled={loading}
        onClick={() => {
          reports();
          void predict(applied);
        }}
      >
        Retry
      </button>
    </div>
  );
  const themeIcon = theme === "light" ? <Moon size={19} /> : <Sun size={19} />;
  return (
    <MotionConfig reducedMotion="user">
      <div
        className="cb relative isolate min-h-dvh"
        data-theme={theme}
        data-palette={palette}
      >
        <div
          className="cb-mesh pointer-events-none fixed inset-0 -z-10 overflow-hidden"
          aria-hidden
        >
          <i />
          <i />
          <i />
        </div>
        <div inert={!!sheet}>
          <motion.nav
            aria-label="Workspace"
            className="dock"
            initial={{ opacity: 0, scale: 0.85 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.7, ease: EXPO }}
          >
            {nav.map(({ id, title, icon: Icon }) => (
              <button
                key={id}
                aria-current={page === id ? "page" : undefined}
                aria-label={title}
                onClick={() => change(id)}
                className="cb-dock-btn"
              >
                <Icon size={19} />
                <span className="cb-tipr">{title}</span>
              </button>
            ))}
            <i />
            <a
              href={apiUrl("/docs")}
              target="_blank"
              rel="noreferrer"
              className="cb-dock-btn"
              aria-label="API reference"
            >
              <BookOpen size={19} />
              <span className="cb-tipr">API reference</span>
            </a>
            <button
              className="cb-dock-btn"
              aria-label="Appearance"
              onClick={() => setSheet("appearance")}
            >
              <Palette size={19} />
              <span className="cb-tipr">Appearance</span>
            </button>
            <button
              className="cb-dock-btn"
              aria-label="Toggle color theme"
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
            >
              {themeIcon}
              <span className="cb-tipr">Switch theme</span>
            </button>
          </motion.nav>
          <main className="workspace">
            <header className="flex items-center justify-between gap-3">
              <button className="brand" onClick={() => change("overview")}>
                <svg viewBox="0 0 40 40" width="34" aria-hidden>
                  {Array.from({ length: 20 }, (_, i) => (
                    <path
                      key={i}
                      transform={"rotate(" + i * 18 + " 20 20)"}
                      d="M20 1v10"
                      stroke="currentColor"
                      strokeWidth="3.1"
                    />
                  ))}
                </svg>
                Helio
              </button>
              <div className="flex items-center gap-4">
                <span className="service">
                  <i className={connected ? "ready" : ""} />
                  {loading
                    ? "Calculating"
                    : connected
                      ? "Model ready"
                      : "Offline"}
                </span>
                <a
                  className="cb-btn cb-btn-sm"
                  href={repo}
                  target="_blank"
                  rel="noreferrer"
                >
                  <Code2 size={16} /> GitHub
                  <ArrowUpRight size={14} />
                </a>
              </div>
            </header>
            {reportsError && (
              <div className="notice">
                Some model data could not load.
                <button onClick={reports} className="cb-btn">
                  Retry
                </button>
              </div>
            )}
            <AnimatePresence mode="wait">
              <motion.div
                key={page}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.26, ease: EXPO }}
              >
                {page === "overview" ? (
                  <div className="content-stack">
                    <div className="page-heading">
                      <div>
                        <h1>Energy overview</h1>
                        <button
                          className="context"
                          onClick={edit}
                          disabled={loading}
                        >
                          <MapPin size={15} />
                          {forecast?.site.name || "Antananarivo"}
                          <span>·</span>
                          {config?.profiles.find(
                            (p) => p.id === applied.profile,
                          )?.name || applied.profile}
                          <span>·</span>
                          <CalendarDays size={14} />
                          {dateText(applied.date)}
                        </button>
                      </div>
                      <div className="flex gap-2">
                        <button
                          className="cb-btn"
                          onClick={exportCsv}
                          disabled={!forecast}
                        >
                          {exported ? (
                            <Check size={16} />
                          ) : (
                            <Download size={16} />
                          )}
                          {exported ? "Saved" : "Export CSV"}
                        </button>
                        <button
                          className="cb-btn cb-btn-ink"
                          onClick={edit}
                          disabled={loading}
                        >
                          <SlidersHorizontal size={16} />
                          Edit scenario
                        </button>
                      </div>
                    </div>
                    {failure}
                    {forecast ? (
                      <Results forecast={forecast} scenario={applied} />
                    ) : loading ? (
                      <div role="status" className="panel empty">
                        <RefreshCw className="animate-spin" size={21} />
                        Preparing your 24-hour forecast…
                      </div>
                    ) : null}
                  </div>
                ) : page === "models" ? (
                  <ModelPanel model={model} drift={drift} />
                ) : (
                  <PipelinePanel />
                )}
              </motion.div>
            </AnimatePresence>
            <footer>
              Helio · Madagascar{" "}
              <a
                target="_blank"
                rel="noreferrer"
                href={apiUrl("/openapi.json")}
              >
                OpenAPI schema ↗
              </a>
            </footer>
          </main>
        </div>
        <Sheet
          open={!!sheet}
          title={sheet === "scenario" ? "Edit scenario" : "Appearance"}
          onClose={close}
        >
          {sheet === "scenario" ? (
            <>
              {failure}
              <ScenarioForm
                config={config}
                scenario={scenario}
                setScenario={setScenario}
                loading={loading}
                predict={() => predict(scenario)}
                reset={() => setScenario(defaults)}
              />
            </>
          ) : (
            <>
              <h3>Theme</h3>
              <Segmented
                label="Theme"
                value={theme}
                onChange={setTheme}
                items={[
                  { id: "light", label: "Light" },
                  { id: "dark", label: "Dark" },
                ]}
              />
              <h3 id="cb-set-pal">Palette</h3>
              <PalettePicker value={palette} onChange={setPalette} />
            </>
          )}
        </Sheet>
      </div>
    </MotionConfig>
  );
}
export default App;
