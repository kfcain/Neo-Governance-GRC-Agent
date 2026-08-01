/** Curriculum for Sourceline AI × GRC Lab */

export const TRACKS = [
  'Foundations',
  'Telemetry & evidence',
  'TPRM & delivery',
  'Multi-cloud & control planes',
  'Practice',
]

export const LESSONS = [
  {
    id: 'spine',
    track: 'Foundations',
    title: 'The assurance spine',
    takeaway:
      'If an acronym does not map to asset → control → signal → evidence → binding → decision, it is not operational yet.',
    beats: [
      {
        h: 'One compression',
        body: 'You own the assurance OS. Engineering owns the pipes. Frameworks are bindings hung on evidence packs — not separate programs.',
      },
      {
        h: 'Four planes',
        body: 'AI/agent estate · TPRM/TPM · product/cloud GRC · delivery (CI/CD). Same spine for all four.',
      },
      {
        h: 'When you run what',
        body: 'Before = TPRM/AIBOM · Runtime = gateway/Meridian/DLP · Continuous = CCM/traces/evals · After = evidence packs.',
      },
    ],
    links: [
      { href: '/boards.html#operating-model', label: 'Open board 1' },
      { href: '#/guide', label: 'Operating model guide' },
    ],
  },
  {
    id: 'roles',
    track: 'Foundations',
    title: 'Plaid-shaped vs Zscaler-shaped work',
    takeaway:
      'Plaid builds the spine as a product (controls-as-code, CCM). Zscaler narrates and fields it (Zero Trust, DLP, shadow AI).',
    beats: [
      {
        h: 'GRC Engineering',
        body: 'Evidence → telemetry, FedRAMP 20x KSIs, agentic compliance workflows, Terraform/OPA/Python — the lab’s practice harnesses target this muscle.',
      },
      {
        h: 'AI Security Specialist',
        body: 'LLMs, RAG, agents, MCP, model governance, SSE/ZTNA/DLP — board 8 is the field map.',
      },
      {
        h: 'Overlap',
        body: 'Both need gateway coverage, eval gates, AIBOM, and regenerable audit packages. Differ on who builds vs who sells/consults the story.',
      },
    ],
    links: [{ href: '#/learn/shadow-ai', label: 'Next: shadow AI' }],
  },
  {
    id: 'shadow-ai',
    track: 'Foundations',
    title: 'Shadow AI and MCP risk',
    takeaway: 'If the path is not on the identity edge + gateway, it is a finding — not an exception to ignore.',
    beats: [
      {
        h: 'Inventory first',
        body: 'AIBOM + agent registry + data-flow map. Unsanctioned models and MCP servers are shadow assets.',
      },
      {
        h: 'Mandatory gateway',
        body: 'Authn/z, model allowlist, MCP allowlist, DLP. % traffic through gateway is the north-star KPI.',
      },
      {
        h: 'MCP as TPRM',
        body: 'New MCP connectors reopen vendor risk — same trigger class as model swaps.',
      },
    ],
    links: [{ href: '/boards.html#ai-telemetry', label: 'Open board 2' }],
  },
  {
    id: 'telemetry',
    track: 'Telemetry & evidence',
    title: 'AI / agent telemetry you must measure',
    takeaway: 'Agentic collection = gateway logs + schema-hashed tool args + retrieval ACL decisions — not raw chat dumps.',
    beats: [
      {
        h: 'Pipeline',
        body: 'Inventories → gateway → runtimes → observability → metrics store.',
      },
      {
        h: 'Scorecard',
        body: 'Span completeness · autonomy mix · eval trends · model drift vs AIBOM · DLP hits · authority denials · incidents tagged to agent/vendor.',
      },
      {
        h: 'Privacy as infrastructure',
        body: 'Redact at the collector (NIST GOVERN). Evidence packs store hashes and dispositions, not secrets.',
      },
    ],
    links: [
      { href: '/boards.html#ai-telemetry', label: 'Board 2' },
      { href: '#/practice', label: 'Practice: agent tracer' },
    ],
  },
  {
    id: 'evidence',
    track: 'Telemetry & evidence',
    title: 'Evidence fabric',
    takeaway: 'Audit time regenerates packages. It does not scramble. Custody breaks are findings.',
    beats: [
      {
        h: 'Flow',
        body: 'Control library → detectors (CI, CCM, gateway, evals, Meridian) → hashed packs → framework bindings.',
      },
      {
        h: 'Cadence',
        body: 'Continuous CCM · weekly AI/vendor drift · monthly risk · quarterly TPRM · audit regenerate.',
      },
      {
        h: 'Assess once / comply many',
        body: 'One MFA fail binds to SOC2 + ISO + AI Act logging in the same pack.',
      },
    ],
    links: [{ href: '/boards.html#evidence-fabric', label: 'Board 3' }],
  },
  {
    id: 'tprm',
    track: 'TPRM & delivery',
    title: 'AI TPRM lifecycle',
    takeaway: 'Questionnaires are intake. Telemetry + evals prove reality. Model swaps reopen risk.',
    beats: [
      {
        h: 'Lifecycle',
        body: 'Discover → intake (AI addendum + AIBOM) → contract (no-train, notify, kill-switch) → approve → monitor → offboard.',
      },
      {
        h: 'Dependency graph',
        body: '3P vendor → model → 4P provider, plus MCP/tools and modalities.',
      },
      {
        h: 'Triggers',
        body: 'Model swap · new MCP · modality↑ · eval regress · training-on → pause_and_reassess | kill | offboard.',
      },
    ],
    links: [
      { href: '/boards.html#tprm', label: 'Board 4' },
      { href: '#/practice', label: 'Practice: TPRM harness' },
    ],
  },
  {
    id: 'cicd',
    track: 'TPRM & delivery',
    title: 'CI/CD assurance',
    takeaway: 'You do not watch Actions. You consume signed artifacts and fail closed on missing packs.',
    beats: [
      {
        h: 'Stages as detectors',
        body: 'Source → build → test+AI evals → SAST/SCA → PaC → IaC → SBOM → attested deploy.',
      },
      {
        h: 'Attestation bundle',
        body: 'Commit SHA · policy results · SBOM hash · approvers · ticket · eval report hash → evidence fabric.',
      },
      {
        h: 'Sev1 rule',
        body: 'AI promote without an eval gate is Sev1. Break-glass is dual-control + timed.',
      },
    ],
    links: [{ href: '/boards.html#cicd', label: 'Board 5' }],
  },
  {
    id: 'multicloud',
    track: 'Multi-cloud & control planes',
    title: 'Track across AWS · Azure · GCP',
    takeaway: 'Do not buy three SOCs. Buy three adapters into one investigation bus + one decision policy.',
    beats: [
      {
        h: 'Detectors',
        body: 'AWS GuardDuty/Security Hub/Macie · Azure Defender/Sentinel/Purview · GCP SCC/Chronicle/SDP.',
      },
      {
        h: 'AI investigation',
        body: 'GuardDuty Investigation Agent (trigger prompt, MCP, CRIS residency) and cloud peers enrich findings into risk · confidence · ATT&CK · actions.',
      },
      {
        h: 'Normalized bus',
        body: 'finding_id · cloud · account · risk · confidence · techniques · resources · actions · residency_note · evidence_hash → SIEM, fabric, TPRM, decision.',
      },
    ],
    links: [
      { href: '/boards.html#multicloud', label: 'Board 7' },
      { href: '#/guide/multicloud', label: 'Deep guide' },
    ],
  },
  {
    id: 'control-planes',
    track: 'Multi-cloud & control planes',
    title: 'Network · ZTNA · CSPM · DLP × agents',
    takeaway: 'Every plane feeds agents and gates agents. Shadow AI is usually a ZTNA miss + DLP miss.',
    beats: [
      {
        h: 'Network / SSE',
        body: 'Use flow/DNS/URL as IR context. Gate tool/MCP egress with allowlists; span every destination.',
      },
      {
        h: 'ZTNA',
        body: 'Agent→prod only via private/identity edge. Kill switch = revoke segment + gateway route together.',
      },
      {
        h: 'CSPM',
        body: 'Misconfig/exposure scopes investigations. Agents propose fixes; mutate only via PaC + ticket.',
      },
      {
        h: 'DLP dual-use',
        body: '(1) Finding source. (2) Runtime redact/block on prompts, RAG, MCP egress — disposition on the span.',
      },
    ],
    links: [{ href: '/boards.html#control-planes', label: 'Board 8' }],
  },
  {
    id: 'governance-engine',
    track: 'Agentic operating model',
    title: 'AI governance engine (flows + secure deploy)',
    takeaway:
      'Same shape as a campaign engine: trigger → plan → human sign-off → loops/graphs → verticals → results into the brain. Deploy few typed agents behind identity, gateway, sandbox, and promote gates.',
    beats: [
      {
        h: 'The flow',
        body: 'Trigger (finding/agent/vendor/drift) → options → pull gCONTROL + market → synthesize plan → security/GRC sign-off → execute with loops (draft→check→fix) and graphs (stage maps).',
      },
      {
        h: 'What it ships',
        body: 'Evidence packs, framework bindings, TPRM/AIBOM packets, funnel audit routes, investigation packs, agent releases, CCM measures — then results reset the brain.',
      },
      {
        h: 'Secure deploy',
        body: 'Registry + agent identity → MCP gateway allowlist → OCI sandbox → required OTel spans → OPA/eval/human promote. Kill switch = revoke ID + gateway route + ZTNA together. No raw tool mesh.',
      },
    ],
    links: [
      { href: '/boards.html#governance-engine', label: 'Board 9' },
      { href: '#/scenario', label: 'Five-stage scenario' },
    ],
  },
  {
    id: 'agent-sdlc',
    track: 'Agentic operating model',
    title: 'Agent SDLC — pin, handoff, stacked PRs',
    takeaway:
      'Copy Anthropic-style practice: git versions definitions, sessions become packs, pin-and-promote explicit versions, one feature per session, generator≠evaluator, stacked PRs for release layers.',
    beats: [
      {
        h: 'Pin-and-promote',
        body: 'Create versions cheaply; prod callers pass agent_version explicitly. Attestation = file hashes + git_commit. Rollback = re-pin prior version.',
      },
      {
        h: 'Handoff + stacks',
        body: 'Long runs: progress.md + features.json + git commit each session. Releases: stacked PRs tool_graph → Rego → evals → agent.yaml pin.',
      },
      {
        h: 'Sandbox job',
        body: 'python3 sandbox/agent-job/run_job.py — allowlisted tools pass; prod_shell / password MCP denied; evidence stub carries version + commit.',
      },
    ],
    links: [
      { href: '#/scenario', label: 'Stage 5 promote' },
      { href: '#/practice', label: 'Commands' },
    ],
  },
  {
    id: 'kpis',
    track: 'Multi-cloud & control planes',
    title: 'Capability catalog & exec KPIs',
    takeaway: 'You define capabilities. Platform builds them. GRC eng wires detectors→packs. You accept residual risk.',
    beats: [
      {
        h: 'Scorecard',
        body: 'Shadow AI↓ · gateway↑ · % automated↑ · audit hours↓ · MTTD drift↓ · vendor SLA% · attestation completeness · aged AI risks→0 · eval bypasses=0.',
      },
      {
        h: 'Investigation SLA',
        body: '% Sev≥High findings with completed investigation pack within SLA — per cloud.',
      },
      {
        h: 'Weekly rhythm',
        body: 'Risk standup → exceptions → TPRM triggers → evidence health → ship one automation.',
      },
    ],
    links: [{ href: '/boards.html#capabilities', label: 'Board 6' }],
  },
  {
    id: 'scf-mappings',
    track: 'GRC Engineering',
    title: 'SCF mappings — SOC2, 800-53, FedRAMP, KSI, CR26',
    takeaway:
      'Assess SCF hubs once; bind SOC2 TSC, NIST 800-53, and FedRAMP Rev5 via the ethanolivertroy/hackIDLE SCF API. Overlay FedRAMP 20x KSIs and CR26 themes locally, then point each lab CTRL at satisfy_how evidence.',
    beats: [
      {
        h: 'SCF API',
        body: 'hackidle.github.io/scf-api — static JSON, no keys. Crosswalks: general-aicpa-tsc-2017, general-nist-800-53-r5-2, usa-federal-gsa-fedramp-5-mod.',
      },
      {
        h: 'Lab flow',
        body: 'mappings/lab-control-scf.json lists SCF hubs + satisfy_how + KSI/CR26. practice.scf_mapper resolves hubs and writes mappings/framework-satisfaction.json.',
      },
      {
        h: 'CR26 vs KSI',
        body: 'CR26 = Consolidated Rules for 2026 umbrella. KSIs = machine-readable outcomes. Same detectors/packs satisfy both when evidence is regenerable and deny decisions keep custody.',
      },
    ],
    links: [
      { href: '#/practice', label: 'Commands' },
      { href: 'https://hackidle.github.io/scf-api/', label: 'SCF API' },
    ],
  },
  {
    id: 'hf-traces',
    track: 'Practice',
    title: 'Govern Hugging Face agent traces',
    takeaway:
      'Public OTel GenAI traces are a gift for learning — and a liability if you skip redaction, span coverage, and tool allowlists.',
    beats: [
      {
        h: 'Pull',
        body: 'Stream Exgentic/agent-llm-traces-v2 with datasets.load_dataset(..., streaming=True). Chat spans carry gen_ai.*.messages and tool_call parts.',
      },
      {
        h: 'Protect + trace',
        body: 'Redact messages before packs. Infer tool spans from tool_calls. Chat-only exports usually fail retrieval coverage — require full OTel in prod.',
      },
      {
        h: 'Govern actions',
        body: 'Flag MCP tools like show_account_passwords / login. Same allowlist + human gate pattern as Stage 5 agent promote.',
      },
    ],
    links: [
      { href: '#/practice', label: 'Commands' },
      { href: 'https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2', label: 'HF dataset' },
    ],
  },
  {
    id: 'five-stages',
    track: 'Practice',
    title: 'Five-stage Northstar scenario',
    takeaway:
      'The Sourceline quiz is an operating model: control YAML → OIDC collector → OPA on plan JSON → hashed board → agent promote attestation.',
    beats: [
      {
        h: 'What you run',
        body: 'cd scenarios/five-stages-northstar && python3 run_scenario.py — then open out/stage4/control_board.json.',
      },
      {
        h: 'What “real life” looks like',
        body: 'GitHub Actions OIDC roles, terraform show -json into Conftest, Checkov as second gate, evidence buckets with KMS, agent tool graphs + Environment reviewers.',
      },
      {
        h: 'Hashes matter',
        body: 'Every measurement, plan, policy, and eval report gets sha256 so auditors regenerate packages instead of trusting screenshots.',
      },
    ],
    links: [
      { href: '#/scenario', label: 'Scenario walkthrough' },
      { href: '#/practice', label: 'Commands' },
    ],
  },
  {
    id: 'practice-loop',
    track: 'Practice',
    title: 'Lab practice loops',
    takeaway: 'Offline first ($0), then optional budget-safe AWS lab. Destroy after class.',
    beats: [
      {
        h: 'Agent tracer',
        body: 'Scenarios happy / missing_tool_span / leaky_secret → hashed evidence packs. Optional --governed Meridian hooks.',
      },
      {
        h: 'TPRM harness',
        body: 'model_swap · new_mcp · modality · hallucination · training_enabled → approve / pause / decline.',
      },
      {
        h: 'AWS lab',
        body: 'Gateway + CCM evaluator, lab_mode broken|compliant, ≤$5 budget alarm. No VPC/NAT/ALB/GuardDuty in the teaching stack.',
      },
    ],
    links: [{ href: '#/practice', label: 'Commands' }],
  },
]

export function lessonById(id) {
  return LESSONS.find((l) => l.id === id) ?? LESSONS[0]
}
