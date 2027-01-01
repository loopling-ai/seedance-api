// Reference images: who and what is in the clip, without fixing its first frame. Needs LOOPLING_API_KEY and Node 18 or later.
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const headers = { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` }

// 1. Submit
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'seedance-2.6-flash',
    prompt: 'The hot-air balloon in the first image rises behind the girl with the red kite in the second image. She turns to look at it. Burner roar, gulls, wind.',
    reference_image_urls: [
      'https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp',
      'https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp',
    ],
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 6,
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
await fs.promises.writeFile('kite.mp4', Buffer.from(await file.arrayBuffer()))
console.log('Saved kite.mp4')
