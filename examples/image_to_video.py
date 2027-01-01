"""Image to video: the clip opens on your picture. Needs LOOPLING_API_KEY and the requests package.

The picture is one we host: put a public link of your own, or a file id, in its place.
"""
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
        "prompt": "The paper boat drifts across the puddle as rain begins to fall; the neon reflections ripple around it",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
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
with open("boat.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
print("Saved boat.mp4")
