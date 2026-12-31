# Seedance API pricing

loopling sells the Seedance API pay as you go, with no subscription. A second at 720p, sound included, costs <!-- prices:start rate model=seedance-2.6 resolution=720p -->$0.1690<!-- prices:end --> on Seedance 2.6, <!-- prices:start rate model=seedance-2.5 resolution=720p -->$0.1745<!-- prices:end --> on Seedance 2.5 and <!-- prices:start rate model=seedance-2.0 resolution=720p -->$0.1164<!-- prices:end --> on Seedance 2.0.

What a clip costs: seconds × the rate for the model and the resolution, rounded up to the cent once a clip. This works it out from the live price list, no key needed:

```python
"""What a clip will cost, from the live price list. No key needed. Needs the requests package."""
import math

import requests

MODELS = {m["id"]: m for m in requests.get("https://loopling.ai/v1/models").json()["data"]}


def clip_cost(model: str, resolution: str, seconds: int, reference_video_seconds: float = 0) -> float:
    """US dollars. reference_video_seconds: every reference video's length, added up."""
    pricing = MODELS[model]["pricing"]
    if reference_video_seconds:
        rate = pricing["usd_payg_per_second_with_video"][resolution]
        billed = seconds + max(reference_video_seconds, math.ceil(seconds * 2 / 3))
    else:
        rate = pricing["usd_payg_per_second"][resolution]
        billed = seconds
    return math.ceil(round(rate * billed * 100, 6)) / 100  # rounded up to the cent, once a clip


if __name__ == "__main__":
    print("5 s of 2.6 Flash at 720p:", clip_cost("seedance-2.6-flash", "720p", 5))
    print("10 s of 2.5 at 1080p:", clip_cost("seedance-2.5", "1080p", 10))
    print("5 s of 2.0 at 720p after a 10 s reference video:", clip_cost("seedance-2.0", "720p", 5, 10))
```

## Per second

<!-- prices:start table models=seedance-2.6*,seedance-2.5*,seedance-2.0* -->
| Model | `model` | 480p | 720p | 1080p | 4K | Length |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Seedance 2.6 | `seedance-2.6` | – | $0.1690 | $0.4790 | $0.7783 | 4–30 s |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 | $0.0781 | $0.1571 | – | 4–30 s |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 | $0.1164 | – | – | 4–30 s |
| Seedance 2.5 | `seedance-2.5` | $0.0775 | $0.1745 | $0.4150 | $0.7035 | 4–30 s |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 | $0.0582 | – | – | 4–15 s |
| Seedance 2.0 | `seedance-2.0` | $0.0541 | $0.1164 | $0.2881 | $0.5987 | 4–15 s |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 | $0.0810 | – | – | 4–15 s |

US dollars per second of video, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

From text, a first frame, a last frame, reference images or reference audio: the same rate. Sound on or off: the same rate.

## Per clip

Seedance 2.6 Flash:

<!-- prices:start ladder model=seedance-2.6-flash seconds=5,10,15,30 -->
| Clip | 480p | 720p | 1080p |
| --- | ---: | ---: | ---: |
| 5 s | $0.20 | $0.40 | $0.79 |
| 10 s | $0.39 | $0.79 | $1.58 |
| 15 s | $0.58 | $1.18 | $2.36 |
| 30 s | $1.16 | $2.35 | $4.72 |

Seedance 2.6 Flash, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

Seedance 2.6:

<!-- prices:start ladder model=seedance-2.6 seconds=5,10,15,30 -->
| Clip | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: |
| 5 s | $0.85 | $2.40 | $3.90 |
| 10 s | $1.69 | $4.79 | $7.79 |
| 15 s | $2.54 | $7.19 | $11.68 |
| 30 s | $5.07 | $14.37 | $23.35 |

Seedance 2.6, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

Seedance 2.5:

<!-- prices:start ladder model=seedance-2.5 seconds=5,10,15,30 -->
| Clip | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| 5 s | $0.39 | $0.88 | $2.08 | $3.52 |
| 10 s | $0.78 | $1.75 | $4.15 | $7.04 |
| 15 s | $1.17 | $2.62 | $6.23 | $10.56 |
| 30 s | $2.33 | $5.24 | $12.45 | $21.11 |

Seedance 2.5, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

Seedance 2.0:

<!-- prices:start ladder model=seedance-2.0 seconds=5,10,15 -->
| Clip | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| 5 s | $0.28 | $0.59 | $1.45 | $3.00 |
| 10 s | $0.55 | $1.17 | $2.89 | $5.99 |
| 15 s | $0.82 | $1.75 | $4.33 | $8.99 |

Seedance 2.0, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

## What a budget buys

<!-- prices:start money models=seedance-2.6*,seedance-2.5*,seedance-2.0* usd=10 -->
| Model | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| Seedance 2.6 | – | 59 s | 20 s | 12 s |
| Seedance 2.6 Flash | 260 s | 128 s | 63 s | – |
| Seedance 2.5 Flash | 193 s | 85 s | – | – |
| Seedance 2.5 | 129 s | 57 s | 24 s | 14 s |
| Seedance 2.0 Mini | 370 s | 171 s | – | – |
| Seedance 2.0 | 184 s | 85 s | 34 s | 16 s |
| Seedance 2.0 Fast | 266 s | 123 s | – | – |

