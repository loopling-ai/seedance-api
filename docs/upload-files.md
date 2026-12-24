# Use your own files

A file on your disk needs no public link. Upload it, and send the `file_…` id wherever a link goes.

```python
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
```

## Upload

**curl**

```bash
curl https://loopling.ai/v1/files \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -F file=@character.png
```

**Python**

```python
import os

import requests

with open("character.png", "rb") as f:
    res = requests.post(
        "https://loopling.ai/v1/files",
        headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
        files={"file": f},
    )
if res.status_code != 201:
    raise SystemExit(res.text)
print(res.json()["id"], res.json()["expires_at"])
```

**Node**

```javascript
import fs from 'node:fs'

const form = new FormData()
form.append('file', new Blob([await fs.promises.readFile('character.png')]), 'character.png')

const res = await fetch('https://loopling.ai/v1/files', {
  method: 'POST',
  headers: { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` }, // no Content-Type: fetch sets it with the boundary
  body: form,
})
const file = await res.json()
if (res.status !== 201) throw new Error(file.error.message)
console.log(file.id, file.expires_at)
```

The answer is `201` with `id`, `kind`, `content_type`, `bytes`, `filename`, `created_at` and `expires_at`, and `seconds` for a video or a recording.

## Where an id goes

`first_frame_url`, `last_frame_url`, `reference_image_urls`, `reference_video_urls`, `reference_audio_urls`, and the `video_url` of an extend or edit. Links and ids mix in one list:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "The woman in the first image watches the balloon in the second",
  "reference_image_urls": [
    "file_5f0c1e7a9b3d4826a1c0e95d7b28f643",
    "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp"
  ],
  "aspect_ratio": "16:9",
  "resolution": "720p",
  "duration": 5
}
```

## Read one, delete one

```bash
FILE_ID=file_5f0c1e7a9b3d4826a1c0e95d7b28f643

curl "https://loopling.ai/v1/files/$FILE_ID" -H "Authorization: Bearer $LOOPLING_API_KEY"
curl -X DELETE "https://loopling.ai/v1/files/$FILE_ID" -H "Authorization: Bearer $LOOPLING_API_KEY"
```

## Rules

- Kept 7 days from the last upload or the last clip that named it, whichever is later.
- The same bytes give the same id, so sending a file twice is harmless.
- Usable with your account's keys alone. Another account's id answers `400 file_not_found`.
- Images up to 20 MiB, recordings up to 100 MiB, videos up to 200 MiB. A clip then applies its own limits: 50 MB for a reference video or an edit's source, 15 MB for audio.
- Two uploads at a time for each key. An account keeps up to 1,000 files, 20 GiB in all.
