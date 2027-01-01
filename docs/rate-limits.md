# Rate limits

An account runs 50 generations at once. Keep your own line behind them, and start the next as one ends:

```python
"""Many prompts, side by side, at most 50 at once. Needs LOOPLING_API_KEY and the requests package."""
import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}
AT_ONCE = 50  # the account's limit, over all its keys
RUN = "seasons-1"  # run again under this name: the same clips come back, none is paid twice. New name, new clips.

PROMPTS = {
    "spring": "A cherry tree on a hill in spring, petals blowing across the frame, static camera",
    "autumn": "The same hill in autumn, one red tree, leaves blowing across the frame, static camera",
    "winter": "The same hill in winter, a bare tree under slow snow, static camera",
}


def render(name: str, prompt: str) -> str:
    body = {"model": "seedance-2.6-flash", "prompt": prompt, "resolution": "480p", "duration": 5}
    while True:
        res = requests.post(API, headers={**HEADERS, "Idempotency-Key": f"{RUN}-{name}"}, json=body)
        if res.status_code != 429:
            break
        time.sleep(float(res.headers["Retry-After"]))
    if res.status_code != 202:
        return f"{name}: {res.json()['error']['message']}"
    generation_id = res.json()["id"]
    while True:
        poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
        if poll.status_code >= 429:  # on a 429 or a 5xx, read again
            time.sleep(5)
            continue
        poll.raise_for_status()
        gen = poll.json()
        if gen["status"] == "succeeded":
            with open(f"{name}.mp4", "wb") as f:
                f.write(requests.get(gen["video"]["url"]).content)
            return f"{name}: saved {name}.mp4"
        if gen["status"] in ("failed", "cancelled"):
            return f"{name}: {(gen.get('error') or {}).get('message', gen['status'])}"
        time.sleep(5)


with ThreadPoolExecutor(AT_ONCE) as pool:
    for line in pool.map(render, PROMPTS.keys(), PROMPTS.values()):
        print(line)
```

For a line that survives a restart, see [the queue worker](queue-worker.md).

## The limits

| Limit | Counted for | Over it |
| --- | --- | --- |
| 50 generations at once | The account, over all its keys | `429 concurrency_limit` |
| 120 requests a minute | Each key. Status reads and `/v1/models` are not counted | `429 rate_limit_exceeded` |
| 1,200 status reads a minute | Each key | `429 rate_limit_exceeded` |
| 2 uploads at once | Each key | `429` |
| 15 videos an hour refused by the content check | Each `user` you name | `429 content_check_limit` |
| 150 videos an hour refused by the content check | The account | `429 content_check_limit` |

Fifty clips polled every 5 seconds make 600 status reads a minute, half the limit.

## Wait as long as you are told

Every `429` and `503` carries `Retry-After`, in seconds.

```python
import os
import time

import requests


def post(body: dict) -> dict:
    while True:
        res = requests.post(
            "https://loopling.ai/v1/video/generations",
            headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
            json=body,
        )
        if res.status_code != 429:
            break
        time.sleep(float(res.headers["Retry-After"]))
    if res.status_code != 202:
        raise RuntimeError(res.json()["error"]["message"])
    return res.json()


print(post({"model": "seedance-2.6-flash", "prompt": "A red tram in the rain", "duration": 5})["id"])
```

A refused submit holds nothing and costs nothing. If it is refused again, double the wait, up to a minute.

## An app with many users

Send `user`, your own id for the person the clip is for:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "A red tram climbs a steep street in the rain at dusk",
  "resolution": "720p",
  "duration": 5,
  "user": "u_58211"
}
```

Someone whose requests the content check keeps refusing then waits alone, and everyone else goes on. Without it your users are counted together. Send an opaque id, never a name or an email address.

## A ceiling on what a key can spend

Give each key a spending limit on [API keys](https://loopling.ai/developers/keys). At the limit that key answers `402 key_ink_limit_reached`, and your other keys go on working. Read where it stands:

```bash
curl -s https://loopling.ai/v1/me \
  -H "Authorization: Bearer $LOOPLING_API_KEY" | jq .key
```

`key.ink_limit` and `key.ink_charged` are in cents.
