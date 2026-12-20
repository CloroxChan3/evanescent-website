# Homepage functions

Each entry links to its definition. The signature shows its inputs; helper calls are listed when they clarify where the work happens.

## [home/src/App.jsx](../../home/src/App.jsx)

Composes the homepage and sets the current motion preference.

- [`App`](../../home/src/App.jsx#L12) Inputs: `{ featuredClips }`. Entry point: `export default function App({ featuredClips }) {`.

## [home/src/Radio.jsx](../../home/src/Radio.jsx)

Connects the existing player controls to the radio state.

- [`Radio`](../../home/src/Radio.jsx#L23) Inputs: `{ motion, sky }`. Entry point: `export default function Radio({ motion, sky }) {`.
- [`Radio.onPrevious callback`](../../home/src/Radio.jsx#L42) No declared inputs. Entry point: `onPrevious={() => invoke((engine) => engine?.move(-1))}`.
- [`Radio.onPrevious callback.invoke callback`](../../home/src/Radio.jsx#L42) Inputs: `engine`. Entry point: `onPrevious={() => invoke((engine) => engine?.move(-1))}`.
- [`Radio.onNext callback`](../../home/src/Radio.jsx#L43) No declared inputs. Entry point: `onNext={() => invoke((engine) => engine?.move(1))}`.
- [`Radio.onNext callback.invoke callback`](../../home/src/Radio.jsx#L43) Inputs: `engine`. Entry point: `onNext={() => invoke((engine) => engine?.move(1))}`.
- [`Radio.onClick callback`](../../home/src/Radio.jsx#L75) No declared inputs. Entry point: `onClick={() => invoke((engine) => engine?.shuffle())}`.
- [`Radio.onClick callback.invoke callback`](../../home/src/Radio.jsx#L75) Inputs: `engine`. Entry point: `onClick={() => invoke((engine) => engine?.shuffle())}`.
- [`Radio.inline callback`](../../home/src/Radio.jsx#L83) Inputs: `{ playing }`. Entry point: `{({ playing }) =>`.
- [`Radio.format callback`](../../home/src/Radio.jsx#L101) Inputs: `seconds`. Entry point: `format={(seconds) => formatTime(Math.round(seconds))}`.

## [home/src/SpectrumVisualizer.jsx](../../home/src/SpectrumVisualizer.jsx)

Reads radio frequencies and draws the moving bars.

- [`SpectrumVisualizer`](../../home/src/SpectrumVisualizer.jsx#L6) Inputs: `{ graph, playing, motion, mobile }`. Entry point: `export default function SpectrumVisualizer({ graph, playing, motion, mobile }) {`.
- [`SpectrumVisualizer.useEffect callback`](../../home/src/SpectrumVisualizer.jsx#L11) No declared inputs. Entry point: `useEffect(() => {`.
- [`SpectrumVisualizer.useEffect callback.update`](../../home/src/SpectrumVisualizer.jsx#L13) No declared inputs. Entry point: `const update = () => setBarCount(spectrumBarCount(node.getBoundingClientRect().width))`.
- [`SpectrumVisualizer.useEffect callback.inline callback`](../../home/src/SpectrumVisualizer.jsx#L17) No declared inputs. Entry point: `return () => observer.disconnect()`.
- [`SpectrumVisualizer.useEffect callback`](../../home/src/SpectrumVisualizer.jsx#L19) No declared inputs. Entry point: `useEffect(() => {`.
- [`SpectrumVisualizer.useEffect callback.subscribeFrame callback`](../../home/src/SpectrumVisualizer.jsx#L27) Inputs: `now`. Entry point: `return subscribeFrame((now) => {`.

## [home/src/components/IntroSection.jsx](../../home/src/components/IntroSection.jsx)

- [`IntroSection`](../../home/src/components/IntroSection.jsx#L6) Inputs: `{ motion }`. Entry point: `export default function IntroSection({ motion }) {`.

## [home/src/components/LightningBackground.jsx](../../home/src/components/LightningBackground.jsx)

- [`LightningBackground`](../../home/src/components/LightningBackground.jsx#L4) Inputs: `{ sky, motion }`. Entry point: `export default function LightningBackground({ sky, motion }) {`.

## [home/src/components/SectionLabel.jsx](../../home/src/components/SectionLabel.jsx)

- [`SectionLabel`](../../home/src/components/SectionLabel.jsx#L3) Inputs: `{ number, name }`. Entry point: `export default function SectionLabel({ number, name }) {`.

## [home/src/components/SiteFooter.jsx](../../home/src/components/SiteFooter.jsx)

- [`SiteFooter`](../../home/src/components/SiteFooter.jsx#L3) No declared inputs. Entry point: `export default function SiteFooter() {`.

## [home/src/components/SiteHeader.jsx](../../home/src/components/SiteHeader.jsx)

- [`SiteHeader`](../../home/src/components/SiteHeader.jsx#L4) No declared inputs. Entry point: `export default function SiteHeader() {`.

## [home/src/components/SocialSection.jsx](../../home/src/components/SocialSection.jsx)

- [`SocialSection`](../../home/src/components/SocialSection.jsx#L6) No declared inputs. Entry point: `export default function SocialSection() {`.

## [home/src/components/ui/alert.tsx](../../home/src/components/ui/alert.tsx)

- [`Alert`](../../home/src/components/ui/alert.tsx#L21) Inputs: `{ className, variant, ...props }`. Entry point: `function Alert({`.
- [`AlertTitle`](../../home/src/components/ui/alert.tsx#L36) Inputs: `{ className, ...props }`. Entry point: `function AlertTitle({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`AlertDescription`](../../home/src/components/ui/alert.tsx#L46) Inputs: `{ className, ...props }`. Entry point: `function AlertDescription({ className, ...props }: React.ComponentProps<'div'>) {`.

## [home/src/components/ui/audio-player.tsx](../../home/src/components/ui/audio-player.tsx)

- [`useAudioPlayerPart`](../../home/src/components/ui/audio-player.tsx#L35) Inputs: `part`. Entry point: `const useAudioPlayerPart = (part: string) => {`.
- [`useAudioPlayerContext`](../../home/src/components/ui/audio-player.tsx#L44) No declared inputs. Entry point: `export const useAudioPlayerContext = (): AudioPlayerController =>`.
- [`InternalPlayer`](../../home/src/components/ui/audio-player.tsx#L66) Inputs: `{ options, children, }`. Entry point: `const InternalPlayer = ({`.
- [`isEditable`](../../home/src/components/ui/audio-player.tsx#L77) Inputs: `target`. Entry point: `const isEditable = (target: EventTarget | null) =>`.
- [`inSliderTarget`](../../home/src/components/ui/audio-player.tsx#L83) Inputs: `target`. Entry point: `const inSliderTarget = (target: HTMLElement) =>`.
- [`shortcutFor`](../../home/src/components/ui/audio-player.tsx#L87) Inputs: `event, player`. Entry point: `const shortcutFor = (event: ShortcutEvent, player: AudioPlayerController): (() => void) | null => {`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L93) No declared inputs. Entry point: `' ': togglesPlayback ? () => player.toggle() : null,`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L94) No declared inputs. Entry point: `ArrowDown: sliderKeys ? () => player.setVolume(clamp(player.volume - VOLUME_STEP, 0, 1)) : null,`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L95) No declared inputs. Entry point: `ArrowLeft: sliderKeys ? () => player.seek(player.currentTime - seekAmount) : null,`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L96) No declared inputs. Entry point: `ArrowRight: sliderKeys ? () => player.seek(player.currentTime + seekAmount) : null,`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L97) No declared inputs. Entry point: `ArrowUp: sliderKeys ? () => player.setVolume(clamp(player.volume + VOLUME_STEP, 0, 1)) : null,`.
- [`shortcutFor.End`](../../home/src/components/ui/audio-player.tsx#L98) No declared inputs. Entry point: `End: () => player.seek(player.duration),`.
- [`shortcutFor.Home`](../../home/src/components/ui/audio-player.tsx#L99) No declared inputs. Entry point: `Home: () => player.seek(0),`.
- [`shortcutFor.inline callback`](../../home/src/components/ui/audio-player.tsx#L100) No declared inputs. Entry point: `k: togglesPlayback ? () => player.toggle() : null,`.
- [`shortcutFor.m`](../../home/src/components/ui/audio-player.tsx#L101) No declared inputs. Entry point: `m: () => player.setMuted(!player.muted),`.
- [`PlayerRoot`](../../home/src/components/ui/audio-player.tsx#L106) Inputs: `{ player, onPrevious, onNext, onTimeUpdate, shortcuts, className, children, onKeyDown, ...props }`. Entry point: `const PlayerRoot = ({`.
- [`PlayerRoot.useMemo callback`](../../home/src/components/ui/audio-player.tsx#L121) No declared inputs. Entry point: `() => ({ onNext, onPrevious, player }),`.
- [`PlayerRoot.useEffectEvent callback`](../../home/src/components/ui/audio-player.tsx#L127) Inputs: `time`. Entry point: `const reportTime = useEffectEvent((time: number) => {`.
- [`PlayerRoot.useEffect callback`](../../home/src/components/ui/audio-player.tsx#L131) No declared inputs. Entry point: `useEffect(() => {`.
- [`PlayerRoot.handleKeyDown`](../../home/src/components/ui/audio-player.tsx#L135) Inputs: `event`. Entry point: `const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {`.
- [`AudioPlayer`](../../home/src/components/ui/audio-player.tsx#L171) Inputs: `{ player, src, autoPlay, loop, volume, muted, playbackRate, preload, crossOrigin, onPlay, onPause, onEnded, onError, shortcuts = true, ...props }`. Entry point: `export const AudioPlayer = ({`.
- [`AudioPlayer.inline callback`](../../home/src/components/ui/audio-player.tsx#L208) Inputs: `internal`. Entry point: `{(internal) => <PlayerRoot player={internal} shortcuts={shortcuts} {...props} />}`.
- [`AudioPlayerArtwork`](../../home/src/components/ui/audio-player.tsx#L213) Inputs: `{ className, alt = '', ...props }`. Entry point: `export const AudioPlayerArtwork = ({ className, alt = '', ...props }: ComponentProps<'img'>) => (`.
- [`AudioPlayerTitle`](../../home/src/components/ui/audio-player.tsx#L222) Inputs: `{ className, ...props }`. Entry point: `export const AudioPlayerTitle = ({ className, ...props }: ComponentProps<'span'>) => (`.
- [`AudioPlayerDescription`](../../home/src/components/ui/audio-player.tsx#L230) Inputs: `{ className, ...props }`. Entry point: `export const AudioPlayerDescription = ({ className, ...props }: ComponentProps<'span'>) => (`.
- [`AudioPlayerControls`](../../home/src/components/ui/audio-player.tsx#L238) Inputs: `{ className, ...props }`. Entry point: `export const AudioPlayerControls = ({ className, ...props }: ComponentProps<'div'>) => (`.
- [`usePlayerButton`](../../home/src/components/ui/audio-player.tsx#L253) Inputs: `slot, label, onClick, { render, className, children, ...props }, options`. Entry point: `const usePlayerButton = (`.
- [`AudioPlayerPlay`](../../home/src/components/ui/audio-player.tsx#L281) Inputs: `{ children, className, ...props }`. Entry point: `export const AudioPlayerPlay = ({ children, className, ...props }: AudioPlayerPlayProps) => {`.
- [`AudioPlayerPlay.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L289) No declared inputs. Entry point: `() => {`.
- [`AudioPlayerPrevious`](../../home/src/components/ui/audio-player.tsx#L304) Inputs: `props`. Entry point: `export const AudioPlayerPrevious = (props: PlayerButtonProps) => {`.
- [`AudioPlayerPrevious.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L306) No declared inputs. Entry point: `return usePlayerButton('audio-player-previous', 'Previous', () => onPrevious?.(), props, {`.
- [`AudioPlayerNext`](../../home/src/components/ui/audio-player.tsx#L311) Inputs: `props`. Entry point: `export const AudioPlayerNext = (props: PlayerButtonProps) => {`.
- [`AudioPlayerNext.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L313) No declared inputs. Entry point: `return usePlayerButton('audio-player-next', 'Next', () => onNext?.(), props, {`.
- [`AudioPlayerSkipBack`](../../home/src/components/ui/audio-player.tsx#L323) Inputs: `{ seconds = 10, ...props }`. Entry point: `export const AudioPlayerSkipBack = ({ seconds = 10, ...props }: AudioPlayerSkipProps) => {`.
- [`AudioPlayerSkipBack.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L328) No declared inputs. Entry point: `() => player.seek(player.currentTime - seconds),`.
- [`AudioPlayerSkipForward`](../../home/src/components/ui/audio-player.tsx#L333) Inputs: `{ seconds = 10, ...props }`. Entry point: `export const AudioPlayerSkipForward = ({ seconds = 10, ...props }: AudioPlayerSkipProps) => {`.
- [`AudioPlayerSkipForward.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L338) No declared inputs. Entry point: `() => player.seek(player.currentTime + seconds),`.
- [`AudioPlayerSeek`](../../home/src/components/ui/audio-player.tsx#L353) Inputs: `{ step = SEEK_STEP, largeStep = SEEK_LARGE_STEP, className, ...props }`. Entry point: `export const AudioPlayerSeek = ({`.
- [`AudioPlayerSeek.useFrameSource callback`](../../home/src/components/ui/audio-player.tsx#L364) Inputs: `next`. Entry point: `useFrameSource(player.time, (next) => {`.
- [`AudioPlayerSeek.onValueChange callback`](../../home/src/components/ui/audio-player.tsx#L381) Inputs: `next`. Entry point: `onValueChange={(next) => setDragValue(next)}`.
- [`AudioPlayerSeek.onValueCommitted callback`](../../home/src/components/ui/audio-player.tsx#L382) Inputs: `next`. Entry point: `onValueCommitted={(next) => {`.
- [`AudioPlayerSeek.getAriaValueText callback`](../../home/src/components/ui/audio-player.tsx#L409) No declared inputs. Entry point: `getAriaValueText={() => '${formatTime(value)} of ${formatTime(duration)}'}`.
- [`AudioPlayerSeek.onKeyDown callback`](../../home/src/components/ui/audio-player.tsx#L410) Inputs: `event`. Entry point: `onKeyDown={(event) => {`.
- [`defaultTimeFormat`](../../home/src/components/ui/audio-player.tsx#L430) Inputs: `seconds, type`. Entry point: `const defaultTimeFormat = (seconds: number, type: 'current' | 'remaining' | 'duration') =>`.
- [`AudioPlayerTime`](../../home/src/components/ui/audio-player.tsx#L433) Inputs: `{ type = 'current', format = defaultTimeFormat, className, style, ...props }`. Entry point: `export const AudioPlayerTime = ({`.
- [`AudioPlayerVolume`](../../home/src/components/ui/audio-player.tsx#L475) Inputs: `{ children, className, ...props }`. Entry point: `export const AudioPlayerVolume = ({ children, className, ...props }: AudioPlayerVolumeProps) => {`.
- [`AudioPlayerVolume.onMutedChange callback`](../../home/src/components/ui/audio-player.tsx#L482) Inputs: `value`. Entry point: `onMutedChange={(value) => player.setMuted(value)}`.
- [`AudioPlayerVolume.onValueChange callback`](../../home/src/components/ui/audio-player.tsx#L483) Inputs: `value`. Entry point: `onValueChange={(value) => player.setVolume(value)}`.
- [`AudioPlayerRate`](../../home/src/components/ui/audio-player.tsx#L501) Inputs: `{ rates = DEFAULT_RATES, children, ...props }`. Entry point: `export const AudioPlayerRate = ({`.
- [`AudioPlayerRate.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L512) No declared inputs. Entry point: `() => player.setPlaybackRate(next),`.
- [`AudioPlayerRate.rates.map callback`](../../home/src/components/ui/audio-player.tsx#L519) Inputs: `rate`. Entry point: `'--rate-width': '${Math.max(...rates.map((rate) => '${rate}×'.length))}ch',`.
- [`AudioPlayerLoop`](../../home/src/components/ui/audio-player.tsx#L532) Inputs: `props`. Entry point: `export const AudioPlayerLoop = (props: PlayerButtonProps) => {`.
- [`AudioPlayerLoop.usePlayerButton callback`](../../home/src/components/ui/audio-player.tsx#L537) No declared inputs. Entry point: `() => player.setLoop(!player.loop),`.

## [home/src/components/ui/avatar.tsx](../../home/src/components/ui/avatar.tsx)

- [`Avatar`](../../home/src/components/ui/avatar.tsx#L7) Inputs: `{ className, size = 'default', ...props }`. Entry point: `function Avatar({`.
- [`AvatarImage`](../../home/src/components/ui/avatar.tsx#L27) Inputs: `{ className, ...props }`. Entry point: `function AvatarImage({ className, ...props }: React.ComponentProps<typeof AvatarPrimitive.Image>) {`.
- [`AvatarFallback`](../../home/src/components/ui/avatar.tsx#L37) Inputs: `{ className, ...props }`. Entry point: `function AvatarFallback({`.
- [`AvatarBadge`](../../home/src/components/ui/avatar.tsx#L53) Inputs: `{ className, ...props }`. Entry point: `function AvatarBadge({ className, ...props }: React.ComponentProps<'span'>) {`.
- [`AvatarGroup`](../../home/src/components/ui/avatar.tsx#L69) Inputs: `{ className, ...props }`. Entry point: `function AvatarGroup({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`AvatarGroupCount`](../../home/src/components/ui/avatar.tsx#L82) Inputs: `{ className, ...props }`. Entry point: `function AvatarGroupCount({ className, ...props }: React.ComponentProps<'div'>) {`.

## [home/src/components/ui/badge.tsx](../../home/src/components/ui/badge.tsx)

- [`Badge`](../../home/src/components/ui/badge.tsx#L27) Inputs: `{ className, variant = 'default', asChild = false, ...props }`. Entry point: `function Badge({`.

## [home/src/components/ui/button.tsx](../../home/src/components/ui/button.tsx)

- [`Button`](../../home/src/components/ui/button.tsx#L38) Inputs: `{ className, variant = 'default', size = 'default', asChild = false, ...props }`. Entry point: `function Button({`.

## [home/src/components/ui/card.tsx](../../home/src/components/ui/card.tsx)

- [`Card`](../../home/src/components/ui/card.tsx#L4) Inputs: `{ className, ...props }`. Entry point: `function Card({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardHeader`](../../home/src/components/ui/card.tsx#L17) Inputs: `{ className, ...props }`. Entry point: `function CardHeader({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardTitle`](../../home/src/components/ui/card.tsx#L30) Inputs: `{ className, ...props }`. Entry point: `function CardTitle({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardDescription`](../../home/src/components/ui/card.tsx#L40) Inputs: `{ className, ...props }`. Entry point: `function CardDescription({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardAction`](../../home/src/components/ui/card.tsx#L50) Inputs: `{ className, ...props }`. Entry point: `function CardAction({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardContent`](../../home/src/components/ui/card.tsx#L60) Inputs: `{ className, ...props }`. Entry point: `function CardContent({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`CardFooter`](../../home/src/components/ui/card.tsx#L64) Inputs: `{ className, ...props }`. Entry point: `function CardFooter({ className, ...props }: React.ComponentProps<'div'>) {`.

## [home/src/components/ui/dialog.tsx](../../home/src/components/ui/dialog.tsx)

- [`Dialog`](../../home/src/components/ui/dialog.tsx#L10) Inputs: `{ ...props }`. Entry point: `function Dialog({ ...props }: React.ComponentProps<typeof DialogPrimitive.Root>) {`.
- [`DialogTrigger`](../../home/src/components/ui/dialog.tsx#L14) Inputs: `{ ...props }`. Entry point: `function DialogTrigger({ ...props }: React.ComponentProps<typeof DialogPrimitive.Trigger>) {`.
- [`DialogPortal`](../../home/src/components/ui/dialog.tsx#L18) Inputs: `{ ...props }`. Entry point: `function DialogPortal({ ...props }: React.ComponentProps<typeof DialogPrimitive.Portal>) {`.
- [`DialogClose`](../../home/src/components/ui/dialog.tsx#L22) Inputs: `{ ...props }`. Entry point: `function DialogClose({ ...props }: React.ComponentProps<typeof DialogPrimitive.Close>) {`.
- [`DialogOverlay`](../../home/src/components/ui/dialog.tsx#L26) Inputs: `{ className, ...props }`. Entry point: `function DialogOverlay({`.
- [`DialogContent`](../../home/src/components/ui/dialog.tsx#L42) Inputs: `{ className, children, showCloseButton = true, ...props }`. Entry point: `function DialogContent({`.
- [`DialogHeader`](../../home/src/components/ui/dialog.tsx#L76) Inputs: `{ className, ...props }`. Entry point: `function DialogHeader({ className, ...props }: React.ComponentProps<'div'>) {`.
- [`DialogFooter`](../../home/src/components/ui/dialog.tsx#L86) Inputs: `{ className, showCloseButton = false, children, ...props }`. Entry point: `function DialogFooter({`.
- [`DialogTitle`](../../home/src/components/ui/dialog.tsx#L110) Inputs: `{ className, ...props }`. Entry point: `function DialogTitle({ className, ...props }: React.ComponentProps<typeof DialogPrimitive.Title>) {`.
- [`DialogDescription`](../../home/src/components/ui/dialog.tsx#L120) Inputs: `{ className, ...props }`. Entry point: `function DialogDescription({`.

## [home/src/components/ui/electric-bar-visualizer.tsx](../../home/src/components/ui/electric-bar-visualizer.tsx)

- [`layoutElectricBars`](../../home/src/components/ui/electric-bar-visualizer.tsx#L156) Inputs: `width, height, { align, barCount, barGap, barWidth, orientation }`. Entry point: `export const layoutElectricBars = (`.
- [`barFrom`](../../home/src/components/ui/electric-bar-visualizer.tsx#L188) Inputs: `layout, level`. Entry point: `const barFrom = (layout: ElectricLayout, level: number) =>`.
- [`barTo`](../../home/src/components/ui/electric-bar-visualizer.tsx#L191) Inputs: `layout, level`. Entry point: `const barTo = (layout: ElectricLayout, level: number) => {`.
- [`tipDirection`](../../home/src/components/ui/electric-bar-visualizer.tsx#L200) Inputs: `layout, tip`. Entry point: `const tipDirection = (layout: ElectricLayout, tip: Tip) => {`.
- [`jitterAmplitude`](../../home/src/components/ui/electric-bar-visualizer.tsx#L209) Inputs: `layout, intensity, level`. Entry point: `const jitterAmplitude = (layout: ElectricLayout, intensity: number, level: number) =>`.
- [`loudestIndex`](../../home/src/components/ui/electric-bar-visualizer.tsx#L250) Inputs: `levels`. Entry point: `const loudestIndex = (levels: Float32Array) => {`.
- [`createElectricScene`](../../home/src/components/ui/electric-bar-visualizer.tsx#L267) Inputs: `{ arcs, barCount, intensity, loading, reducedMotion, seed, sparks, }`. Entry point: `export const createElectricScene = ({`.
- [`createElectricScene.signed`](../../home/src/components/ui/electric-bar-visualizer.tsx#L278) No declared inputs. Entry point: `const signed = () => random() * 2 - 1`.
- [`createElectricScene.Array.from callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L281) No declared inputs. Entry point: `const arcList: ElectricArc[] = Array.from({ length: MAX_ARCS }, () => ({`.
- [`createElectricScene.rerollFilaments`](../../home/src/components/ui/electric-bar-visualizer.tsx#L296) Inputs: `centered`. Entry point: `const rerollFilaments = (centered: boolean) => {`.
- [`createElectricScene.startArc`](../../home/src/components/ui/electric-bar-visualizer.tsx#L311) Inputs: `arc, [index, reach], tip, nowMs`. Entry point: `const startArc = (`.
- [`createElectricScene.followSweep`](../../home/src/components/ui/electric-bar-visualizer.tsx#L325) Inputs: `nowMs, levels, centered`. Entry point: `const followSweep = (nowMs: number, levels: Float32Array, centered: boolean) => {`.
- [`createElectricScene.spawnArcs`](../../home/src/components/ui/electric-bar-visualizer.tsx#L336) Inputs: `nowMs, levels, centered`. Entry point: `const spawnArcs = (nowMs: number, levels: Float32Array, centered: boolean) => {`.
- [`createElectricScene.spawnArcs.arcList.find callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L342) Inputs: `arc`. Entry point: `const free = arcList.find((arc) => arc.lifeMs === 0)`.
- [`createElectricScene.spawnArcs.arcList.some callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L343) Inputs: `arc`. Entry point: `const taken = arcList.some((arc) => arc.lifeMs > 0 && arc.index === index)`.
- [`createElectricScene.updateArcs`](../../home/src/components/ui/electric-bar-visualizer.tsx#L350) Inputs: `nowMs, levels, centered`. Entry point: `const updateArcs = (nowMs: number, levels: Float32Array, centered: boolean) => {`.
- [`createElectricScene.expireArcs`](../../home/src/components/ui/electric-bar-visualizer.tsx#L366) Inputs: `nowMs`. Entry point: `const expireArcs = (nowMs: number) => {`.
- [`createElectricScene.launchSpark`](../../home/src/components/ui/electric-bar-visualizer.tsx#L374) Inputs: `index, level, layout`. Entry point: `const launchSpark = (index: number, level: number, layout: ElectricLayout) => {`.
- [`createElectricScene.emitSparks`](../../home/src/components/ui/electric-bar-visualizer.tsx#L390) Inputs: `nowMs, levels, layout`. Entry point: `const emitSparks = (nowMs: number, levels: Float32Array, layout: ElectricLayout) => {`.
- [`createElectricScene.step`](../../home/src/components/ui/electric-bar-visualizer.tsx#L404) Inputs: `nowMs, levels, layout`. Entry point: `const step = (nowMs: number, levels: Float32Array, layout: ElectricLayout) => {`.
- [`plot`](../../home/src/components/ui/electric-bar-visualizer.tsx#L442) Inputs: `context, layout, across, along, move`. Entry point: `const plot = (`.
- [`strideFor`](../../home/src/components/ui/electric-bar-visualizer.tsx#L459) Inputs: `length`. Entry point: `const strideFor = (length: number) => {`.
- [`alpha`](../../home/src/components/ui/electric-bar-visualizer.tsx#L477) Inputs: `level`. Entry point: `alpha: (level) => 0.1 + 0.35 * level,`.
- [`alpha`](../../home/src/components/ui/electric-bar-visualizer.tsx#L485) Inputs: `level`. Entry point: `alpha: (level) => 0.35 + 0.35 * level,`.
- [`alpha`](../../home/src/components/ui/electric-bar-visualizer.tsx#L493) Inputs: `level`. Entry point: `alpha: (level) => 0.8 + 0.2 * level,`.
- [`traceFilament`](../../home/src/components/ui/electric-bar-visualizer.tsx#L500) Inputs: `context, { intensity, layout, scene }, index, level, bendShare`. Entry point: `const traceFilament = (`.
- [`strokeFilaments`](../../home/src/components/ui/electric-bar-visualizer.tsx#L521) Inputs: `context, input, pass`. Entry point: `const strokeFilaments = (`.
- [`tipOf`](../../home/src/components/ui/electric-bar-visualizer.tsx#L537) Inputs: `{ intensity, layout, scene }, index, level, tip`. Entry point: `const tipOf = (`.
- [`fillTips`](../../home/src/components/ui/electric-bar-visualizer.tsx#L550) Inputs: `context, input, radius`. Entry point: `const fillTips = (context: CanvasRenderingContext2D, input: PaintInput, radius: number) => {`.
- [`traceArc`](../../home/src/components/ui/electric-bar-visualizer.tsx#L569) Inputs: `context, input, arc`. Entry point: `const traceArc = (context: CanvasRenderingContext2D, input: PaintInput, arc: ElectricArc) => {`.
- [`strokeArcs`](../../home/src/components/ui/electric-bar-visualizer.tsx#L596) Inputs: `context, input, lineWidth, alpha`. Entry point: `const strokeArcs = (`.
- [`paintGlow`](../../home/src/components/ui/electric-bar-visualizer.tsx#L614) Inputs: `context, input`. Entry point: `const paintGlow = (context: CanvasRenderingContext2D, input: PaintInput) => {`.
- [`paintMain`](../../home/src/components/ui/electric-bar-visualizer.tsx#L624) Inputs: `context, input`. Entry point: `const paintMain = (context: CanvasRenderingContext2D, input: PaintInput) => {`.
- [`ElectricBarVisualizer`](../../home/src/components/ui/electric-bar-visualizer.tsx#L638) Inputs: `{ source, levels, barCount = DEFAULT_BAR_COUNT, align = 'center', mirrored = false, minLevel = DEFAULT_MIN_LEVEL, idle = 'static', loading = false, orientation: orientationProp, intensity = DEFAULT_INTENSITY, arcs = true, sparks = true, barWidth = DEFAULT_BAR_WIDTH, barGap = DEFAULT_BAR_GAP, actionsRef, className, ref, ...props }`. Entry point: `export const ElectricBarVisualizer = ({`.
- [`ElectricBarVisualizer.useCallback callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L667) Inputs: `next`. Entry point: `const paint = useCallback((next: ArrayLike<number>) => {`.
- [`ElectricBarVisualizer.useFrameSource callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L671) Inputs: `frame`. Entry point: `useFrameSource(source, (frame) => {`.
- [`ElectricBarVisualizer.useEffect callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L678) No declared inputs. Entry point: `useEffect(() => {`.
- [`ElectricBarVisualizer.useImperativeHandle callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L688) No declared inputs. Entry point: `useImperativeHandle(actionsRef, () => ({ paint }), [paint])`.
- [`ElectricBarVisualizer.useEffect callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L690) No declared inputs. Entry point: `useEffect(() => {`.
- [`ElectricBarVisualizer.useEffect callback.resize`](../../home/src/components/ui/electric-bar-visualizer.tsx#L729) No declared inputs. Entry point: `const resize = () => {`.
- [`ElectricBarVisualizer.useEffect callback.tick`](../../home/src/components/ui/electric-bar-visualizer.tsx#L737) Inputs: `nowMs`. Entry point: `const tick = (nowMs: number) => {`.
- [`ElectricBarVisualizer.useEffect callback.inline callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L771) No declared inputs. Entry point: `return () => {`.
- [`ElectricBarVisualizer.useCallback callback`](../../home/src/components/ui/electric-bar-visualizer.tsx#L794) Inputs: `node`. Entry point: `(node: HTMLDivElement | null) => {`.

## [home/src/components/ui/input.tsx](../../home/src/components/ui/input.tsx)

- [`Input`](../../home/src/components/ui/input.tsx#L4) Inputs: `{ className, type, ...props }`. Entry point: `function Input({ className, type, ...props }: React.ComponentProps<'input'>) {`.

## [home/src/components/ui/label.tsx](../../home/src/components/ui/label.tsx)

- [`Label`](../../home/src/components/ui/label.tsx#L7) Inputs: `{ className, ...props }`. Entry point: `function Label({ className, ...props }: React.ComponentProps<typeof LabelPrimitive.Root>) {`.

## [home/src/components/ui/separator.tsx](../../home/src/components/ui/separator.tsx)

- [`Separator`](../../home/src/components/ui/separator.tsx#L7) Inputs: `{ className, orientation = 'horizontal', decorative = true, ...props }`. Entry point: `function Separator({`.

## [home/src/components/ui/slider.tsx](../../home/src/components/ui/slider.tsx)

- [`Slider`](../../home/src/components/ui/slider.tsx#L7) Inputs: `{ className, defaultValue, value, min = 0, max = 100, ...props }`. Entry point: `function Slider({`.
- [`Slider.React.useMemo callback`](../../home/src/components/ui/slider.tsx#L16) No declared inputs. Entry point: `() => (Array.isArray(value) ? value : Array.isArray(defaultValue) ? defaultValue : [min, max]),`.
- [`Slider.Array.from callback`](../../home/src/components/ui/slider.tsx#L46) Inputs: `_, index`. Entry point: `{Array.from({ length: _values.length }, (_, index) => (`.

## [home/src/components/ui/volume-control.tsx](../../home/src/components/ui/volume-control.tsx)

- [`toPosition`](../../home/src/components/ui/volume-control.tsx#L25) Inputs: `volume`. Entry point: `toPosition: (volume: number) => volume,`.
- [`toVolume`](../../home/src/components/ui/volume-control.tsx#L26) Inputs: `position`. Entry point: `toVolume: (position: number) => position,`.
- [`toPosition`](../../home/src/components/ui/volume-control.tsx#L29) Inputs: `volume`. Entry point: `toPosition: (volume: number) => volume ** (1 / PERCEPTUAL_EXPONENT),`.
- [`toVolume`](../../home/src/components/ui/volume-control.tsx#L30) Inputs: `position`. Entry point: `toVolume: (position: number) => position ** PERCEPTUAL_EXPONENT,`.
- [`useVolumeControl`](../../home/src/components/ui/volume-control.tsx#L49) Inputs: `part`. Entry point: `const useVolumeControl = (part: string) => {`.
- [`levelFor`](../../home/src/components/ui/volume-control.tsx#L57) Inputs: `volume, muted`. Entry point: `const levelFor = (volume: number, muted: boolean): VolumeLevel => {`.
- [`VolumeControlMute`](../../home/src/components/ui/volume-control.tsx#L72) Inputs: `{ render, className, children, ...props }`. Entry point: `export const VolumeControlMute = ({`.
- [`VolumeControlSlider`](../../home/src/components/ui/volume-control.tsx#L116) Inputs: `{ className, ...props }`. Entry point: `export const VolumeControlSlider = ({ className, ...props }: VolumeControlSliderProps) => {`.
- [`VolumeControlSlider.onValueChange callback`](../../home/src/components/ui/volume-control.tsx#L133) Inputs: `next`. Entry point: `onValueChange={(next) => setPosition(next)}`.
- [`VolumeControlSlider.getAriaValueText callback`](../../home/src/components/ui/volume-control.tsx#L163) No declared inputs. Entry point: `getAriaValueText={() => (muted ? 'Muted' : '${Math.round(volume * PERCENT)}%')}`.
- [`VolumeControlValue`](../../home/src/components/ui/volume-control.tsx#L171) Inputs: `{ className, ...props }`. Entry point: `export const VolumeControlValue = ({ className, ...props }: ComponentProps<'span'>) => {`.
- [`VolumeControl`](../../home/src/components/ui/volume-control.tsx#L209) Inputs: `{ value: valueProp, defaultValue = 1, onValueChange, onValueCommitted, muted: mutedProp, defaultMuted = false, onMutedChange, step = 0.05, curve = 'perceptual', orientation = 'horizontal', size: sizeProp, disabled: disabledProp, className, children, ...props }`. Entry point: `export const VolumeControl = ({`.
- [`VolumeControl.useState callback`](../../home/src/components/ui/volume-control.tsx#L229) No declared inputs. Entry point: `const [uncontrolledVolume, setUncontrolledVolume] = useState(() => clamp(defaultValue, 0, 1))`.
- [`VolumeControl.useCallback callback`](../../home/src/components/ui/volume-control.tsx#L237) Inputs: `next`. Entry point: `(next: number) => {`.
- [`VolumeControl.useCallback callback`](../../home/src/components/ui/volume-control.tsx#L250) Inputs: `next`. Entry point: `(next: boolean) => {`.
- [`VolumeControl.useMemo callback`](../../home/src/components/ui/volume-control.tsx#L260) No declared inputs. Entry point: `() => ({`.
- [`VolumeControl.useMemo callback.commit`](../../home/src/components/ui/volume-control.tsx#L261) No declared inputs. Entry point: `commit: () => onValueCommitted?.(volume),`.
- [`VolumeControl.useMemo callback.setPosition`](../../home/src/components/ui/volume-control.tsx#L267) Inputs: `position`. Entry point: `setPosition: (position: number) => {`.
- [`VolumeControl.useMemo callback.toggleMuted`](../../home/src/components/ui/volume-control.tsx#L275) No declared inputs. Entry point: `toggleMuted: () => {`.

## [home/src/features/clips/ClipCard.jsx](../../home/src/features/clips/ClipCard.jsx)

Opens and closes a Medal player without leaving its iframe running behind the dialog.

- [`ClipCard`](../../home/src/features/clips/ClipCard.jsx#L16) Inputs: `{ clip }`. Entry point: `export default function ClipCard({ clip }) {`.
- [`ClipCard.onOpenChange callback`](../../home/src/features/clips/ClipCard.jsx#L23) Inputs: `next`. Entry point: `onOpenChange={(next) => {`.
- [`ClipCard.onOpenChange callback.flushSync callback`](../../home/src/features/clips/ClipCard.jsx#L29) No declared inputs. Entry point: `flushSync(() => setOpen(false))`.
- [`ClipCard.onOpenAutoFocus callback`](../../home/src/features/clips/ClipCard.jsx#L64) Inputs: `event`. Entry point: `onOpenAutoFocus={(event) => {`.

## [home/src/features/clips/ClipsSection.jsx](../../home/src/features/clips/ClipsSection.jsx)

- [`ClipsSection`](../../home/src/features/clips/ClipsSection.jsx#L6) Inputs: `{ featuredClips }`. Entry point: `export default function ClipsSection({ featuredClips }) {`.
- [`ClipsSection.featuredClips.map callback`](../../home/src/features/clips/ClipsSection.jsx#L21) Inputs: `clip`. Entry point: `{featuredClips.map((clip) => (`.

## [home/src/features/clips/catalog.js](../../home/src/features/clips/catalog.js)

- [`clipUrls`](../../home/src/features/clips/catalog.js#L199) Inputs: `{ slug, id, invite }`. Entry point: `export function clipUrls({ slug, id, invite }) {`.

## [home/src/features/clips/rotation.js](../../home/src/features/clips/rotation.js)

Continues the clip rotation across visits, with a fallback when storage is unavailable.

- [`clips.map callback`](../../home/src/features/clips/rotation.js#L5) Inputs: `clip`. Entry point: `const clipById = new Map(clips.map((clip) => [clip.id, clip]))`.
- [`validIds`](../../home/src/features/clips/rotation.js#L8) Inputs: `value`. Entry point: `function validIds(value) {`.
- [`validIds.value.filter callback`](../../home/src/features/clips/rotation.js#L9) Inputs: `id`. Entry point: `return Array.isArray(value) ? [...new Set(value.filter((id) => clipById.has(id)))] : []`.
- [`rotateClips`](../../home/src/features/clips/rotation.js#L12). Uses the remaining pool before reshuffling. Inputs: `previous, random`.
- [`rotateClips.shuffleOrder(allIds.length, random).map callback`](../../home/src/features/clips/rotation.js#L21) Inputs: `index`. Entry point: `const shuffled = shuffleOrder(allIds.length, random).map((index) => allIds[index])`.
- [`rotateClips.shuffled.filter callback`](../../home/src/features/clips/rotation.js#L23) Inputs: `id`. Entry point: `...shuffled.filter((id) => !recent.has(id)),`.
- [`rotateClips.shuffled.filter callback`](../../home/src/features/clips/rotation.js#L24) Inputs: `id`. Entry point: `...shuffled.filter((id) => recent.has(id)),`.
- [`selectFeaturedClips`](../../home/src/features/clips/rotation.js#L32). Selects the homepage batch and updates the saved rotation. Inputs: `random, storage`.
- [`selectFeaturedClips.rotation.lastVisit.map callback`](../../home/src/features/clips/rotation.js#L47) Inputs: `id`. Entry point: `return rotation.lastVisit.map((id) => clipById.get(id))`.

## [home/src/features/radio/spectrum.js](../../home/src/features/radio/spectrum.js)

- [`spectrumBarCount`](../../home/src/features/radio/spectrum.js#L3) Inputs: `width`. Entry point: `export function spectrumBarCount(width) {`.
- [`measureSpectrum`](../../home/src/features/radio/spectrum.js#L9). Converts frequency data into values for the displayed bars. Inputs: `bins, bands`.

## [home/src/features/radio/useAudioController.js](../../home/src/features/radio/useAudioController.js)

Adapts the radio state and actions to the Audiocn controls.

- [`useAudioController`](../../home/src/features/radio/useAudioController.js#L7) Inputs: `{ audio, engine, state, invoke }`. Entry point: `export function useAudioController({ audio, engine, state, invoke }) {`.
- [`useAudioController.useEffect callback`](../../home/src/features/radio/useAudioController.js#L9) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioController.useEffect callback`](../../home/src/features/radio/useAudioController.js#L12) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioController.useEffect callback.subscribeFrame callback`](../../home/src/features/radio/useAudioController.js#L15) No declared inputs. Entry point: `() => time.emit(Math.min(audio.current?.currentTime || 0, state.duration || Infinity)),`.
- [`useAudioController.play`](../../home/src/features/radio/useAudioController.js#L35) No declared inputs. Entry point: `play: async () => invoke((radio) => radio?.play()),`.
- [`useAudioController.play.invoke callback`](../../home/src/features/radio/useAudioController.js#L35) Inputs: `radio`. Entry point: `play: async () => invoke((radio) => radio?.play()),`.
- [`useAudioController.pause`](../../home/src/features/radio/useAudioController.js#L36) No declared inputs. Entry point: `pause: () => engine.current?.pause(),`.
- [`useAudioController.toggle`](../../home/src/features/radio/useAudioController.js#L37) No declared inputs. Entry point: `toggle: async () => invoke((radio) => radio?.toggle()),`.
- [`useAudioController.toggle.invoke callback`](../../home/src/features/radio/useAudioController.js#L37) Inputs: `radio`. Entry point: `toggle: async () => invoke((radio) => radio?.toggle()),`.
- [`useAudioController.seek`](../../home/src/features/radio/useAudioController.js#L38) Inputs: `seconds`. Entry point: `seek: (seconds) => engine.current?.seek(seconds),`.
- [`useAudioController.setVolume`](../../home/src/features/radio/useAudioController.js#L39) Inputs: `volume`. Entry point: `setVolume: (volume) => engine.current?.setVolume(volume),`.
- [`useAudioController.setMuted`](../../home/src/features/radio/useAudioController.js#L40) Inputs: `muted`. Entry point: `setMuted: (muted) => {`.
- [`useAudioController.setPlaybackRate`](../../home/src/features/radio/useAudioController.js#L45) No declared inputs. Entry point: `setPlaybackRate: () => {},`.
- [`useAudioController.setLoop`](../../home/src/features/radio/useAudioController.js#L46) No declared inputs. Entry point: `setLoop: () => {},`.

## [home/src/features/radio/useRadio.js](../../home/src/features/radio/useRadio.js)

Wires the radio engine to React and the analyser. Releases listeners, animation jobs, and the audio graph.

- [`useRadio`](../../home/src/features/radio/useRadio.js#L9) Inputs: `motion`. Entry point: `export function useRadio(motion) {`.
- [`useRadio.activateGraph`](../../home/src/features/radio/useRadio.js#L29) No declared inputs. Entry point: `function activateGraph() {`.
- [`useRadio.activateGraph.graph.current.context.resume().catch callback`](../../home/src/features/radio/useRadio.js#L39) No declared inputs. Entry point: `graph.current.context.resume().catch(() => {})`.
- [`useRadio.activateGraph.context .resume() .then callback`](../../home/src/features/radio/useRadio.js#L47) No declared inputs. Entry point: `.then(() => {`.
- [`useRadio.activateGraph.context .resume() .then callback.context.close().catch callback`](../../home/src/features/radio/useRadio.js#L49) No declared inputs. Entry point: `context.close().catch(() => {})`.
- [`useRadio.activateGraph.context .resume() .then(() => { if (graphInit.current !== context || !audio.current || context.state !== 'running') { context.close().catch(() => {}) return } const analyser = context.createAnalyser() analyser.fftSize = 256 analyser.smoothingTimeConstant = 0.55 const source = context.createMediaElementSource(audio.current) source.connect(analyser) analyser.connect(context.destination) graph.current = { context, source, analyser } }) .catch callback`](../../home/src/features/radio/useRadio.js#L60) No declared inputs. Entry point: `.catch(() => context.close().catch(() => {}))`.
- [`useRadio.activateGraph.context .resume() .then(() => { if (graphInit.current !== context || !audio.current || context.state !== 'running') { context.close().catch(() => {}) return } const analyser = context.createAnalyser() analyser.fftSize = 256 analyser.smoothingTimeConstant = 0.55 const source = context.createMediaElementSource(audio.current) source.connect(analyser) analyser.connect(context.destination) graph.current = { context, source, analyser } }) .catch callback.context.close().catch callback`](../../home/src/features/radio/useRadio.js#L60) No declared inputs. Entry point: `.catch(() => context.close().catch(() => {}))`.
- [`useRadio.activateGraph.context .resume() .then(() => { if (graphInit.current !== context || !audio.current || context.state !== 'running') { context.close().catch(() => {}) return } const analyser = context.createAnalyser() analyser.fftSize = 256 analyser.smoothingTimeConstant = 0.55 const source = context.createMediaElementSource(audio.current) source.connect(analyser) analyser.connect(context.destination) graph.current = { context, source, analyser } }) .catch(() => context.close().catch(() => {})) .finally callback`](../../home/src/features/radio/useRadio.js#L61) No declared inputs. Entry point: `.finally(() => {`.
- [`useRadio.useEffect callback`](../../home/src/features/radio/useRadio.js#L69) No declared inputs. Entry point: `useEffect(() => {`.
- [`useRadio.useEffect callback.claim`](../../home/src/features/radio/useRadio.js#L73) No declared inputs. Entry point: `const claim = () => {`.
- [`useRadio.useEffect callback.pause`](../../home/src/features/radio/useRadio.js#L82) No declared inputs. Entry point: `const pause = () => radio.pause()`.
- [`useRadio.useEffect callback.onClipOpen`](../../home/src/features/radio/useRadio.js#L83) No declared inputs. Entry point: `const onClipOpen = () => radio.suspendForClip()`.
- [`useRadio.useEffect callback.onClipClose`](../../home/src/features/radio/useRadio.js#L84) No declared inputs. Entry point: `const onClipClose = () => radio.resumeAfterClip()`.
- [`useRadio.useEffect callback.onStorage`](../../home/src/features/radio/useRadio.js#L85) Inputs: `event`. Entry point: `const onStorage = (event) => {`.
- [`useRadio.useEffect callback.onGesture`](../../home/src/features/radio/useRadio.js#L94) Inputs: `event`. Entry point: `const onGesture = (event) => {`.
- [`useRadio.useEffect callback.inline callback`](../../home/src/features/radio/useRadio.js#L105) Inputs: `event`. Entry point: `channel.onmessage = (event) => {`.
- [`useRadio.useEffect callback.inline callback`](../../home/src/features/radio/useRadio.js#L115) No declared inputs. Entry point: `return () => {`.
- [`useRadio.useEffect callback.inline callback.activeGraph.context.close().catch callback`](../../home/src/features/radio/useRadio.js#L130) No declared inputs. Entry point: `activeGraph.context.close().catch(() => {})`.
- [`useRadio.useEffect callback`](../../home/src/features/radio/useRadio.js#L136) No declared inputs. Entry point: `useEffect(() => {`.
- [`useRadio.useEffect callback.update`](../../home/src/features/radio/useRadio.js#L138) No declared inputs. Entry point: `const update = () =>`.
- [`useRadio.useEffect callback.inline callback`](../../home/src/features/radio/useRadio.js#L143) No declared inputs. Entry point: `return () => {`.
- [`useRadio.invoke`](../../home/src/features/radio/useRadio.js#L149) Inputs: `action`. Entry point: `const invoke = (action) => {`.

## [home/src/features/radio/useWaveEnergy.js](../../home/src/features/radio/useWaveEnergy.js)

Updates the visual energy value from playback state and time.

- [`useWaveEnergy`](../../home/src/features/radio/useWaveEnergy.js#L7) Inputs: `audio, sky, stem, active`. Entry point: `export function useWaveEnergy(audio, sky, stem, active) {`.
- [`useWaveEnergy.useEffect callback`](../../home/src/features/radio/useWaveEnergy.js#L8) No declared inputs. Entry point: `useEffect(() => {`.
- [`useWaveEnergy.useEffect callback.update`](../../home/src/features/radio/useWaveEnergy.js#L15) No declared inputs. Entry point: `const update = () => {`.
- [`useWaveEnergy.useEffect callback.subscribeFrame callback`](../../home/src/features/radio/useWaveEnergy.js#L26) Inputs: `now`. Entry point: `const stop = subscribeFrame((now) => {`.
- [`useWaveEnergy.useEffect callback.inline callback`](../../home/src/features/radio/useWaveEnergy.js#L32) No declared inputs. Entry point: `return () => {`.

## [home/src/features/radio/wave-energy.js](../../home/src/features/radio/wave-energy.js)

- [`sampleWaveEnergy`](../../home/src/features/radio/wave-energy.js#L1). Interpolates the precomputed energy values for the current track position. Inputs: `levels, seconds, step`.

## [home/src/hooks/use-audio-config.tsx](../../home/src/hooks/use-audio-config.tsx)

- [`AudioConfigProvider`](../../home/src/hooks/use-audio-config.tsx#L35) Inputs: `{ value, children }`. Entry point: `export const AudioConfigProvider = ({ value, children }: AudioConfigProviderProps) => {`.
- [`AudioConfigProvider.useMemo callback`](../../home/src/hooks/use-audio-config.tsx#L40) No declared inputs. Entry point: `() => ({`.
- [`useAudioConfig`](../../home/src/hooks/use-audio-config.tsx#L57) No declared inputs. Entry point: `export const useAudioConfig = (): AudioConfig => useContext(AudioConfigContext)`.

## [home/src/hooks/use-audio-context.tsx](../../home/src/hooks/use-audio-context.tsx)

- [`getSharedAudioContext`](../../home/src/hooks/use-audio-context.tsx#L13) No declared inputs. Entry point: `export const getSharedAudioContext = (): AudioContext | null => {`.
- [`AudioContextProvider`](../../home/src/hooks/use-audio-context.tsx#L30) Inputs: `{ context, children }`. Entry point: `export const AudioContextProvider = ({ context, children }: AudioContextProviderProps) => (`.
- [`useProvidedAudioContext`](../../home/src/hooks/use-audio-context.tsx#L35) No declared inputs. Entry point: `export const useProvidedAudioContext = (): AudioContext | null => useContext(ProvidedContext)`.
- [`noop`](../../home/src/hooks/use-audio-context.tsx#L39) No declared inputs. Entry point: `const noop = () => {`.
- [`getServerContext`](../../home/src/hooks/use-audio-context.tsx#L43) No declared inputs. Entry point: `const getServerContext = () => null`.
- [`getServerStatus`](../../home/src/hooks/use-audio-context.tsx#L45) No declared inputs. Entry point: `const getServerStatus = (): AudioContextStatus => 'suspended'`.
- [`useAudioContext`](../../home/src/hooks/use-audio-context.tsx#L58) No declared inputs. Entry point: `export const useAudioContext = (): UseAudioContextResult => {`.
- [`useAudioContext.useSyncExternalStore callback`](../../home/src/hooks/use-audio-context.tsx#L62) No declared inputs. Entry point: `() => noop,`.
- [`useAudioContext.useSyncExternalStore callback`](../../home/src/hooks/use-audio-context.tsx#L63) No declared inputs. Entry point: `() => provided ?? getSharedAudioContext(),`.
- [`useAudioContext.useCallback callback`](../../home/src/hooks/use-audio-context.tsx#L68) Inputs: `onChange`. Entry point: `(onChange: () => void) => {`.
- [`useAudioContext.useCallback callback.inline callback`](../../home/src/hooks/use-audio-context.tsx#L73) No declared inputs. Entry point: `return () => {`.
- [`useAudioContext.useSyncExternalStore callback`](../../home/src/hooks/use-audio-context.tsx#L82) No declared inputs. Entry point: `(): AudioContextStatus => context?.state ?? 'unsupported',`.
- [`useAudioContext.useEffect callback`](../../home/src/hooks/use-audio-context.tsx#L86) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioContext.useEffect callback.resumeOnGesture`](../../home/src/hooks/use-audio-context.tsx#L90) No declared inputs. Entry point: `const resumeOnGesture = async () => {`.
- [`useAudioContext.useEffect callback.inline callback`](../../home/src/hooks/use-audio-context.tsx#L103) No declared inputs. Entry point: `return () => {`.
- [`useAudioContext.useCallback callback`](../../home/src/hooks/use-audio-context.tsx#L110) No declared inputs. Entry point: `const resume = useCallback(async () => {`.

## [home/src/hooks/use-audio-player.ts](../../home/src/hooks/use-audio-player.ts)

- [`bufferedEnd`](../../home/src/hooks/use-audio-player.ts#L76) Inputs: `element`. Entry point: `const bufferedEnd = (element: HTMLAudioElement) => {`.
- [`safeDuration`](../../home/src/hooks/use-audio-player.ts#L81) Inputs: `element`. Entry point: `const safeDuration = (element: HTMLAudioElement) =>`.
- [`createElementStore`](../../home/src/hooks/use-audio-player.ts#L85) No declared inputs. Entry point: `const createElementStore = () => {`.
- [`createElementStore.get`](../../home/src/hooks/use-audio-player.ts#L88) No declared inputs. Entry point: `get: () => {`.
- [`createElementStore.subscribe`](../../home/src/hooks/use-audio-player.ts#L94) No declared inputs. Entry point: `subscribe: () => () => {`.
- [`createElementStore.subscribe.inline callback`](../../home/src/hooks/use-audio-player.ts#L94) No declared inputs. Entry point: `subscribe: () => () => {`.
- [`getServerElement`](../../home/src/hooks/use-audio-player.ts#L100) No declared inputs. Entry point: `const getServerElement = () => null`.
- [`usePlaybackState`](../../home/src/hooks/use-audio-player.ts#L105) Inputs: `element, callbacks, initial`. Entry point: `const usePlaybackState = (`.
- [`usePlaybackState.useEffectEvent callback`](../../home/src/hooks/use-audio-player.ts#L118) No declared inputs. Entry point: `const emitEnded = useEffectEvent(() => callbacks.onEnded?.())`.
- [`usePlaybackState.useEffectEvent callback`](../../home/src/hooks/use-audio-player.ts#L119) Inputs: `mediaError`. Entry point: `const emitError = useEffectEvent((mediaError: MediaError | null) =>`.
- [`usePlaybackState.useEffectEvent callback`](../../home/src/hooks/use-audio-player.ts#L122) No declared inputs. Entry point: `const emitPause = useEffectEvent(() => callbacks.onPause?.())`.
- [`usePlaybackState.useEffectEvent callback`](../../home/src/hooks/use-audio-player.ts#L123) No declared inputs. Entry point: `const emitPlay = useEffectEvent(() => callbacks.onPlay?.())`.
- [`usePlaybackState.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L125) No declared inputs. Entry point: `useEffect(() => {`.
- [`usePlaybackState.useEffect callback.patch`](../../home/src/hooks/use-audio-player.ts#L129) Inputs: `next`. Entry point: `const patch = (next: Partial<PlaybackState>) => {`.
- [`usePlaybackState.useEffect callback.patch.setState callback`](../../home/src/hooks/use-audio-player.ts#L130) Inputs: `previous`. Entry point: `setState((previous) => ({ ...previous, ...next }))`.
- [`usePlaybackState.useEffect callback.sync`](../../home/src/hooks/use-audio-player.ts#L132) No declared inputs. Entry point: `const sync = () => {`.
- [`usePlaybackState.useEffect callback.canplay`](../../home/src/hooks/use-audio-player.ts#L140) No declared inputs. Entry point: `canplay: () => {`.
- [`usePlaybackState.useEffect callback.canplay.setState callback`](../../home/src/hooks/use-audio-player.ts#L141) Inputs: `previous`. Entry point: `setState((previous) =>`.
- [`usePlaybackState.useEffect callback.emptied`](../../home/src/hooks/use-audio-player.ts#L146) No declared inputs. Entry point: `emptied: () => patch({ buffered: 0, currentTime: 0, duration: 0 }),`.
- [`usePlaybackState.useEffect callback.ended`](../../home/src/hooks/use-audio-player.ts#L147) No declared inputs. Entry point: `ended: () => {`.
- [`usePlaybackState.useEffect callback.error`](../../home/src/hooks/use-audio-player.ts#L151) No declared inputs. Entry point: `error: () => {`.
- [`usePlaybackState.useEffect callback.loadstart`](../../home/src/hooks/use-audio-player.ts#L156) No declared inputs. Entry point: `loadstart: () => patch({ failure: null, status: 'loading' }),`.
- [`usePlaybackState.useEffect callback.pause`](../../home/src/hooks/use-audio-player.ts#L157) No declared inputs. Entry point: `pause: () => {`.
- [`usePlaybackState.useEffect callback.pause.setState callback`](../../home/src/hooks/use-audio-player.ts#L158) Inputs: `previous`. Entry point: `setState((previous) =>`.
- [`usePlaybackState.useEffect callback.playing`](../../home/src/hooks/use-audio-player.ts#L163) No declared inputs. Entry point: `playing: () => {`.
- [`usePlaybackState.useEffect callback.progress`](../../home/src/hooks/use-audio-player.ts#L167) No declared inputs. Entry point: `progress: () => patch({ buffered: bufferedEnd(element) }),`.
- [`usePlaybackState.useEffect callback.ratechange`](../../home/src/hooks/use-audio-player.ts#L168) No declared inputs. Entry point: `ratechange: () => patch({ playbackRate: element.playbackRate }),`.
- [`usePlaybackState.useEffect callback.timeupdate`](../../home/src/hooks/use-audio-player.ts#L170) No declared inputs. Entry point: `timeupdate: () => patch({ currentTime: element.currentTime }),`.
- [`usePlaybackState.useEffect callback.volumechange`](../../home/src/hooks/use-audio-player.ts#L171) No declared inputs. Entry point: `volumechange: () => patch({ muted: element.muted, volume: element.volume }),`.
- [`usePlaybackState.useEffect callback.inline callback`](../../home/src/hooks/use-audio-player.ts#L177) No declared inputs. Entry point: `return () => {`.
- [`usePlaybackState.useEffect callback.inline callback.setState callback`](../../home/src/hooks/use-audio-player.ts#L181) Inputs: `previous`. Entry point: `setState((previous) =>`.
- [`tryPlay`](../../home/src/hooks/use-audio-player.ts#L190) Inputs: `audio`. Entry point: `const tryPlay = async (audio: HTMLAudioElement) => {`.
- [`useAudioPlayer`](../../home/src/hooks/use-audio-player.ts#L199) Inputs: `{ src, autoPlay = false, loop = false, volume = 1, muted = false, playbackRate = 1, preload = 'metadata', crossOrigin, onPlay, onPause, onEnded, onError, }`. Entry point: `export const useAudioPlayer = ({`.
- [`useAudioPlayer.useMemo callback`](../../home/src/hooks/use-audio-player.ts#L213) No declared inputs. Entry point: `const store = useMemo(() => createElementStore(), [])`.
- [`useAudioPlayer.useMemo callback`](../../home/src/hooks/use-audio-player.ts#L221) No declared inputs. Entry point: `const time = useMemo(() => createFrameEmitter<number>(), [])`.
- [`useAudioPlayer.useEffectEvent callback`](../../home/src/hooks/use-audio-player.ts#L229) No declared inputs. Entry point: `const shouldAutoPlay = useEffectEvent(() => autoPlay)`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L231) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback.inline callback`](../../home/src/hooks/use-audio-player.ts#L233) No declared inputs. Entry point: `return () => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L238) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L245) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L271) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L279) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L287) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L297) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback`](../../home/src/hooks/use-audio-player.ts#L307) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAudioPlayer.useEffect callback.subscribeFrame callback`](../../home/src/hooks/use-audio-player.ts#L312) No declared inputs. Entry point: `return subscribeFrame(() => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L317) No declared inputs. Entry point: `const play = useCallback(async () => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L328) No declared inputs. Entry point: `const pause = useCallback(() => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L332) No declared inputs. Entry point: `const toggle = useCallback(async () => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L341) Inputs: `seconds`. Entry point: `(seconds: number) => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L354) Inputs: `next`. Entry point: `(next: number) => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L364) Inputs: `next`. Entry point: `(next: boolean) => {`.
- [`useAudioPlayer.useCallback callback`](../../home/src/hooks/use-audio-player.ts#L374) Inputs: `next`. Entry point: `(next: number) => {`.

## [home/src/hooks/use-frame-source.ts](../../home/src/hooks/use-frame-source.ts)

- [`useFrameSource`](../../home/src/hooks/use-frame-source.ts#L16) Inputs: `source, onFrame, { enabled = true }`. Entry point: `export const useFrameSource = <T>(`.
- [`useFrameSource.useEffect callback`](../../home/src/hooks/use-frame-source.ts#L23) No declared inputs. Entry point: `useEffect(() => {`.
- [`useFrameSource.useEffect callback.source.subscribe callback`](../../home/src/hooks/use-frame-source.ts#L27) Inputs: `frame`. Entry point: `return source.subscribe((frame) => {`.

## [home/src/hooks/use-reduced-motion.ts](../../home/src/hooks/use-reduced-motion.ts)

- [`subscribe`](../../home/src/hooks/use-reduced-motion.ts#L7) Inputs: `onChange`. Entry point: `const subscribe = (onChange: () => void) => {`.
- [`subscribe.inline callback`](../../home/src/hooks/use-reduced-motion.ts#L9) No declared inputs. Entry point: `return () => {`.
- [`subscribe.inline callback`](../../home/src/hooks/use-reduced-motion.ts#L15) No declared inputs. Entry point: `return () => {`.
- [`getSnapshot`](../../home/src/hooks/use-reduced-motion.ts#L20) No declared inputs. Entry point: `const getSnapshot = () =>`.
- [`getServerSnapshot`](../../home/src/hooks/use-reduced-motion.ts#L23) No declared inputs. Entry point: `const getServerSnapshot = () => false`.
- [`useReducedMotion`](../../home/src/hooks/use-reduced-motion.ts#L26) No declared inputs. Entry point: `export const useReducedMotion = (): boolean =>`.

## [home/src/hooks/use-visibility.ts](../../home/src/hooks/use-visibility.ts)

- [`useVisibility`](../../home/src/hooks/use-visibility.ts#L12) Inputs: `target, onChange`. Entry point: `export const useVisibility = (`.
- [`useVisibility.useEffectEvent callback`](../../home/src/hooks/use-visibility.ts#L17) Inputs: `visible`. Entry point: `const handleChange = useEffectEvent((visible: boolean) => {`.
- [`useVisibility.useEffect callback`](../../home/src/hooks/use-visibility.ts#L20) No declared inputs. Entry point: `useEffect(() => {`.
- [`useVisibility.useEffect callback.inline callback`](../../home/src/hooks/use-visibility.ts#L25) Inputs: `entries`. Entry point: `const observer = new IntersectionObserver((entries) => {`.
- [`useVisibility.useEffect callback.inline callback`](../../home/src/hooks/use-visibility.ts#L34) No declared inputs. Entry point: `return () => {`.

## [home/src/hooks/useAnimatedTitle.js](../../home/src/hooks/useAnimatedTitle.js)

- [`useAnimatedTitle`](../../home/src/hooks/useAnimatedTitle.js#L3) Inputs: `motion`. Entry point: `export function useAnimatedTitle(motion) {`.
- [`useAnimatedTitle.useEffect callback`](../../home/src/hooks/useAnimatedTitle.js#L4) No declared inputs. Entry point: `useEffect(() => {`.
- [`useAnimatedTitle.useEffect callback.tick`](../../home/src/hooks/useAnimatedTitle.js#L11) No declared inputs. Entry point: `const tick = () => {`.
- [`useAnimatedTitle.useEffect callback.inline callback`](../../home/src/hooks/useAnimatedTitle.js#L24) No declared inputs. Entry point: `return () => {`.

## [home/src/hooks/useMediaQuery.js](../../home/src/hooks/useMediaQuery.js)

- [`useMediaQuery`](../../home/src/hooks/useMediaQuery.js#L3) Inputs: `query`. Entry point: `export function useMediaQuery(query) {`.
- [`useMediaQuery.useState callback`](../../home/src/hooks/useMediaQuery.js#L4) No declared inputs. Entry point: `const [matches, setMatches] = useState(() => window.matchMedia(query).matches)`.
- [`useMediaQuery.useEffect callback`](../../home/src/hooks/useMediaQuery.js#L5) No declared inputs. Entry point: `useEffect(() => {`.
- [`useMediaQuery.useEffect callback.update`](../../home/src/hooks/useMediaQuery.js#L7) No declared inputs. Entry point: `const update = () => setMatches(media.matches)`.
- [`useMediaQuery.useEffect callback.inline callback`](../../home/src/hooks/useMediaQuery.js#L10) No declared inputs. Entry point: `return () => media.removeEventListener('change', update)`.
- [`useMotionPreference`](../../home/src/hooks/useMediaQuery.js#L15). Reads whether the device allows motion. No declared inputs.

## [home/src/lib/audio/ballistics.ts](../../home/src/lib/audio/ballistics.ts)

- [`resolveBallistics`](../../home/src/lib/audio/ballistics.ts#L25) Inputs: `input`. Entry point: `export const resolveBallistics = (input: BallisticsInput = 'peak'): BallisticsOptions => {`.
- [`smoothingFactor`](../../home/src/lib/audio/ballistics.ts#L44) Inputs: `elapsedMs, timeConstantMs`. Entry point: `const smoothingFactor = (elapsedMs: number, timeConstantMs: number): number => {`.
- [`createBallistics`](../../home/src/lib/audio/ballistics.ts#L55) Inputs: `input`. Entry point: `export const createBallistics = (input?: BallisticsInput): Ballistics => {`.
- [`createBallistics.reset`](../../home/src/lib/audio/ballistics.ts#L62) No declared inputs. Entry point: `const reset = () => {`.
- [`createBallistics.step`](../../home/src/lib/audio/ballistics.ts#L69) Inputs: `inputDb, nowMs`. Entry point: `const step = (inputDb: number, nowMs: number): BallisticsState => {`.

## [home/src/lib/audio/bands.ts](../../home/src/lib/audio/bands.ts)

- [`logBandEdges`](../../home/src/lib/audio/bands.ts#L11) Inputs: `count, minHz, maxHz`. Entry point: `export const logBandEdges = (count: number, minHz: number, maxHz: number): Float32Array => {`.
- [`bandsFromSpectrum`](../../home/src/lib/audio/bands.ts#L29) Inputs: `spectrumDb, sampleRate, edges, out, { minDb = SPECTRUM_MIN_DB, maxDb = SPECTRUM_MAX_DB }`. Entry point: `export const bandsFromSpectrum = (`.
- [`resampleLevels`](../../home/src/lib/audio/bands.ts#L59) Inputs: `source, start, length, out`. Entry point: `export const resampleLevels = (`.

## [home/src/lib/audio/bar-levels.ts](../../home/src/lib/audio/bar-levels.ts)

- [`idleLevel`](../../home/src/lib/audio/bar-levels.ts#L42) Inputs: `idle, index, seconds`. Entry point: `const idleLevel = (idle: BarIdle, index: number, seconds: number) => {`.
- [`sweepLevel`](../../home/src/lib/audio/bar-levels.ts#L52) Inputs: `index, count, seconds`. Entry point: `const sweepLevel = (index: number, count: number, seconds: number) => {`.
- [`targetIndexFor`](../../home/src/lib/audio/bar-levels.ts#L58) Inputs: `index, count, half, mirrored`. Entry point: `const targetIndexFor = (index: number, count: number, half: number, mirrored: boolean) => {`.
- [`loudestOf`](../../home/src/lib/audio/bar-levels.ts#L65) Inputs: `values`. Entry point: `const loudestOf = (values: Float32Array) => {`.
- [`createBarLevels`](../../home/src/lib/audio/bar-levels.ts#L78) Inputs: `{ barCount, idle, loading, minLevel, mirrored, reducedMotion, }`. Entry point: `export const createBarLevels = ({`.
- [`createBarLevels.extraLevel`](../../home/src/lib/audio/bar-levels.ts#L93) Inputs: `index, seconds, quiet`. Entry point: `const extraLevel = (index: number, seconds: number, quiet: boolean) => {`.
- [`createBarLevels.readInput`](../../home/src/lib/audio/bar-levels.ts#L100) Inputs: `input`. Entry point: `const readInput = (input: ArrayLike<number> | null) => {`.
- [`createBarLevels.step`](../../home/src/lib/audio/bar-levels.ts#L108) Inputs: `nowMs, input`. Entry point: `const step = (nowMs: number, input: ArrayLike<number> | null) => {`.
- [`createBarLevels.settled`](../../home/src/lib/audio/bar-levels.ts#L138) No declared inputs. Entry point: `get settled() {`.

## [home/src/lib/audio/click.ts](../../home/src/lib/audio/click.ts)

- [`merge`](../../home/src/lib/audio/click.ts#L65) Inputs: `base, changes`. Entry point: `const merge = (base: ClickSoundParams, changes: ClickSoundChanges): ClickSoundParams => ({`.
- [`synthesize`](../../home/src/lib/audio/click.ts#L81) Inputs: `context, { lengthMs, noise, tone }`. Entry point: `const synthesize = (context: BaseAudioContext, { lengthMs, noise, tone }: ClickSoundParams) => {`.
- [`resumeContext`](../../home/src/lib/audio/click.ts#L101) Inputs: `context`. Entry point: `const resumeContext = async (context: AudioContext) => {`.
- [`clickSound`](../../home/src/lib/audio/click.ts#L110) Inputs: `params`. Entry point: `const clickSound = (params: ClickSoundParams): ClickSound => {`.
- [`clickSound.bufferFor`](../../home/src/lib/audio/click.ts#L115) Inputs: `context`. Entry point: `const bufferFor = (context: BaseAudioContext) => {`.
- [`clickSound.start`](../../home/src/lib/audio/click.ts#L125) Inputs: `context, { destination, when }`. Entry point: `const start = (context: AudioContext, { destination, when }: ClickPlayOptions) => {`.
- [`clickSound.start.source.addEventListener callback`](../../home/src/lib/audio/click.ts#L133) No declared inputs. Entry point: `source.addEventListener('ended', () => {`.
- [`clickSound.heldBack`](../../home/src/lib/audio/click.ts#L141) Inputs: `minIntervalMs`. Entry point: `const heldBack = (minIntervalMs = 0) => {`.
- [`clickSound.releaseWhenResumed`](../../home/src/lib/audio/click.ts#L151) Inputs: `context, resumed, source`. Entry point: `const releaseWhenResumed = async (`.
- [`clickSound.play`](../../home/src/lib/audio/click.ts#L163) Inputs: `options`. Entry point: `const play = (options: ClickPlayOptions = {}) => {`.
- [`clickSound.with`](../../home/src/lib/audio/click.ts#L193) Inputs: `changes`. Entry point: `with: (changes) => clickSound(merge(params, changes)),`.
- [`createClickSound`](../../home/src/lib/audio/click.ts#L198) Inputs: `changes`. Entry point: `export const createClickSound = (changes: ClickSoundChanges = {}): ClickSound =>`.

## [home/src/lib/audio/decibels.ts](../../home/src/lib/audio/decibels.ts)

- [`clamp`](../../home/src/lib/audio/decibels.ts#L12) Inputs: `value, min, max`. Entry point: `export const clamp = (value: number, min: number, max: number): number =>`.
- [`dbToGain`](../../home/src/lib/audio/decibels.ts#L16) Inputs: `db`. Entry point: `export const dbToGain = (db: number): number => {`.
- [`gainToDb`](../../home/src/lib/audio/decibels.ts#L24) Inputs: `gain`. Entry point: `export const gainToDb = (gain: number): number => {`.
- [`dbToLevel`](../../home/src/lib/audio/decibels.ts#L32) Inputs: `db, minDb, maxDb`. Entry point: `export const dbToLevel = (`.
- [`levelToDb`](../../home/src/lib/audio/decibels.ts#L44) Inputs: `level, minDb, maxDb`. Entry point: `export const levelToDb = (`.
- [`clampDb`](../../home/src/lib/audio/decibels.ts#L54) Inputs: `db, minDb, maxDb, options`. Entry point: `export const clampDb = (`.
- [`formatDb`](../../home/src/lib/audio/decibels.ts#L84) Inputs: `db, options`. Entry point: `export const formatDb = (db: number, options: FormatDbOptions = {}): string => {`.
- [`peakDb`](../../home/src/lib/audio/decibels.ts#L112) Inputs: `samples`. Entry point: `export const peakDb = (samples: Iterable<number>): number => {`.
- [`rmsDb`](../../home/src/lib/audio/decibels.ts#L124) Inputs: `samples`. Entry point: `export const rmsDb = (samples: Iterable<number>): number => {`.

## [home/src/lib/audio/frame-loop.ts](../../home/src/lib/audio/frame-loop.ts)

- [`hasListeners`](../../home/src/lib/audio/frame-loop.ts#L11) No declared inputs. Entry point: `const hasListeners = () => listeners.update.size + listeners.paint.size > 0`.
- [`reportError`](../../home/src/lib/audio/frame-loop.ts#L13) Inputs: `error`. Entry point: `const reportError = (error: unknown) => {`.
- [`reportError.queueMicrotask callback`](../../home/src/lib/audio/frame-loop.ts#L14) No declared inputs. Entry point: `queueMicrotask(() => {`.
- [`tick`](../../home/src/lib/audio/frame-loop.ts#L19) Inputs: `nowMs`. Entry point: `const tick = (nowMs: number) => {`.
- [`subscribeFrame`](../../home/src/lib/audio/frame-loop.ts#L42) Inputs: `listener, phase`. Entry point: `export const subscribeFrame = (`.
- [`subscribeFrame.inline callback`](../../home/src/lib/audio/frame-loop.ts#L50) No declared inputs. Entry point: `return () => {`.
- [`createFrameTask`](../../home/src/lib/audio/frame-loop.ts#L74) Inputs: `step`. Entry point: `export const createFrameTask = (step: FrameTaskStep): FrameTask => {`.
- [`createFrameTask.sleep`](../../home/src/lib/audio/frame-loop.ts#L78) No declared inputs. Entry point: `const sleep = () => {`.
- [`createFrameTask.run`](../../home/src/lib/audio/frame-loop.ts#L83) Inputs: `nowMs`. Entry point: `const run = (nowMs: number) => {`.
- [`createFrameTask.wake`](../../home/src/lib/audio/frame-loop.ts#L89) No declared inputs. Entry point: `const wake = () => {`.
- [`createFrameTask.stop`](../../home/src/lib/audio/frame-loop.ts#L98) No declared inputs. Entry point: `stop: () => {`.
- [`createPainterClock`](../../home/src/lib/audio/frame-loop.ts#L114) No declared inputs. Entry point: `export const createPainterClock = (): ((nowMs: number) => number) => {`.
- [`createPainterClock.inline callback`](../../home/src/lib/audio/frame-loop.ts#L117) Inputs: `nowMs`. Entry point: `return (nowMs) => {`.

## [home/src/lib/audio/frame-source.ts](../../home/src/lib/audio/frame-source.ts)

- [`createFrameEmitter`](../../home/src/lib/audio/frame-source.ts#L14) No declared inputs. Entry point: `export const createFrameEmitter = <T>(): FrameEmitter<T> => {`.
- [`createFrameEmitter.emit`](../../home/src/lib/audio/frame-source.ts#L19) Inputs: `frame`. Entry point: `emit: (frame) => {`.
- [`createFrameEmitter.latest`](../../home/src/lib/audio/frame-source.ts#L25) No declared inputs. Entry point: `get latest() {`.
- [`createFrameEmitter.subscribe`](../../home/src/lib/audio/frame-source.ts#L28) Inputs: `listener`. Entry point: `subscribe: (listener) => {`.
- [`createFrameEmitter.subscribe.inline callback`](../../home/src/lib/audio/frame-source.ts#L30) No declared inputs. Entry point: `return () => {`.
- [`createFrameRelay`](../../home/src/lib/audio/frame-source.ts#L46) No declared inputs. Entry point: `export const createFrameRelay = <T>(): FrameRelay<T> => {`.
- [`createFrameRelay.forward`](../../home/src/lib/audio/frame-source.ts#L51) Inputs: `frame`. Entry point: `const forward = (frame: T) => {`.
- [`createFrameRelay.attach`](../../home/src/lib/audio/frame-source.ts#L57) No declared inputs. Entry point: `const attach = () => {`.
- [`createFrameRelay.release`](../../home/src/lib/audio/frame-source.ts#L63) No declared inputs. Entry point: `const release = () => {`.
- [`createFrameRelay.setSource`](../../home/src/lib/audio/frame-source.ts#L69) Inputs: `next`. Entry point: `setSource: (next) => {`.
- [`createFrameRelay.subscribe`](../../home/src/lib/audio/frame-source.ts#L77) Inputs: `listener`. Entry point: `subscribe: (listener) => {`.
- [`createFrameRelay.subscribe.inline callback`](../../home/src/lib/audio/frame-source.ts#L80) No declared inputs. Entry point: `return () => {`.

## [home/src/lib/audio/history-playback.ts](../../home/src/lib/audio/history-playback.ts)

- [`createHistoryPlayback`](../../home/src/lib/audio/history-playback.ts#L10) No declared inputs. Entry point: `export const createHistoryPlayback = () => {`.
- [`createHistoryPlayback.clear`](../../home/src/lib/audio/history-playback.ts#L16) No declared inputs. Entry point: `const clear = () => {`.
- [`createHistoryPlayback.read`](../../home/src/lib/audio/history-playback.ts#L23) Inputs: `frame, nowMs`. Entry point: `const read = (frame: VisualFrame, nowMs: number): { frame: VisualFrame; progress: number } => {`.

## [home/src/lib/audio/history.ts](../../home/src/lib/audio/history.ts)

- [`appendHistory`](../../home/src/lib/audio/history.ts#L3) Inputs: `frame, level, nowMs, intervalMs`. Entry point: `export const appendHistory = (`.

## [home/src/lib/audio/taper.ts](../../home/src/lib/audio/taper.ts)

- [`linearTaper`](../../home/src/lib/audio/taper.ts#L9) Inputs: `min, max`. Entry point: `export const linearTaper = (min: number, max: number): Taper => ({`.
- [`linearTaper.toPosition`](../../home/src/lib/audio/taper.ts#L10) Inputs: `value`. Entry point: `toPosition: (value) => {`.
- [`linearTaper.toValue`](../../home/src/lib/audio/taper.ts#L16) Inputs: `position`. Entry point: `toValue: (position) => min + clamp(position, 0, 1) * (max - min),`.
- [`audioTaper`](../../home/src/lib/audio/taper.ts#L30) Inputs: `{ minDb = DEFAULT_MIN_DB, maxDb = DEFAULT_FADER_MAX_DB, unityPosition = DEFAULT_UNITY_POSITION, }`. Entry point: `export const audioTaper = ({`.
- [`audioTaper.toPosition`](../../home/src/lib/audio/taper.ts#L38) Inputs: `db`. Entry point: `const toPosition = (db: number): number => {`.
- [`audioTaper.toValue`](../../home/src/lib/audio/taper.ts#L53) Inputs: `position`. Entry point: `const toValue = (position: number): number => {`.
- [`logTaper`](../../home/src/lib/audio/taper.ts#L69) Inputs: `min, max`. Entry point: `export const logTaper = (min: number, max: number): Taper => {`.
- [`logTaper.toPosition`](../../home/src/lib/audio/taper.ts#L72) Inputs: `value`. Entry point: `toPosition: (value) => {`.
- [`logTaper.toValue`](../../home/src/lib/audio/taper.ts#L78) Inputs: `position`. Entry point: `toValue: (position) => min * Math.exp(clamp(position, 0, 1) * span),`.
- [`resolveTaper`](../../home/src/lib/audio/taper.ts#L85) Inputs: `taper, min, max`. Entry point: `export const resolveTaper = (taper: TaperInput, min: number, max: number): Taper => {`.

## [home/src/lib/audio/time.ts](../../home/src/lib/audio/time.ts)

- [`pad`](../../home/src/lib/audio/time.ts#L12) Inputs: `value`. Entry point: `const pad = (value: number): string => String(value).padStart(2, '0')`.
- [`formatTime`](../../home/src/lib/audio/time.ts#L15) Inputs: `seconds, options`. Entry point: `export const formatTime = (seconds: number, options: FormatTimeOptions = {}): string => {`.

## [home/src/lib/audio/wave-line.ts](../../home/src/lib/audio/wave-line.ts)

- [`triggerIndex`](../../home/src/lib/audio/wave-line.ts#L75) Inputs: `samples`. Entry point: `export const triggerIndex = (samples: ArrayLike<number>): number => {`.
- [`peakOf`](../../home/src/lib/audio/wave-line.ts#L87) Inputs: `values, count`. Entry point: `const peakOf = (values: ArrayLike<number>, count: number) => {`.
- [`fillScope`](../../home/src/lib/audio/wave-line.ts#L96) Inputs: `samples, out, count, gain`. Entry point: `const fillScope = (samples: ArrayLike<number>, out: Float32Array, count: number, gain: number) => {`.
- [`loadingPulse`](../../home/src/lib/audio/wave-line.ts#L110) Inputs: `position, seconds`. Entry point: `const loadingPulse = (position: number, seconds: number) => {`.
- [`createWaveLine`](../../home/src/lib/audio/wave-line.ts#L121) Inputs: `{ loading, mode, reducedMotion, sensitivity, }`. Entry point: `export const createWaveLine = ({`.
- [`createWaveLine.fillWave`](../../home/src/lib/audio/wave-line.ts#L146) Inputs: `frame, nowMs`. Entry point: `const fillWave = (frame: VisualFrame | null, nowMs: number) => {`.
- [`createWaveLine.fillTargets`](../../home/src/lib/audio/wave-line.ts#L161) Inputs: `nowMs, frame`. Entry point: `const fillTargets = (nowMs: number, frame: VisualFrame | null) => {`.
- [`createWaveLine.ease`](../../home/src/lib/audio/wave-line.ts#L180) Inputs: `elapsedMs`. Entry point: `const ease = (elapsedMs: number) => {`.
- [`createWaveLine.step`](../../home/src/lib/audio/wave-line.ts#L190) Inputs: `nowMs, frame, count`. Entry point: `const step = (nowMs: number, frame: VisualFrame | null, count: number) => {`.

## [home/src/lib/audio/zones.ts](../../home/src/lib/audio/zones.ts)

- [`zoneForDb`](../../home/src/lib/audio/zones.ts#L16) Inputs: `db, zones`. Entry point: `export const zoneForDb = (db: number, zones: MeterZone[] = DEFAULT_ZONES): MeterZoneName => {`.

## [home/src/lib/electric.ts](../../home/src/lib/electric.ts)

- [`fract`](../../home/src/lib/electric.ts#L25) Inputs: `value`. Entry point: `const fract = (value: number) => value - Math.floor(value)`.
- [`createRandom`](../../home/src/lib/electric.ts#L28) Inputs: `seed`. Entry point: `export const createRandom = (seed: number): (() => number) => {`.
- [`createRandom.inline callback`](../../home/src/lib/electric.ts#L30) No declared inputs. Entry point: `return () => {`.
- [`displace`](../../home/src/lib/electric.ts#L41) Inputs: `out, start, count, ends, random, roughness`. Entry point: `export const displace = (`.
- [`readElectricColors`](../../home/src/lib/electric.ts#L70) Inputs: `main, glow`. Entry point: `export const readElectricColors = (`.
- [`fitElectricCanvases`](../../home/src/lib/electric.ts#L93) Inputs: `main, glow`. Entry point: `export const fitElectricCanvases = (`.
- [`clearElectricCanvas`](../../home/src/lib/electric.ts#L108) Inputs: `context, size, ratio`. Entry point: `export const clearElectricCanvas = (`.
- [`createElectricSparks`](../../home/src/lib/electric.ts#L135) Inputs: `size`. Entry point: `export const createElectricSparks = (size: number): ElectricSparks => ({`.
- [`emitSpark`](../../home/src/lib/electric.ts#L154) Inputs: `sparks, { lifeMs, vx, vy, x, y }`. Entry point: `export const emitSpark = (sparks: ElectricSparks, { lifeMs, vx, vy, x, y }: SparkLaunch): void => {`.
- [`moveSparks`](../../home/src/lib/electric.ts#L166) Inputs: `sparks, seconds, gravity`. Entry point: `export const moveSparks = (sparks: ElectricSparks, seconds: number, gravity: number): void => {`.
- [`strokeSparks`](../../home/src/lib/electric.ts#L184) Inputs: `context, sparks, lineWidth, trailSeconds`. Entry point: `export const strokeSparks = (`.

## [home/src/lib/shuffle.js](../../home/src/lib/shuffle.js)

- [`shuffleOrder`](../../home/src/lib/shuffle.js#L1) Inputs: `length, random`. Entry point: `export function shuffleOrder(length, random = Math.random) {`.
- [`shuffleOrder.Array.from callback`](../../home/src/lib/shuffle.js#L2) Inputs: `_, i`. Entry point: `const result = Array.from({ length }, (_, i) => i)`.

## [home/src/lib/utils.ts](../../home/src/lib/utils.ts)

- [`cn`](../../home/src/lib/utils.ts#L3) Inputs: `inputs`. Entry point: `export function cn(...inputs: ClassValue[]) {`.

## [home/src/radio-engine.js](../../home/src/radio-engine.js)

Owns the one audio element, playback order, browser handoff, and pause/resume rules.

- [`RadioEngine.constructor`](../../home/src/radio-engine.js#L6) Inputs: `audio, tracks, publish, claim, random`. Entry point: `constructor(audio, tracks, publish, claim = () => {}, random = Math.random) {`.
- [`RadioEngine.constructor.inline callback`](../../home/src/radio-engine.js#L6) No declared inputs. Entry point: `constructor(audio, tracks, publish, claim = () => {}, random = Math.random) {`.
- [`RadioEngine.constructor.play`](../../home/src/radio-engine.js#L24) No declared inputs. Entry point: `play: () => {`.
- [`RadioEngine.constructor.playing`](../../home/src/radio-engine.js#L33) No declared inputs. Entry point: `playing: () => {`.
- [`RadioEngine.constructor.pause`](../../home/src/radio-engine.js#L43) No declared inputs. Entry point: `pause: () => {`.
- [`RadioEngine.constructor.ended`](../../home/src/radio-engine.js#L50) No declared inputs. Entry point: `ended: () => {`.
- [`RadioEngine.constructor.error`](../../home/src/radio-engine.js#L53) No declared inputs. Entry point: `error: () => {`.
- [`RadioEngine.constructor.loadedmetadata`](../../home/src/radio-engine.js#L58) No declared inputs. Entry point: `loadedmetadata: () => this.emit(),`.
- [`RadioEngine.constructor.durationchange`](../../home/src/radio-engine.js#L59) No declared inputs. Entry point: `durationchange: () => this.emit(),`.
- [`RadioEngine.constructor.timeupdate`](../../home/src/radio-engine.js#L60) No declared inputs. Entry point: `timeupdate: () => this.emit(),`.
- [`RadioEngine.constructor.volumechange`](../../home/src/radio-engine.js#L61) No declared inputs. Entry point: `volumechange: () => this.emit(),`.
- [`RadioEngine.constructor.Object.entries(this.events).forEach callback`](../../home/src/radio-engine.js#L63) Inputs: `[event, handler]`. Entry point: `Object.entries(this.events).forEach(([event, handler]) =>`.
- [`RadioEngine.track`](../../home/src/radio-engine.js#L68) No declared inputs. Entry point: `get track() {`.
- [`RadioEngine.duration`](../../home/src/radio-engine.js#L71) No declared inputs. Entry point: `get duration() {`.
- [`RadioEngine.snapshot`](../../home/src/radio-engine.js#L78) No declared inputs. Entry point: `get snapshot() {`.
- [`RadioEngine.emit`](../../home/src/radio-engine.js#L91) No declared inputs. Entry point: `emit() {`.
- [`RadioEngine.start`](../../home/src/radio-engine.js#L95) No declared inputs. Entry point: `start() {`.
- [`RadioEngine.play`](../../home/src/radio-engine.js#L99) Inputs: `allowRetry`. Entry point: `play(allowRetry = false) {`.
- [`RadioEngine.play.Promise.resolve(result) .then callback`](../../home/src/radio-engine.js#L115) No declared inputs. Entry point: `.then(() => {`.
- [`RadioEngine.play.Promise.resolve(result) .then(() => { if (this.disposed || !this.desired) this.audio.pause() if (generation !== this.generation || this.disposed) return this.pending = false this.status = this.audio.paused ? 'paused' : 'playing' this.emit() }) .catch callback`](../../home/src/radio-engine.js#L122) Inputs: `error`. Entry point: `.catch((error) => {`.
- [`RadioEngine.pause`](../../home/src/radio-engine.js#L136) No declared inputs. Entry point: `pause() {`.
- [`RadioEngine.suspendForClip`](../../home/src/radio-engine.js#L148). Pauses audio and remembers whether the track was playing. No declared inputs.
- [`RadioEngine.resumeAfterClip`](../../home/src/radio-engine.js#L155). Resumes only if the clip interrupted playing audio and the handoff still belongs to this tab. No declared inputs.
- [`RadioEngine.toggle`](../../home/src/radio-engine.js#L161) No declared inputs. Entry point: `toggle() {`.
- [`RadioEngine.retryOnGesture`](../../home/src/radio-engine.js#L164). Retries browser-blocked playback after a user gesture when appropriate. No declared inputs.
- [`RadioEngine.load`](../../home/src/radio-engine.js#L168) Inputs: `continuePlaying, allowRetry`. Entry point: `load(continuePlaying, allowRetry = false) {`.
- [`RadioEngine.move`](../../home/src/radio-engine.js#L176) Inputs: `step, ended`. Entry point: `move(step, ended = false) {`.
- [`RadioEngine.shuffle`](../../home/src/radio-engine.js#L186) No declared inputs. Entry point: `shuffle() {`.
- [`RadioEngine.seek`](../../home/src/radio-engine.js#L195) Inputs: `seconds`. Entry point: `seek(seconds) {`.
- [`RadioEngine.setVolume`](../../home/src/radio-engine.js#L205) Inputs: `value`. Entry point: `setVolume(value) {`.
- [`RadioEngine.toggleMute`](../../home/src/radio-engine.js#L210) No declared inputs. Entry point: `toggleMute() {`.
- [`RadioEngine.dispose`](../../home/src/radio-engine.js#L215). Releases the radio engine and removes its listeners. No declared inputs.
- [`RadioEngine.dispose.Object.entries(this.events).forEach callback`](../../home/src/radio-engine.js#L218) Inputs: `[event, handler]`. Entry point: `Object.entries(this.events).forEach(([event, handler]) =>`.
