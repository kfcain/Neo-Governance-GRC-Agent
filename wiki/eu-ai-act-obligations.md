# EU AI Act — Obligations (lab view)

Risk-tiered. High-risk systems carry the heavy engineering load: risk management, data governance, transparency, human oversight, accuracy/robustness/cybersecurity, **logging**, technical documentation, post-market monitoring.

## Traceability articles that drive this lab

- **Art. 11** — technical documentation
- **Art. 12** — automatic logging (retain enough to verify operation)
- **Art. 14** — human oversight (record overrides)
- **Art. 15** — accuracy, robustness, cybersecurity

## GRC Eng move

Treat Art. 12 logging requirements as CCM detectors over agent traces. Failed span coverage = failed control = CAPA ticket — same pattern as a missing CloudTrail.
