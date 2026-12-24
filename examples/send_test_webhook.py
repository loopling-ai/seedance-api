"""Post a signed test event to your own webhook receiver, so you can try it before any clip is made.

    LOOPLING_WEBHOOK_SECRET=whsec_... python send_test_webhook.py http://127.0.0.1:8787/

Needs the requests package.
"""
import base64
import hashlib
import hmac
import json
import os
import sys
import time
import uuid

import requests

body = json.dumps({
    "type": "video.generation.succeeded",
    "created_at": "2026-12-24T08:13:10.000Z",
    "data": {
        "id": "vgen_test",
        "object": "video.generation",
        "status": "succeeded",
        "video": {"url": "https://loopling.ai/landing/media/seedance-sample25flash-1280-h264-7f0a97163e.mp4"},
    },
})
msg_id, timestamp = f"msg_{uuid.uuid4().hex}", str(int(time.time()))
key = base64.b64decode(os.environ["LOOPLING_WEBHOOK_SECRET"].removeprefix("whsec_"))
signature = base64.b64encode(hmac.new(key, f"{msg_id}.{timestamp}.{body}".encode(), hashlib.sha256).digest()).decode()

res = requests.post(sys.argv[1], data=body, headers={
    "Content-Type": "application/json",
    "webhook-id": msg_id,
    "webhook-timestamp": timestamp,
    "webhook-signature": f"v1,{signature}",
})
print(res.status_code, "accepted" if res.ok else "refused")
