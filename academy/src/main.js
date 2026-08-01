import './style.css'
import { LESSONS, TRACKS, lessonById } from './data/curriculum.js'
import { GUIDES, PRACTICE, BOARD_CARDS, SCENARIO } from './data/guides.js'
import { runFiveStageScenario } from './scenario/runner.js'

const PROGRESS_KEY = 'sourceline-ai-grc-progress-v1'

function loadProgress() {
  try {
    return new Set(JSON.parse(localStorage.getItem(PROGRESS_KEY) || '[]'))
  } catch {
    return new Set()
  }
}

function saveProgress(set) {
  localStorage.setItem(PROGRESS_KEY, JSON.stringify([...set]))
}

let progress = loadProgress()

function statusPill(status) {
  const s = (status || 'unknown').toLowerCase()
  return `<span class="pill pill-${s}">${s}</span>`
}

function viewTrustLoading() {
  return `
    <section class="hero trust-hero">
      <div class="brand-kicker" style="margin-bottom:0.5rem">Neo Governance</div>
      <h1>Trust Center</h1>
      <p>Loading continuous evidence snapshot…</p>
    </section>
  `
}

function viewTrust(snapshot, runs) {
  if (!snapshot) {
    return `
      <section class="hero trust-hero">
        <div class="brand-kicker" style="margin-bottom:0.5rem">Neo Governance</div>
        <h1>Trust Center</h1>
        <p>No snapshot yet. Run <code>PYTHONPATH=. python3 -m practice.evidence_lake cycle</code> then refresh.</p>
      </section>
    `
  }

  const summary = snapshot.summary || {}
  const persistence = snapshot.persistence || {}
  const controls = snapshot.controls || []
  const ksi = snapshot.ksi || []
  const frameworks = Object.entries(snapshot.frameworks || {})
  const recent = snapshot.recent_runs || runs || []

  const fwChips = frameworks
    .map(
      ([key, meta]) => `
      <div class="fw-chip">
        <div class="meta">${meta.overlay ? 'overlay' : 'SCF sheet'}</div>
        <strong>${meta.display_name || key}</strong>
      </div>`,
    )
    .join('')

  const controlRows = controls
    .map((c) => {
      const bindings = c.framework_bindings || {}
      const iso = (bindings.ISO_42001_2023 || []).slice(0, 3).join(', ') || '—'
      const rmf = (bindings.NIST_AI_RMF_100_1 || []).slice(0, 3).join(', ') || '—'
      const aiuc = (bindings.AIUC_1 || []).join(', ') || '—'
      const ksis = (c.ksi || []).join(', ') || '—'
      return `
        <tr>
          <td><code>${c.control_id}</code><div class="muted">${c.title || ''}</div></td>
          <td>${statusPill(c.status)}</td>
          <td>${ksis}</td>
          <td><span class="mono-tiny">${iso}</span></td>
          <td><span class="mono-tiny">${rmf}</span></td>
          <td><span class="mono-tiny">${aiuc}</span></td>
        </tr>`
    })
    .join('')

  const ksiCards = ksi
    .map(
      (k) => `
      <article class="tile">
        <div class="meta">${statusPill(k.status)}</div>
        <h3>${k.ksi}</h3>
        <p>${(k.controls || []).join(' · ')}</p>
      </article>`,
    )
    .join('')

  const runRows = recent
    .slice(0, 10)
    .map(
      (r) => `
      <tr>
        <td><code>${r.run_id || ''}</code></td>
        <td>${r.collector || ''}</td>
        <td>${statusPill(r.status)}</td>
        <td>${r.finished_at || '—'}</td>
        <td>${r.object_count ?? '—'}</td>
      </tr>`,
    )
    .join('')

  return `
    <section class="hero trust-hero">
      <div class="brand-kicker" style="margin-bottom:0.5rem">Neo Governance · continuous assurance</div>
      <h1>Trust Center</h1>
      <p>
        Persistence of evidence collection against lab controls and FedRAMP 20x KSIs,
        with bindings across SOC 2, 800-53, FedRAMP, ISO 42001, NIST AI RMF, and AIUC-1.
      </p>
      <div class="trust-stat-row">
        <div class="trust-stat"><div class="meta">Controls pass</div><strong>${summary.pass ?? 0}/${summary.controls_total ?? 0}</strong></div>
        <div class="trust-stat"><div class="meta">KSI pass</div><strong>${summary.ksi_pass ?? 0}/${summary.ksi_total ?? 0}</strong></div>
        <div class="trust-stat"><div class="meta">Assurance streak</div><strong>${persistence.assurance_ok_streak ?? 0}</strong></div>
        <div class="trust-stat"><div class="meta">Last evaluation</div><strong class="mono-tiny">${persistence.last_evaluation_at || '—'}</strong></div>
      </div>
    </section>

    <div class="section-head">
      <h2>Framework coverage</h2>
      <p>Assess once via SCF hubs; overlays for KSIs, CR26, and AIUC-1.</p>
    </div>
    <div class="fw-row">${fwChips}</div>

    <div class="section-head">
      <h2>Controls × frameworks</h2>
      <p>Live status from the latest evidence lake cycle.</p>
    </div>
    <div class="table-wrap">
      <table class="trust-table">
        <thead>
          <tr>
            <th>Control</th>
            <th>Status</th>
            <th>KSI</th>
            <th>ISO 42001</th>
            <th>AI RMF</th>
            <th>AIUC-1</th>
          </tr>
        </thead>
        <tbody>${controlRows}</tbody>
      </table>
    </div>

    <div class="section-head">
      <h2>FedRAMP 20x KSIs</h2>
      <p>Outcome rollup across mapped lab controls.</p>
    </div>
    <div class="grid grid-3">${ksiCards}</div>

    <div class="section-head">
      <h2>Collection persistence</h2>
      <p>Recent hashed collector runs (cron / Actions / Lambda).</p>
    </div>
    <div class="table-wrap">
      <table class="trust-table">
        <thead>
          <tr><th>Run</th><th>Collector</th><th>Status</th><th>Finished</th><th>Objects</th></tr>
        </thead>
        <tbody>${runRows}</tbody>
      </table>
    </div>
    <p class="muted trust-foot">Snapshot sha256: <code>${snapshot.sha256 || 'pending'}</code></p>
  `
}

