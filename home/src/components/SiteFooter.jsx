import { AudioLines, ArrowUpRight } from 'lucide-react'

export default function SiteFooter() {
  return (
    <footer className="shell footer">
      <span>
        <AudioLines size={16} strokeWidth={1.5} /> evanescent.cool
      </span>
      <a href="https://img.evanescent.cool/" target="_blank" rel="noreferrer">
        Screenshot host <ArrowUpRight size={16} strokeWidth={1.5} />
      </a>
    </footer>
  )
}
