# Extend and edit a video

Send a clip as `video_url` with a `task`. `extend` films what happens next. `edit` films the same shot with one thing changed.

## Extend: what happens next

```python
"""Extend a clip: the file you get is the new seconds alone. Needs LOOPLING_API_KEY and the requests package."""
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
        "task": "extend",
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "The balloon climbs past the cliff edge and the camera tilts up to follow it into the evening sky",
        "resolution": "720p",
        "duration": 4,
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
with open("balloon-next.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved balloon-next.mp4")
```

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "task": "extend",
    "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
    "prompt": "The balloon climbs past the cliff edge and the camera tilts up to follow it",
    "resolution": "720p",
    "duration": 4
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
        "task": "extend",
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "The balloon climbs past the cliff edge and the camera tilts up to follow it",
        "resolution": "720p",
        "duration": 4,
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
    task: 'extend',
    video_url: 'https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4',
    prompt: 'The balloon climbs past the cliff edge and the camera tilts up to follow it',
    resolution: '720p',
    duration: 4,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

`duration` is the new seconds. **The file you get is the new footage alone**, and it opens on the source's last frame. The source's sound is not read: describe a voice or music that should go on in `prompt`.

## Join the two into one file

`source.mp4` is the clip you sent, `next.mp4` the one you got back.

```bash
ffmpeg -i source.mp4 -i next.mp4 -filter_complex \
  "[1:v][0:v]scale2ref=w=iw:h=ih[next][source];[source]fps=24,setsar=1[a];[next]fps=24,setsar=1[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][s]" \
  -map "[v]" -map "[s]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac joined.mp4
```

Both files need a sound track for this command. Send the source's resolution in the extend and nothing is rescaled.

## Edit: the same shot, one change

```python
"""Edit a clip in words: same shot, same length, one thing changed. Needs LOOPLING_API_KEY and the requests package."""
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
        "task": "edit",
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "The balloon is plain white silk instead of striped",
        "resolution": "720p",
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
with open("balloon-white.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved balloon-white.mp4")
```

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "task": "edit",
    "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
    "prompt": "The balloon is plain white silk instead of striped",
    "resolution": "720p"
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
        "task": "edit",
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "The balloon is plain white silk instead of striped",
        "resolution": "720p",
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
    task: 'edit',
    video_url: 'https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4',
    prompt: 'The balloon is plain white silk instead of striped',
    resolution: '720p',
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

Leave `duration` out: the result runs as long as the source, rounded up to a whole second. An edit is a new render that follows the source's camera move, timing and framing. It is not a pixel-exact retouch.

## Edit with a picture of the new thing

Images and audio may join the source. Point at them from the prompt.

```json
{
  "model": "seedance-2.6-flash",
  "task": "edit",
  "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
  "prompt": "The girl in image 1 stands on the cliff, watching the balloon",
  "reference_image_urls": [
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp"
  ],
  "resolution": "720p"
}
```

## Extend into another shape

With a task, `aspect_ratio` follows the source, as the nearest fixed ratio. Send one to change it:

```json
{
  "model": "seedance-2.6-flash",
  "task": "extend",
  "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
  "prompt": "The camera follows the balloon straight up",
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 5
}
```

## The source clip

| | Extend | Edit |
| --- | --- | --- |
| Format | MP4 or MOV with a picture | The same |
| Up to | 200 MB | 50 MB |
| At least | – | The model's shortest clip, 4 s |
| At most | – | The model's longest clip: 30 s, or 15 s on the 2.0 models |
| Where | A public `http` or `https` link, or [a file id](upload-files.md) | The same |

## What it costs

- **Extend**: the new seconds alone, at the price of any clip. The source's length does not matter.
- **Edit**: the source's seconds plus the result's, so about twice the source, at the with-reference rate.

| | Seconds billed | Seedance 2.6 Flash, 720p | Seedance 2.6, 1080p |
| --- | --- | ---: | ---: |
| Extend any clip by 5 s | 5 | <!-- prices:start cost model=seedance-2.6-flash resolution=720p seconds=5 -->$0.40<!-- prices:end --> | <!-- prices:start cost model=seedance-2.6 resolution=1080p seconds=5 -->$2.40<!-- prices:end --> |
| Extend any clip by 10 s | 10 | <!-- prices:start cost model=seedance-2.6-flash resolution=720p seconds=10 -->$0.79<!-- prices:end --> | <!-- prices:start cost model=seedance-2.6 resolution=1080p seconds=10 -->$4.79<!-- prices:end --> |
| Edit an 8 s clip | 8 + 8 | <!-- prices:start cost model=seedance-2.6-flash resolution=720p seconds=16 rate=with_video -->$0.75<!-- prices:end --> | <!-- prices:start cost model=seedance-2.6 resolution=1080p seconds=16 rate=with_video -->$4.61<!-- prices:end --> |

## When it is refused

| `code` | What to do |
| --- | --- |
| `missing_video_url` | A `task` needs `video_url`. |
| `missing_prompt` | Say what happens next, or what changes. |
| `unsupported_parameter` on `video_url` | You sent a clip with no `task`. To guide a new clip with a video, use `reference_video_urls`. |
| `unsupported_parameter` on `duration` | An edit has its source's length. Leave `duration` out. |
| `conflicting_references` | With a task, no frames and no `reference_video_urls`. With an extend, no reference of any kind. |
| `source_unreachable` | The link did not give us the file, or it is over the size above. |
| `source_too_short`, `source_too_long` | Trim the clip into the lengths above. |

The prompt holds up to <!-- prices:start chars model=seedance-2.6-flash with=task -->14,600<!-- prices:end --> characters with a task.
