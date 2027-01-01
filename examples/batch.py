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
