# Seedance API

loopling sells every Seedance model on one REST API and one key, pay as you go, with no subscription: Seedance 2.6 from <!-- prices:start rate model=seedance-2.6 resolution=720p -->$0.1690<!-- prices:end --> per second, 2.6 Flash from <!-- prices:start rate model=seedance-2.6-flash resolution=480p -->$0.0384<!-- prices:end -->, Seedance 2.5 from <!-- prices:start rate model=seedance-2.5 resolution=480p -->$0.0775<!-- prices:end -->, 2.5 Flash from <!-- prices:start rate model=seedance-2.5-flash resolution=480p -->$0.0517<!-- prices:end -->, Seedance 2.0 from <!-- prices:start rate model=seedance-2.0 resolution=480p -->$0.0541<!-- prices:end -->, 2.0 Fast from <!-- prices:start rate model=seedance-2.0-fast resolution=480p -->$0.0375<!-- prices:end --> and 2.0 Mini from <!-- prices:start rate model=seedance-2.0-mini resolution=480p -->$0.0270<!-- prices:end -->. One at a time: [2.6](https://github.com/loopling-ai/seedance-2.6-api), [2.5](https://github.com/loopling-ai/seedance-2.5-api), [2.0](https://github.com/loopling-ai/seedance-2.0-api). Text, a picture, or reference images, videos and sounds in; an MP4 with sound out. You pay per second of video, <!-- prices:start below model=seedance-2.5-flash -->23%<!-- prices:end --> to <!-- prices:start below model=seedance-2.0-fast -->33%<!-- prices:end --> below the official price.

loopling is an independent service, not affiliated with ByteDance.

[Get a key](https://loopling.ai/developers/keys) · [Guides](#guides) · [Every price](https://loopling.ai/developers/pricing) · [Models as JSON](https://loopling.ai/v1/models)

## Which model

| You want | Send as `model` |
| --- | --- |
| A place to start: 480p to 1080p, up to 30 seconds | `seedance-2.6-flash` |
| The newest full model, up to 4K, up to 50 references | `seedance-2.6` |
| A 480p draft first, then the same shot at 1080p or 4K | `seedance-2.5` |
| A lower price per second: up to 15 seconds, 480p or 720p | `seedance-2.0-mini` |
| 4K for less than 2.5 or 2.6, up to 15 seconds | `seedance-2.0` |

All seven take the same request to the same endpoint. To change model, change one field. [Try one prompt on several](docs/prompts.md#try-one-prompt-on-several-models).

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

Frames or references, not both in one request. Aspect ratios on every model: `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, and `adaptive` with a first frame.

## Seedance API pricing per second

The Seedance 2.6 API costs <!-- prices:start line model=seedance-2.6 -->$0.1690 a second at 720p, $0.4790 at 1080p and $0.7783 at 4K<!-- prices:end --> on loopling. The Seedance 2.5 API costs <!-- prices:start line model=seedance-2.5 -->$0.0775 a second at 480p, $0.1745 at 720p, $0.4150 at 1080p and $0.7035 at 4K<!-- prices:end -->.

<!-- prices:start table models=seedance-2.6*,seedance-2.5*,seedance-2.0* -->
| Model | `model` | 480p | 720p | 1080p | 4K | Length |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Seedance 2.6 | `seedance-2.6` | – | $0.1690 | $0.4790 | $0.7783 | 4–30 s |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 | $0.0781 | $0.1571 | – | 4–30 s |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 | $0.1164 | – | – | 4–30 s |
| Seedance 2.5 | `seedance-2.5` | $0.0775 | $0.1745 | $0.4150 | $0.7035 | 4–30 s |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 | $0.0582 | – | – | 4–15 s |
| Seedance 2.0 | `seedance-2.0` | $0.0541 | $0.1164 | $0.2881 | $0.5980 | 4–15 s |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 | $0.0810 | – | – | 4–15 s |

US dollars per second of video, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

What a video costs at each length: [Seedance 2.6 API pricing](https://loopling.ai/developers/guides/seedance-2.6-api-pricing), [Seedance 2.5 API pricing](https://loopling.ai/developers/guides/seedance-2.5-api-pricing) and [Seedance 2.0 API pricing](https://loopling.ai/developers/guides/seedance-2.0-api-pricing).

Text to video and image to video cost the same. A failed clip costs nothing. A reference video and an edit bill at [another rate](docs/pricing.md#with-a-reference-video-an-extend-or-an-edit), an extend its new seconds alone.

## Quickstart

### Seedance in Claude Code, Codex and Cursor

Add our MCP server, sign in with your browser, and ask for a clip in the chat, from words or from your own picture. You need no API key, only one top-up, from $10.

Claude Code: run this in a terminal, then type `/mcp` in Claude Code, pick loopling and sign in.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp
```

Codex: run this in a terminal, then sign in on the page it opens.

```bash
codex mcp add loopling --url https://loopling.ai/mcp
```

Cursor, Gemini CLI, Claude's chat, and how to set what each may spend: [video generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

### Seedance from your own code

1. Sign in at [loopling.ai/developers/keys](https://loopling.ai/developers/keys), add funds once (from $10), create a key.
2. `export LOOPLING_API_KEY="lpl_…"`
3. Run one of these. Each makes a 5-second clip at 720p, for <!-- prices:start cost model=seedance-2.6-flash resolution=720p seconds=5 -->$0.40<!-- prices:end -->.

### curl

It submits, prints the id, reads the status every 5 seconds, then saves the MP4. After a 429, a 5xx or a lost connection it reads again. It needs `curl` and `jq`. Stopped it early? The clip is still made: [read it by its id](https://loopling.ai/developers/docs/get-video-generation).

```bash
R=$(curl -sS https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it. Wheels on wet rails, soft rain.",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5
  }')
ID=$(printf '%s' "$R" | jq -r '.id // empty')
echo "${ID:-$R}"

s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 5
  R=$(curl -sS -w '%{http_code}' https://loopling.ai/v1/video/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  case "$R" in *429|*5??) continue ;; esac
  s=$(printf '%s' "${R%???}" | jq -r '.error.message // .status')
  s=${s:-running}
done

[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o tram.mp4
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

### Python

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

### Node

```javascript
// Text to video. Needs LOOPLING_API_KEY and Node 18 or later.
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const headers = { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` }

// 1. Submit
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'seedance-2.6-flash',
    prompt: 'A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it. Wheels on wet rails, soft rain.',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log('Submitted', generation.id)

// 2. Poll every 5 seconds
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  if (poll.status >= 429) { // on a 429 or a 5xx, read again
    await new Promise((r) => setTimeout(r, 5000))
    continue
  }
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error.message)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download
const file = await fetch(gen.video.url)
await fs.promises.writeFile('tram.mp4', Buffer.from(await file.arrayBuffer()))
console.log('Saved tram.mp4')
```

## Guides

| You want to | Guide |
| --- | --- |
| Make a clip from a prompt | [Text to video](docs/text-to-video.md) |
| Open on a picture, or go from one picture to another | [Image to video](docs/image-to-video.md) |
| Keep a face, a product, a motion or a sound | [Reference to video](docs/reference-to-video.md) |
| Continue a clip, or change something in it | [Extend and edit](docs/extend-and-edit.md) |
| Have someone speak, choose the sounds, or make it silent | [Sound and dialogue](docs/sound-and-dialogue.md) |
| Set the shape, the resolution and the length | [Size and length](docs/size-and-length.md) |
| Write a prompt that does what you meant | [Prompts](docs/prompts.md) |
| Send a file from your disk | [Your own files](docs/upload-files.md) |
| Know when a clip is done | [Polling and webhooks](docs/polling-and-webhooks.md) |
| Save the clip, get a fresh link, delete it | [Download and keep](docs/download.md) |
| Handle a refusal or a failed render | [Errors and retries](docs/errors-and-retries.md) |
| Run many at once | [Rate limits](docs/rate-limits.md) |
| Know the cost before you send | [Pricing](docs/pricing.md) |
| Look up a field | [Every parameter](docs/parameters.md) |
| Move from the official API or from fal | [Migrate](docs/migrate.md) |
| Build it into an app | [Next.js](docs/nextjs.md) · [FastAPI](docs/fastapi.md) · [A queue worker](docs/queue-worker.md) |
| Have a coding agent write it | [Coding agents](docs/coding-agents.md) |

One model alone, in depth: [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) · [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api). In ComfyUI: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video).

## Questions

### What does the Seedance API cost per second?

Audio included:

- Seedance 2.6: <!-- prices:start line model=seedance-2.6 -->$0.1690 a second at 720p, $0.4790 at 1080p and $0.7783 at 4K<!-- prices:end -->
- Seedance 2.6 Flash: <!-- prices:start line model=seedance-2.6-flash -->$0.0384 a second at 480p, $0.0781 at 720p and $0.1571 at 1080p<!-- prices:end -->
- Seedance 2.5: <!-- prices:start line model=seedance-2.5 -->$0.0775 a second at 480p, $0.1745 at 720p, $0.4150 at 1080p and $0.7035 at 4K<!-- prices:end -->
- Seedance 2.5 Flash: <!-- prices:start line model=seedance-2.5-flash -->$0.0517 a second at 480p and $0.1164 at 720p<!-- prices:end -->
- Seedance 2.0: <!-- prices:start line model=seedance-2.0 -->$0.0541 a second at 480p, $0.1164 at 720p, $0.2881 at 1080p and $0.5980 at 4K<!-- prices:end -->
- Seedance 2.0 Fast: <!-- prices:start line model=seedance-2.0-fast -->$0.0375 a second at 480p and $0.0810 at 720p<!-- prices:end -->
- Seedance 2.0 Mini: <!-- prices:start line model=seedance-2.0-mini -->$0.0270 a second at 480p and $0.0582 at 720p<!-- prices:end -->

### What is the lowest Seedance API price on loopling?

Seedance 2.0 Mini’s: <!-- prices:start line model=seedance-2.0-mini -->$0.0270 a second at 480p and $0.0582 at 720p<!-- prices:end -->. Every Seedance model is <!-- prices:start below model=seedance-2.5-flash -->23%<!-- prices:end --> to <!-- prices:start below model=seedance-2.0-fast -->33%<!-- prices:end --> below the official price: [both prices side by side](docs/pricing.md#beside-the-official-price).

### How do I get a Seedance API key?

Sign in with Google or an emailed link, make one top-up from $10, create the key. There is no waitlist and no contract, and one key calls all seven models. Step by step: [Seedance 2.6 API access](https://loopling.ai/developers/guides/seedance-2.6-api-access) · [Seedance 2.5 API access](https://loopling.ai/developers/guides/seedance-2.5-api-access) · [Seedance 2.0 API access](https://loopling.ai/developers/guides/seedance-2.0-api-access).

### Seedance 2.6 or Seedance 2.5?

Both run 4–30 seconds, take up to 50 references, and generate, extend and edit. Seedance 2.6 renders <!-- prices:start sizes model=seedance-2.6 -->720p, 1080p and 4K<!-- prices:end -->. Seedance 2.5 adds 480p and a draft you can promote. At 720p they cost <!-- prices:start rate model=seedance-2.6 resolution=720p -->$0.1690<!-- prices:end --> and <!-- prices:start rate model=seedance-2.5 resolution=720p -->$0.1745<!-- prices:end --> a second.

### What is Flash?

The same request at a lower price, with up to 20 references in place of 50 and no 4K. At 720p, Seedance 2.6 Flash costs <!-- prices:start rate model=seedance-2.6-flash resolution=720p -->$0.0781<!-- prices:end --> a second.

### Can I call the Seedance API from Python or ComfyUI?

Yes. The [quickstart](#quickstart) has the whole Python script, and [FastAPI](docs/fastapi.md) and [Next.js](docs/nextjs.md) have guides of their own. In ComfyUI, the loopling Video nodes ([comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video)) list every Seedance model and run on the same API key.

### Do the clips have a watermark?

No. They are kept until you delete them.

### Can I use code written for the official Seedance API?

Yes. Change the address and the key. The model's name and the rest of the request stay.

```bash
curl https://loopling.ai/api/v3/contents/generations/tasks \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2-6-261215",
    "content": [
      {"type": "text", "text": "A paper lantern drifting over a night harbour, slow dolly in"}
    ],
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 8
  }'
```

Read the task at the same path with its `id` at the end, until `status` is `succeeded`. The clip is at `content.video_url`. As pasted: 8 seconds at 720p, <!-- prices:start cost model=seedance-2.6 resolution=720p seconds=8 -->$1.36<!-- prices:end -->. What it reads and what it refuses: [Seedance format](https://loopling.ai/developers/docs/seedance-format).

The names it reads, with the date at the end or without:

| In your code | Here |
| --- | --- |
| `seedance-2-6-261215` | `seedance-2.6` |
| `seedance-2-6-flash-261215` | `seedance-2.6-flash` |
| `seedance-2-5-260628` | `seedance-2.5` |
| `seedance-2-5-flash-261115` | `seedance-2.5-flash` |
| `seedance-2-0-260128` | `seedance-2.0` |
| `seedance-2-0-fast-260128` | `seedance-2.0-fast` |
| `seedance-2-0-mini-260615` | `seedance-2.0-mini` |

### Can I use my OpenAI, OpenRouter, Replicate or fal code with Seedance?

Yes. With the OpenAI SDK, change three lines: the address, the key and the model.

```python
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
video = client.videos.create_and_poll(
    model="seedance-2.6",
    prompt="A paper lantern drifting over a night harbour, slow dolly in",
    seconds="8",
    size="1280x720",
)
client.videos.download_content(video.id).write_to_file("lantern.mp4")
```

As pasted: 8 seconds at 720p, <!-- prices:start cost model=seedance-2.6 resolution=720p seconds=8 -->$1.36<!-- prices:end -->. Code for [OpenRouter](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/openrouter-video-generation-alternative.md), [Replicate](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/replicate-alternative-for-video-generation.md) or [fal](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/fal-ai-alternative-for-video-generation.md) changes two, the address and the key, and the model keeps its name.

## License

MIT for the code here. The API is a paid service under its own [terms](https://loopling.ai/legal/terms).
