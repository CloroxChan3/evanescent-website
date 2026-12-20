import { test } from 'node:test'
import assert from 'node:assert/strict'
import { tracks } from '../src/features/radio/tracks.js'
import { waveEnergy, waveStep } from '../src/features/radio/wave-energy-data.js'
import { sampleWaveEnergy } from '../src/features/radio/wave-energy.js'

test('the background follows playback position and interpolates gently', () => {
  assert.equal(sampleWaveEnergy([0, 100, 0], 0.5, 1), 0.5)
  assert.equal(sampleWaveEnergy([0, 100, 0], 1, 1), 1)
  assert.equal(sampleWaveEnergy([0, 100, 0], 2.5, 1), 0)
  assert.equal(sampleWaveEnergy([100], 1, 1), 0)
  assert.equal(sampleWaveEnergy(undefined, 1, 1), 0)
  assert.equal(sampleWaveEnergy([100], -1, 1), 0)
})

test('each shipped track has bounded, nonconstant measured energy for its duration', () => {
  for (const [, , stem, duration] of tracks) {
    const levels = waveEnergy[stem]
    assert.ok(Math.abs(levels.length * waveStep - duration) < 0.25, stem)
    assert.ok(levels.every((sample) => Number.isInteger(sample) && sample >= 0 && sample <= 100))
    assert.ok(new Set(levels).size > 20)
  }
})
