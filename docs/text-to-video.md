# Text to video

Send a prompt, get an id, read the id until the clip is there. This is the whole job in Python:

```python
"""Text to video. Needs LOOPLING_API_KEY and the requests package."""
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
        "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it. Wheels on wet rails, soft rain.",
        "aspect_ratio": "16:9",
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
with open("tram.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved tram.mp4")
```

The same in [Node](../examples/quickstart.mjs) and in [bash](../examples/quickstart.sh).

## Submit only

The submit answers `202` at once. The clip renders in the background.

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it",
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
        "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it",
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
    prompt: 'A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

The answer, shortened:

```json
{
  "id": "vgen_01J9X6K3M8Q2",
  "object": "video.generation",
  "status": "queued",
  "model": "seedance-2.6-flash",
  "seed": 1830472915,
  "request": {
    "model": "seedance-2.6-flash",
    "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5,
    "generate_audio": true
  }
}
```

`request` is what will be rendered, with the defaults filled in. Store `id` before anything else: it is how you find the clip after a crash.

## The least you can send

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A red tram climbs a steep street in the rain at dusk"
}
```

| Left out | You get |
| --- | --- |
| `resolution` | `720p` |
| `aspect_ratio` | `16:9` |
| `duration` | `5` |
| `generate_audio` | `true` |
| `seed` | One we pick and return |

## A vertical clip for a phone

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A barista pours a swan into a flat white, close on the cup, morning light",
  "aspect_ratio": "9:16",
  "resolution": "1080p",
  "duration": 8
}
```

## A long single take

2.6, 2.6 Flash, 2.5 and 2.5 Flash run up to 30 seconds. The 2.0 models stop at 15.

```json
{
  "model": "seedance-2.6",
  "prompt": "One continuous take: a waiter carries a tray through a crowded restaurant, out of the kitchen, between the tables and up to a couple by the window",
  "resolution": "1080p",
  "duration": 30
}
```

## The same clip again

The same request with the same `seed` returns the same video for 7 days. Another seed gives another take.

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A red tram climbs a steep street in the rain at dusk",
  "resolution": "720p",
  "duration": 5,
  "seed": 1830472915
}
```

"The same request" means the same account, model, prompt, settings and input files. Change one word and it is a new take, whatever the seed. A repeat is billed like any clip.

## Rules

- `prompt` holds up to <!-- prices:start chars model=seedance-2.6-flash -->15,000<!-- prices:end --> characters.
- `duration` is a whole number of seconds. `"5"` and `"auto"` are refused.
- A field the API does not know is ignored, not refused. Its name comes back in `ignored_parameters`, so check that list when a setting seems to do nothing.
- The key stays on your server. Never call this from a browser or a mobile app.

Next: [wait for it without polling](polling-and-webhooks.md), [write a better prompt](prompts.md), [what it costs](pricing.md).
