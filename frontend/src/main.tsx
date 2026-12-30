import { createRoot } from 'react-dom/client'
import { App } from './app/App'
import './styles/app.css'
import './styles/history.css'
import '../../docs/specs/v4.1/vee.css'
import './styles/vee.css'

createRoot(document.getElementById('root')!).render(<App />)
