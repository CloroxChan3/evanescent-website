import { ArrowUpRight, Camera, Link2, MessageCircle } from 'lucide-react'
import { Button } from './ui/button'
import { Card } from './ui/card'
import SectionLabel from './SectionLabel'

export default function SocialSection() {
  return (
    <section id="links" className="site-panel links-section" aria-labelledby="socials-heading">
      <SectionLabel number="03" name="Socials" />
      <div className="section-head">
        <div>
          <h2 id="socials-heading">Find me</h2>
        </div>
      </div>
      <div className="socials">
        <Card className="social-card">
          <a href="https://www.instagram.com/evanescent456/" target="_blank" rel="noreferrer">
            <Camera size={16} strokeWidth={1.5} />
            <span>
              <strong>Instagram</strong>
              <small>@evanescent456</small>
            </span>
            <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </Card>
        <Card className="social-card">
          <a href="https://discord.com/users/794209260392808468" target="_blank" rel="noreferrer">
            <MessageCircle size={16} strokeWidth={1.5} />
            <span>
              <strong>Discord</strong>
              <small>evanescent4</small>
            </span>
            <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </Card>
        <Card className="social-card">
          <a href="https://www.reddit.com/u/Evanescent44/" target="_blank" rel="noreferrer">
            <Link2 size={16} strokeWidth={1.5} />
            <span>
              <strong>Reddit</strong>
              <small>u/Evanescent44</small>
            </span>
            <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </Card>
      </div>
      <Card className="post">
        <span>
          <small>r/AnimeNYC · Aug 21, 2026</small>
          <strong>StreetPasses from Anime NYC</strong>
        </span>
        <Button asChild variant="outline" className="external">
          <a
            href="https://www.reddit.com/r/AnimeNYC/comments/1vurhyv/streetpasses_received_so_far_from_anyc/"
            target="_blank"
            rel="noreferrer"
          >
            Read post <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </Button>
      </Card>
    </section>
  )
}
