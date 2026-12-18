import { useRef } from 'react'
import BlueWaves from './components/BlueWaves'
import SiteHeader from './components/SiteHeader'
import IntroSection from './components/IntroSection'
import ClipsSection from './features/clips/ClipsSection'
import SocialSection from './components/SocialSection'
import SiteFooter from './components/SiteFooter'
import Radio from './Radio'
import { useMotionPreference } from './hooks/useMediaQuery'
import { useAnimatedTitle } from './hooks/useAnimatedTitle'

export default function App({ featuredClips }) {
  const sky = useRef(null)
  const motion = useMotionPreference()
  useAnimatedTitle(motion)
  return (
    <div className="site">
      <BlueWaves sky={sky} />
      <a className="skip" href="#main">
        Skip to content
      </a>
      <SiteHeader />
      <main className="shell" id="main">
        <IntroSection motion={motion} />
        <ClipsSection featuredClips={featuredClips} />
        <SocialSection />
      </main>
      <Radio motion={motion} sky={sky} />
      <SiteFooter />
    </div>
  )
}
