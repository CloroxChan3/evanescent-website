import { test } from 'node:test'
import assert from 'node:assert/strict'
import { spectrumBarCount, measureSpectrum } from '../src/features/radio/spectrum.js'

test('spectrum density follows slot width within drawing limits', () => {
  assert.equal(spectrumBarCount(60), 8)
  assert.equal(spectrumBarCount(480), 48)
  assert.equal(spectrumBarCount(1200), 96)
})

test('spectrum is silent at zero and responsive to frequency peaks', () => {
  const bins = new Uint8Array(128),
    bands = new Float32Array(64)
  measureSpectrum(bins, bands)
  assert.ok(bands.every((v) => v === 0))
  bins[5] = 255
  measureSpectrum(bins, bands)
  assert.ok(bands.some((v) => v > 0.5))
  assert.ok(bands.every((v) => Number.isFinite(v) && v >= 0 && v <= 1))
})
