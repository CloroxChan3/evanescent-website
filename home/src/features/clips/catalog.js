// This checkout uses canonical Medal links without private invite parameters.
export const clips = [
  {
    title: "It's THE SAME GAME",
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'lCksS8sYxK9QfPIoq',
  },
  {
    title: 'Elden Ball',
    game: 'Elden Ring',
    slug: 'elden-ring',
    id: '12RcVY-O6-K0jk',
  },
  {
    title: 'Where Is HE GOING',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'nJc6d2NysgjY-QP4Q',
  },
  {
    title: 'OH YEAHH',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'iP3v2hme3IHFOTdjg',
  },
  {
    title: 'WHAT DOES THAT MEAN',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'mICkQPazIB1paGWPz',
  },
  {
    title: 'Damn her shoulders are polished too',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'jWcwDybu1KZlBEj0L',
  },
  {
    title: 'Fishhooks',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'iBKO4f5qeYAfDShF8',
  },
  {
    title: 'THE DOG',
    game: "Burglin' Gnomes",
    slug: 'burglin-gnomes',
    id: 'mYK5UtWC9eZ5wekFg',
  },
  {
    title: 'Kyle PTSD',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'mBEpaMlFvzG3w6n9y',
  },
  {
    title: 'Bell gets tossed around',
    game: 'PEAK',
    slug: 'peak',
    id: 'lCM0DLmsBeauyLTRU',
  },
  {
    title: "Bro everyone's going for dunks",
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'lCkOYzP6ly74uLpDz',
  },
  {
    title: 'god damn it',
    game: 'BlueStacks',
    slug: 'bluestacks',
    id: 'lp9NHYKzOx3CpmmAp',
  },
  {
    title: 'someone HELP ME',
    game: 'PEAK',
    slug: 'peak',
    id: 'kBJxb2EXQcJIZwn72',
  },
  {
    title: 'ARE YOU SERIOUS',
    game: 'PEAK',
    slug: 'peak',
    id: 'kAVEU43nIPr_ptLmj',
  },
  {
    title: "I WASN'T PAYING ATTENTION",
    game: 'PEAK',
    slug: 'peak',
    id: 'kASUofEaC0P9IPkAP',
  },
  {
    title: 'GIVE ME MY IRON',
    game: 'Minecraft',
    slug: 'minecraft',
    id: 'k6u0BOgaP0NZNvlEF',
  },
  {
    title: 'YAY',
    game: 'Roblox',
    slug: 'roblox',
    id: 'jYdPOD3nZqpOu10NX',
  },
  {
    title: 'WHY U WATCH SEX SCENE',
    game: 'Screen Recording',
    slug: 'screen-capture',
    id: 'jS6jsQyN6rw8MedZv',
  },
  {
    title: 'killed justus, became mimic',
    game: 'Lethal Company',
    slug: 'lethal-company',
    id: 'jLSHbAmyoZU20ACbN',
  },
  {
    title: 'absolute chaos',
    game: 'Roblox',
    slug: 'roblox',
    id: 'jKZ8uKYeoTBYo4GZ9',
  },
  {
    title: 'DANCING',
    game: 'Roblox',
    slug: 'roblox',
    id: 'juukRWViqjg8C1Fp2',
  },
  {
    title: 'YOU LED ME TO IT',
    game: 'Roblox',
    slug: 'roblox',
    id: 'jufvkGDTsQYFTVnSb',
  },
  {
    title: 'DANCING PART 2',
    game: 'Roblox',
    slug: 'roblox',
    id: 'jueE9s9gx5lWo4RE1',
  },
  {
    title: 'Angie SCREAM',
    game: 'Panicore',
    slug: 'panicore',
    id: 'jmhcJM2bvGzSrOC_D',
  },
  {
    title: 'PURE CHAOS',
    game: 'Lethal Company',
    slug: 'lethal-company',
    id: 'iyxl7aSsjlJ9lT2ss',
  },
  {
    title: 'voice of an angel </3',
    game: 'Roblox',
    slug: 'roblox',
    id: 'ixHcPYL6W-68HA9Hb',
  },
  {
    title: 'NOO SONIC',
    game: 'Roblox',
    slug: 'roblox',
    id: 'ixGIRjlh0MXJ40b3W',
  },
  {
    title: 'got em',
    game: 'Roblox',
    slug: 'roblox',
    id: 'ixGcPtCEA-ju8new8',
  },
  {
    title: 'JEFFRY ESPTEIN????????????',
    game: 'Roblox',
    slug: 'roblox',
    id: 'iqIAA6pERHN-ebvGh',
  },
  {
    title: "I'm mad",
    game: 'Roblox',
    slug: 'roblox',
    id: 'iqIqMEPpS1moVDQli',
  },
  {
    title: '2nd PLACE',
    game: 'Roblox',
    slug: 'roblox',
    id: 'iqHTgR5A7vBZGEA67',
  },
  {
    title: 'MY EGG',
    game: "Burglin' Gnomes",
    slug: 'burglin-gnomes',
    id: 'mYJFHI04bDdkQpiQV',
  },
]

export const FEATURED_CLIP_COUNT = 6

export function clipUrls({ slug, id, invite }) {
  const base = 'https://medal.tv/games/' + slug
  const suffix = invite ? '?invite=' + invite : ''
  return { url: base + '/clips/' + id + suffix, embedUrl: base + '/clip/' + id + suffix }
}
