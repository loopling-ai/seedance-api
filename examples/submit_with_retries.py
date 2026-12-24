"""Submit once, whatever the network does. Needs LOOPLING_API_KEY and the requests package.

429 and 500: wait, then send the same request with the same Idempotency-Key.
502 and 503: wait, then send it with a new key, unless the answer says retryable: false.
Any other error: the request has to change first.
"""
import os
import time
import uuid

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}


def submit(body: dict, attempts: int = 6) -> dict:
    key = str(uuid.uuid4())
    for attempt in range(attempts):
        wait = 2 ** attempt
        try:
            res = requests.post(API, headers={**HEADERS, "Idempotency-Key": key}, json=body, timeout=180)
        except requests.RequestException:
            time.sleep(wait)  # it may have arrived: the same key finds it
            continue
        if res.status_code == 202:
            return res.json()
        error = res.json()["error"]
        if res.status_code in (502, 503) and error.get("retryable", True):
            key = str(uuid.uuid4())  # the old key may be bound to a failed generation
        elif res.status_code not in (429, 500) and not error.get("retryable"):
            raise RuntimeError(f"{error['code']} ({error.get('param', 'no field')}): {error['message']}")
        time.sleep(float(res.headers.get("Retry-After", wait)))
    raise RuntimeError(f"no answer after {attempts} attempts")


if __name__ == "__main__":
    generation = submit({
        "model": "seedance-2.6-flash",
        "prompt": "A lighthouse beam sweeps over a stormy sea at night, waves breaking on the rocks below",
        "resolution": "720p",
        "duration": 5,
    })
    print(generation["id"], generation["status"])
