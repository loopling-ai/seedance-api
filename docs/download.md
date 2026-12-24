# Download and keep a clip

A clip is kept until you delete it. Save it by its id, today or months from now:

```python
"""Save a finished clip by its id, today or months later. Needs LOOPLING_API_KEY and the requests package.

    python download.py vgen_...  clip.mp4
"""
import os
import sys

import requests

generation_id, path = sys.argv[1], sys.argv[2]

with requests.get(
    f"https://loopling.ai/v1/video/generations/{generation_id}/content",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    stream=True,
) as res:
    if not res.ok:
        raise SystemExit(res.text)  # 409: still rendering. 410: the clip was deleted.
    with open(path + ".part", "wb") as f:
        for chunk in res.iter_content(1024 * 1024):
            f.write(chunk)
os.replace(path + ".part", path)  # a broken download never leaves half a file under the real name
print("Saved", path)
```

## In one line

```bash
curl -fL https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o clip.mp4
```

`/content` answers `302` to a fresh link. `-L` follows it.

**Node**

```javascript
import fs from 'node:fs'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

const res = await fetch('https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2/content', {
  headers: { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` },
})
if (!res.ok) throw new Error((await res.json()).error.message)
await pipeline(Readable.fromWeb(res.body), fs.createWriteStream('clip.mp4')) // streamed, never whole in memory
```

## The link in `video.url`

A finished generation carries a signed link:

```json
{
  "status": "succeeded",
  "video": {
    "url": "https://media.loopling.ai/…?sig=…",
    "expires_at": "2026-12-31T08:15:02Z",
    "content_type": "video/mp4",
    "duration_seconds": 5,
    "resolution": "720p",
    "aspect_ratio": "16:9",
    "size_bytes": 8421376
  }
}
```

- It works for 7 days, with no key, for anyone who has it. You can put it in a `<video>` tag or send it to a person.
- For a new one, read the generation again. The clip has not gone anywhere, only the link.
- Do not store the link in your database. Store the generation's id.

**A fresh link, in Python**

```python
import os

import requests

gen = requests.get(
    "https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
).json()
print(gen["video"]["url"], "until", gen["video"]["expires_at"])
```

## The last frame

Ask for it at submit with `"return_last_frame": true`. The finished clip then has `video.last_frame_url`, a PNG at the clip's size, kept as long as the clip.

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A lighthouse beam sweeps over a stormy sea at night",
  "resolution": "720p",
  "duration": 5,
  "return_last_frame": true
}
```

## Delete

```bash
curl -X DELETE https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2 \
  -H "Authorization: Bearer $LOOPLING_API_KEY"
```

The file goes for good. The generation and its charge stay on record, and it then reads `result_expired: true`. Deleting refunds nothing, and deleting twice is harmless.

## When there is no file

| Status | `code` | Meaning |
| --- | --- | --- |
| `404` | `generation_not_found` | Not an id of this account |
| `404` | `result_unavailable` | It failed or was cancelled |
| `409` | `generation_not_ready` | Still rendering |
| `410` | `result_expired` | It was deleted, or closed: a few made before clips were kept can be opened again on [Usage](https://loopling.ai/developers/usage) |
