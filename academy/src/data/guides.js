export const GUIDES = {
  operating: {
    title: 'Program operating model',
    sections: [
      {
        h: 'Spine',
        body: 'asset → control → signal → evidence → framework binding → decision',
      },
      {
        h: 'Planes',
        body: 'AI/agent estate · TPRM · product/cloud GRC · delivery system. Plaid builds; Zscaler narrates.',
      },
      {
        h: 'Boards map',
        body: '1 spine · 2 telemetry · 3 evidence · 4 TPRM · 5 CI/CD · 6 KPIs · 7 multi-cloud · 8 ZTNA/CSPM/DLP · 9 governance engine',
      },
    ],
  },
  multicloud: {
    title: 'Multi-cloud & control planes',
    sections: [
      {
        h: 'Normalized investigation bus',
        body: 'finding_id · cloud · account · risk · confidence · techniques[] · resources[] · actions[] · vendor · residency_note · evidence_hash',
      },
      {
        h: 'GuardDuty Investigation Agent',
        body: 'On-demand AI assessment of GD findings via console/CLI/API/MCP. CRIS may process outside storage Region in-geography — document in AIBOM.',
      },
      {
        h: 'Pattern',
        body: 'CSPM/XDR finding → investigation agent → DLP class → ZTNA/net bound blast radius → evidence pack → decide',
      },
      {
        h: 'Controls',
        body: 'CTRL-MC-INVEST-001 · CTRL-MC-RESIDENCY-001 · CTRL-ZTNA-AGENT-001 · CTRL-NET-EGRESS-001 · CTRL-DLP-AGENT-001 · CTRL-CSPM-SCOPE-001',
      },
    ],
  },
}

export const PRACTICE = {
  title: 'Practice commands',
  blocks: [
    {
      h: 'Hugging Face agent traces → governance',
      code: `pip install -r practice/hf_traces/requirements.txt
PYTHONPATH=. python3 -m practice.hf_traces pull --limit 3
PYTHONPATH=. python3 -m practice.hf_traces govern --limit 3
# Evidence: practice/evidence/hf-*/evidence_pack.json
# Expect TRACE fail (no retrieval) + TOOL-RISK on password MCP tools`,
    },
    {
      h: 'Five-stage Northstar scenario (runs on the site)',
      code: `# In the academy UI:
open http://localhost:5180/#/scenario
# or https://sourceline-ai-grc.vercel.app/#/scenario
click “Run scenario on this site”

# Or CLI twin:
cd scenarios/five-stages-northstar
python3 run_scenario.py`,
    },
    {
      h: 'SCF → SOC2 / 800-53 / FedRAMP / KSI / CR26',
      code: `PYTHONPATH=. python3 -m practice.scf_mapper cache-hubs
PYTHONPATH=. python3 -m practice.scf_mapper map
PYTHONPATH=. python3 -m practice.scf_mapper map --offline
PYTHONPATH=. python3 -m practice.scf_mapper show CTRL-AI-TRACE-001
# Report: mappings/framework-satisfaction.json
# Attribution: docs/SCF-ATTRIBUTION.md`,
    },
    {
      h: 'Sandbox agent job (allowlist / deny)',
      code: `# Allow path
python3 sandbox/agent-job/run_job.py \\
  --workspace sandbox/agent-job/fixtures/workspace \\
  --policy scenarios/five-stages-northstar/stage5-agent-gate \\
  --agent-id care-ops-assistant --agent-version 1.4.2

# Deny path (prod_shell / password MCP)
python3 sandbox/agent-job/run_job.py \\
  --workspace sandbox/agent-job/fixtures/workspace-deny \\
  --policy scenarios/five-stages-northstar/stage5-agent-gate \\
  --agent-id care-ops-assistant --agent-version 1.4.2
# exit 1 + evidence_pack.json result=deny`,
    },
    {
      h: 'Offline tracer & TPRM',
      code: `cd ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy
PYTHONPATH=. python3 -m practice.tprm assess --scenario model_swap
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy --governed`,
    },
    {
      h: 'AWS teaching lab (destroy after)',
      code: `export BUDGET_EMAIL=you@example.com
./scripts/lab_up.sh
./scripts/lab_run_ccm.sh
./scripts/lab_destroy.sh`,
    },
    {
      h: 'Local academy site',
      code: `cd academy && npm run dev
# http://localhost:5180
# http://localhost:5180/#/scenario`,
    },
  ],
}

