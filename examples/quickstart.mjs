// Text to video. Needs LOOPLING_API_KEY and Node 18 or later.
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const headers = { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` }

// 1. Submit
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'seedance-2.6-flash',
    prompt: 'A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it. Wheels on wet rails, soft rain.',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log('Submitted', generation.id)

// 2. Poll every 5 seconds
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  if (poll.status >= 429) { // on a 429 or a 5xx, read again
    await new Promise((r) => setTimeout(r, 5000))
    continue
  }
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error.message)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download
const file = await fetch(gen.video.url)
await fs.promises.writeFile('tram.mp4', Buffer.from(await file.arrayBuffer()))
console.log('Saved tram.mp4')
