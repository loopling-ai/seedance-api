# Move from the official API or from fal

Code written for the official Seedance API runs here as it is. Set the base URL to `https://loopling.ai/api/v3` and use your loopling key: [the request, and the model names it reads](../README.md#can-i-use-code-written-for-the-official-seedance-api).

Code written for [fal](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/fal-ai-alternative-for-video-generation.md) or [Replicate](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/replicate-alternative-for-video-generation.md) can stay as it is too: change the address and the key.

The rest of this page moves a call to our own endpoint, which takes every model we have, Seedance and the others. One address, one Bearer key, the model as a field. The request you end up with:

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.5",
    "prompt": "The paper boat drifts across the puddle, static camera",
    "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5,
    "generate_audio": true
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
        "model": "seedance-2.5",
        "prompt": "The paper boat drifts across the puddle, static camera",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 5,
        "generate_audio": True,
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
    model: 'seedance-2.5',
    prompt: 'The paper boat drifts across the puddle, static camera',
    first_frame_url: 'https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
    generate_audio: true,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

## Names that change

A field we do not know is ignored and listed in `ignored_parameters`, so a leftover name does not fail. It just does nothing.

| You send now | Send here |
| --- | --- |
| `ratio` | `aspect_ratio` |
| `frames` | `duration`, in whole seconds |
| `camera_fixed: true` | `static camera`, in the prompt |
| `watermark: false` | The same, or nothing. No clip has one |
| `watermark: true` | Refused: `unsupported_parameter` |
| `duration: -1` or `"auto"` | A number of seconds. Both are refused |

After you port a call, look once:

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={"model": "seedance-2.5", "prompt": "A paper boat in the rain", "aspect_ratio": "16:9", "duration": 5},
)
generation = res.json()
if res.status_code != 202:
    raise SystemExit(generation["error"]["message"])
print("ignored:", generation.get("ignored_parameters", "nothing"))
```

## From fal

| | On fal | Here |
| --- | --- | --- |
| Base URL | `https://queue.fal.run` | `https://loopling.ai/v1` |
| Header | `Authorization: Key $FAL_KEY` | `Authorization: Bearer $LOOPLING_API_KEY` |
| The model | The endpoint path | The `model` field |
| Waiting | Queue status, then a separate result call | One read of the generation: the status, then the video |
| The result | A file URL | `video.url`, signed, good for 7 days. The clip stays until you delete it |

| Field on fal | Here |
| --- | --- |
| `prompt`, `resolution`, `aspect_ratio`, `generate_audio`, `seed` | The same |
| `duration: "5"` | `duration: 5`, a number |
| `image_url` | `first_frame_url` |
| The end image | `last_frame_url` |
| Reference lists | `reference_image_urls`, `reference_video_urls`, `reference_audio_urls` |

A small function that takes a fal-style image-to-video input:

```python
import os

import requests


def from_fal(arguments: dict, model: str = "seedance-2.5") -> dict:
    """fal's arguments for image to video -> the body to send here."""
    same = ("prompt", "resolution", "aspect_ratio", "generate_audio", "seed")
    body = {"model": model, **{k: arguments[k] for k in same if k in arguments}}
    if "image_url" in arguments:
        body["first_frame_url"] = arguments["image_url"]
    if arguments.get("duration", "auto") != "auto":
        body["duration"] = int(arguments["duration"])  # left out, a clip runs 5 seconds
    return body


res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json=from_fal({
        "prompt": "The paper boat drifts across the puddle",
        "image_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "resolution": "720p",
        "duration": "5",
    }),
)
if res.status_code != 202:
    raise SystemExit(res.text)
print(res.json()["id"])
```

Prices side by side, with their dates and sources: [a fal alternative for Seedance](https://loopling.ai/developers/docs/fal-alternative).

## The rest of the job

1. Swap the wait for [one poll loop or a webhook](polling-and-webhooks.md).
2. Store the generation's id, not the link: [Download and keep](download.md).
3. Send an [`Idempotency-Key`](errors-and-retries.md#idempotency-key) with each submit.
4. A coding agent can do the port: [Coding agents](coding-agents.md).
