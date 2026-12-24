// Submit once, whatever the network does. Needs LOOPLING_API_KEY and Node 18 or later.
// 429 and 500 keep the Idempotency-Key; 502 and 503 take a new one, unless retryable is false.
import crypto from 'node:crypto'

const API = 'https://loopling.ai/v1/video/generations'
const sleep = (seconds) => new Promise((r) => setTimeout(r, seconds * 1000))

export async function submit(body, attempts = 6) {
  let key = crypto.randomUUID()
  for (let attempt = 0; attempt < attempts; attempt++) {
    let res
    try {
      res = await fetch(API, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${process.env.LOOPLING_API_KEY}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': key,
        },
        body: JSON.stringify(body),
      })
    } catch {
      await sleep(2 ** attempt) // it may have arrived: the same key finds it
      continue
    }
    const answer = await res.json()
    if (res.status === 202) return answer
    const { code, message, retryable } = answer.error
    if ([502, 503].includes(res.status) && retryable !== false) key = crypto.randomUUID()
    else if (![429, 500].includes(res.status) && !retryable) throw new Error(`${code}: ${message}`)
    await sleep(Number(res.headers.get('Retry-After') ?? 2 ** attempt))
  }
  throw new Error(`no answer after ${attempts} attempts`)
}

const generation = await submit({
  model: 'seedance-2.6-flash',
  prompt: 'A lighthouse beam sweeps over a stormy sea at night, waves breaking on the rocks below',
  resolution: '720p',
  duration: 5,
})
console.log(generation.id, generation.status)
