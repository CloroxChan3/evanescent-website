import { useEffect, useRef, useState } from 'react'
import { ElectricBarVisualizer } from '@/components/ui/electric-bar-visualizer'
import { subscribeFrame } from '@/lib/audio/frame-loop'
import { measureSpectrum, spectrumBarCount } from './features/radio/spectrum'

export default function SpectrumVisualizer({ graph, playing, motion, mobile }) {
  const actions = useRef(null)
  const container = useRef(null)
  const [barCount, setBarCount] = useState(48)

  useEffect(() => {
    const node = container.current
    const update = () => setBarCount(spectrumBarCount(node.getBoundingClientRect().width))
    const observer = new ResizeObserver(update)
    observer.observe(node)
    update()
    return () => observer.disconnect()
  }, [])
  useEffect(() => {
    const bands = new Float32Array(64)
    const bins = new Uint8Array(128)
    let last = 0
    if (!playing || !motion) {
      actions.current?.paint(bands)
      return
    }
    return subscribeFrame((now) => {
      if (document.hidden || now - last < (mobile ? 50 : 25)) return
      last = now
      const analyser = graph.current?.context.state === 'running' ? graph.current.analyser : null
      if (analyser) {
        analyser.getByteFrequencyData(bins)
        measureSpectrum(bins, bands)
      } else {
        // Ambient fallback when the browser does not permit Web Audio.
        for (let i = 0; i < bands.length; i++) {
          bands[i] =
            0.12 +
            0.22 * Math.sin(now / 360 + i * 0.31) ** 2 +
            0.28 * Math.sin(now / 240 - i * 0.19) ** 2
        }
      }
      actions.current?.paint(bands)
    }, 'update')
  }, [graph, playing, motion, mobile])

  return (
    <ElectricBarVisualizer
      ref={container}
      actionsRef={actions}
      className="radio-electric"
      barCount={barCount}
      barWidth={6}
      barGap={4}
      mirrored
      intensity={playing && motion ? 0.8 : 0}
      arcs={playing && motion && !mobile}
      sparks={playing && motion && !mobile}
      idle="static"
      minLevel={0.04}
    />
  )
}
