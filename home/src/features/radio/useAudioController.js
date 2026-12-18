import { useEffect, useState } from 'react'
import { createFrameEmitter } from '@/lib/audio/frame-source'
import { subscribeFrame } from '@/lib/audio/frame-loop'

// Audiocn accepts a controlled player. The existing radio engine remains
// the sole owner of media playback and of playlist/clip handoff behavior.
export function useAudioController({ audio, engine, state, invoke }) {
  const [time] = useState(createFrameEmitter)
  useEffect(() => {
    time.emit(state.time)
  }, [time, state.time, state.track])
  useEffect(() => {
    if (state.status !== 'playing') return
    return subscribeFrame(
      () => time.emit(Math.min(audio.current?.currentTime || 0, state.duration || Infinity)),
      'update',
    )
  }, [audio, state.status, state.duration, time])

  const element = audio.current
  const buffered = element?.buffered
  return {
    element,
    status: state.status === 'starting' ? 'loading' : state.status,
    playing: state.status !== 'paused',
    currentTime: state.time,
    duration: state.duration,
    buffered: buffered?.length ? Math.min(buffered.end(buffered.length - 1), state.duration) : 0,
    volume: state.volume,
    muted: state.muted,
    playbackRate: 1,
    loop: false,
    error: element?.error || null,
    time,
    play: async () => invoke((radio) => radio?.play()),
    pause: () => engine.current?.pause(),
    toggle: async () => invoke((radio) => radio?.toggle()),
    seek: (seconds) => engine.current?.seek(seconds),
    setVolume: (volume) => engine.current?.setVolume(volume),
    setMuted: (muted) => {
      const radio = engine.current
      if (radio && radio.audio.muted !== muted) radio.toggleMute()
    },
    // The radio always plays its shuffled playlist at original speed.
    setPlaybackRate: () => {},
    setLoop: () => {},
  }
}
