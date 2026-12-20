import { useEffect } from 'react'
import { subscribeFrame } from '@/lib/audio/frame-loop'
import { waveEnergy, waveStep } from './wave-energy-data'
import { sampleWaveEnergy } from './wave-energy'

// Use the media clock and measured bass levels so mobile playback stays native.
export function useWaveEnergy(audio, sky, stem, active) {
  useEffect(() => {
    const node = sky.current
    const player = audio.current
    const levels = waveEnergy[stem]
    if (!node || !player || !active || !levels) return

    let previous = ''
    const update = () => {
      const energy = player.paused ? 0 : sampleWaveEnergy(levels, player.currentTime, waveStep)
      const value = energy.toFixed(2)
      if (value !== previous) {
        node.style.setProperty('--wave-energy', value)
        previous = value
      }
    }

    // Cap CSS updates at 12.5 Hz; the audio element still plays independently.
    let lastFrame = -Infinity
    const stop = subscribeFrame((now) => {
      if (document.hidden || now - lastFrame < 80) return
      lastFrame = now
      update()
    }, 'update')

    return () => {
      stop()
      node.style.removeProperty('--wave-energy')
    }
  }, [audio, sky, stem, active])
}
