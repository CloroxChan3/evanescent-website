import { test } from 'node:test'
import assert from 'node:assert/strict'
import { clips, clipUrls } from '../src/features/clips/catalog.js'
import { rotateClips, selectFeaturedClips } from '../src/features/clips/rotation.js'

test('clip catalog contains 32 unique IDs and exact Medal URLs', () => {
  assert.equal(clips.length, 32)
  assert.equal(new Set(clips.map((clip) => clip.id)).size, clips.length)
  for (const clip of clips) {
    const { url, embedUrl } = clipUrls(clip)
    assert.equal(new URL(url).pathname, '/games/' + clip.slug + '/clips/' + clip.id)
    assert.equal(new URL(embedUrl).pathname, '/games/' + clip.slug + '/clip/' + clip.id)
    assert.equal(new URL(url).searchParams.get('invite'), clip.invite ?? null)
  }
})

test('six unique clips are selected without mutating the catalog', () => {
  const ids = clips.map((clip) => clip.id)
  const first = selectFeaturedClips(() => 0.1).map((clip) => clip.id)
  const second = selectFeaturedClips(() => 0.9).map((clip) => clip.id)
  assert.equal(first.length, 6)
  assert.equal(new Set(first).size, 6)
  assert.notDeepEqual(first, second)
  assert.deepEqual(
    clips.map((clip) => clip.id),
    ids,
  )
})

test('rotation covers every clip before recycling and never repeats consecutive visits', () => {
  let rotation
  const firstCycle = []
  for (let visit = 0; visit < 100; visit++) {
    const previous = rotation
    rotation = rotateClips(previous)
    assert.equal(rotation.lastVisit.length, 6)
    assert.equal(new Set(rotation.lastVisit).size, 6)
    assert.ok(rotation.lastVisit.every((id) => !previous?.lastVisit.includes(id)))
    firstCycle.push(...rotation.lastVisit)
  }
  assert.equal(new Set(firstCycle.slice(0, 32)).size, 32)
})

test('storage persists a rotation across page loads', () => {
  const values = new Map()
  const storage = {
    getItem: (key) => values.get(key),
    setItem: (key, value) => values.set(key, value),
  }
  const visits = Array.from({ length: 6 }, () => selectFeaturedClips(Math.random, storage))
  assert.equal(new Set(visits.flat().map((clip) => clip.id)).size, 32)
  for (let index = 1; index < visits.length; index++) {
    assert.ok(visits[index].every((clip) => !visits[index - 1].includes(clip)))
  }
})

test('rotation recovers from corrupt or unavailable browser storage', () => {
  for (const storage of [
    { getItem: () => '{', setItem: () => {} },
    { getItem: () => '{"remaining":["unknown",null],"lastVisit":null}', setItem: () => {} },
    {
      getItem: () => {
        throw new Error('denied')
      },
      setItem: () => {
        throw new Error('denied')
      },
    },
  ]) {
    assert.equal(new Set(selectFeaturedClips(Math.random, storage)).size, 6)
  }
})
