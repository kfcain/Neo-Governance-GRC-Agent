import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { DefaultColorThemePalette } from 'tldraw'
import 'tldraw/tldraw.css'
import App from './App.jsx'
import './boards.css'

DefaultColorThemePalette.lightMode.black.solid = '#0f172a'
DefaultColorThemePalette.lightMode.grey.solid = '#64748b'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
