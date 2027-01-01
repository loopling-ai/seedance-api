# Prompts that work

Name one action, the light, what the camera does and what is heard. This prompt made the paper boat on our [Seedance 2.5 Flash page](https://loopling.ai/developers/models/seedance-2.5-flash):

**curl**

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.5-flash",
    "prompt": "A paper boat drifts down a rain-filled street gutter at night. Neon signs ripple in the water, raindrops ring the surface, the camera glides low beside the boat at water level. Gentle rain and distant city hum.",
    "aspect_ratio": "16:9",
    "resolution": "720p",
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
        "model": "seedance-2.5-flash",
        "prompt": "A paper boat drifts down a rain-filled street gutter at night. Neon signs ripple in the water, raindrops ring the surface, the camera glides low beside the boat at water level. Gentle rain and distant city hum.",
        "aspect_ratio": "16:9",
        "resolution": "720p",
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
    model: 'seedance-2.5-flash',
    prompt: 'A paper boat drifts down a rain-filled street gutter at night. Neon signs ripple in the water, raindrops ring the surface, the camera glides low beside the boat at water level. Gentle rain and distant city hum.',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 10,
  }),
})
const generation = await res.json()
if (res.status !== 202) throw new Error(generation.error.message)
console.log(generation.id)
```

[Watch it](https://loopling.ai/landing/media/seedance-sample25flash-1280-h264-7f0a97163e.mp4). Its parts:

| Part | In that prompt |
| --- | --- |
| Subject and action | A paper boat drifts down a rain-filled street gutter |
| Time and light | at night. Neon signs ripple in the water |
| Detail that moves | raindrops ring the surface |
| Camera | the camera glides low beside the boat at water level |
| Sound | Gentle rain and distant city hum |

## Say where the camera is

There is no camera field. The words do it.

```json
{
  "model": "seedance-2.0",
  "prompt": "At dawn on a misty lake, an old fisherman hauls a net into his wooden boat. Water streams off the mesh and catches the first warm light; the camera pushes in slowly from the bow. Lapping water and creaking oars.",
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 10
}
```

| You want | Write |
| --- | --- |
| No movement | `static camera` |
| Closer, slowly | `the camera pushes in slowly from the bow` |
| Alongside | `the camera tracks alongside at a distance` |
| No cuts | `one continuous take` |

## Say what must stay in frame

This one asks for the whole rider, always:

```json
{
  "model": "seedance-2.0-fast",
  "prompt": "Golden hour in an empty concrete skate bowl, one continuous wide shot. A skateboarder carves along the curved wall and pops out over the lip, the whole rider always in frame from head to board. Dust glows in the low sun as the camera tracks alongside at a distance. Wheels rumbling on concrete.",
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 10
}
```

## One event, in order

Write a sequence as it happens, each step with its result:

```json
{
  "model": "seedance-2.6",
  "prompt": "Kitchen drama, one continuous take. A pastry chef sets a glass-thin sugar swan on a marble counter and taps it once with a spoon. It shatters, and the pieces skid across the marble and settle. She stares at them, says, \"Well, that's dessert,\" and bursts out laughing. Sound: the tap, the shatter, the pieces skidding, her laugh. No music.",
  "aspect_ratio": "16:9",
  "resolution": "1080p",
  "duration": 10
}
```

## What holds and what slips

We ran three hard prompts on four of these models and kept the first result of each, unpicked. All the clips are in the [arena](https://loopling.ai/arena).

| Asked for | 2.6 | 2.6 Flash | 2.5 | 2.5 Flash |
| --- | --- | --- | --- | --- |
| The swan: one tap shatters it | Yes | Yes | Partly | Yes |
| The swan: pieces skid and settle | Yes | Partly | Yes | Yes |
| A chase: the camera circles a speeding motorbike once and returns | Yes | Partly | Partly | Partly |
| A chase: one take, no cut | No | Yes | Yes | Yes |
| A dive into a painting: the same red-sailed boat on both sides | Yes | No | No | No |

From those twelve clips:

- The person stayed the same all the way through the chase, on all four models. One action on one object mostly came out as written.
- A camera that leaves its subject and has to find it again is where things go missing. Keep the subject in frame, or split the shot in two.
- An object that must survive a change of world changes shape. Send it as a [reference image](reference-to-video.md).

## Try one prompt on several models

```python
"""One prompt on several Seedance models, submitted together. Needs LOOPLING_API_KEY and the requests package."""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}
PROMPT = "A glassblower turns a glowing vase in a dark workshop, sparks drifting, slow push in. Furnace roar."

running = {}
for model in ("seedance-2.6-flash", "seedance-2.5-flash", "seedance-2.0-mini"):
    res = requests.post(API, headers=HEADERS, json={"model": model, "prompt": PROMPT, "resolution": "720p", "duration": 5})
    if res.status_code != 202:
        raise SystemExit(res.text)
    running[model] = res.json()["id"]

while running:
    time.sleep(5)
    for model, generation_id in list(running.items()):
        poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
        if poll.status_code >= 429:  # on a 429 or a 5xx, read again
            continue
        poll.raise_for_status()
        gen = poll.json()
        if gen["status"] in ("queued", "running"):
            continue
        del running[model]
        if gen["status"] == "succeeded":
            with open(f"{model}.mp4", "wb") as f:
                f.write(requests.get(gen["video"]["url"]).content)
            print(f"{model}.mp4: ${gen['usd_payg_charged']:.2f}")
        else:
            print(f"{model}: {(gen.get('error') or {}).get('message', gen['status'])}")
```

## Change one thing at a time

The finished clip carries its `seed`. Another seed is another take of the same words. A changed prompt is a new take whatever the seed, so change one phrase and compare.

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A glassblower turns a glowing vase in a dark workshop, sparks drifting, slow push in. Furnace roar.",
  "resolution": "480p",
  "duration": 5,
  "seed": 7
}
```

480p costs the least on the models that have it, so choose the words there. The larger render is a new take; on Seedance 2.5, a [draft](https://github.com/loopling-ai/seedance-2.5-api/blob/main/docs/drafts.md) keeps the shot you chose.

## With a picture or references

- **A first frame**: write what happens next, not what the picture already shows.
- **References**: say which is which by its place in the list, as in "the balloon in the first image".
- **An edit**: write the change alone, as in "The lantern glows deep blue instead of orange".

## Limits

Up to <!-- prices:start chars model=seedance-2.6 -->15,000<!-- prices:end --> characters, <!-- prices:start chars model=seedance-2.6 with=task -->14,600<!-- prices:end --> with an extend or an edit. The model's own content check reads the prompt, the inputs and the result. When it refuses, `error.param` names which, and nothing is charged: [what to change](errors-and-retries.md#a-clip-that-fails-later).
