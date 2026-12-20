import { createRoot } from 'react-dom/client'
import App from './App'
import { selectFeaturedClips } from './features/clips/rotation.js'
import './site.css'

createRoot(document.getElementById('root')).render(<App featuredClips={selectFeaturedClips()} />)
