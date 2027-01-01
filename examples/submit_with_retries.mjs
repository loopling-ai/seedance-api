// Submit once, whatever the network does. Needs LOOPLING_API_KEY and Node 18 or later.
// No answer, 429, 500, 502, 503: the same Idempotency-Key again, unless the answer says retryable: false.
// A 202 that already reads "failed": an earlier try failed and cost nothing. Only then a new key.
const API = 'https://loopling.ai/v1/video/generations'
const sleep = (seconds) => new Promise((r) => setTimeout(r, seconds * 1000))

export async function submit(job, body, attempts = 8) {
  let key = job // your own name for the clip: run the script again and it finds the same one
  let failed = 0
  for (let attempt = 0; attempt < attempts; attempt++) {
    let res, answer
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
      answer = await res.json()
    } catch {
      await sleep(2 ** attempt) // it may still become a clip: the same key finds it, a new one would pay for a second
      continue
    }
    const { code, message, retryable = res.status >= 429 } = answer.error ?? {}
    if (res.status === 202) {
      if (answer.status !== 'failed' || !retryable) return answer
      key = `${job}.${++failed}` // the old key stays with the failed one
      continue
    }
    if (!retryable) throw new Error(`${code}: ${message}`)
    await sleep(Number(res.headers.get('Retry-After') ?? 2 ** attempt))
  }
  throw new Error('no clip yet: run it again with the same job')
}

const generation = await submit('lighthouse-001', {
  model: 'seedance-2.6-flash',
  prompt: 'A lighthouse beam sweeps over a stormy sea at night, waves breaking on the rocks below',
  resolution: '720p',
  duration: 5,
})
console.log(generation.id, generation.status)