Whole seconds of video $10 buys. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

## Beside the official price

<!-- prices:start official models=seedance-2.6*,seedance-2.5*,seedance-2.0* -->
| Model | Resolution | Official price | loopling | Below official |
| --- | --- | ---: | ---: | ---: |
| Seedance 2.6 | 720p | $0.2527 | $0.1690 | 33% |
| Seedance 2.6 | 1080p | $0.6221 | $0.4790 | 23% |
| Seedance 2.6 | 4K | $1.0109 | $0.7783 | 23% |
| Seedance 2.6 Flash | 480p | $0.0500 | $0.0384 | 23% |
| Seedance 2.6 Flash | 720p | $0.1015 | $0.0781 | 23% |
| Seedance 2.6 Flash | 1080p | $0.2041 | $0.1571 | 23% |
| Seedance 2.5 Flash | 480p | $0.0673 | $0.0517 | 23% |
| Seedance 2.5 Flash | 720p | $0.1512 | $0.1164 | 23% |
| Seedance 2.5 | 480p | $0.1028 | $0.0775 | 24% |
| Seedance 2.5 | 720p | $0.2311 | $0.1745 | 24% |
| Seedance 2.5 | 1080p | $0.5686 | $0.4150 | 27% |
| Seedance 2.5 | 4K | $0.9137 | $0.7035 | 23% |
| Seedance 2.0 Mini | 480p | $0.0352 | $0.0270 | 23% |
| Seedance 2.0 Mini | 720p | $0.0756 | $0.0582 | 23% |
| Seedance 2.0 | 480p | $0.0703 | $0.0541 | 23% |
| Seedance 2.0 | 720p | $0.1512 | $0.1164 | 23% |
| Seedance 2.0 | 1080p | $0.3742 | $0.2881 | 23% |
| Seedance 2.0 | 4K | $0.7776 | $0.5987 | 23% |
| Seedance 2.0 Fast | 480p | $0.0562 | $0.0375 | 33% |
| Seedance 2.0 Fast | 720p | $0.1210 | $0.0810 | 33% |

US dollars per second of video, audio included. Ours from [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026; the official prices from the makers' own pages, read December 27, 2026.
<!-- prices:end -->

## With a reference video, an extend or an edit

A video you send is billed too, at another rate:

<!-- prices:start table models=seedance-2.6*,seedance-2.5*,seedance-2.0* rate=with_video -->
| Model | `model` | 480p | 720p | 1080p | 4K | Length |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Seedance 2.6 | `seedance-2.6` | – | $0.1164 | $0.2881 | $0.4790 | 4–30 s |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0236 | $0.0465 | $0.0935 | – | 4–30 s |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0318 | $0.0715 | – | – | 4–30 s |
| Seedance 2.5 | `seedance-2.5` | $0.0473 | $0.1064 | $0.2619 | $0.4340 | 4–30 s |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0162 | $0.0349 | – | – | 4–15 s |
| Seedance 2.0 | `seedance-2.0` | $0.0332 | $0.0715 | $0.1758 | $0.3592 | 4–15 s |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0255 | $0.0548 | – | – | 4–15 s |

US dollars per billed second with a reference video, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 31, 2026.
<!-- prices:end -->

| You send | Seconds billed |
| --- | --- |
| Reference videos | The clip + the references' seconds. They count as at least two thirds of the clip |
| An extend | The new seconds + the source's last 2 seconds, counted as at least two thirds of the new ones |
| An edit | The source's seconds + the result's |

An example: a 5-second clip at 720p on `seedance-2.0` with a 10-second reference video bills 15 seconds, <!-- prices:start cost model=seedance-2.0 resolution=720p seconds=15 rate=with_video -->$1.08<!-- prices:end -->.

## When you are charged

1. **At submit** the most the clip can cost is held. Too little credit answers `402`, and nothing runs.
2. **On delivery** the hold becomes a charge for the seconds delivered, never more than was held.
3. **If it fails, or you cancel in time,** the hold goes back in full.

Every accepted request is billed as a clip, a repeat with the same seed included. A resend under the same [`Idempotency-Key`](errors-and-retries.md#idempotency-key) is not a new clip and costs nothing.

On the generation, `usd_payg_reserved` is the hold and `usd_payg_charged` the charge, in dollars. `ink_reserved` and `ink_charged` are the same in cents. Read what a clip came to:

```bash
curl -s https://loopling.ai/v1/video/generations/vgen_01J9X6K3M8Q2 \
  -H "Authorization: Bearer $LOOPLING_API_KEY" | jq '{status, usd_payg_charged}'
```

## Paying

Top up from $10. Credit does not expire. A key needs one completed top-up on the account. Give each key [a spending limit](rate-limits.md#a-ceiling-on-what-a-key-can-spend).
