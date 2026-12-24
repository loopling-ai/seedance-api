"""Use a picture from your disk: upload it once, name it by its id. Needs LOOPLING_API_KEY and the requests package.

    python upload_file.py character.png
"""
import os
import sys

import requests

BASE = "https://loopling.ai/v1"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

with open(sys.argv[1], "rb") as f:
    up = requests.post(f"{BASE}/files", headers=HEADERS, files={"file": f})
if up.status_code != 201:
    raise SystemExit(up.text)
file_id = up.json()["id"]  # file_ and 32 hex characters

res = requests.post(
    f"{BASE}/video/generations",
    headers=HEADERS,
    json={
        "model": "seedance-2.6-flash",
        "prompt": "The person in the picture looks up and smiles as the wind lifts their hair",
        "first_frame_url": file_id,
        "resolution": "720p",
        "duration": 5,
    },
)
if res.status_code != 202:
    raise SystemExit(res.text)
print(res.json()["id"])
