import { Land, Count } from "./ui/corbel-sales-dashboard";
import { apiUrl } from "../api";
import {
  Database,
  BrainCircuit,
  ArrowRight,
  CheckCircle2,
  Activity,
  GitBranch,
  Server,
} from "lucide-react";
import type { Model, Drift, Task } from "../types";
const n = (v: number, d = 3) => v.toFixed(d);
function TaskCard({ title, task }: { title: string; task: Task }) {
  return (
    <Land className="panel model-card">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">HELD-OUT TEST</p>
          <h3>{title}</h3>
        </div>
        <span className="tag good">{task.selected}</span>
      </div>
      <div className="metric-trio">
        <div>
          <small>MAE</small>
          <strong>{n(task.test.mae, 4)}</strong>
        </div>
        <div>
          <small>RMSE</small>
          <strong>{n(task.test.rmse, 4)}</strong>
        </div>
        <div>
          <small>R²</small>
          <strong>
            <Count value={task.test.r2} format={(v) => n(v)} />
          </strong>
        </div>
      </div>
      <p className="muted small">
        {task.unit} · {task.rows.test.toLocaleString()} test observations
      </p>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Validation candidate</th>
              <th>MAE</th>
              <th>RMSE</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(task.validation_candidates).map(([name, s]) => (
              <tr key={name}>
                <td>
                  {name}
                  {name === task.selected && (
                    <CheckCircle2 size={14} className="inline-icon" />
                  )}
                </td>
                <td>{n(s.mae, 4)}</td>
                <td>{n(s.rmse, 4)}</td>
              </tr>
            ))}
            <tr>
              <td>Hourly mean baseline (test)</td>
              <td>{n(task.hourly_mean_baseline_test.mae, 4)}</td>
              <td>{n(task.hourly_mean_baseline_test.rmse, 4)}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Land>
  );
}
export default function ModelPanel({
  model,
  drift,
}: {
  model: Model | null;
  drift: Drift | null;
}) {
  return (
    <div className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">VERSIONED MODEL</p>
          <h1>Models & monitoring</h1>
          <p>Compare test scores, training data and seasonal drift.</p>
        </div>
        <a
          href={apiUrl("/docs")}
          target="_blank"
          rel="noreferrer"
          className="button secondary"
        >
          API documentation <ArrowRight size={16} />
        </a>
      </div>
      {model ? (
        <>
          <section className="panel source-strip">
            <div className="source-icon">
              <Database size={24} />
            </div>
            <div>
              <h3>
                {model.weather_rows.toLocaleString()} weather observations
              </h3>
              <p>
                {model.provider} · {model.start} to {model.end}
              </p>
              <small>{model.target_provenance}</small>
            </div>
            <div className="source-version">
              <span>MODEL VERSION</span>
              <code>{model.version}</code>
            </div>
          </section>
          <div className="model-grid">
            <TaskCard title="Solar generation" task={model.solar} />
            <TaskCard title="Demand distribution" task={model.demand} />
          </div>
          <div className="notice">
            <BrainCircuit size={19} />
            <span>
              {model.warning} Validation starts {model.validation_start}; the
              independent test period starts {model.test_start}.
            </span>
          </div>
        </>
      ) : (
        <div className="panel empty">Model report is unavailable.</div>
      )}
      {drift && (
        <section className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">BACKTEST MONITORING</p>
              <h3>Weather drift by PSI</h3>
            </div>
            <span className="tag">{drift.drifted_features} high PSI</span>
          </div>
          <div className="drift-grid">
            {drift.features.map((f) => (
              <div className="drift-card" key={f.feature}>
                <div>
                  <span>{f.feature.replaceAll("_", " ")}</span>
                  <span
                    className={
                      "tag " +
                      (f.status === "high"
                        ? "warning"
                        : f.status === "stable"
                          ? "good"
                          : "")
                    }
                  >
                    {f.status}
                  </span>
                </div>
                <strong>{n(f.psi)}</strong>
                <div className="track">
                  <span
                    style={{ width: Math.min(100, (f.psi / 0.4) * 100) + "%" }}
                    className={f.status === "high" ? "danger-bar" : ""}
                  />
                </div>
              </div>
            ))}
          </div>
          <p className="muted small">
            {drift.method} · {drift.reference} vs. {drift.comparison}.{" "}
            {drift.note}
          </p>
        </section>
      )}
    </div>
  );
}
const repo = "https://github.com/Andryfitia/solar-intelligence-mlops";
const stages = [
  {
    icon: Database,
    title: "Training",
    description:
      "DVC checks the ERA5 archive and builds features. MLflow records the Ridge and boosting experiments.",
    link: "Training code",
    href: repo + "/blob/main/src/training/train.py",
  },
  {
    icon: BrainCircuit,
    title: "Inference API",
    description:
      "FastAPI loads the reviewed model bundle and returns 24 hourly estimates plus a battery simulation.",
    link: "API reference",
    href: apiUrl("/docs"),
  },
  {
    icon: GitBranch,
    title: "Continuous integration",
    description:
      "GitHub Actions reproduces training, checks the energy balance and runs API tests.",
    link: "Workflow runs",
    href: repo + "/actions/workflows/ci.yml",
  },
  {
    icon: Server,
    title: "Container build",
    description:
      "Docker builds React and packages the Python service. CI checks the dashboard, health and demo endpoints.",
    link: "Dockerfile",
    href: repo + "/blob/main/Dockerfile",
  },
  {
    icon: CheckCircle2,
    title: "Deployment",
    description:
      "Render builds the API from GitHub. After CI passes on main, Actions publishes the dashboard to Spaces.",
    link: "Hugging Face Space",
    href: "https://huggingface.co/spaces/ANF001/helio-solar-intelligence",
  },
  {
    icon: Activity,
    title: "Offline monitoring",
    description:
      "PSI and Evidently compare historical weather distributions. Seasonal shifts need review before retraining.",
    link: "PSI report",
    href: repo + "/blob/main/reports/metrics/drift.json",
  },
];
export function PipelinePanel() {
  return (
    <div className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">REPRODUCIBLE WORKFLOW</p>
          <h1>MLOps pipeline</h1>
          <p>From the ERA5 archive to a 24-hour forecast.</p>
        </div>
        <a
          href={repo + "/blob/main/docs/architecture/helio-pipeline-free.png"}
          target="_blank"
          rel="noreferrer"
          className="button secondary"
        >
          View architecture <ArrowRight size={16} />
        </a>
      </div>
      <section className="panel pipeline-panel">
        {stages.map((s, i) => (
          <Land as="div" i={i} className="stage" key={s.title}>
            <div className="stage-icon">
              <s.icon size={24} />
            </div>
            <div>
              <p className="eyebrow">STAGE {String(i + 1).padStart(2, "0")}</p>
              <h3>{s.title}</h3>
              <p>{s.description}</p>
              <a
                href={s.href}
                target="_blank"
                rel="noreferrer"
                className="evidence"
              >
                {s.link}
                <ArrowRight size={15} />
              </a>
            </div>
          </Land>
        ))}
      </section>
      <section className="panel">
        <h3>Reproduce locally</h3>
        <pre>
          python -m src.ingestion.weather{"\n"}dvc repro{"\n"}pytest{"\n"}mlflow
          ui --backend-store-uri sqlite:///helio-mlflow.db
        </pre>
        <p className="muted small">
          DVC records dependencies and output hashes. The committed model bundle
          is loaded by the API.
        </p>
      </section>
    </div>
  );
}
