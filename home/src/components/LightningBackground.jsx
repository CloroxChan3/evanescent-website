import Lightning from './react-bits/Lightning'
import { useMediaQuery } from '../hooks/useMediaQuery'

export default function LightningBackground({ sky, motion }) {
  const mobile = useMediaQuery('(max-width: 640px)')

  return (
    <div ref={sky} className="sky" aria-hidden="true">
      {motion && (
        <Lightning
          className="sky-lightning"
          color="#2f85ff"
          bolts={2}
          spread={mobile ? 0.78 : 2.74}
          angle={mobile ? -8 : -17}
          branches={mobile ? 0.54 : 0.78}
          thickness={1.1}
          glow={1.42}
          intensity={1.24}
          speed={1.45}
          dpr={mobile ? 0.63 : 0.65}
          fade={0.14}
          flicker={0}
          mouseInteraction={false}
          clickStrike={false}
          intro={false}
        />
      )}
    </div>
  )
}