async function loadTrustSnapshot() {
  const [snapRes, runsRes] = await Promise.all([
    fetch('/trust/trust-snapshot.json').catch(() => null),
    fetch('/trust/collection-runs.json').catch(() => null),
  ])
  let snapshot = null
  let runs = []
  if (snapRes && snapRes.ok) snapshot = await snapRes.json()
  if (runsRes && runsRes.ok) runs = await runsRes.json()
  return { snapshot, runs }
}


function parseRoute() {
  const raw = (location.hash || '#/').replace(/^#/, '') || '/'
  const parts = raw.split('/').filter(Boolean)
  const view = parts[0] || 'home'
  const id = parts[1] || null
  return { view, id, raw }
}

function navLink(href, label, current) {
  const active = current === href || (href !== '#/' && current.startsWith(href))
  return `<a href="${href}" class="${active ? 'active' : ''}">${label}</a>`
}

function chrome(inner, route) {
  const cur = `#/${route.view === 'home' ? '' : route.view}${route.id ? '/' + route.id : ''}`.replace(/\/$/, '') || '#/'
  const done = progress.size
  const total = LESSONS.length
  const pct = Math.round((done / total) * 100)

  return `
    <header class="topnav">
      <div class="brand">
        <div class="brand-kicker">Sourceline Academy · dedicated track</div>
        <div class="brand-name">AI × GRC Lab</div>
      </div>
      <nav class="nav-links" aria-label="Primary">
        ${navLink('#/', 'Home', cur)}
        ${navLink('#/trust', 'Trust Center', cur)}
        ${navLink('#/learn', 'Learn', cur.startsWith('#/learn') ? '#/learn' : cur)}
        ${navLink('#/scenario', 'Scenario', cur)}
        ${navLink('#/boards', 'Boards', cur)}
        ${navLink('#/guide', 'Guide', cur.startsWith('#/guide') ? '#/guide' : cur)}
        ${navLink('#/practice', 'Practice', cur)}
      </nav>
      <a class="nav-ext" href="https://sourceline-academy.vercel.app" target="_blank" rel="noreferrer">← Main academy</a>
    </header>
    <main class="shell">
      <div class="progress-bar" title="${done}/${total} lessons"><span style="width:${pct}%"></span></div>
      ${inner}
      <footer class="foot">
        <span>SOURCELINE — AI governance · TPRM · GRC engineering</span>
        <span>Evidence lake · Trust Center · boards · wiki</span>
      </footer>
    </main>
  `
}

function viewHome() {
  return `
    <section class="hero">
      <div class="brand-kicker" style="margin-bottom:0.5rem">Mission-control track</div>
      <h1>AI governance for GRC engineers</h1>
      <p>
        A dedicated Sourceline Academy subsite for the operating model you’d run as head of
        AI governance, AI TPRM, and GRC engineering — across AWS, Azure, GCP, ZTNA, CSPM, and DLP.
      </p>
      <div class="hero-cta">
        <a class="btn btn-primary" href="#/learn/spine">Start learning</a>
        <a class="btn btn-ghost" href="#/trust">Trust Center</a>
        <a class="btn btn-ghost" href="#/scenario">Five-stage scenario</a>
        <a class="btn btn-ghost" href="/boards.html">Open capability boards</a>
      </div>
    </section>

    <div class="section-head">
      <h2>What you will operate</h2>
      <p>Same spine everywhere. Cloud brands and vendors are adapters.</p>
    </div>
    <div class="grid grid-3">
      <article class="tile">
        <div class="meta">Before</div>
        <h3>TPRM / AIBOM</h3>
        <p>Vendor packets, contracts, registry, model & MCP intake.</p>
      </article>
      <article class="tile">
        <div class="meta">Runtime</div>
        <h3>Gateway · ZTNA · DLP</h3>
        <p>Allowlists, Meridian hooks, redaction, private paths to prod.</p>
      </article>
      <article class="tile">
        <div class="meta">Continuous → After</div>
        <h3>CCM · traces · packs</h3>
        <p>Detectors, investigation agents, hashed evidence, decisions.</p>
      </article>
    </div>

    <div class="section-head">
      <h2>Tracks</h2>
      <p>${TRACKS.join(' · ')}</p>
    </div>
    <div class="grid grid-3">
      ${LESSONS.slice(0, 6)
        .map(
          (l, i) => `
        <a class="tile" href="#/learn/${l.id}" style="animation-delay:${i * 40}ms;color:inherit;display:block">
          <div class="meta">${l.track}</div>
          <h3>${l.title}</h3>
          <p>${l.takeaway.slice(0, 110)}…</p>
        </a>`,
        )
        .join('')}
    </div>
  `
}

function viewLearn(id) {
  const lesson = lessonById(id || 'spine')
  const byTrack = TRACKS.map((t) => ({
    track: t,
    items: LESSONS.filter((l) => l.track === t),
  }))

  const beats = lesson.beats
    .map(
      (b) => `
      <div class="beat">
        <h3>${b.h}</h3>
        <p>${b.body}</p>
      </div>`,
    )
    .join('')

  const links = (lesson.links || [])
    .map((l) => `<a class="btn btn-ghost" href="${l.href}">${l.label}</a>`)
    .join('')

  const nav = byTrack
    .map((g) => {
      const items = g.items
        .map((l) => {
          const done = progress.has(l.id) ? 'done' : ''
          const active = l.id === lesson.id ? 'active' : ''
          return `<button type="button" class="lesson-btn ${done} ${active}" data-lesson="${l.id}">${l.title}</button>`
        })
        .join('')
      return `<div class="track-label">${g.track}</div>${items}`
    })
    .join('')

  return `
    <div class="learn-layout">
      <aside class="lesson-nav" id="lesson-nav">${nav}</aside>
      <article class="lesson-body">
        <div class="meta" style="font-family:var(--mono);font-size:0.72rem;color:var(--signal);letter-spacing:0.06em;text-transform:uppercase">${lesson.track}</div>
        <h1>${lesson.title}</h1>
        <div class="takeaway">${lesson.takeaway}</div>
        ${beats}
        <div class="lesson-actions">
          <button type="button" class="btn btn-primary" id="mark-done">${progress.has(lesson.id) ? 'Completed' : 'Mark complete'}</button>
          ${links}
        </div>
      </article>
    </div>
  `
}

function viewBoards() {
  const cards = BOARD_CARDS.map(
    (b, i) => `
    <a class="tile" href="/boards.html#${b.id}" style="animation-delay:${i * 30}ms">
      <div class="meta">Scene ${b.n}</div>
      <h3>${b.title}</h3>
      <p>${b.blurb}</p>
    </a>`,
  ).join('')

  return `
    <section class="hero" style="padding-top:1.25rem">
      <h1 style="max-width:18ch;font-size:clamp(1.8rem,4vw,2.6rem)">Capability boards</h1>
      <p>Interactive tldraw maps — nine compositions of the same program. Pan, zoom, switch scenes.</p>
      <div class="hero-cta">
        <a class="btn btn-primary" href="/boards.html">Launch board studio</a>
      </div>
    </section>
    <div class="grid grid-3 board-cards">${cards}</div>
  `
}

function viewGuide(id) {
  const key = id === 'multicloud' ? 'multicloud' : 'operating'
  const g = GUIDES[key]
  const sections = g.sections
    .map(
      (s) => `
      <div class="beat">
        <h3>${s.h}</h3>
        <p>${s.body}</p>
      </div>`,
    )
    .join('')

  return `
    <section class="hero" style="padding-top:1.25rem">
      <h1 style="max-width:16ch;font-size:clamp(1.8rem,4vw,2.6rem)">${g.title}</h1>
      <div class="hero-cta">
        <a class="btn btn-ghost" href="#/guide">Operating model</a>
        <a class="btn btn-ghost" href="#/guide/multicloud">Multi-cloud</a>
      </div>
    </section>
    <article class="lesson-body">${sections}</article>
  `
}

function viewScenario() {
  const stages = SCENARIO.stages
    .map(
      (s) => `
      <article class="tile" id="stage-card-${s.n}" style="animation-delay:${s.n * 40}ms">
        <div class="meta">Stage ${s.n}</div>
        <h3>${s.title}</h3>
        <p><strong>Correct:</strong> ${s.correct}</p>
        <p style="margin-top:0.45rem">${s.why}</p>
        <div class="stage-live" id="stage-live-${s.n}" hidden></div>
      </article>`,
    )
    .join('')

  return `
    <section class="hero" style="padding-top:1.25rem">
      <div class="brand-kicker" style="margin-bottom:0.45rem">Runs in your browser · Web Crypto hashes · live policy eval</div>
      <h1 style="max-width:18ch;font-size:clamp(1.8rem,4vw,2.6rem)">${SCENARIO.title}</h1>
      <p>${SCENARIO.intro}</p>
      <div class="hero-cta">
        <button type="button" class="btn btn-primary" id="run-scenario">Run scenario on this site</button>
        <a class="btn btn-ghost" href="#/learn/five-stages">Lesson</a>
        <a class="btn btn-ghost" href="/boards.html">Boards</a>
      </div>
      <p id="scenario-status" class="scenario-status" aria-live="polite">Click run to execute all five stages against fixture data shipped with the site.</p>
    </section>
    <div class="grid" style="gap:0.85rem" id="scenario-stages">${stages}</div>
    <div class="section-head"><h2>Full run output</h2></div>
    <pre class="mono-block" id="scenario-output">Waiting for run…</pre>
  `
}

function renderStageLive(n, html) {
  const el = document.getElementById(`stage-live-${n}`)
  if (!el) return
  el.hidden = false
  el.innerHTML = html
}

function bindScenarioHandlers() {
  const btn = document.getElementById('run-scenario')
  const status = document.getElementById('scenario-status')
  const output = document.getElementById('scenario-output')
  if (!btn) return

  btn.addEventListener('click', async () => {
    btn.disabled = true
    btn.textContent = 'Running…'
    status.textContent = 'Starting…'
    output.textContent = ''
    for (let i = 1; i <= 5; i++) {
      const live = document.getElementById(`stage-live-${i}`)
      if (live) {
        live.hidden = true
        live.innerHTML = ''
      }
    }

    try {
      const result = await runFiveStageScenario(({ stage, label }) => {
        status.textContent = `Stage ${stage}: ${label}`
      })
      const { stage1, stage2, stage3, stage4, stage5 } = result.stages

      renderStageLive(
        1,
        `<pre class="mono-block">control_sha256=${stage1.control_sha256}\n\n${stage1.preview.replace(/</g, '&lt;')}</pre>`,
      )
      renderStageLive(
        2,
        `<pre class="mono-block">result=${stage2.result}  rate=${stage2.rate}
failing_users_hashed=${stage2.failing_count}
measurement_sha256=${stage2.measurement_sha256}
evidence_pack_sha256=${stage2.evidence_pack_sha256}</pre>`,
      )
      renderStageLive(
        3,
        `<pre class="mono-block">bad_plan_denied=${stage3.bad_plan_denied}  good_plan_clean=${stage3.good_plan_clean}
policy_sha256=${stage3.policy_sha256}

OPA deny (bad plan):
${stage3.opa_deny_bad.map((d) => '• ' + d).join('\n')}

OPA deny (good plan): ${JSON.stringify(stage3.opa_deny_good)}</pre>`,
      )
      renderStageLive(
        4,
        `<pre class="mono-block">board_sha256=${stage4.board_sha256}

${stage4.board.controls
  .map(
    (c) =>
      `${c.control_id}  ${c.status}${c.rate != null ? '  rate=' + c.rate : ''}
  evidence: ${JSON.stringify(c.evidence)}`,
  )
  .join('\n\n')}</pre>`,
      )
      renderStageLive(
        5,
        `<pre class="mono-block">eval=${stage5.eval_result}
attestation_sha256=${stage5.attestation_sha256}

OPA probes:
${stage5.probes
  .map(
    (p) =>
      `• ${p.input.tool} expect=${p.expect} → ${p.ok ? 'OK' : 'FAIL'}${
        p.denies?.length ? ' [' + p.denies.join('; ') + ']' : p.allow ? ' allow' : ''
      }`,
  )
  .join('\n')}

${stage5.attestation}</pre>`,
      )

      output.textContent = JSON.stringify(result, null, 2)
      status.textContent = `Done · ran_at ${result.ran_at} · runtime=${result.runtime}`
      btn.textContent = 'Run again'
    } catch (err) {
      console.error(err)
      status.textContent = `Error: ${err.message || err}`
      output.textContent = String(err?.stack || err)
      btn.textContent = 'Retry'
    } finally {
      btn.disabled = false
    }
  })
}

function viewPractice() {
  const blocks = PRACTICE.blocks
    .map(
      (b) => `
      <div class="section-head"><h2>${b.h}</h2></div>
      <pre class="mono-block">${b.code.replace(/</g, '&lt;')}</pre>`,
    )
    .join('')

  return `
    <section class="hero" style="padding-top:1.25rem">
      <h1 style="max-width:14ch;font-size:clamp(1.8rem,4vw,2.6rem)">${PRACTICE.title}</h1>
      <p>Run these from the lab repo. The site teaches the model; the harnesses produce evidence.</p>
    </section>
    ${blocks}
  `
}

function bindLearnHandlers(lessonId) {
  document.querySelectorAll('[data-lesson]').forEach((btn) => {
    btn.addEventListener('click', () => {
      location.hash = `#/learn/${btn.getAttribute('data-lesson')}`
    })
  })
  const mark = document.getElementById('mark-done')
  if (mark) {
    mark.addEventListener('click', () => {
      progress.add(lessonId)
      saveProgress(progress)
      render()
    })
  }
}

async function render() {
  const route = parseRoute()
  let inner = ''
  let after = null

  switch (route.view) {
    case 'learn':
      inner = viewLearn(route.id)
      after = () => bindLearnHandlers(lessonById(route.id).id)
      break
    case 'boards':
      inner = viewBoards()
      break
    case 'guide':
      inner = viewGuide(route.id)
      break
    case 'scenario':
      inner = viewScenario()
      after = () => bindScenarioHandlers()
      break
    case 'practice':
      inner = viewPractice()
      break
    case 'trust': {
      document.getElementById('app').innerHTML = chrome(viewTrustLoading(), route)
      const { snapshot, runs } = await loadTrustSnapshot()
      // Route may have changed while fetching
      if (parseRoute().view !== 'trust') return
      inner = viewTrust(snapshot, runs)
      break
    }
    case 'home':
    default:
      inner = viewHome()
      break
  }

  document.getElementById('app').innerHTML = chrome(inner, route)
  after?.()
  window.scrollTo(0, 0)
}

window.addEventListener('hashchange', () => {
  void render()
})
void render()
