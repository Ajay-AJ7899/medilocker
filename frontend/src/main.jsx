import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import Emergency from './Emergency.jsx'

const root = createRoot(document.getElementById('root'))
function renderPage() {
  const prefix = '#/emergency/'
  const hash = window.location.hash
  root.render(
    <StrictMode>
      {hash.startsWith(prefix) ? <Emergency key={hash} code={hash.slice(prefix.length)} /> : <App />}
    </StrictMode>,
  )
}
window.addEventListener('hashchange', renderPage)
renderPage()
