import { createRoot } from 'react-dom/client'
import { App } from './app/App'
import './styles/app.css'
import './styles/history.css'
import '../../docs/specs/v4.1/mira.css'
import './styles/mira.css'

createRoot(document.getElementById('root')!).render(<App />)
