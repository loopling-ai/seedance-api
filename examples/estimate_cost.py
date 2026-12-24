"""What a clip will cost, from the live price list. No key needed. Needs the requests package."""
import math

import requests

MODELS = {m["id"]: m for m in requests.get("https://loopling.ai/v1/models").json()["data"]}


def clip_cost(model: str, resolution: str, seconds: int, reference_video_seconds: float = 0) -> float:
    """US dollars, pay as you go. reference_video_seconds: every reference video's length, added up."""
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
