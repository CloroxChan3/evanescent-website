# Evanescent homepage

A static React + Vite site deployed to evanescent.cool. Tailwind and the MIT-licensed shadcn/ui primitives provide the UI; the radio uses one native audio element.

## Development

- `npm ci` (Node 22.12+)
- `npm run dev`
- `npm test` verifies playback state, cross-tab handoff, clip suspension and randomized selection.
- `npm run format` / `npm run format:check` apply or verify the source formatter.
- `npm run build` creates the production site.
- `npm run preview` serves the production build locally.

## Structure

- `src/App.jsx`: page layout and motion preference.
- `src/components/`: header, sections, background, and shadcn/ui primitives.
- `src/features/clips/`: clip catalog, selection, and embed lifecycle.
- `src/features/radio/`: track catalog and playback integration.
- `src/radio-engine.js`: single-audio-element state machine.
- `src/SpectrumVisualizer.jsx`: Audiocn electric bar visualizer connected to the audio analyser.
- `src/hooks/`: title animation, reduced-motion preferences, and Audiocn playback hooks.
- `src/site.css`: theme, layout and responsive styles.
- `scripts/`: shared shadcn component and stylesheet generation for Evanescent Media.
- `public/`: public files served as-is. Add approved thumbnails, favicon, avatar and audio locally; they aren’t bundled in this public repo.

Six unique clips are drawn from a shuffled rotation once per page load. A browser-local queue consumes the entire catalog before reshuffling, avoiding repeats across consecutive visits. If storage is unavailable, each visit draws a fresh random selection. The radio attempts sound-on autoplay at 20%, respects browser autoplay policy and user pause, and resumes the same track after a clip is closed if it was playing beforehand. A single player owns playback and coordinates handoff across tabs. The OS reduced-motion preference disables the opening waves and animated title and selects a still profile image.

## Deployment

Build, copy the hashed assets and new public files to the homepage document root, then atomically replace the HTML after backing up the previous release. Verify the live page, thumbnails, and player. The screenshot host is a separate application and must not be overwritten.

shadcn/ui source: https://github.com/shadcn-ui/ui (MIT).

## shadcn/ui registry

The UI primitives are sourced from the official New York Radix registry:
https://ui.shadcn.com/r/styles/new-york-v4/. The implementation keeps the
registry component APIs, with local import aliases and the accessible name
passed to each Slider thumb. Theme colors and radius are semantic CSS tokens.
The animated waves, media artwork and spectrum drawing remain site-specific.

The screenshot host generates server-renderable Button, Card, Input, Label,
Badge and Alert attributes directly from these same React components with
`renderToStaticMarkup`. No React hydration or third-party JS is required on
authenticated pages. Rebuild the generated UI assets with:

```sh
npm exec vite build -- --ssr scripts/media-components.jsx --outDir .component-build
node .component-build/media-components.js ../app/host/ui/components.json
npm exec vite build -- --config scripts/media-css.config.js
cp .media-css/shadcn.css ../app/static/shadcn.css
```

### Audiocn mini player

The floating transport, track metadata, seeking, time, volume and electric
visualizer use the original [Audiocn registry](https://audiocn.dev/).
Audiocn controls the same RadioEngine used for autoplay, tab handoff and pausing around clips. It doesn’t create a second player. The visualizer receives the existing analyser's
frequency bands; on browsers without safe Web Audio routing, it uses
ambient levels. Track catalog durations in seconds are measured from the non-fragmented audio files. Keep the catalogue and audio files in sync; do not replace the measured durations with unverified browser metadata. Audiocn's MIT notice is in AUDIOCN-LICENSE.md.

## Audio-reactive background

The homepage uses [React Bits Aurora](https://reactbits.dev/backgrounds/aurora) for the blue ribbons.
It keeps flowing with the music off. While a track plays, its measured bass lifts and brightens the
ribbons without changing playback or starting a second audio graph. Muting or pausing removes the bass
pulse, not the flow. Browsers without WebGL2 and devices set to reduced motion get the still gradient.

The vendored component is from [React Bits revision 957dd1c](https://github.com/DavidHDev/react-bits/tree/957dd1c336252fd04179a8b912cb6ddb2b8fd17b/src/content/Backgrounds/Aurora).
The upstream [license notice](public/react-bits-license.txt) ships with the site. When tracks change,
run `python3 scripts/build-wave-energy.py` with FFmpeg, then `npm test`.

The original profile GIF still loops. Reduced motion uses the still portrait instead.
