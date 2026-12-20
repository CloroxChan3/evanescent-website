import { useState } from 'react'
import { flushSync } from 'react-dom'
import { ArrowUpRight, Play } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { clipUrls } from './catalog'
import { CLIP_OPEN, CLIP_CLOSE } from '@/lib/events'

export default function ClipCard({ clip }) {
  const [open, setOpen] = useState(false)
  const { title, game, id } = clip
  const { url, embedUrl } = clipUrls(clip)
  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        if (next) {
          document.dispatchEvent(new Event(CLIP_OPEN))
          setOpen(true)
        } else {
          // Remove the media iframe before resuming radio, within the close gesture.
          flushSync(() => setOpen(false))
          document.dispatchEvent(new Event(CLIP_CLOSE))
        }
      }}
    >
      <Card className="clip-card">
        <DialogTrigger asChild>
          <Button variant="ghost" className="thumbnail" aria-label={'Play ' + title}>
            <img
              src={'/medal-' + id + '-640.webp'}
              srcSet={'/medal-' + id + '-320.webp 320w, /medal-' + id + '-640.webp 640w'}
              sizes="(max-width: 560px) 46vw, (max-width: 780px) 46vw, 350px"
              alt=""
              width="640"
              height="360"
              loading="lazy"
              decoding="async"
            />
            <span className="clip-play">
              <Play size={16} strokeWidth={1.5} fill="currentColor" />
            </span>
          </Button>
        </DialogTrigger>
        <CardContent className="clip-caption">
          <div>
            <h3>{title}</h3>
            <p>{game}</p>
          </div>
          <a href={url} target="_blank" rel="noreferrer" aria-label={'Open ' + title + ' on Medal'}>
            <ArrowUpRight size={16} strokeWidth={1.5} />
          </a>
        </CardContent>
      </Card>
      <DialogContent
        className="clip-dialog"
        onOpenAutoFocus={(event) => {
          // Escape in the cross-origin player cannot reach the parent dialog.
          const close = event.currentTarget.querySelector('[data-slot="dialog-close"]')
          if (close) {
            event.preventDefault()
            close.focus()
          }
        }}
      >
        <DialogTitle>{title}</DialogTitle>
        <DialogDescription>
          {game} ·{' '}
          <a href={url} target="_blank" rel="noreferrer">
            Open on Medal
          </a>
        </DialogDescription>
        {open && (
          <iframe
            src={embedUrl}
            title={title + ' on Medal'}
            allow="autoplay; fullscreen; picture-in-picture"
            allowFullScreen
          />
        )}
      </DialogContent>
    </Dialog>
  )
}