export const BOARD_CARDS = [
  { id: 'operating-model', n: '01', title: 'Operating model', blurb: 'One spine, four planes.' },
  { id: 'ai-telemetry', n: '02', title: 'AI telemetry', blurb: 'Gateway metrics that prove coverage.' },
  { id: 'evidence-fabric', n: '03', title: 'Evidence fabric', blurb: 'Detectors → packs → bindings.' },
  { id: 'tprm', n: '04', title: 'AI TPRM', blurb: 'Intake → triggers → escalation.' },
  { id: 'cicd', n: '05', title: 'CI/CD assurance', blurb: 'PaC · IaC · SBOM · attest.' },
  { id: 'capabilities', n: '06', title: 'KPI catalog', blurb: 'Exec scorecard for the program.' },
  { id: 'multicloud', n: '07', title: 'Multi-cloud IR', blurb: 'AWS · Azure · GCP → one bus.' },
  { id: 'control-planes', n: '08', title: 'ZTNA · CSPM · DLP', blurb: 'Feed agents and gate agents.' },
  { id: 'governance-engine', n: '09', title: 'Governance engine', blurb: 'Plan → sign-off → loops/graphs → ship.' },
]

/** Sourceline five-stage quiz → Northstar end-to-end scenario */
export const SCENARIO = {
  title: 'Five stages — Northstar Healthcare',
  intro:
    'The Sourceline quiz, executed as a real program: control objects, OIDC, OPA on terraform plan JSON, evidence hashes, and an agent promote harness.',
  run: 'cd scenarios/five-stages-northstar && python3 run_scenario.py',
  stages: [
    {
      n: 1,
      title: 'Define the metric',
      correct: 'Rate: strong_factors / ACTIVE users; threshold 0.99; owner Identity',
      why: 'Testable, owned, thresholded — this becomes CCM. Wiki narratives and quarterly screenshots do not.',
      files: ['stage1-control/CTRL-IAM-MFA-001.yaml'],
    },
    {
      n: 2,
      title: 'Choose runtime identity',
      correct: 'CI OIDC → vault / short-lived token; PutObject-only role',
      why: 'Least privilege + no long-lived laptop keys. Confidentiality and attributable custody.',
      files: [
        'stage2-identity/terraform/oidc_ccm_role.tf',
        'workflows/ccm-okta-mfa.yml',
        'stage2-identity/collectors/okta_mfa_collector.py',
      ],
      sample: {
        rate: 0.99,
        result: 'pass',
        measurement_sha256: 'ab4c1e8a6e3614f0d961ffbf6d9d45979d5ddaa0e171adfce6a293ac4e78de25',
        pack_sha256: 'd199b11eec76f4ecbbe4052a024449ccc698e6cef448afe56b8cfaa9a1c1a704',
      },
    },
    {
      n: 3,
      title: 'Cloud change gate',
      correct: 'terraform plan JSON → Conftest/OPA deny + Checkov; block merge; upload artifacts',
      why: 'Prevention at change-time with integrity of artifacts for auditors — not LGTM or “Wiz next week.”',
      files: [
        'stage3-change-gate/terraform/bad_public_bucket.tf',
        'stage3-change-gate/policy/s3_public.rego',
        'workflows/terraform-change-gate.yml',
      ],
      sampleDeny: [
        'S3 bucket aws_s3_bucket.analytics_export sets acl=public-read (CTRL-AWS-S3-PUBLIC-001)',
        'aws_s3_bucket_public_access_block.analytics_export disables block_public_acls',
        'aws_s3_bucket_public_access_block.analytics_export disables restrict_public_buckets',
      ],
    },
    {
      n: 4,
      title: 'Continuous report',
      correct: 'Control board: pass/fail/exception + freshness SLO + link to evidence hashes',
      why: 'Decision-grade continuous reporting on real objects — not Slack emojis or PII in Notion.',
      files: ['out/stage4/control_board.json (after run)'],
      boardPreview: [
        { id: 'CTRL-IAM-MFA-001', status: 'pass', rate: 0.99, evidence: 'pack_sha256 d199b11e…' },
        { id: 'CTRL-AWS-S3-PUBLIC-001', status: 'pass', evidence: 'OPA denied public bucket PR' },
        { id: 'CTRL-AI-AGENT-PROMOTE-001', status: 'pass', evidence: 'attestation.sha256' },
      ],
    },
    {
      n: 5,
      title: 'AI / agent release gate',
      correct: 'Pin-and-promote: git-versioned graph + tool OPA + eval + attestation(git_commit) + human approve',
      why: 'Orchestration as CI/CD: explicit version pin, policy, protected promote, traces carry agent_version + git_commit. Stack PRs: allowlist → Rego → evals → pin.',
      files: [
        'stage5-agent-gate/agent/agent.yaml',
        'stage5-agent-gate/agent/tool_graph.json',
        'stage5-agent-gate/policy/agent_tools.rego',
        'stage5-agent-gate/handoff/features.json',
        'workflows/agent-promote.yml',
      ],
      opaProbes: [
        'tool.prod_shell → DENY',
        'jira.create_issue without ticket → DENY',
        'jira.create_issue + CARE-1234 → ALLOW',
        'notes.read + ehr_adjacent redaction → ALLOW',
      ],
    },
  ],
}
