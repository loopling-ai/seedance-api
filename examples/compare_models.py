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
