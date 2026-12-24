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
