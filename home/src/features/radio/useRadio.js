import { useEffect, useRef, useState } from 'react'
import { RadioEngine } from '../../radio-engine.js'
import { useMediaQuery } from '../../hooks/useMediaQuery'
import { CLIP_OPEN, CLIP_CLOSE } from '../../lib/events'
import { tracks } from './tracks'

const channelName = 'evanescent-radio-v2'

export function useRadio(motion) {
  const audio = useRef(null)
  const engine = useRef(null)
  const dock = useRef(null)
  const graph = useRef(null)
  const graphInit = useRef(null)
  const motionRef = useRef(motion)
  motionRef.current = motion
  const [state, setState] = useState({
    track: tracks[0],
    status: 'paused',
    time: 0,
    duration: tracks[0][3],
    volume: 0.2,
    muted: false,
    hint: '',
  })
  const mobile = useMediaQuery('(max-width: 560px)')

  // Optional visualizer uses the exact same audio element, routed only once.
  function activateGraph() {
    if (
      !motionRef.current ||
      !window.AudioContext ||
      !audio.current ||
      window.matchMedia('(pointer: coarse)').matches
    )
      return
    try {
      if (graph.current) {
        graph.current.context.resume().catch(() => {})
        return
      }
      if (graphInit.current) return
      const context = new AudioContext()
      graphInit.current = context
      context
        .resume()
        .then(() => {
          if (graphInit.current !== context || !audio.current || context.state !== 'running') {
            context.close().catch(() => {})
            return
          }
          const analyser = context.createAnalyser()
          analyser.fftSize = 256
          analyser.smoothingTimeConstant = 0.55
          const source = context.createMediaElementSource(audio.current)
          source.connect(analyser)
          analyser.connect(context.destination)
          graph.current = { context, source, analyser }
        })
        .catch(() => context.close().catch(() => {}))
        .finally(() => {
          if (graphInit.current === context) graphInit.current = null
        })
    } catch {
      /* Playback remains native when WebAudio isn't available. */
    }
  }

  useEffect(() => {
    const playerId = globalThis.crypto?.randomUUID?.() || String(Date.now()) + Math.random()
    const channel =
      typeof BroadcastChannel === 'function' ? new BroadcastChannel(channelName) : null
    const claim = () => {
      try {
        localStorage.setItem(channelName, playerId)
      } catch {
        channel?.postMessage(playerId)
      }
    }
    const radio = new RadioEngine(audio.current, tracks, setState, claim)
    engine.current = radio
    const pause = () => radio.pause()
    const onClipOpen = () => radio.suspendForClip()
    const onClipClose = () => radio.resumeAfterClip()
    const onStorage = (event) => {
      if (event.key !== channelName || !event.newValue || event.newValue === playerId) return
      try {
        if (localStorage.getItem(channelName) === playerId) return
      } catch {
        // Storage may be unavailable; still honor the other player's claim.
      }
      pause()
    }
    const onGesture = (event) => {
      if (
        !event.isTrusted ||
        event.target.closest?.('.mini-dock, [role="dialog"], a, button, input, select, textarea')
      )
        return
      if (event.type === 'keydown' && !['Enter', ' '].includes(event.key)) return
      if (radio.retry || radio.desired) activateGraph()
      radio.retryOnGesture()
    }
    if (channel)
      channel.onmessage = (event) => {
        if (event.data !== playerId) pause()
      }
    window.addEventListener('storage', onStorage)
    window.addEventListener('pagehide', pause)
    document.addEventListener(CLIP_OPEN, onClipOpen)
    document.addEventListener(CLIP_CLOSE, onClipClose)
    document.addEventListener('click', onGesture)
    document.addEventListener('keydown', onGesture)
    radio.start()
    return () => {
      radio.dispose()
      engine.current = null
      channel?.close()
      window.removeEventListener('storage', onStorage)
      window.removeEventListener('pagehide', pause)
      document.removeEventListener(CLIP_OPEN, onClipOpen)
      document.removeEventListener(CLIP_CLOSE, onClipClose)
      document.removeEventListener('click', onGesture)
      document.removeEventListener('keydown', onGesture)
      graphInit.current = null
      const activeGraph = graph.current
      if (activeGraph) {
        activeGraph.source.disconnect()
        activeGraph.analyser.disconnect()
        activeGraph.context.close().catch(() => {})
        graph.current = null
      }
    }
  }, [])

  useEffect(() => {
    const root = document.documentElement
    const update = () =>
      root.style.setProperty('--dock-height', dock.current.getBoundingClientRect().height + 'px')
    const observer = new ResizeObserver(update)
    observer.observe(dock.current)
    update()
    return () => {
      observer.disconnect()
      root.style.removeProperty('--dock-height')
    }
  }, [])

  const invoke = (action) => {
    activateGraph()
    action(engine.current)
  }
  return { audio, engine, dock, graph, state, mobile, invoke }
}
