export function sampleWaveEnergy(levels, seconds, step) {
  if (!levels?.length || !Number.isFinite(seconds) || seconds < 0 || step <= 0) return 0
  const offset = seconds / step
  const index = Math.floor(offset)
  if (index >= levels.length) return 0
  const current = levels[index]
  const next = levels[index + 1] ?? 0
  return (current + (next - current) * (offset - index)) / 100
}
