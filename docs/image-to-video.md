# Image to video

Put the picture's link in `first_frame_url`. The clip opens on it, and the prompt says what happens next.

```python
"""Image to video: the clip opens on your picture. Needs LOOPLING_API_KEY and the requests package.

The picture is one we host: put a public link of your own, or a file id, in its place.
"""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

# 1. Submit
res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "seedance-2.6-flash",
        "prompt": "The paper boat drifts across the puddle as rain begins to fall; the neon reflections ripple around it",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "resolution": "720p",
        "duration": 5,
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)  # the error says which field to fix
generation_id = res.json()["id"]
print("Submitted", generation_id)

# 2. Poll every 5 seconds
while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        time.sleep(5)
        continue
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise SystemExit(f"{gen['status']}: {(gen.get('error') or {}).get('message', '')}")
    time.sleep(5)

# 3. Download
with open("boat.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved boat.mp4")
```

The same in [Node](../examples/image_to_video.mjs). It costs what text to video costs.

## Submit only

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "The paper boat drifts across the puddle as rain begins to fall",
    "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
    "resolution": "720p",
    "duration": 5
  }'
```

**Python**

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "seedance-2.6-flash",
        "prompt": "The paper boat drifts across the puddle as rain begins to fall",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "resolution": "720p",
        "duration": 5,
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)  # the error says which field to fix
print(res.json()["id"])
```

**Node**

```javascript
const res = await fetch('https://loopling.ai/v1/video/generations', {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${process.env.LOOPLING_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'seedance-2.6-flash',
    prompt: 'The paper boat drifts across the puddle as rain begins to fall',
    first_frame_url: 'https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

## First and last frame

Add `last_frame_url` and the clip ends on that picture. A last frame needs a first one.

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "The balloon drifts out from the misty hills until the land falls away and it hangs over the sea beside the cliff",
    "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-hot-air-balloon.webp",
    "last_frame_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.webp",
    "resolution": "720p",
    "duration": 8
  }'
```

**Python**

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "seedance-2.6-flash",
        "prompt": "The balloon drifts out from the misty hills until the land falls away and it hangs over the sea beside the cliff",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-hot-air-balloon.webp",
        "last_frame_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.webp",
        "resolution": "720p",
        "duration": 8,
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)  # the error says which field to fix
print(res.json()["id"])
```

**Node**

```javascript
const res = await fetch('https://loopling.ai/v1/video/generations', {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${process.env.LOOPLING_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'seedance-2.6-flash',
    prompt: 'The balloon drifts out from the misty hills until the land falls away and it hangs over the sea beside the cliff',
    first_frame_url: 'https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-hot-air-balloon.webp',
    last_frame_url: 'https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.webp',
    resolution: '720p',
    duration: 8,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

Complete file: [`first_and_last_frame.py`](../examples/first_and_last_frame.py).

## Keep the picture's shape, or choose another

Leave `aspect_ratio` out and the clip takes the first frame's shape. Send one, and both frames are center-cropped to it:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "The paper boat turns slowly in the current",
  "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 5
}
```

A 16:9 picture cut to 9:16 keeps about a third of its width. Crop it yourself first if the subject is off center.

## With no prompt

Seedance takes a first frame alone and decides the movement:

```json
{
  "model": "seedance-2.6-flash",
  "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
  "resolution": "720p",
  "duration": 5
}
```

## A picture on your disk

Upload it once, then send its id where the link would go. No public link needed: [Your own files](upload-files.md).

```python
"""Use a picture from your disk: upload it once, name it by its id. Needs LOOPLING_API_KEY and the requests package.

    python upload_file.py character.png
"""
import os
import sys

import requests

BASE = "https://loopling.ai/v1"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

with open(sys.argv[1], "rb") as f:
    up = requests.post(f"{BASE}/files", headers=HEADERS, files={"file": f})
if up.status_code != 201:
    raise SystemExit(up.text)
file_id = up.json()["id"]  # file_ and 32 hex characters

res = requests.post(
    f"{BASE}/video/generations",
    headers=HEADERS,
    json={
        "model": "seedance-2.6-flash",
        "prompt": "The person in the picture looks up and smiles as the wind lifts their hair",
        "first_frame_url": file_id,
        "resolution": "720p",
        "duration": 5,
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)
print(res.json()["id"])
```

## Open the next shot on the last frame of this one

`"return_last_frame": true` adds `video.last_frame_url`, a PNG at the clip's size, at no charge. Send that link as the next clip's `first_frame_url`:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "The paper boat reaches a storm drain and tips over the edge",
  "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
  "resolution": "720p",
  "duration": 5,
  "return_last_frame": true
}
```

## What the picture must be

| | |
| --- | --- |
| Format | JPEG, PNG, WebP, BMP, TIFF, HEIC/HEIF, or GIF (its first frame) |
| Size | Up to 30 MB |
| Sides | 300 to 6,000 px each |
| Width ÷ height | 0.4 to 2.5 |
| Link | Public `http` or `https`, to the file itself, up to 2,048 characters |

## When it is refused

| `code` | What to do |
| --- | --- |
| `reference_unreachable` | The link did not give us the file. Open it in a private window: it must download with no sign-in. |
| `unsupported_reference_format` | Often a sharing page, not the picture. Link the file itself. |
| `invalid_reference_dimensions` | Resize it into the limits above. |
| `missing_first_frame` | You sent `last_frame_url` alone. |
| `conflicting_references` | Frames and `reference_*` lists cannot share a request. To keep a character without fixing the first frame, use [references](reference-to-video.md) alone. |

A render that ends `failed` with `reason: "mode_mismatch"` had a prompt that describes something other than the picture. Write what happens from the picture on, or send the picture as a reference.

What Kling, HappyWan, PixVerse and the other models on the same key take, and their price a second: [Image to video API](https://loopling.ai/developers/guides/image-to-video-api).
