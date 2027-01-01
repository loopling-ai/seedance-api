# Reference to video

References show the model who, what and how, without fixing the first frame. Images give the subject and the style, videos give the motion, audio gives the sound.

```python
"""Reference images: who and what is in the clip, without fixing its first frame. Needs LOOPLING_API_KEY and the requests package."""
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
        "prompt": "The hot-air balloon in the first image rises behind the girl with the red kite in the second image. She turns to look at it. Burner roar, gulls, wind.",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp",
        ],
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 6,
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
with open("kite.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved kite.mp4")
```

The same in [Node](../examples/references_to_video.mjs).

## Submit only

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "The hot-air balloon in the first image rises behind the girl with the red kite in the second image. She turns to look at it.",
    "reference_image_urls": [
      "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
      "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp"
    ],
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 6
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
        "prompt": "The hot-air balloon in the first image rises behind the girl with the red kite in the second image. She turns to look at it.",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp",
        ],
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 6,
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
    prompt: 'The hot-air balloon in the first image rises behind the girl with the red kite in the second image. She turns to look at it.',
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
console.log(generation.id)
```

Say in the prompt which image is which, in the order of the list: "the balloon in the first image", "the girl in image 2".

## Motion from a video

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A paper lantern moves through the frame the way the balloon in the video does, over a night harbour",
  "reference_video_urls": [
    "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4"
  ],
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 5
}
```

A reference video's seconds are billed beside the clip's. This one is 4 seconds long, so 9 seconds are billed: <!-- prices:start cost model=seedance-2.6-flash resolution=720p seconds=9 rate=with_video -->$0.42<!-- prices:end -->. [How that is counted](pricing.md#with-a-reference-video-an-extend-or-an-edit).

## Sound from a recording

2.6, 2.6 Flash, 2.5 and 2.5 Flash take audio with nothing beside it but a prompt:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A hot-air balloon at dawn, its burner firing as gulls circle, with the sound of the recording",
  "reference_audio_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"
  ],
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 5
}
```

2.0, 2.0 Fast and 2.0 Mini need an image or a video beside any audio:

```json
{
  "model": "seedance-2.0-fast",
  "prompt": "The balloon in the image drifts past, with the sound of the recording",
  "reference_image_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp"
  ],
  "reference_audio_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"
  ],
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 5
}
```

## All three together

```json
{
  "model": "seedance-2.6",
  "prompt": "The balloon in the first image drifts past the girl in the second, moving as in the video, with the burner and gulls of the recording",
  "reference_image_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp"
  ],
  "reference_video_urls": [
    "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4"
  ],
  "reference_audio_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"
  ],
  "aspect_ratio": "16:9",
  "resolution": "1080p",
  "duration": 6
}
```

## The same character in many clips

Upload the character's pictures once and name them by id in every request. A file is kept for 7 days after the last clip that used it, so a set in use stays.

```python
import os

import requests

BASE = "https://loopling.ai/v1"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}


def upload(path: str) -> str:
    with open(path, "rb") as f:
        res = requests.post(f"{BASE}/files", headers=HEADERS, files={"file": f})
    if res.status_code != 201:
        raise SystemExit(res.text)
    return res.json()["id"]


mara = [upload("mara-front.png"), upload("mara-side.png")]

for scene in (
    "Mara, the woman in both images, unlocks a bicycle outside a bakery at dawn",
    "Mara, the woman in both images, rides across an empty bridge in the fog",
):
    res = requests.post(f"{BASE}/video/generations", headers=HEADERS, json={
        "model": "seedance-2.6",
        "prompt": scene,
        "reference_image_urls": mara,
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 6,
    })
    if res.status_code != 202:
        raise SystemExit(res.text)
    print(res.json()["id"], scene)
```

## How many

| Model | In all | Images | Videos | Audio | Video length |
| --- | ---: | ---: | ---: | ---: | --- |
| `seedance-2.6` | 50 | 30 | 10 | 10 | 2–30 s each, 30 s in all |
| `seedance-2.6-flash` | 20 | 10 | 5 | 5 | 2–30 s each, 30 s in all |
| `seedance-2.5` | 50 | 30 | 10 | 10 | 30 s in all |
| `seedance-2.5-flash` | 20 | 10 | 5 | 5 | 30 s in all |
| `seedance-2.0`, `-fast`, `-mini` | 12 | 9 | 3 | 3 | 15 s in all |

## Rules

- Images: the same formats and sizes as [a first frame](image-to-video.md#what-the-picture-must-be).
- Videos: MP4 or MOV, up to 50 MB. Audio: MP3 or WAV, up to 15 MB.
- Images and audio cost nothing extra.
- Set `aspect_ratio` yourself. Without a first frame, `adaptive` is refused on most of these models: [the table](size-and-length.md#adaptive).
- No frames beside references: `conflicting_references`.
- A reference that shows a real person can be refused by the model's content check, with `reason: "real_person"`.
- Over a list's own cap the answer is `too_many`. Over the total it is `reference_limit`.
