# Implemented architecture

```mermaid
flowchart TD
  S[Single-tank simulation] --> M[Loopback FC04 read-only protocol lab]
  M --> C[Local collector / packet analysis]
  S --> D[Recorded CSV data]
  D --> A[Physics, statistics, Dynamic PCA]
  A --> B[Calibration and hybrid evaluation]
  B --> R[Reports]
  P[Configured inventory and policy] --> F[FastAPI lab dashboard]
  R --> F
  E[Manually verified risk inputs] --> F
  F --> H[Human analyst]
  I[Validated synthetic evidence] --> L[Optional local Ollama CLI]
  L --> H
```

The simulator-driven Modbus endpoint exposes changing samples; the benchmark and dashboard analyze independent recorded data, not a live network stream. The collector does not publish actuator commands. The API does not access the Modbus service or Ollama. The analyst CLI may optionally request local Ollama text, but has no industrial tools. Docker packages only offline analytics. The static asset inventory and communication evaluator are separate from packet capture and enforcement.
