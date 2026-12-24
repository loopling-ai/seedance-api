# Seedance in a Next.js app

Two route handlers and a page. The key stays on the server, the browser asks your own `/api/clips`. App Router, no package to install.

`app/api/clips/route.js` submits:

```javascript
// POST /api/clips {"prompt": "…"} → {"id": "vgen_…"}. The key stays on the server.
export async function POST(request) {
  const { prompt } = await request.json()
  if (typeof prompt !== 'string' || !prompt.trim() || prompt.length > 2000) {
    return Response.json({ error: 'Send a prompt of 1 to 2,000 characters.' }, { status: 400 })
  }
  const res = await fetch('https://loopling.ai/v1/video/generations', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${process.env.LOOPLING_API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'seedance-2.6-flash',
      prompt,
      aspect_ratio: '16:9',
      resolution: '720p',
      duration: 5,
    }),
  })
  const body = await res.json()
  if (res.status !== 202) return Response.json({ error: body.error.message }, { status: res.status })
  return Response.json({ id: body.id }, { status: 202 })
}
```

`app/api/clips/[id]/route.js` reads one:

```javascript
// GET /api/clips/vgen_… → {"status", "url"?, "error"?}
export async function GET(_request, { params }) {
  const { id } = await params
  const res = await fetch(`https://loopling.ai/v1/video/generations/${encodeURIComponent(id)}`, {
    headers: { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` },
    cache: 'no-store',
  })
  const body = await res.json()
  if (!res.ok) return Response.json({ error: body.error.message }, { status: res.status })
  return Response.json({ status: body.status, url: body.video?.url, error: body.error?.message })
}
```

`app/page.jsx` asks and plays:

```jsx
'use client'
import { useState } from 'react'

export default function Page() {
  const [clip, setClip] = useState(null)

  async function make(event) {
    event.preventDefault()
    const prompt = new FormData(event.currentTarget).get('prompt')
    const res = await fetch('/api/clips', { method: 'POST', body: JSON.stringify({ prompt }) })
    const { id, error } = await res.json()
    if (error) return setClip({ error })
    setClip({ status: 'queued' })
    for (;;) {
      await new Promise((r) => setTimeout(r, 5000))
      const next = await (await fetch(`/api/clips/${id}`)).json()
      setClip(next)
      if (next.error || !['queued', 'running'].includes(next.status)) return
    }
  }

  return (
    <form onSubmit={make}>
      <textarea name="prompt" required maxLength={2000} />
      <button>Make the clip</button>
      {clip?.url ? <video src={clip.url} controls /> : <p>{clip?.error ?? clip?.status}</p>}
    </form>
  )
}
```

Put the key in `.env.local`, never under a name that starts with `NEXT_PUBLIC_`:

```bash
echo 'LOOPLING_API_KEY=lpl_…' >> .env.local
npm run dev
```

## With a webhook in place of polling

For clips made while nobody is looking at the page. Add `webhook_url` to the submit, the public address of this handler, `app/api/loopling-webhook/route.js`:

```javascript
// loopling posts here when a clip ends, if the submit named this address as webhook_url.
import crypto from 'node:crypto'

export const runtime = 'nodejs'

export async function POST(request) {
  const rawBody = await request.text() // not request.json(): the signature covers the bytes as sent
  const id = request.headers.get('webhook-id')
  const timestamp = request.headers.get('webhook-timestamp')
  const key = Buffer.from(process.env.LOOPLING_WEBHOOK_SECRET.slice('whsec_'.length), 'base64')
  const expected = crypto.createHmac('sha256', key).update(`${id}.${timestamp}.${rawBody}`).digest()
  const fresh = Math.abs(Date.now() / 1000 - Number(timestamp)) <= 300
  const signed = (request.headers.get('webhook-signature') ?? '').split(' ').some((entry) => {
    const [version, signature] = entry.split(',')
    const given = Buffer.from(signature ?? '', 'base64')
    return version === 'v1' && given.length === expected.length && crypto.timingSafeEqual(given, expected)
  })
  if (!fresh || !signed) return new Response(null, { status: 401 })

  const { type, data } = JSON.parse(rawBody)
  if (type === 'video.generation.succeeded') {
    console.log(data.id, data.video.url) // save it on the row you made at submit
  }
  return new Response(null, { status: 204 })
}
```

`LOOPLING_WEBHOOK_SECRET` is on [API keys](https://loopling.ai/developers/keys). [Try it with a test event](polling-and-webhooks.md#try-your-receiver-before-any-clip-is-made).

## Before you open it to the public

- **Sign people in, and count.** Each press spends your credit. Set a limit for each person, and [a spending limit on the key](rate-limits.md#a-ceiling-on-what-a-key-can-spend).
- **Check that the clip is theirs** in `/api/clips/[id]`. As written, it reads any clip of your account whose id it is given.
- **Send `user`**, your id for the person: [why](rate-limits.md#an-app-with-many-users).
- **Do not wait for the render inside one request.** Submit, answer, and poll from the page. Serverless functions have a time limit, and a render can outlast it.
- **Store the id.** `video.url` stops working after 7 days. Read the generation again for a new one.

The same files, ready to copy: [`examples/nextjs`](../examples/nextjs).
