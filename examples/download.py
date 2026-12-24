"""Save a finished clip by its id, today or months later. Needs LOOPLING_API_KEY and the requests package.

    python download.py vgen_...  clip.mp4
"""
import os
import sys

import requests

generation_id, path = sys.argv[1], sys.argv[2]

with requests.get(
    f"https://loopling.ai/v1/video/generations/{generation_id}/content",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    stream=True,
) as res:
    if not res.ok:
        raise SystemExit(res.text)  # 409: still rendering. 410: the clip was deleted.
    with open(path + ".part", "wb") as f:
        for chunk in res.iter_content(1024 * 1024):
            f.write(chunk)
os.replace(path + ".part", path)  # a broken download never leaves half a file under the real name
print("Saved", path)
