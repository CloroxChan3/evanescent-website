import { clips, FEATURED_CLIP_COUNT } from './catalog.js'
import { shuffleOrder } from '../../lib/shuffle.js'

const STORAGE_KEY = 'evanescent-clip-rotation-v1'
const clipById = new Map(clips.map((clip) => [clip.id, clip]))
const allIds = [...clipById.keys()]

function validIds(value) {
  return Array.isArray(value) ? [...new Set(value.filter((id) => clipById.has(id)))] : []
}

export function rotateClips(previous, random = Math.random) {
  const remaining = validIds(previous?.remaining)
  const lastVisit = new Set(validIds(previous?.lastVisit))
  const selected = remaining.splice(0, FEATURED_CLIP_COUNT)

  if (selected.length < FEATURED_CLIP_COUNT) {
    // Reshuffle only after exhausting the current deck. Defer recent clips
    // to the end of the new deck so the boundary never repeats a clip.
    const recent = new Set([...lastVisit, ...selected])
    const shuffled = shuffleOrder(allIds.length, random).map((index) => allIds[index])
    remaining.push(
      ...shuffled.filter((id) => !recent.has(id)),
      ...shuffled.filter((id) => recent.has(id)),
    )
    selected.push(...remaining.splice(0, FEATURED_CLIP_COUNT - selected.length))
  }

  return { remaining, lastVisit: selected }
}

export function selectFeaturedClips(random = Math.random, storage) {
  let previous
  try {
    storage ??= globalThis.localStorage
    previous = JSON.parse(storage?.getItem(STORAGE_KEY) ?? 'null')
  } catch {
    // Storage can be disabled in private or restricted browsing.
  }

  const rotation = rotateClips(previous, random)
  try {
    storage?.setItem(STORAGE_KEY, JSON.stringify(rotation))
  } catch {
    // Selection still works without persistence.
  }
  return rotation.lastVisit.map((id) => clipById.get(id))
}
