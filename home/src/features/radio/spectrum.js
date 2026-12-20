// Keep the meter filled across its available width without drawing more
// filaments than can be resolved on screen.
export function spectrumBarCount(width) {
  return Math.max(8, Math.min(96, Math.ceil(width / 10)))
}

// Log-spaced bands leave enough room for bass transients and bright detail.
// Blend peak and mean energy to preserve motion without amplifying silence.
export function measureSpectrum(bins, bands) {
  const limit = Math.max(1, Math.floor(bins.length * 0.8))
  for (let i = 0; i < bands.length; i++) {
    const start = Math.floor((i / bands.length) ** 1.7 * limit)
    const end = Math.max(start + 1, Math.floor(((i + 1) / bands.length) ** 1.7 * limit))
    let sum = 0
    let peak = 0
    for (let j = start; j < end; j++) {
      sum += bins[j]
      peak = Math.max(peak, bins[j])
    }
    const level = ((0.65 * sum) / (end - start) + 0.35 * peak) / 255
    bands[i] = Math.min(1, level ** 0.58)
  }
}
