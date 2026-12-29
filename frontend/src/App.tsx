import { useLanguage } from "@/i18n";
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
import { api, apiUrl, ApiError } from "./api";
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

const nav = [
  { id: "overview", title: "Energy overview", icon: LayoutGrid },
  { id: "models", title: "Models & monitoring", icon: Activity },
  { id: "pipeline", title: "MLOps pipeline", icon: GitBranch },
] as const;
type Page = (typeof nav)[number]["id"];

const repo = "https://github.com/Andryfitia/solar-intelligence-mlops";
function App() {
  const { t, lang, setLang, date, fr, profile } = useLanguage();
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
  const [error, setError] = useState<number | null>(null);
  const [connected, setConnected] = useState(false);
  const wasLoaded = useRef(false);

  useEffect(() => {
    localStorage.setItem("helio-theme", theme);
    localStorage.setItem("helio-palette", palette);
  }, [theme, palette]);
  const close = useCallback(() => setSheet(null), []);
  async function predict(input: Scenario) {
    setLoading(true);
    setError(null);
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
      setError(e instanceof ApiError ? e.status : -1);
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
    const sep = fr ? ";" : ",";
    const headers = fr
      ? [
          "Horodatage",
          "Production solaire (kWh)",
          "Demande (kWh)",
          "Besoin non couvert (kWh)",
          "Batterie (%)",
          "Surplus inutilisé (kWh)",
          "Température (°C)",
          "Rayonnement (W/m²)",
        ]
      : keys;
    const csv = [
      headers.join(sep),
      ...forecast.hourly.map((r) =>
        keys.map((k) => (fr ? String(r[k]).replace(".", ",") : r[k])).join(sep),
      ),
    ].join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([fr ? "\uFEFF" : "", csv], { type: "text/csv" }),
    );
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
      {error === 422
        ? t("Please check the scenario values and date.")
        : t("Forecast unavailable. Check your connection and try again.")}
      <button
        className="cb-btn"
        disabled={loading}
        onClick={() => {
          reports();
          void predict(sheet === "scenario" ? scenario : applied);
        }}
      >
        {t("Retry")}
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
            aria-label={t("Workspace")}
            className="dock"
            initial={{ opacity: 0, scale: 0.85 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.7, ease: EXPO }}
          >
            {nav.map(({ id, title, icon: Icon }) => (
              <button
                key={id}
                aria-current={page === id ? "page" : undefined}
                aria-label={t(title)}
                onClick={() => change(id)}
                className="cb-dock-btn"
              >
                <Icon size={19} />
                <span className="cb-tipr">{t(title)}</span>
              </button>
            ))}
            <i />
            <a
              href={apiUrl("/docs")}
              target="_blank"
              rel="noreferrer"
              className="cb-dock-btn"
              aria-label={t("API reference")}
            >
              <BookOpen size={19} />
              <span className="cb-tipr">{t("API reference")}</span>
            </a>
            <button
              className="cb-dock-btn"
              aria-label={t("Appearance")}
              onClick={() => setSheet("appearance")}
            >
              <Palette size={19} />
              <span className="cb-tipr">{t("Appearance")}</span>
            </button>
            <button
              className="cb-dock-btn"
              aria-label={t("Toggle color theme")}
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
            >
              {themeIcon}
              <span className="cb-tipr">{t("Switch theme")}</span>
            </button>
          </motion.nav>
          <main className="workspace">
            <header className="flex items-center justify-between gap-3">
              <button className="brand" onClick={() => change("overview")}>
                <img
                  src="/helio-aluminium.svg?v=1"
                  alt="HELIO"
                  width="156"
                  height="38"
                />
              </button>
              <div className="flex items-center gap-4">
                <div
                  className="language"
                  role="group"
                  aria-label={t("Language")}
                >
                  {(["fr", "en"] as const).map((code) => (
                    <button
                      type="button"
                      key={code}
                      lang={code}
                      aria-label={code === "fr" ? "Français" : "English"}
                      aria-pressed={lang === code}
                      onClick={() => setLang(code)}
                    >
                      {code.toUpperCase()}
                    </button>
                  ))}
                </div>
                <span className="service">
                  <i className={connected ? "ready" : ""} />
                  {loading
                    ? t("Calculating")
                    : connected
                      ? t("Model ready")
                      : t("Offline")}
                </span>
                <a
                  aria-label="GitHub"
                  className="cb-btn cb-btn-sm github"
                  href={repo}
                  target="_blank"
                  rel="noreferrer"
                >
                  <Code2 size={16} /> <span>GitHub</span>
                  <ArrowUpRight size={14} />
                </a>
              </div>
            </header>
            {reportsError && (
              <div className="notice">
                {t("Some model data could not load.")}
                <button onClick={reports} className="cb-btn">
                  {t("Retry")}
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
                        <h1>{t("Energy overview")}</h1>
                        <button
                          className="context"
                          onClick={edit}
                          disabled={loading}
                        >
                          <MapPin size={15} />
                          {forecast?.site.name || "Antananarivo"}
                          <span>·</span>
                          {profile(applied.profile)}
                          <span>·</span>
                          <CalendarDays size={14} />
                          {date(applied.date, true)}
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
                          {exported ? t("Saved") : t("Export CSV")}
                        </button>
                        <button
                          className="cb-btn cb-btn-ink"
                          onClick={edit}
                          disabled={loading}
                        >
                          <SlidersHorizontal size={16} />
                          {t("Edit scenario")}
                        </button>
                      </div>
                    </div>
                    {sheet !== "scenario" && failure}
                    {forecast ? (
                      <Results
                        forecast={forecast}
                        scenario={applied}
                        onCompare={(next) => {
                          setScenario(next);
                          setSheet("scenario");
                        }}
                      />
                    ) : loading ? (
                      <div role="status" className="panel empty">
                        <RefreshCw className="animate-spin" size={21} />
                        {t("Preparing your 24-hour forecast…")}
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
                {t("OpenAPI schema ↗")}
              </a>
            </footer>
          </main>
        </div>
        <Sheet
          open={!!sheet}
          title={sheet === "scenario" ? t("Edit scenario") : t("Appearance")}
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
              <h3>{t("Theme")}</h3>
              <Segmented
                label={t("Theme")}
                value={theme}
                onChange={setTheme}
                items={[
                  { id: "light", label: t("Light") },
                  { id: "dark", label: t("Dark") },
                ]}
              />
              <h3 id="cb-set-pal">{t("Palette")}</h3>
              <PalettePicker value={palette} onChange={setPalette} />
            </>
          )}
        </Sheet>
      </div>
    </MotionConfig>
  );
}
export default App;
