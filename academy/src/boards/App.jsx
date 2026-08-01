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
  const hashScene = () => {
    const id = (location.hash || '').replace(/^#/, '')
    return SCENES.find((s) => s.id === id)?.id ?? SCENES[0].id
  }

  const [sceneId, setSceneId] = useState(hashScene)
  const scene = SCENES.find((s) => s.id === sceneId) ?? SCENES[0]

  useEffect(() => {
    const onHash = () => setSceneId(hashScene())
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  const select = (id) => {
    setSceneId(id)
    location.hash = id
  }

  const onMount = useCallback((editor) => {
    editor.updateInstanceState({ isGridMode: true })
  }, [])

  return (
    <div className="app-shell">
      <aside className="rail">
        <div className="rail-brand">
          <div className="rail-kicker">Sourceline · AI × GRC</div>
          <h1>Capability boards</h1>
          <p>Eight interactive maps of the program. Dedicated academy track.</p>
          <p className="back">
            <a href="/#/boards">← Lab home</a>
            {' · '}
            <a href="https://sourceline-academy.vercel.app" target="_blank" rel="noreferrer">
              Main academy
            </a>
          </p>
        </div>

        <nav className="scene-nav" aria-label="Diagram scenes">
          {SCENES.map((s) => (
            <button
              key={s.id}
              type="button"
              className={s.id === scene.id ? 'scene-btn active' : 'scene-btn'}
              onClick={() => select(s.id)}
            >
              <span className="scene-label">{s.label}</span>
              <span className="scene-blurb">{s.blurb}</span>
            </button>
          ))}
        </nav>
      </aside>

      <main className="canvas-wrap">
        <header className="canvas-header">
          <div className="canvas-kicker">Scene</div>
          <h2>{scene.label}</h2>
          <p>{scene.blurb}</p>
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
