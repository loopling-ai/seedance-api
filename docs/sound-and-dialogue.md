# Sound and dialogue

Every Seedance clip has a synchronised sound track unless you turn it off. Write the line in quotes and name the sounds.

```python
"""A spoken line and named sounds, from the prompt alone. Needs LOOPLING_API_KEY and the requests package."""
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
        "prompt": "Kitchen drama, one continuous take. A pastry chef sets a glass-thin sugar swan on a marble counter and taps it once with a spoon. It shatters, and the pieces skid across the marble and settle. She stares at them, says, \"Well, that's dessert,\" and bursts out laughing. Sound: the tap, the shatter, the pieces skidding, her laugh. No music.",
        "aspect_ratio": "16:9",
        "resolution": "1080p",
        "duration": 10,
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
with open("dessert.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved dessert.mp4")
```

## Submit only

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "Travel vlog, one continuous take. A woman in a yellow raincoat films herself walking through a rainy night market. She says, \"Wait, look at this,\" and turns the camera to a stall of paper lanterns. Sound: rain and market chatter. No music.",
    "aspect_ratio": "9:16",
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
        "prompt": "Travel vlog, one continuous take. A woman in a yellow raincoat films herself walking through a rainy night market. She says, \"Wait, look at this,\" and turns the camera to a stall of paper lanterns. Sound: rain and market chatter. No music.",
        "aspect_ratio": "9:16",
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
    prompt: 'Travel vlog, one continuous take. A woman in a yellow raincoat films herself walking through a rainy night market. She says, "Wait, look at this," and turns the camera to a stall of paper lanterns. Sound: rain and market chatter. No music.',
    aspect_ratio: '9:16',
    resolution: '720p',
    duration: 8,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

## How to write it

| You want | Write |
| --- | --- |
| A spoken line | `She says, "Almost there," and takes another bite.` |
| Named sounds | `Sound: engine, wind and passing traffic.` |
| No score under it | `No music.` |
| Room tone and nothing else | `Sound: a quiet kitchen, a clock.` |

The lines and sounds above come from prompts we rendered on 2.5 and 2.6, each with its clip and what went right and wrong in it, in the [arena](https://loopling.ai/arena).

- Say who speaks and when, next to the action: `She stares at them, says, "Well, that's dessert," and bursts out laughing.`
- Keep a line short enough to be said in the seconds you asked for.
- List the sounds at the end, in the order they happen.

In JSON the quotes inside the prompt are escaped:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A night bus, almost empty. The driver looks in the mirror and says, \"Last stop.\" Sound: the engine idling, doors opening. No music.",
  "resolution": "720p",
  "duration": 6
}
```

## A silent clip

For footage that gets its own track in the edit. The price is the same.

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "Slow aerial over a terraced rice valley at sunrise",
  "resolution": "1080p",
  "duration": 10,
  "generate_audio": false
}
```

## A sound you already have

Send a recording as a reference, and say in the prompt what it is.

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "The balloon in the image drifts over the hills, its burner firing and gulls calling as in the recording",
    "reference_image_urls": [
      "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp"
    ],
    "reference_audio_urls": [
      "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"
    ],
    "aspect_ratio": "16:9",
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
        "prompt": "The balloon in the image drifts over the hills, its burner firing and gulls calling as in the recording",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
        ],
        "reference_audio_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3",
        ],
        "aspect_ratio": "16:9",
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
    prompt: 'The balloon in the image drifts over the hills, its burner firing and gulls calling as in the recording',
    reference_image_urls: [
      'https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp',
    ],
    reference_audio_urls: [
      'https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3',
    ],
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

- MP3 or WAV, up to 15 MB each. No extra charge.
- On 2.6 and 2.6 Flash, 2–30 seconds each, 30 seconds in all.
- On 2.0, 2.0 Fast and 2.0 Mini, send an image or a video beside it, or the call answers `reference_limit`.
- It is a reference, not a sound track laid under the picture. To keep your file exactly as it is, render the clip silent and put the two together:

```bash
ffmpeg -i clip.mp4 -i voice.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -shortest with-voice.mp4
```

## Take the sound out of a clip

```bash
ffmpeg -i clip.mp4 -vn -c:a libmp3lame -q:a 2 clip.mp3
```
