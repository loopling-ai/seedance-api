// Receive finished clips instead of polling. No package to install; Node 18 or later.
// Needs LOOPLING_WEBHOOK_SECRET (whsec_…, on https://loopling.ai/developers/keys).
import crypto from 'node:crypto'
import http from 'node:http'

const SECRET = process.env.LOOPLING_WEBHOOK_SECRET
const seen = new Set() // use your database: a delivery can arrive twice

function verified(rawBody, headers) {
  const id = headers['webhook-id']
  const timestamp = headers['webhook-timestamp']
  const key = Buffer.from(SECRET.slice('whsec_'.length), 'base64')
  const expected = crypto.createHmac('sha256', key).update(`${id}.${timestamp}.${rawBody}`).digest()
  const fresh = Math.abs(Date.now() / 1000 - Number(timestamp)) <= 300
  return fresh && String(headers['webhook-signature']).split(' ').some((entry) => {
    const [version, signature] = entry.split(',')
    const given = Buffer.from(signature ?? '', 'base64')
    return version === 'v1' && given.length === expected.length && crypto.timingSafeEqual(given, expected)
  })
}

http.createServer(async (req, res) => {
  const chunks = []
  for await (const chunk of req) chunks.push(chunk)
  const rawBody = Buffer.concat(chunks).toString('utf8') // the bytes as sent: verify before parsing
  if (!verified(rawBody, req.headers)) return res.writeHead(401).end()
  res.writeHead(204).end() // answer first, work after
  if (seen.has(req.headers['webhook-id'])) return
  seen.add(req.headers['webhook-id'])

  const { type, data } = JSON.parse(rawBody)
  if (type === 'video.generation.succeeded') console.log(data.id, data.video.url)
  if (type === 'video.generation.failed') console.log(data.id, data.error.reason, data.error.message)
}).listen(Number(process.env.PORT ?? 8787))
