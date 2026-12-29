# Executed DVC dependency graph

The actual completed DVC pipeline returned: **Data and pipelines are up to date.**

```mermaid
flowchart TD
  V[validate] --> F[features]
  F --> T[train]
  F --> M[monitor]
  T --> R[report]
```

The DOT capture is in dvc-dag.dot. The complete architecture including data acquisition, inference, dashboard, CI and deployment is shown in the [deployment diagram](helio-pipeline-en.png). MLflow stores experiment tracking and the versioned model artifact locally.
