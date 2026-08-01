import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { DefaultColorThemePalette } from 'tldraw'
import 'tldraw/tldraw.css'
import App from './App.jsx'
import './styles.css'

// Slightly cooler ink for geo shapes on dark page
DefaultColorThemePalette.lightMode.black.solid = '#0f172a'
DefaultColorThemePalette.lightMode.grey.solid = '#64748b'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
