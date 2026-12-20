import Aurora from './react-bits/Aurora'
import { useMediaQuery } from '../hooks/useMediaQuery'

const BLUE_STOPS = ['#223bd4', '#247dff', '#55d8ff', '#3656ed']

export default function AuroraBackground({ sky, motion }) {
  const mobile = useMediaQuery('(max-width: 640px)')

  return (
    <div ref={sky} className="sky" aria-hidden="true">
      {motion && (
        <Aurora
          className="sky-aurora"
          colorStops={BLUE_STOPS}
          amplitude={1.65}
          blend={0.52}
          brightness={1.14}
          glow={0.88}
          height={0.49}
          speed={1.55}
          layers={mobile ? 1 : 2}
          dpr={mobile ? 0.58 : 0.7}
          mouseInteraction={false}
          intro={false}
        />
      )}
    </div>
  )
}
