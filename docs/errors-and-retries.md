# Errors and retries

Retry what can succeed, fix what cannot, and never render the same clip twice by accident. This does all three:

```python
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
```

The same in [Node](../examples/submit_with_retries.mjs).

## Read an error

Every error has this shape:

```json
{
  "error": {
    "type": "invalid_request_error",
    "code": "invalid_duration",
    "message": "duration must be an integer between 4 and 30 seconds for seedance-2.6-flash",
    "param": "duration",
    "request_id": "0b7c6f1e-2d4a-4e8b-9c3f-5a1d7e2b8c40"
  }
}
```

Branch on `code`. Log `message` and `request_id`. `param` names the field to fix.

## What to do, by status

| Status | `code` | Send it again? |
| --- | --- | --- |
| `400` | `invalid_…`, `unsupported_…`, `conflicting_references` and other field codes | No. Fix `param`. |
| `400` | `reference_unreachable` | Only if `retryable` is `true`: the file's host was slow or busy |
| `401` | `invalid_api_key` | No. The key is missing, wrong or revoked |
| `402` | `insufficient_ink` | After you add funds. `needed_usd` and `available_usd` say how much |
| `402` | `key_ink_limit_reached` | After you raise this key's spending limit |
| `403` | `tier_gated` | After a first top-up |
| `409` | `idempotency_conflict` | With a new key: this one belongs to another request |
| `413` | `payload_too_large` | No. The body is over 512 KiB |
| `422` | `content_rejected` | No. Change what `param` names |
| `429` | `rate_limit_exceeded`, `concurrency_limit`, `source_busy`, `reference_busy` | After `Retry-After`, same `Idempotency-Key` |
| `500` | `internal_error` | With backoff, same `Idempotency-Key` |
| `502` | `provider_error` | Only if `retryable` is `true`, same `Idempotency-Key` |
| `503` | `provider_unavailable` | After `Retry-After`, same `Idempotency-Key`, unless `retryable` is `false` |

None of these is charged.

## `Idempotency-Key`

A timeout on a submit does not tell you whether it arrived. Send a key of your own with it and the question goes away: the same key returns the first generation, and nothing renders twice.

```bash
curl https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: order-1042-shot-3" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "A red tram climbs a steep street in the rain at dusk",
    "resolution": "720p",
    "duration": 5
  }'
```

- One key for each clip you mean to make: an order number and a shot number work well.
- 1 to 128 letters, digits, `.` `_` `:` `-`.
- A repeat answers with the header `Idempotent-Replayed: true`.
- Keep the key through every retry, whatever the answer was. A submit that got no answer can still become a clip minutes later: the same key gets you that one, a new key pays for a second.
- Take a new key only when the answer is a `202` that already reads `"status": "failed"`. An earlier try failed under the old key, and cost nothing.

## A clip that fails later

After a `202` the clip can still fail. The generation then reads `failed` and nothing is charged:

```json
{
  "id": "vgen_01J9X6K3M8Q2",
  "status": "failed",
  "error": {
    "code": "provider_failed",
    "message": "The render didn't finish. Nothing was charged; retry with a new Idempotency-Key.",
    "reason": "render_failed",
    "retryable": true,
    "retry_after_seconds": 0
  }
}
```

`retryable` decides. `reason` says what to change:

| `reason` | `retryable` | What to do |
| --- | --- | --- |
| `capacity` | `true` | Send it again after `retry_after_seconds` |
| `render_failed`, `timeout`, `interrupted`, `storage_failed` | `true` | Send it again |
| `render_too_long` | `false` | Ask for a shorter clip or a smaller resolution |
| `content_policy` | `false` | Change what `param` names: the prompt, an input, or `output`, the finished picture |
| `copyright` | `false` | Steer the prompt or the references away from the protected work |
| `real_person` | `false` | Replace the reference that shows a real person |
| `reference_download` | `false` | Make the link public, and good for more than one read |
| `reference_format` | `false` | Save the image as JPEG or PNG, the video as MP4, the audio as MP3 |
| `reference_length` | `false` | Trim the reference to the model's length |
| `mode_mismatch` | `false` | The prompt does not fit the first frame. Rewrite it, or send the picture as a reference |
| `settings_refused` | `false` | Change the resolution or the references |
| `unsupported_request`, `refused`, `unknown` | `false` | Read `message`, then change the request |

New reasons may come. Treat one you do not know by its `retryable`.

## When a setting seems to do nothing

A field the API does not know is ignored, and named in the answer:

```json
{
  "id": "vgen_01J9X6K3M8Q2",
  "status": "queued",
  "ignored_parameters": ["ratio", "camera_fixed"]
}
```

Fail your tests when `ignored_parameters` is there. [What those two are called here](migrate.md#names-that-change).
