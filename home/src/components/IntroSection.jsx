import { ArrowDown, Clapperboard } from 'lucide-react'
import { Button } from './ui/button'
import { Avatar, AvatarImage, AvatarFallback } from './ui/avatar'
import SectionLabel from './SectionLabel'

export default function IntroSection({ motion }) {
  return (
    <section id="intro" className="site-panel intro-panel" aria-labelledby="hero-heading">
      <SectionLabel number="01" name="Intro" />
      <div className="hero">
        <div className="hero-copy">
          <h1 id="hero-heading">Evanescent</h1>
          <p>City pop, game clips, and whatever else ends up here</p>
          <div className="hero-actions">
            <Button asChild className="primary">
              <a href="#clips">
                <Clapperboard size={16} strokeWidth={1.5} /> Watch clips
              </a>
            </Button>
            <Button asChild variant="ghost" className="secondary">
              <a href="#links">
                Find me <ArrowDown size={16} strokeWidth={1.5} />
              </a>
            </Button>
          </div>
        </div>
        <div className="hero-art">
          <Avatar className="avatar-shell">
            <AvatarImage
              width="420"
              height="420"
              src={motion ? '/avatar-20261206.gif' : '/avatar-still-20261206.jpg'}
              alt="Evanescent profile picture"
            />
            <AvatarFallback>E</AvatarFallback>
          </Avatar>
          <span className="avatar-tag">@Evanescent44</span>
        </div>
      </div>
    </section>
  )
}
