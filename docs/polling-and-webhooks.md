# Know when a clip is done

Read the generation every 5 seconds, or name a `webhook_url` and be told.

## Poll

**Python**

```python
import os
import time

import requests

HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}


def wait_for_clip(generation_id: str) -> dict:
    while True:
        res = requests.get(f"https://loopling.ai/v1/video/generations/{generation_id}", headers=HEADERS)
        if res.status_code >= 429:  # on a 429 or a 5xx, read again
            time.sleep(5)
            continue
        res.raise_for_status()
        gen = res.json()
        if gen["status"] == "succeeded":
            return gen["video"]
        if gen["status"] in ("failed", "cancelled"):
            raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
        time.sleep(max(5, gen.get("estimated_seconds", 0) / 10))


print(wait_for_clip("vgen_01J9X6K3M8Q2")["url"])
```

**Node**

```javascript
const headers = { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` }

async function waitForClip(id) {
  for (;;) {
    const res = await fetch(`https://loopling.ai/v1/video/generations/${id}`, { headers })
    if (res.status >= 429) { // on a 429 or a 5xx, read again
      await new Promise((r) => setTimeout(r, 5000))
      continue
    }
    const gen = await res.json()
    if (!res.ok) throw new Error(gen.error.message)
    if (gen.status === 'succeeded') return gen.video
    if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
    await new Promise((r) => setTimeout(r, Math.max(5, (gen.estimated_seconds ?? 0) / 10) * 1000))
  }
}

const video = await waitForClip('vgen_01J9X6K3M8Q2')
console.log(video.url)
```

**curl**

```bash
curl -s https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2 \
  -H "Authorization: Bearer $LOOPLING_API_KEY" | jq '{status, progress, url: .video.url, error}'
```

| `status` | Meaning |
| --- | --- |
| `queued` | Accepted, waiting to start |
| `running` | Rendering, or waiting its turn |
| `succeeded` | `video.url` is ready |
| `failed` | No clip, nothing charged. `error` says why |
| `cancelled` | You stopped it in time. Nothing charged |

- Set no timeout of your own. Giving up does not stop a render: it finishes and is charged. `deadline_at` on a running clip is the latest moment it can end.
- After a restart, go on polling the id you stored. Submitting again makes, and bills, a second clip.
- `estimated_seconds` is how long clips like yours took lately, when there is a figure. `running_late` turns `true` past it.

## Be told: `webhook_url`

Any public `https` address of yours:

**Python**

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "seedance-2.6",
        "prompt": "A red tram climbs a steep street in the rain at dusk",
        "resolution": "1080p",
        "duration": 20,
        "webhook_url": os.environ["WEBHOOK_URL"],
        "metadata": {"order": "A-1042"},
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)
print(res.json()["id"])
```

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6",
    "prompt": "A red tram climbs a steep street in the rain at dusk",
    "resolution": "1080p",
    "duration": 20,
    "webhook_url": "'"$WEBHOOK_URL"'",
    "metadata": {"order": "A-1042"}
  }'
```

When the clip ends, one signed `POST` arrives. `data` is the same object a poll returns, link included. Your `metadata` is in `data.request`.

```json
{
  "type": "video.generation.succeeded",
  "created_at": "2026-12-24T08:13:10.000Z",
  "data": {
    "id": "vgen_01J9X6K3M8Q2",
    "object": "video.generation",
    "status": "succeeded",
    "video": { "url": "https://media.loopling.ai/…?sig=…", "content_type": "video/mp4", "duration_seconds": 20 },
    "request": { "model": "seedance-2.6", "metadata": { "order": "A-1042" } }
  }
}
```

| `type` | When |
| --- | --- |
| `video.generation.succeeded` | The clip is ready |
| `video.generation.failed` | It ended without one. `data.error` says why |
| `video.generation.cancelled` | You cancelled it |

New types may come. Answer `2xx` to one you do not know.

## A receiver that checks the signature

```javascript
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
```

In Python, the check on its own:

```python
import base64
import hashlib
import hmac
import time


def verified(raw_body: bytes, headers, secret: str) -> bool:
    """headers: any mapping that finds lower-case names. secret: whsec_… from the API keys page."""
    msg_id, timestamp = headers["webhook-id"], headers["webhook-timestamp"]
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signed = f"{msg_id}.{timestamp}.".encode() + raw_body
    expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode()
    fresh = abs(time.time() - int(timestamp)) <= 300
    given = [s.split(",", 1)[1] for s in headers["webhook-signature"].split() if s.startswith("v1,")]
    return fresh and any(hmac.compare_digest(expected, s) for s in given)
```

Whole apps: [FastAPI](fastapi.md), [Next.js](nextjs.md).

- Verify the raw bytes. A body parsed and printed again does not match.
- The secret is on [API keys](https://loopling.ai/developers/keys): **Reveal** shows it, **Rotate** makes a new one. For 24 hours after that a delivery carries two signatures, so accept any one that matches.

## Try your receiver before any clip is made

```python
"""Post a signed test event to your own webhook receiver, so you can try it before any clip is made.

    LOOPLING_WEBHOOK_SECRET=whsec_... python send_test_webhook.py http://127.0.0.1:8787/

Needs the requests package.
"""
import base64
import hashlib
import hmac
import json
import os
import sys
import time
import uuid

import requests

body = json.dumps({
    "type": "video.generation.succeeded",
    "created_at": "2026-12-24T08:13:10.000Z",
    "data": {
        "id": "vgen_test",
        "object": "video.generation",
        "status": "succeeded",
        "video": {"url": "https://loopling.ai/landing/media/seedance-sample25flash-1280-h264-7f0a97163e.mp4"},
    },
})
msg_id, timestamp = f"msg_{uuid.uuid4().hex}", str(int(time.time()))
key = base64.b64decode(os.environ["LOOPLING_WEBHOOK_SECRET"].removeprefix("whsec_"))
signature = base64.b64encode(hmac.new(key, f"{msg_id}.{timestamp}.{body}".encode(), hashlib.sha256).digest()).decode()

res = requests.post(sys.argv[1], data=body, headers={
    "Content-Type": "application/json",
    "webhook-id": msg_id,
    "webhook-timestamp": timestamp,
    "webhook-signature": f"v1,{signature}",
})
print(res.status_code, "accepted" if res.ok else "refused")
```

## When your server does not answer

A delivery counts when you answer `2xx` within 10 seconds. If not, it is sent again after 5 seconds, 30 seconds, 2 minutes, 10 minutes, 30 minutes and 1 hour, then stops.

- The same event can arrive twice. Keep the `webhook-id` you have handled and drop repeats.
- Answer first, download after.
- Missed them all? The clip is still there: read it by its id. `webhook.status` and `webhook.attempts` on the generation say what happened.

## Cancel

```bash
curl -X POST https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2/cancel \
  -H "Authorization: Bearer $LOOPLING_API_KEY"
```

`200` with `status: "cancelled"` if the render had not been sent yet, and nothing is charged. After that, `409 not_cancellable`: it runs to its end and is charged only if it succeeds.
