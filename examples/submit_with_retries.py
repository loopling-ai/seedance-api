"""Submit once, whatever the network does. Needs LOOPLING_API_KEY and the requests package.

No answer, 429, 500, 502, 503: wait, then send the same request with the same Idempotency-Key, unless it says retryable: false.
A 202 that already reads "failed": an earlier try failed and cost nothing. Only then a new key.
Any other error: the request has to change first.
"""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}


def submit(job: str, body: dict, attempts: int = 8) -> dict:
    key, failed = job, 0  # your own name for the clip: run the script again and it finds the same one
    for attempt in range(attempts):
        wait = 2 ** attempt
        try:
            res = requests.post(API, headers={**HEADERS, "Idempotency-Key": key}, json=body, timeout=240)
            answer = res.json()
        except (requests.RequestException, ValueError):
            time.sleep(wait)  # it may still become a clip: the same key finds it, a new one would pay for a second
            continue
        error = answer.get("error") or {}
        again = error.get("retryable", res.status_code >= 429)
        if res.status_code == 202:
            if answer["status"] != "failed" or not again:
                return answer
            failed += 1
            key = f"{job}.{failed}"  # the old key stays with the failed one
            continue
        if not again:
            raise RuntimeError(f"{error['code']} ({error.get('param', 'no field')}): {error['message']}")
        time.sleep(float(res.headers.get("Retry-After", wait)))
    raise RuntimeError("no clip yet: run it again with the same job")


if __name__ == "__main__":
    generation = submit("lighthouse-001", {
        "model": "seedance-2.6-flash",
        "prompt": "A lighthouse beam sweeps over a stormy sea at night, waves breaking on the rocks below",
        "resolution": "720p",
        "duration": 5,
    })
    print(generation["id"], generation["status"])
