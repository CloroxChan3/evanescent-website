import { Disc3, Pause, Play, Shuffle, SkipBack, SkipForward, Volume2, VolumeX } from 'lucide-react'
import { Button } from './components/ui/button'
import { Card } from './components/ui/card'
import {
  AudioPlayer,
  AudioPlayerControls,
  AudioPlayerDescription,
  AudioPlayerNext,
  AudioPlayerPlay,
  AudioPlayerPrevious,
  AudioPlayerSeek,
  AudioPlayerTime,
  AudioPlayerTitle,
  AudioPlayerVolume,
} from './components/ui/audio-player'
import { VolumeControlMute, VolumeControlSlider } from './components/ui/volume-control'
import { useRadio } from './features/radio/useRadio'
import { useAudioController } from './features/radio/useAudioController'
import { formatTime } from './lib/audio/time'
import SpectrumVisualizer from './SpectrumVisualizer'
import { useWaveEnergy } from './features/radio/useWaveEnergy'

export default function Radio({ motion, sky }) {
  const radio = useRadio(motion)
  const { audio, dock, graph, state, mobile, invoke } = radio
  const player = useAudioController(radio)
  const [title, artist, stem] = state.track
  useWaveEnergy(
    audio,
    sky,
    stem,
    motion && state.status === 'playing' && !state.muted && state.volume > 0,
  )

  return (
    <aside ref={dock} className="mini-dock" aria-label="City pop mini player">
      <Card className="mini-wrap">
        <AudioPlayer
          player={player}
          className="mini-player"
          aria-label="City pop radio"
          onPrevious={() => invoke((engine) => engine?.move(-1))}
          onNext={() => invoke((engine) => engine?.move(1))}
        >
          <audio ref={audio} preload="metadata" playsInline />
          <div className="mini-controls">
            <div className="mini-main">
              <div className="song">
                <span className="record">
                  <Disc3 size={25} />
                </span>
                <div>
                  <span className="mini-label">
                    <i className={state.status === 'playing' ? 'on' : ''} /> City pop radio
                  </span>
                  <AudioPlayerTitle className="mini-song-title">{title}</AudioPlayerTitle>
                  <AudioPlayerDescription>{artist}</AudioPlayerDescription>
                </div>
              </div>
              <div className="mini-wave spectrum-visualizer" aria-hidden="true">
                <SpectrumVisualizer
                  graph={graph}
                  playing={state.status === 'playing'}
                  motion={motion}
                  mobile={mobile}
                />
              </div>
              <AudioPlayerControls className="transport">
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  className="icon-btn shuffle"
                  aria-label="Reshuffle playlist"
                  onClick={() => invoke((engine) => engine?.shuffle())}
                >
                  <Shuffle size={16} />
                </Button>
                <AudioPlayerPrevious className="icon-btn" aria-label="Previous track">
                  <SkipBack fill="currentColor" size={15} />
                </AudioPlayerPrevious>
                <AudioPlayerPlay className="play-btn mini-play">
                  {({ playing }) =>
                    playing ? (
                      <Pause size={18} fill="currentColor" />
                    ) : (
                      <Play size={18} fill="currentColor" />
                    )
                  }
                </AudioPlayerPlay>
                <AudioPlayerNext className="icon-btn" aria-label="Next track">
                  <SkipForward fill="currentColor" size={15} />
                </AudioPlayerNext>
              </AudioPlayerControls>
            </div>
            <div className="mini-timeline">
              <AudioPlayerTime data-media-time />
              <AudioPlayerSeek className="mini-slider" />
              <AudioPlayerTime
                type="duration"
                format={(seconds) => formatTime(Math.round(seconds))}
                data-media-time
              />
              <AudioPlayerVolume className="mini-volume" curve="linear" step={0.01}>
                <VolumeControlMute className="mini-mute">
                  {state.muted || !state.volume ? <VolumeX size={16} /> : <Volume2 size={16} />}
                </VolumeControlMute>
                <VolumeControlSlider className="mini-volume-slider" />
              </AudioPlayerVolume>
            </div>
            {!player.playing && state.hint && (
              <p className="mini-note" role="status">
                {state.hint}
              </p>
            )}
          </div>
        </AudioPlayer>
      </Card>
    </aside>
  )
}
