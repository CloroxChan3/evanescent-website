import { test } from 'node:test'
import assert from 'node:assert/strict'
import { RadioEngine } from '../src/radio-engine.js'

class AudioStub extends EventTarget {
  constructor() {
    super()
    this.paused = true
    this.ended = false
    this.currentTime = 0
    this.duration = 240
    this.volume = 1
    this.muted = false
    this.playCalls = 0
    this.src = ''
    this.delayPlay = false
  }
  fire(event) {
    this.dispatchEvent(new Event(event))
  }
  play() {
    this.playCalls++
    if (this.fail)
      return Promise.reject(Object.assign(new Error('blocked'), { name: 'NotAllowedError' }))
    if (this.delayPlay)
      return new Promise((resolve) => {
        this.finishPlay = () => {
          this.paused = false
          this.fire('play')
          this.fire('playing')
          resolve()
        }
      })
    this.paused = false
    this.ended = false
    this.fire('play')
    this.fire('playing')
    return Promise.resolve()
  }
  pause() {
    const active = !this.paused
    this.paused = true
    if (active) this.fire('pause')
  }
  load() {
    this.currentTime = 0
    this.ended = false
    this.paused = true
    this.fire('loadedmetadata')
  }
  removeAttribute() {
    this.src = ''
  }
  end() {
    this.ended = true
    this.paused = true
    this.fire('ended')
  }
}
const tracks = [
  ['a', 'a', 'a'],
  ['b', 'b', 'b'],
  ['c', 'c', 'c'],
  ['d', 'd', 'd'],
]
const settle = () => new Promise((resolve) => setImmediate(resolve))
function create(claim) {
  const a = new AudioStub()
  let snapshot
  const r = new RadioEngine(
    a,
    tracks,
    (s) => (snapshot = s),
    claim,
    () => 0.6,
  )
  return {
    a,
    r,
    get state() {
      return snapshot
    },
  }
}
test('single element, default 20% volume, autoplay, pause and resume', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  assert.equal(a.volume, 0.2)
  assert.equal(a.paused, false)
  assert.equal(r.status, 'playing')
  r.pause()
  assert.equal(a.paused, true)
  r.retryOnGesture()
  assert.equal(a.playCalls, 1)
  r.play()
  await settle()
  assert.equal(a.paused, false)
})
test('manual pause cancels a pending play promise and late play event', async () => {
  const { a, r } = create()
  a.delayPlay = true
  r.start()
  r.pause()
  a.finishPlay()
  await settle()
  assert.equal(r.status, 'paused')
  assert.equal(a.paused, true)
  assert.equal(r.desired, false)
})
test('blocked autoplay only retries once then respects pause', async () => {
  const { a, r } = create()
  a.fail = true
  r.start()
  await settle()
  assert.equal(r.retry, true)
  a.fail = false
  r.retryOnGesture()
  await settle()
  assert.equal(r.status, 'playing')
  r.pause()
  r.retryOnGesture()
  assert.equal(a.playCalls, 2)
  assert.equal(a.paused, true)
})
test('next and shuffle never resume paused playback, retain same audio element', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  r.pause()
  const previous = a.src
  r.move(1)
  assert.notEqual(a.src, previous)
  assert.equal(a.paused, true)
  r.shuffle()
  assert.equal(a.paused, true)
  r.play()
  await settle()
  r.move(1)
  await settle()
  assert.equal(a.paused, false)
  assert.equal(r.audio, a)
})
test('completed track advances automatically and manual pause blocks stale ended event', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  const previous = a.src
  a.end()
  await settle()
  assert.notEqual(a.src, previous)
  assert.equal(a.paused, false)
  r.pause()
  const stopped = a.src
  a.end()
  assert.equal(a.src, stopped)
})
test('rapid track changes cannot reactivate after explicit pause', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  a.delayPlay = true
  r.move(1)
  const finish1 = a.finishPlay
  r.move(1)
  const finish2 = a.finishPlay
  r.pause()
  finish1()
  finish2()
  await settle()
  assert.equal(a.paused, true)
  assert.equal(r.status, 'paused')
})
test('two coordinated engines hand off sound without overlap', async () => {
  let x, y
  x = create(() => y?.r.pause())
  y = create(() => x.r.pause())
  x.r.start()
  await settle()
  y.r.start()
  await settle()
  assert.equal(x.a.paused, true)
  assert.equal(y.a.paused, false)
  x.r.play()
  await settle()
  assert.equal(x.a.paused, false)
  assert.equal(y.a.paused, true)
})
test('volume, mute and seek work without starting a paused track', () => {
  const { a, r } = create()
  r.setVolume(0.3)
  r.toggleMute()
  assert.equal(a.muted, true)
  r.setVolume(0.5)
  assert.equal(a.muted, false)
  r.seek(25)
  assert.equal(a.currentTime, 25)
  assert.equal(a.paused, true)
})
test('clip suspension resumes the same song at the same position', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  r.seek(37)
  const source = a.src
  r.suspendForClip()
  r.suspendForClip()
  assert.equal(a.paused, true)
  r.resumeAfterClip()
  await settle()
  assert.equal(a.paused, false)
  assert.equal(a.src, source)
  assert.equal(a.currentTime, 37)
  r.resumeAfterClip()
  assert.equal(a.playCalls, 2)
})
test('closing a clip never restarts manually paused music', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  r.pause()
  r.suspendForClip()
  r.resumeAfterClip()
  await settle()
  assert.equal(a.paused, true)
  assert.equal(a.playCalls, 1)
})
test('another tab claiming sound while clip is open cancels resume', async () => {
  const { a, r } = create()
  r.start()
  await settle()
  r.suspendForClip()
  r.pause()
  r.resumeAfterClip()
  await settle()
  assert.equal(a.paused, true)
})
test('clip dismiss can recover autoplay blocked on initial visit', async () => {
  const { a, r } = create()
  a.fail = true
  r.start()
  await settle()
  r.suspendForClip()
  a.fail = false
  r.resumeAfterClip()
  await settle()
  assert.equal(a.paused, false)
})

test('verified track duration takes priority over incorrect mobile metadata', () => {
  const a = new AudioStub()
  const catalog = [['verified', 'artist', 'verified-v2', 306.986009]]
  const r = new RadioEngine(
    a,
    catalog,
    () => {},
    undefined,
    () => 0,
  )
  r.start()
  for (const incorrect of [0, 10, Infinity, 900]) {
    a.duration = incorrect
    a.fire('durationchange')
    assert.equal(r.snapshot.duration, 306.986009)
  }
  r.seek(999)
  assert.equal(a.currentTime, 306.986009)
  r.dispose()
})

test('verified durations switch with the track instead of stale browser metadata', () => {
  const a = new AudioStub()
  const catalog = [
    ['first', 'artist', 'first-v2', 240],
    ['second', 'artist', 'second-v2', 310],
  ]
  const r = new RadioEngine(
    a,
    catalog,
    () => {},
    undefined,
    () => 0.9,
  )
  r.start()
  const first = r.snapshot.duration
  r.move(1)
  assert.notEqual(r.snapshot.duration, first)
  assert.equal(r.snapshot.duration, r.track[3])
  assert.equal(r.snapshot.time, 0)
  r.dispose()
})
