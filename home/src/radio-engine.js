import { shuffleOrder } from './lib/shuffle.js'

// Own exactly one HTMLAudioElement. This is the only place that starts or
// pauses sound, changes its source, or advances the playlist.
export class RadioEngine {
  constructor(audio, tracks, publish, claim = () => {}, random = Math.random) {
    this.audio = audio
    this.tracks = tracks
    this.publish = publish
    this.claim = claim
    this.random = random
    this.order = shuffleOrder(tracks.length, random)
    this.position = 0
    this.desired = false
    this.pending = false
    this.retry = false
    this.clipResume = null
    this.generation = 0
    this.status = 'paused'
    this.hint = ''
    this.disposed = false
    this.audio.volume = 0.2
    this.events = {
      play: () => {
        if (!this.desired || this.disposed) {
          this.audio.pause()
          return
        }
        this.retry = false
        this.claim()
        this.emit()
      },
      playing: () => {
        if (!this.desired || this.disposed) {
          this.audio.pause()
          return
        }
        this.pending = false
        this.status = 'playing'
        this.hint = ''
        this.emit()
      },
      pause: () => {
        if (!this.audio.paused || this.audio.ended) return
        if (this.pending && this.desired) return
        this.desired = false
        this.status = 'paused'
        this.emit()
      },
      ended: () => {
        if (this.desired && this.audio.ended) this.move(1, true)
      },
      error: () => {
        this.pause()
        this.hint = 'This track did not load. Try another.'
        this.emit()
      },
      loadedmetadata: () => this.emit(),
      durationchange: () => this.emit(),
      timeupdate: () => this.emit(),
      volumechange: () => this.emit(),
    }
    Object.entries(this.events).forEach(([event, handler]) =>
      audio.addEventListener(event, handler),
    )
  }

  get track() {
    return this.tracks[this.order[this.position]]
  }
  get duration() {
    // Catalog duration is authoritative for browser metadata discrepancies.
    const [, , , known] = this.track
    if (Number.isFinite(known) && known > 0) return known
    const reported = this.audio.duration
    return Number.isFinite(reported) && reported > 0 ? reported : 0
  }
  get snapshot() {
    return {
      track: this.track,
      status: this.status,
      time: Number.isFinite(this.audio.currentTime)
        ? Math.max(0, Math.min(this.audio.currentTime, this.duration || Infinity))
        : 0,
      duration: this.duration,
      volume: this.audio.volume,
      muted: this.audio.muted,
      hint: this.hint,
    }
  }
  emit() {
    if (!this.disposed) this.publish(this.snapshot)
  }

  start() {
    this.load(true, true)
  }

  play(allowRetry = false) {
    if (this.disposed || this.clipResume !== null) return
    const generation = ++this.generation
    this.desired = true
    this.pending = true
    this.retry = false
    this.status = 'starting'
    this.hint = ''
    this.emit()
    let result
    try {
      result = this.audio.play()
    } catch (error) {
      result = Promise.reject(error)
    }
    Promise.resolve(result)
      .then(() => {
        if (this.disposed || !this.desired) this.audio.pause()
        if (generation !== this.generation || this.disposed) return
        this.pending = false
        this.status = this.audio.paused ? 'paused' : 'playing'
        this.emit()
      })
      .catch((error) => {
        if (generation !== this.generation || this.disposed) return
        this.desired = false
        this.pending = false
        this.status = 'paused'
        this.retry = allowRetry && error?.name === 'NotAllowedError'
        this.hint =
          error?.name === 'NotAllowedError'
            ? 'Tap play to tune in.'
            : 'Playback interrupted. Try play again.'
        this.emit()
      })
  }

  pause() {
    if (this.clipResume !== null) this.clipResume = false
    this.generation++
    this.desired = false
    this.pending = false
    this.retry = false
    this.status = 'paused'
    this.hint = ''
    this.audio.pause()
    this.emit()
  }

  suspendForClip() {
    if (this.clipResume !== null) return
    const resume = this.desired || this.retry
    this.pause()
    this.clipResume = resume
  }

  resumeAfterClip() {
    const resume = this.clipResume
    this.clipResume = null
    if (resume) this.play()
  }

  toggle() {
    this.desired ? this.pause() : this.play()
  }
  retryOnGesture() {
    if (this.retry) this.play(false)
  }

  load(continuePlaying, allowRetry = false) {
    this.pause()
    this.audio.src = '/music/' + this.track[2] + '.m4a'
    this.audio.load()
    this.emit()
    if (continuePlaying) this.play(allowRetry)
  }

  move(step, ended = false) {
    if (!ended && step < 0 && this.audio.currentTime > 3) {
      this.seek(0)
      return
    }
    const wasPlaying = this.desired
    this.position = (this.position + step + this.order.length) % this.order.length
    this.load(wasPlaying)
  }

  shuffle() {
    const wasPlaying = this.desired
    const next = shuffleOrder(this.tracks.length, this.random)
    if (next[0] === this.order[this.position] && next.length > 1) next.push(next.shift())
    this.order = next
    this.position = 0
    this.load(wasPlaying)
  }

  seek(seconds) {
    if (this.duration > 0 && Number.isFinite(seconds)) {
      try {
        this.audio.currentTime = Math.max(0, Math.min(seconds, this.duration))
        this.emit()
      } catch {
        // Some mobile browsers defer seeking until metadata is loaded.
      }
    }
  }
  setVolume(value) {
    this.audio.volume = Math.max(0, Math.min(1, value))
    if (value > 0) this.audio.muted = false
    this.emit()
  }
  toggleMute() {
    this.audio.muted = !this.audio.muted
    this.emit()
  }

  dispose() {
    this.disposed = true
    this.pause()
    Object.entries(this.events).forEach(([event, handler]) =>
      this.audio.removeEventListener(event, handler),
    )
    this.audio.removeAttribute('src')
    this.audio.load()
  }
}
