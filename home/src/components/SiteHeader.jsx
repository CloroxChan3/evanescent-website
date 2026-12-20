import { AudioLines, BookOpen, Images } from 'lucide-react'
import { Button } from './ui/button'

export default function SiteHeader() {
  return (
    <header className="shell top">
      <a href="#" className="brand">
        <span>
          <AudioLines size={16} strokeWidth={1.5} />
        </span>
        evanescent.cool
      </a>
      <nav className="section-nav" aria-label="Main">
        <a href="#intro">Intro</a>
        <a href="#clips">Clips</a>
        <a href="#links">Socials</a>
      </nav>
      <nav className="site-nav" aria-label="Evanescent sites">
        <Button asChild variant="outline">
          <a href="https://blog.evanescent.cool/">
            <BookOpen size={16} strokeWidth={1.5} /> Blog
          </a>
        </Button>
        <Button asChild variant="outline">
          <a href="https://img.evanescent.cool/">
            <Images size={16} strokeWidth={1.5} /> Media
          </a>
        </Button>
      </nav>
    </header>
  )
}
