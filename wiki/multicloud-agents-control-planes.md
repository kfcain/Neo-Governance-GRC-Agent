# Multi-cloud investigation & control planes

How the program **tracks** security and AI activity across **AWS, Azure, and GCP**, and how agents **use and are constrained by** network, ZTNA, CSPM, and DLP stacks — including managed AI investigation agents such as the [Amazon GuardDuty investigation agent](https://aws.amazon.com/blogs/security/introducing-the-amazon-guardduty-investigation-agent-on-demand-ai-powered-threat-assessment/).

Boards: scene **7** (multi-cloud investigation) · scene **8** (agents × control planes). Run `cd boards && npm run dev`.

---

## Compression

Same spine everywhere:

**asset → control → signal → evidence → framework binding → decision**

Clouds and vendors are **adapters**. You own one **normalized investigation bus** and one **agent runtime policy**. You do not buy three SOCs with three evidence taxonomies.

| Plane | Role for agents |
|---|---|
| **Detectors (CSPM / CNAPP / XDR)** | Scope and findings agents investigate |
| **AI investigation agents** | Correlate → risk/confidence/ATT&CK/actions pack |
| **Network / SSE / NGFW** | Context for IR; **egress gate** for tool/MCP calls |
| **ZTNA / identity edge** | Who/what/device accessed; **no agent bypass to prod** |
| **DLP / DSPM** | Sensitive-data findings; **redact prompts, RAG, egress** |

---

## Track across AWS · Azure · GCP

### 1. Detector layer (continuous signals)

| Capability | AWS | Azure | GCP |
|---|---|---|---|
| Threat / runtime findings | GuardDuty | Defender for Cloud / XDR | Security Command Center (SCC) |
| CSPM / posture | Security Hub + Config rules | Defender for Cloud recommendations | SCC posture / assets |
| Identity risk | IAM Access Analyzer, CloudTrail | Entra ID Protection | Cloud Audit + IAM Insights |
| Data discovery | Macie | Purview | Sensitive Data Protection |
| Central bus (optional) | Security Hub / EventBridge | Sentinel | Chronicle / SCC |

**KPI:** % of accounts/subscriptions/projects with required detectors **on**, findings flowing to the bus within SLA.

### 2. AI investigation layer (on-demand enrichment)

Pattern (GuardDuty Investigation Agent is the reference implementation):

1. Finding (or account/org scope, or natural-language **trigger prompt**) arrives.
2. Async job: `CreateInvestigation` → poll `GetInvestigation`.
3. Structured result: **risk · confidence · techniques · resources · recommended actions**.
4. Emit onto the **normalized bus** with `cloud`, residency note, model/vendor id, **evidence_hash**.

| Cloud | Investigation-shaped capability (examples) |
|---|---|
| AWS | GuardDuty Investigation Agent (preview); APIs + **AWS MCP server**; CRIS cross-Region inference |
| Azure | Security Copilot / investigative agents over Defender + Sentinel graph |
| GCP | SCC / Chronicle AI-assisted investigation on findings + logs |

Treat each as an **AIBOM entry**: opaque model, data-flow (including cross-region processing), admin-only invoke, MCP exposure.

**KPI:** % of Sev≥High findings with a completed investigation pack within SLA, **per cloud**.

### 3. Normalized investigation bus (your product)

Minimum schema (logical):

```text
finding_id, cloud, account_or_project, risk, confidence,
techniques[], resources[], actions[],
investigation_vendor, model_or_feature_id,
residency_note, started_at, ended_at, evidence_hash
```

Downstream:

- **SIEM/SOAR** — enriched ticket; auto-close low risk + high confidence per policy  
- **Evidence fabric** — bind to IR / continuous monitoring controls  
- **AI TPRM** — cloud AI feature packet (residency, MCP, training)  
- **Decision** — contain / escalate to human IR or AWS SIR-class support  

---

## Network solutions

**Use (agent as consumer):** flow logs, DNS, URL/category, east-west anomalies enrich investigation context (“which path did this compromise use?”).

**Gate (agent as subject):**

- Tool and MCP egress only through approved NGFW/SSE policies  
- Deny direct internet from agent runtimes except allowlisted model/MCP endpoints  
- Log every destination on the agent span  

Examples: AWS Network Firewall, Azure Firewall, Cloud Armor, Zscaler/Palo/Cloudflare SSE.

**Track:** `tool_call → destination_fqdn → firewall_action (allow/deny) → span_id`.

---

## ZTNA

**Use:** session identity, device posture, app segment — answers “who reached the sensitive app?” for both humans and machine identities.

**Gate:**

- Agents accessing prod APIs/data must present as **workload identities through ZTNA** (or equivalent private access) — never a shadow path  
- Human-in-the-loop approval UIs sit behind ZTNA  
- Kill switch = revoke ZTNA app segment + gateway route together  

Examples: AWS Verified Access, Entra Private Access, GCP IAP, Zscaler ZPA.

**Track:** gateway coverage KPI includes “% agent→prod sessions with ZTNA (or private) path.” Shadow AI is often **ZTNA miss + DLP miss**.

---

## CSPM / CNAPP

**Use:** misconfigurations, public exposure, toxic combinations become **investigation scopes** (“investigate publicly exposed buckets with GD malware findings in account X”).

**Gate:**

- Remediation agents may **propose** IaC/PRs; they must not mutate cloud state without PaC + change ticket (your CI/CD board)  
- CSPM pass/fail is a continuous control detector into the evidence fabric  

Examples: Security Hub, Defender for Cloud, SCC, Wiz/Orca/Prisma.

**Pairing rule:** CSPM without investigation agents = inventory theater. Agents without CSPM scope = noisy IR.

---

## DLP / DSPM

Dual-use — this is the Zscaler-shaped muscle in the program.

### As a finding source
Sensitive-data events (Macie, Purview, GCP SDP, SSE DLP) enter the same bus; investigation agents correlate with identity and network.

### As a runtime control on agents
Before prompt / tool arg / RAG chunk / MCP egress leaves the trust boundary:

1. Classify (DLP/DSPM policy)  
2. Redact or block  
3. Record disposition on the span (`dlp_action=redact|block|allow`)  
4. Hash schemas of tool payloads — don’t store raw secrets in evidence  

**Track:** DLP hit rate on agent paths; block rate; false-positive budget; % agent egress with DLP inline.

---

## End-to-end use pattern

```text
CSPM / GuardDuty / Defender / SCC finding
    → (optional) AI investigation agent  [risk, confidence, ATT&CK]
    → DLP confirms data class / exposure
    → Network + ZTNA bound blast radius (egress + private access)
    → Normalized pack → evidence fabric + SIEM
    → Decision: auto-close | contain | escalate IR
```

Human remains accountable for high-impact actions; agents draft and correlate.

---

## Governance checklist (multi-cloud AI IR)

- [ ] AIBOM entries for each cloud investigation AI feature + MCP surface  
- [ ] Residency / CRIS-style processing documented per cloud  
- [ ] IAM: create-investigation admin-only; members read own results  
- [ ] Agent gateway: allowlist investigation APIs; trace every invoke  
- [ ] DLP inline on agent prompts and tool egress  
- [ ] ZTNA/private path required for agent→prod  
- [ ] Network egress allowlists for models and MCP  
- [ ] Investigation packs hashed into evidence fabric with framework bindings  
- [ ] KPI dashboard: detector coverage · investigation SLA · gateway/ZTNA/DLP coverage — by cloud  

---

## Related

[[capability-boards]] · [[ai-governance-spine]] · [[agent-tracing-as-evidence]] · [[shadow-ai-and-mcp-risk]] · [[tprm-ai-governance]] · [[evidence-as-telemetry]] · [[continuous-controls-monitoring]]

External: [GuardDuty investigation agent announcement](https://aws.amazon.com/blogs/security/introducing-the-amazon-guardduty-investigation-agent-on-demand-ai-powered-threat-assessment/)
