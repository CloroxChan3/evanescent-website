import { useEffect } from 'react'

export function useAnimatedTitle(motion) {
  useEffect(() => {
    const title = 'Evanescent'
    document.title = title
    if (!motion) return
    let length = title.length
    let direction = -1
    let timer
    const tick = () => {
      length += direction
      document.title = title.slice(0, length) + (length === title.length ? '' : ' ▏')
      if (length === title.length) {
        return
      } else if (length === 1) {
        direction = 1
        timer = setTimeout(tick, 450)
      } else {
        timer = setTimeout(tick, direction === 1 ? 170 : 95)
      }
    }
    timer = setTimeout(tick, 800)
    return () => {
      clearTimeout(timer)
      document.title = title
    }
  }, [motion])
}
