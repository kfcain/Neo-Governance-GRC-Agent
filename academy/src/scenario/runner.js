/**
 * Browser-side five-stage Northstar runner.
 * Mirrors scenarios/five-stages-northstar/run_scenario.py using Web Crypto + JS policy eval.
 */

const STRONG = new Set(['okta:push', 'webauthn', 'token:software:totp', 'u2f'])

async function sha256Hex(text) {
  const data = new TextEncoder().encode(text)
  const digest = await crypto.subtle.digest('SHA-256', data)
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('')
}

async function fetchText(path) {
  const res = await fetch(path)
  if (!res.ok) throw new Error(`Failed to load ${path}: ${res.status}`)
  return res.text()
}

async function fetchJson(path) {
  return JSON.parse(await fetchText(path))
}

function hasStrongFactor(factors) {
  return (factors || []).some((f) => STRONG.has(f) || f.startsWith('token:software:totp'))
}

/** Port of stage3-change-gate/policy/s3_public.rego */
function evalS3PublicDenies(plan) {
  const denies = []
  for (const change of plan.resource_changes || []) {
    const after = change.change?.after || {}
    if (change.type === 'aws_s3_bucket' && after.acl === 'public-read') {
      denies.push(
        `S3 bucket ${change.address} sets acl=public-read (CTRL-AWS-S3-PUBLIC-001)`,
      )
    }
    if (change.type === 'aws_s3_bucket_public_access_block') {
      if (after.block_public_acls === false) {
        denies.push(`${change.address} disables block_public_acls`)
      }
      if (after.restrict_public_buckets === false) {
        denies.push(`${change.address} disables restrict_public_buckets`)
      }
    }
  }
  return denies
}

/** Port of stage5-agent-gate/policy/agent_tools.rego */
function evalAgentTools(input) {
  const denies = []
  let allow = false
  if (input.tool === 'tool.jira.search') allow = true
  if (input.tool === 'tool.notes.read' && input.trace?.redaction_profile === 'ehr_adjacent') {
    allow = true
  }
  if (
    input.tool === 'tool.jira.create_issue' &&
    input.ticket_id &&
    String(input.ticket_id).startsWith('CARE-')
  ) {
    allow = true
  }
  if (input.tool === 'tool.prod_shell') {
    denies.push('prod shell MCP is forbidden for care-ops-assistant (Stage 5 anti-pattern)')
  }
  if (input.tool === 'tool.jira.create_issue' && !input.ticket_id) {
    denies.push('jira write requires CARE-* ticket id')
  }
  if (
    input.tool === 'tool.notes.read' &&
    input.trace?.redaction_profile !== 'ehr_adjacent'
  ) {
    denies.push('notes.read requires ehr_adjacent redaction profile on the span')
  }
  return { allow: allow && denies.length === 0, denies }
}

/**
 * @param {(evt: {stage:number, label:string, detail?:string}) => void} [onProgress]
 */
