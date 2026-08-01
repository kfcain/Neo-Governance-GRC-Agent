import { useCallback, useEffect, useState } from 'react'
import { Tldraw, useEditor } from 'tldraw'
import { SCENES } from './scenes/index.js'

function SceneLoader({ sceneId, build }) {
  const editor = useEditor()

  useEffect(() => {
    if (!editor || !build) return

    const ids = [...editor.getCurrentPageShapeIds()]
    if (ids.length) editor.deleteShapes(ids)

    build(editor)

    requestAnimationFrame(() => {
      const bounds = editor.getCurrentPageBounds()
      if (bounds) {
        editor.zoomToBounds(bounds, {
          inset: 48,
          animation: { duration: 220 },
        })
      }
    })
  }, [editor, sceneId, build])

  return null
}

export default function App() {
  const [sceneId, setSceneId] = useState(SCENES[0].id)
  const scene = SCENES.find((s) => s.id === sceneId) ?? SCENES[0]

  const onMount = useCallback((editor) => {
    editor.updateInstanceState({ isGridMode: true })
  }, [])

  return (
    <div className="app-shell">
      <aside className="rail">
        <div className="rail-brand">
          <div className="rail-kicker">AI GRC Governance Lab</div>
          <h1>Capability boards</h1>
          <p>
            Interactive tldraw maps for the operating model you’d run as head of
            AI governance, AI TPRM, and GRC engineering.
          </p>
        </div>

        <nav className="scene-nav" aria-label="Diagram scenes">
          {SCENES.map((s) => (
            <button
              key={s.id}
              type="button"
              className={s.id === scene.id ? 'scene-btn active' : 'scene-btn'}
              onClick={() => setSceneId(s.id)}
            >
              <span className="scene-label">{s.label}</span>
              <span className="scene-blurb">{s.blurb}</span>
            </button>
          ))}
        </nav>

        <div className="rail-foot">
          <p>
            Tip: pan / zoom freely. Switch scenes from the rail — each board is a
            separate composition of the same program.
          </p>
          <p className="mono">lab · boards · tldraw</p>
        </div>
      </aside>

      <main className="canvas-wrap">
        <header className="canvas-header">
          <div>
            <div className="canvas-kicker">Scene</div>
            <h2>{scene.label}</h2>
            <p>{scene.blurb}</p>
          </div>
        </header>
        <div className="tldraw-host">
          <Tldraw key={scene.id} onMount={onMount}>
            <SceneLoader sceneId={scene.id} build={scene.build} />
          </Tldraw>
        </div>
      </main>
    </div>
  )
}
