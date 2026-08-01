import { buildOperatingModel } from './01-operating-model.js'
import { buildAiTelemetry } from './02-ai-telemetry.js'
import { buildEvidenceFabric } from './03-evidence-fabric.js'
import { buildTprmLifecycle } from './04-tprm-lifecycle.js'
import { buildCicdAssurance } from './05-cicd-assurance.js'
import { buildCapabilityCatalog } from './06-capability-catalog.js'
import { buildMulticloudInvestigation } from './07-multicloud-investigation.js'
import { buildAgentsControlPlanes } from './08-agents-control-planes.js'
import { buildGovernanceEngine } from './09-governance-engine.js'

export const SCENES = [
  {
    id: 'operating-model',
    label: '1 · Operating model',
    blurb: 'Five layers from AI surface → decision. One spine for the whole program.',
    build: buildOperatingModel,
  },
  {
    id: 'ai-telemetry',
    label: '2 · AI / agent telemetry',
    blurb: 'What you must measure on every AI and agent run — and where it fails.',
    build: buildAiTelemetry,
  },
  {
    id: 'evidence-fabric',
    label: '3 · Evidence fabric',
    blurb: 'How signals become immutable packs that survive auditor and legal review.',
    build: buildEvidenceFabric,
  },
  {
    id: 'tprm',
    label: '4 · AI TPRM lifecycle',
    blurb: 'Vendor / model / MCP intake → decision → continuous reassessment triggers.',
    build: buildTprmLifecycle,
  },
  {
    id: 'cicd',
    label: '5 · CI/CD assurance',
    blurb: 'IaC · Policy-as-Code · deps / AIBOM · agent eval gates before promote.',
    build: buildCicdAssurance,
  },
  {
    id: 'capabilities',
    label: '6 · Capability catalog',
    blurb: 'What the program owns, which lab artifacts map, and which KPIs matter.',
    build: buildCapabilityCatalog,
  },
  {
    id: 'multicloud',
    label: '7 · Multi-cloud investigation',
    blurb: 'AWS · Azure · GCP detectors + AI investigation agents into one evidence bus.',
    build: buildMulticloudInvestigation,
  },
  {
    id: 'control-planes',
    label: '8 · Network · ZTNA · CSPM · DLP',
    blurb: 'How agents consume those planes — and how those planes gate agents.',
    build: buildAgentsControlPlanes,
  },
  {
    id: 'governance-engine',
    label: '9 · Governance engine',
    blurb: 'Campaign-shaped flow: trigger → plan → sign-off → loops/graphs → verticals → brain.',
    build: buildGovernanceEngine,
  },
]
