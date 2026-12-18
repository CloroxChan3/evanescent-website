import { ArrowUpRight } from 'lucide-react'
import { Button } from '@/components/ui/button'
import SectionLabel from '@/components/SectionLabel'
import ClipCard from './ClipCard'

export default function ClipsSection({ featuredClips }) {
  return (
    <section className="site-panel clips-section" id="clips" aria-labelledby="clips-heading">
      <SectionLabel number="02" name="Clips" />
      <div className="section-head">
        <div>
          <h2 id="clips-heading">Game clips</h2>
        </div>
        <Button asChild variant="outline" className="external">
          <a href="https://medal.tv/u/Evanescent44" target="_blank" rel="noreferrer">
            Medal profile <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </Button>
      </div>
      <div className="clip-grid">
        {featuredClips.map((clip) => (
          <ClipCard key={clip.id} clip={clip} />
        ))}
      </div>
    </section>
  )
}
