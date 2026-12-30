# Threat model and requirements

| Hazard / threat | Observation | Control | Evidence |
|---|---|---|---|
| Sensor inconsistency | Physical residual | Detect and review | benchmark, unit tests |
| Missing / stale data | Gap or invalid number | Reject invalid telemetry, no zero substitution | gap/missing tests |
| Unexpected communication | Recorded tuple not allowlisted | Policy evaluation, human investigation | allowed/denied tests |
| Unauthorized control | Non-FC04 request | Fixed read-only local service rejects unsupported requests | protocol tests |
| Unsupported AI interpretation | Free-text uncertainty | Strict evidence fields, restricted output schema, fallback, human review | invalid/fallback tests |
| Vulnerability applicability | Missing product/version match | No risk score until applicability and KEV status verified | unknown tests |
| Supply-chain risk | Dependency vulnerability / secret | lockfile, scanning, review | user's scan report |

No adversary attribution is inferred from faults. The prototype is not a safety system. A process engineer must approve any real operational response; this lab contains no actuation.
