"""What each Seedance model takes right now. No key needed. Needs the requests package."""
import requests

for model in requests.get("https://loopling.ai/v1/models").json()["data"]:
    if not model["id"].startswith("seedance-"):
        continue
    limits = model["constraints"]
    seconds, refs = limits["duration_seconds"], limits["references"]
    open_now = [r for r, ok in model["availability"]["resolutions"].items() if ok]
    print(
        f"{model['id']}: {seconds['min']}-{seconds['max']} s, {', '.join(open_now)}, "
        f"{refs['images']} images, {refs['videos']} videos, {refs['audio']} audio ({refs['total']} in all)"
    )
