# Aspect ratio, resolution and length

Three fields set the size: `aspect_ratio`, `resolution`, `duration`.

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "A lighthouse beam sweeps over a stormy sea at night",
    "aspect_ratio": "9:16",
    "resolution": "1080p",
    "duration": 10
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
        "prompt": "A lighthouse beam sweeps over a stormy sea at night",
        "aspect_ratio": "9:16",
        "resolution": "1080p",
        "duration": 10,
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
    prompt: 'A lighthouse beam sweeps over a stormy sea at night',
    aspect_ratio: '9:16',
    resolution: '1080p',
    duration: 10,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

## What each model takes

<!-- prices:start limits models=seedance-2.6*,seedance-2.5*,seedance-2.0* -->
| Model | `model` | Resolutions | Length | Frames | References | Does | Sound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Seedance 2.6 | `seedance-2.6` | 720p, 1080p, 4K | 4–30 s | yes | 30 images, 10 videos, 10 audio | new clip, extend, edit | on or off |
| Seedance 2.6 Flash | `seedance-2.6-flash` | 480p, 720p, 1080p | 4–30 s | yes | 10 images, 5 videos, 5 audio | new clip, extend, edit | on or off |
| Seedance 2.5 Flash | `seedance-2.5-flash` | 480p, 720p | 4–30 s | yes | 10 images, 5 videos, 5 audio | new clip, extend, edit | on or off |
| Seedance 2.5 | `seedance-2.5` | 480p, 720p, 1080p, 4K | 4–30 s | yes | 30 images, 10 videos, 10 audio | new clip, extend, edit | on or off |
| Seedance 2.0 Mini | `seedance-2.0-mini` | 480p, 720p | 4–15 s | yes | 9 images, 3 videos, 3 audio | new clip, extend, edit | on or off |
| Seedance 2.0 | `seedance-2.0` | 480p, 720p, 1080p, 4K | 4–15 s | yes | 9 images, 3 videos, 3 audio | new clip, extend, edit | on or off |
| Seedance 2.0 Fast | `seedance-2.0-fast` | 480p, 720p | 4–15 s | yes | 9 images, 3 videos, 3 audio | new clip, extend, edit | on or off |
<!-- prices:end -->

Read the same from the API, with what is open right now. No key needed:

```python
"""What each Seedance model takes right now. No key needed. Needs the requests package."""
import requests

for model in requests.get("https://loopling.ai/v1/models").json()["data"]:
    if not model["id"].startswith("seedance-"):
        continue
    limits = model["constraints"]
    seconds, refs = limits["duration_seconds"], limits["references"]
    open_now = [r for r, ok in model["availability"]["resolutions"].items() if ok]
    print(
        f"{model['id']}: {seconds['min']}-{seconds['max']} s, {', '.join(open_now)}, "
        f"{refs['images']} images, {refs['videos']} videos, {refs['audio']} audio ({refs['total']} in all)"
    )
```

```bash
curl -s https://loopling.ai/v1/models \
  | jq '.data[] | select(.id | startswith("seedance-")) | {id, seconds: .constraints.duration_seconds, open: .availability.resolutions}'
```

## Aspect ratio

| `aspect_ratio` | For |
| --- | --- |
| `16:9` | Screens, YouTube. The default. |
| `9:16` | Phones: Reels, Shorts, TikTok |
| `1:1` | Square feeds |
| `4:3`, `3:4` | Slides, portrait posts |
| `21:9` | Cinema-wide |
| `adaptive` | The shape of your first frame |

Every resolution takes every fixed ratio, 4K at `9:16` included.

## `adaptive`

With a first frame, leave `aspect_ratio` out: that is `adaptive`, on every model. Without one:

| Model | With reference images | With reference videos alone | From text |
| --- | --- | --- | --- |
| 2.6, 2.6 Flash, 2.5 Flash | Refused | Refused | Refused |
| 2.5 at 480p or 720p | Follows the references | Follows the references | Taken. Send a ratio to choose the shape |
| 2.5 at 1080p, at 4K, or a draft | Refused | Refused | Refused |
| 2.0, 2.0 Fast | Follows the first image | Refused | 16:9 |
| 2.0 at 4K | Refused | Refused | Refused |
| 2.0 Mini | Taken. Send a ratio to be sure of the shape | The same | The same |

Refused means `400 unsupported_aspect_ratio`, before anything is charged. To be safe, name a ratio whenever there is no first frame.

`video.aspect_ratio` on the finished clip says the shape you got.

## 4K

`seedance-2.6`, `seedance-2.5` and `seedance-2.0`.

```json
{
  "model": "seedance-2.6",
  "prompt": "Macro shot of frost growing across a window pane, blue morning light",
  "aspect_ratio": "16:9",
  "resolution": "4k",
  "duration": 5
}
```

Write `"4k"`, in lower case. When 4K cannot be taken for the moment the submit answers `503 provider_unavailable` and charges nothing. It never falls back to a smaller size.

## Length

- Whole seconds, as a number: `10`, not `"10"`.
- 4–30 on 2.6, 2.6 Flash, 2.5 and 2.5 Flash. 4–15 on 2.0, 2.0 Fast and 2.0 Mini.
- Five seconds when you leave it out.
- For more than 30 seconds, open the next clip on [the last frame of this one](image-to-video.md#open-the-next-shot-on-the-last-frame-of-this-one), or [extend it](extend-and-edit.md).

## Pixels at 480p on the 2.0 models

| Ratio | Pixels |
| --- | --- |
| 16:9 | 864 × 496 |
| 9:16 | 496 × 864 |
| 1:1 | 640 × 640 |
| 4:3 | 752 × 560 |
| 3:4 | 560 × 752 |
| 21:9 | 992 × 432 |

## The file

H.264 video at 24 frames a second, in an MP4. For editing software that prefers QuickTime, ask for a MOV: the same frames, not re-encoded, at the same price.

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A lighthouse beam sweeps over a stormy sea at night",
  "resolution": "1080p",
  "duration": 10,
  "output_format": "mov"
}
```

## When it is refused

| `code` | Message |
| --- | --- |
| `invalid_duration` | `duration must be an integer between 4 and 15 seconds for seedance-2.0-fast` |
| `unsupported_resolution` | `seedance-2.6 supports 720p, 1080p, 4k` |
| `invalid_enum` | `aspect_ratio must be one of 21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive` |
