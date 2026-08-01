# AI TPRM / TPM (Third-Party Risk & Third-Party Management)

In this lab, **TPM** = Third-Party Management (lifecycle) and **TPRM** = Third-Party Risk Management (assessment + monitoring). Not Trusted Platform Module.

AI breaks classical vendor risk: the "product" can change behavior overnight (model swap), hide fourth parties (foundation model providers), and take **autonomous** actions (agents/MCP) that standard SIG/CAIQ never asked about.

## Why GRC Engineering owns this

Questionnaires are intake. GRC Eng turns TPRM into:

1. **Structured vendor/AI BOM** (inventory as code)
2. **Contractual control requirements** mapped to detectors
3. **Continuous signal** from gateways, traces, evals — not annual PDFs
4. **Escalation triggers** that reopen assessment before renewal

Same spine as [[continuous-controls-monitoring]] and [[assess-once-comply-many]].

## AI third-party taxonomy

| Tier | Examples | Typical blind spot |
|---|---|---|
| 1P / you | Your agent runtime, prompts, policies | Shadow tools bypass TPM |
| 3P vendor | Copilot SaaS, support bot, analytics AI | Embedded AI not declared at procurement |
| 4P model provider | OpenAI, Anthropic, Bedrock models, open weights host | Silent model upgrades; training on prompts |
| 4P+ connectors | MCP servers, plugins, retrieval APIs | Tool blast radius; supply-chain malware |
| Data vendors | Labelers, eval datasets, embeddings hosts | PII in fine-tunes; retention |

See [[ai-dependency-graph]].

## Framework hooks

| Framework | Third-party angle |
|---|---|
| ISO 42001 A.10 | Supplier/customer responsibilities for AI |
| NIST AI RMF GOVERN 6 / MAP 4 / MANAGE 3 | Third-party risk in value chain |
| EU AI Act Art. 25, 53–55 | Value-chain roles; GPAI provider duties |
| SOC 2 CC9 / vendor management | Complementary, insufficient alone for AI |

## Job relevance

- **Plaid GRC Eng**: Third-Party Ecosystem Risk is called out as a workstream you engineer for — automate questionnaires, map vendors→controls→evidence, alert on drift.
- **Zscaler AI Sec**: Every enterprise AI deal is a TPRM conversation — data path, model provider, shadow AI, DLP, modality risk.

Practice: [[practice-tprm-vendor-packet]] · risks deep-dive: [[model-deployment-risk]].
