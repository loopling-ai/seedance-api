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