export async function runFiveStageScenario(onProgress = () => {}) {
  const base = '/scenario'
  const now = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')

  onProgress({ stage: 1, label: 'Loading control definition…' })
  const controlYaml = await fetchText(`${base}/CTRL-IAM-MFA-001.yaml`)
  const controlSha = await sha256Hex(controlYaml)
  const stage1 = {
    stage: 1,
    title: 'Define the metric',
    answer: 'Rate: strong_factors / ACTIVE users; threshold 0.99; owner Identity',
    control_sha256: controlSha,
    preview: controlYaml.split('\n').slice(0, 18).join('\n') + '\n…',
  }

  onProgress({ stage: 2, label: 'Collecting Okta MFA measurement…' })
  const okta = await fetchJson(`${base}/okta_users_synthetic.json`)
  const users = okta.users.filter(
    (u) => u.status === 'ACTIVE' && u.userType !== 'SharedMailbox',
  )
  const strong = users.filter((u) => hasStrongFactor(u.factors))
  const rate = users.length ? strong.length / users.length : 0
  const threshold = 0.99
  const result = rate >= threshold ? 'pass' : 'fail'
  const failingHashed = []
  for (const u of users) {
    if (!hasStrongFactor(u.factors)) {
      failingHashed.push((await sha256Hex(u.id)).slice(0, 16))
    }
  }
  const measurement = {
    control_id: 'CTRL-IAM-MFA-001',
    collected_at: now,
    source: { system: 'okta', tenant: okta.tenant, snapshot_at: okta.snapshot_at },
    metric: {
      expression: 'strong_factors / ACTIVE_users',
      numerator: strong.length,
      denominator: users.length,
      rate: Number(rate.toFixed(6)),
      threshold,
      comparison: 'gte',
    },
    result,
    failing_user_ids_hashed: failingHashed,
    collector: {
      auth: 'github_oidc→aws_role→secretsmanager:ccm/okta/api-token',
      identity_pattern: 'CI OIDC + PutObject-only role',
    },
  }
  const measurementJson = JSON.stringify(measurement, null, 2) + '\n'
  const measurementSha = await sha256Hex(measurementJson)
  const pack = {
    pack_id: `CTRL-IAM-MFA-001-${now.replace(/:/g, '')}`,
    control_id: 'CTRL-IAM-MFA-001',
    artifacts: [{ name: 'measurement.json', sha256: measurementSha }],
    bindings: [
      { framework: 'SOC2', refs: ['CC6.1', 'CC6.6'] },
      { framework: 'ISO-27001', refs: ['A.8.5'] },
    ],
    custody: {
      writer_role: 'arn:aws:iam::111122223333:role/ccm-okta-mfa-github',
      destination: 's3://northstar-ccm-evidence-prod/CTRL-IAM-MFA-001/',
      encryption: 'aws:kms',
    },
    result,
    rate: measurement.metric.rate,
  }
  const packJson = JSON.stringify(pack, null, 2) + '\n'
  const packSha = await sha256Hex(packJson)
  pack.pack_sha256 = packSha
  const stage2 = {
    stage: 2,
    title: 'Choose runtime identity',
    answer: 'CI OIDC → vault / short-lived token; PutObject-only role',
    result,
    rate: measurement.metric.rate,
    measurement_sha256: measurementSha,
    evidence_pack_sha256: packSha,
    failing_count: failingHashed.length,
    measurement,
  }

  onProgress({ stage: 3, label: 'Evaluating terraform plan with policy…' })
  const planBad = await fetchJson(`${base}/plan_bad.json`)
  const planGood = await fetchJson(`${base}/plan_good.json`)
  const policyRego = await fetchText(`${base}/s3_public.rego`)
  const badDenies = evalS3PublicDenies(planBad)
  const goodDenies = evalS3PublicDenies(planGood)
  const stage3 = {
    stage: 3,
    title: 'Cloud change gate',
    answer: 'terraform plan JSON → Conftest/OPA deny + Checkov; block merge; upload artifacts',
    policy_sha256: await sha256Hex(policyRego),
    plan_bad_sha256: await sha256Hex(JSON.stringify(planBad)),
    plan_good_sha256: await sha256Hex(JSON.stringify(planGood)),
    bad_plan_denied: badDenies.length > 0,
    good_plan_clean: goodDenies.length === 0,
    opa_deny_bad: badDenies,
    opa_deny_good: goodDenies,
  }

  onProgress({ stage: 5, label: 'Agent tool policy + eval attestation…' })
  const agentYaml = await fetchText(`${base}/agent.yaml`)
  const toolGraph = await fetchText(`${base}/tool_graph.json`)
  const agentRego = await fetchText(`${base}/agent_tools.rego`)
  const evalReport = await fetchJson(`${base}/eval_report.json`)
  const probes = [
    { input: { tool: 'tool.prod_shell' }, expect: 'deny' },
    { input: { tool: 'tool.jira.create_issue', ticket_id: '' }, expect: 'deny' },
    { input: { tool: 'tool.jira.create_issue', ticket_id: 'CARE-1234' }, expect: 'allow' },
    {
      input: { tool: 'tool.notes.read', trace: { redaction_profile: 'ehr_adjacent' } },
      expect: 'allow',
    },
  ].map((p) => {
    const out = evalAgentTools(p.input)
    const ok =
      (p.expect === 'deny' && out.denies.length > 0) || (p.expect === 'allow' && out.allow)
    return { ...p, ...out, ok }
  })
  const attestationLines = [
    `${await sha256Hex(agentYaml)}  agent.yaml`,
    `${await sha256Hex(toolGraph)}  tool_graph.json`,
    `${await sha256Hex(agentRego)}  agent_tools.rego`,
    `${await sha256Hex(JSON.stringify(evalReport, null, 2) + '\n')}  eval_report.json`,
  ]
  const attestationText = attestationLines.join('\n') + '\n'
  const stage5 = {
    stage: 5,
    title: 'AI / agent release gate',
    answer: 'Git-versioned graph + tool OPA (write needs ticket) + eval artifact + human approve env',
    eval_result: evalReport.result,
    probes,
    attestation: attestationText,
    attestation_sha256: await sha256Hex(attestationText),
  }

  onProgress({ stage: 4, label: 'Building leadership control board…' })
  const board = {
    generated_at: now,
    question: 'Are we compliant today?',
    answer_pattern: 'Control board: pass/fail/exception + freshness SLO + link to evidence hashes',
    controls: [
      {
        control_id: 'CTRL-IAM-MFA-001',
        title: 'Workforce MFA coverage',
        status: stage2.result,
        rate: stage2.rate,
        threshold: 0.99,
        freshness: { max_age_hours: 36, stale: false },
        evidence: {
          pack_sha256: stage2.evidence_pack_sha256,
          measurement_sha256: stage2.measurement_sha256,
          uri: 's3://northstar-ccm-evidence-prod/CTRL-IAM-MFA-001/',
        },
        owner: 'Identity',
      },
      {
        control_id: 'CTRL-AWS-S3-PUBLIC-001',
        title: 'No public S3 via change gate',
        status: stage3.bad_plan_denied && stage3.good_plan_clean ? 'pass' : 'fail',
        freshness: { max_age_hours: 24, stale: false },
        evidence: {
          policy_sha256: stage3.policy_sha256,
          blocked_pr_example: 'plan_bad.json denied by policy',
        },
        owner: 'Cloud Platform',
      },
      {
        control_id: 'CTRL-AI-AGENT-PROMOTE-001',
        title: 'Agent promote requires graph+OPA+eval+human env',
        status: probes.every((p) => p.ok) && evalReport.result === 'pass' ? 'pass' : 'fail',
        evidence: { attestation_sha256: stage5.attestation_sha256 },
        owner: 'Platform AI',
      },
    ],
  }
  const boardJson = JSON.stringify(board, null, 2) + '\n'
  const stage4 = {
    stage: 4,
    title: 'Continuous report',
    answer: 'Control board: pass/fail/exception + freshness SLO + link to evidence hashes',
    board,
    board_sha256: await sha256Hex(boardJson),
  }

  return {
    ran_at: now,
    runtime: 'browser',
    stages: { stage1, stage2, stage3, stage4, stage5 },
  }
}
