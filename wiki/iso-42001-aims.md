# ISO/IEC 42001 — AI Management System

Certifiable AIMS. Think ISO 27001 for AI: policy, roles, risk, lifecycle, suppliers, monitoring, improvement.

## Why GRC engineers care

42001 forces **evidence of operation**, not policy PDFs. That matches [[evidence-as-telemetry]].

Useful Annex A / clause themes for this lab:

- AI policy & roles (5.x, A.2, A.3)
- Resources for AI systems (A.4)
- Impact assessment (A.5, 8.4)
- Lifecycle (design → retire) (A.6)
- Data for AI systems (A.7)
- Third-party / customer relationships (A.10)
- Responsible use / human oversight (A.9)
- Documented information & monitoring (7.5, 9.x)

ISO 42001 ≠ legal compliance with [[eu-ai-act-obligations]], but it produces much of the QMS evidence the Act expects.

## How this lab binds it

SCF crosswalk: `general-iso-42001-2023` (via [hackIDLE/scf-api](https://github.com/hackIDLE/scf-api)).

```text
CTRL-* → SCF hubs (incl. AAT-*) → ISO 42001 clause / Annex A IDs
```

See [[scf-framework-mappings]] and `mappings/framework-satisfaction.json` → `framework_bindings.ISO_42001_2023`.

Pair with [[nist-ai-rmf]] (design layer) and [[aiuc-1]] (agent attestation / testing layer).
