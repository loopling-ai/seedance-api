"""Clips behind your own FastAPI app: submit, status, and the webhook that says a clip is done.

    pip install fastapi httpx uvicorn
    uvicorn fastapi_app:app

Needs LOOPLING_API_KEY, LOOPLING_WEBHOOK_SECRET (whsec_...) and PUBLIC_URL, this app's own https address.
"""
import base64
import hashlib
import hmac
import json
import os
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

API = "https://loopling.ai/v1/video/generations"
clips: dict[str, dict] = {}  # use your database: this one is gone at a restart


@asynccontextmanager
async def lifespan(app: FastAPI):
    headers = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}
    async with httpx.AsyncClient(headers=headers, timeout=180) as client:
        app.state.loopling = client
        yield


app = FastAPI(lifespan=lifespan)


class NewClip(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    seconds: int = Field(default=5, ge=4, le=10)  # your own ceiling, so no request spends more than you allow


@app.post("/clips", status_code=202)
async def create_clip(clip: NewClip):
    res = await app.state.loopling.post(API, json={
        "model": "seedance-2.6-flash",
        "prompt": clip.prompt,
        "resolution": "720p",
        "duration": clip.seconds,
        "webhook_url": f"{os.environ['PUBLIC_URL']}/webhooks/loopling",
    })
    body = res.json()
    if res.status_code != 202:
        raise HTTPException(res.status_code, body["error"]["message"])
    clips[body["id"]] = {"id": body["id"], "status": body["status"]}
    return clips[body["id"]]


@app.get("/clips/{clip_id}")
async def read_clip(clip_id: str):
    if clip_id not in clips:
        raise HTTPException(404)
    return clips[clip_id]


def verified(raw_body: bytes, headers) -> bool:
    try:
        key = base64.b64decode(os.environ["LOOPLING_WEBHOOK_SECRET"].removeprefix("whsec_"))
        signed = f"{headers['webhook-id']}.{headers['webhook-timestamp']}.".encode() + raw_body
        expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode()
        fresh = abs(time.time() - int(headers["webhook-timestamp"])) <= 300
        given = [s.split(",", 1)[1] for s in headers["webhook-signature"].split() if s.startswith("v1,")]
    except (KeyError, ValueError):
        return False
    return fresh and any(hmac.compare_digest(expected, s) for s in given)


@app.post("/webhooks/loopling", status_code=204)
async def loopling_webhook(request: Request):
    raw_body = await request.body()  # the bytes as sent: verify before parsing
    if not verified(raw_body, request.headers):
        raise HTTPException(401)
    event = json.loads(raw_body)
    gen = event["data"]
    if event["type"] == "video.generation.succeeded":
        clips[gen["id"]] = {"id": gen["id"], "status": "succeeded", "url": gen["video"]["url"]}
    elif event["type"] == "video.generation.failed":
        clips[gen["id"]] = {"id": gen["id"], "status": "failed", "reason": gen["error"]["message"]}
