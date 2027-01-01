"""A render queue in one file: SQLite keeps the jobs, this process runs them, and a restart loses nothing.

    python worker.py add tram '{"model": "seedance-2.6-flash", "prompt": "A red tram in the rain", "duration": 5}'
    python worker.py run        # works until the queue is empty; clips land in ./clips

Needs LOOPLING_API_KEY and the requests package.
"""
import json
import os
import pathlib
import sqlite3
import sys
import time

import requests

API = "https://loopling.ai/v1/video/generations"
AT_ONCE = 50  # the account's limit, over all its keys
ATTEMPTS = 3

db = sqlite3.connect("clips.db", isolation_level=None)
db.row_factory = sqlite3.Row
db.execute("""CREATE TABLE IF NOT EXISTS jobs (
    name TEXT PRIMARY KEY, body TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'waiting',
    attempt INTEGER NOT NULL DEFAULT 1, not_before REAL NOT NULL DEFAULT 0, generation_id TEXT, detail TEXT)""")


def headers(**extra) -> dict:
    return {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}", **extra}


def update(name: str, **fields) -> None:
    db.execute(f"UPDATE jobs SET {', '.join(f'{k} = ?' for k in fields)} WHERE name = ?", (*fields.values(), name))


def again(job: sqlite3.Row, wait: float, detail: str) -> None:
    """Another attempt, or the end of the job."""
    if job["attempt"] >= ATTEMPTS:
        update(job["name"], state="failed", detail=detail)
    else:
        update(job["name"], state="waiting", attempt=job["attempt"] + 1, not_before=time.time() + wait, detail=detail)


def submit(job: sqlite3.Row) -> None:
    # One key until a clip is seen failed, and then that clip's id beside the name: a lost answer or a crash finds the same clip.
    key = "-".join(filter(None, (job["name"], job["generation_id"])))
    try:
        res = requests.post(API, headers=headers(**{"Idempotency-Key": key}), json=json.loads(job["body"]), timeout=240)
        answer = res.json()
    except (requests.RequestException, ValueError) as err:
        return update(job["name"], not_before=time.time() + 5, detail=str(err))
    if res.status_code == 202:
        return update(job["name"], state="running", generation_id=answer["id"])
    error, wait = answer["error"], float(res.headers.get("Retry-After", 10))
    if res.status_code in (429, 500):
        update(job["name"], not_before=time.time() + wait, detail=error["message"])
    elif error.get("retryable", res.status_code in (502, 503)):
        again(job, wait, error["message"])
    elif res.status_code in (401, 402):
        raise SystemExit(error["message"])  # the key or the balance: no job can run until you fix it
    else:
        update(job["name"], state="failed", detail=error["message"])


def follow(job: sqlite3.Row) -> None:
    gen = requests.get(f"{API}/{job['generation_id']}", headers=headers(), timeout=30).json()
    if gen["status"] == "succeeded":
        clip = requests.get(f"{API}/{gen['id']}/content", headers=headers(), timeout=300)
        clip.raise_for_status()
        pathlib.Path("clips").mkdir(exist_ok=True)
        pathlib.Path("clips", f"{job['name']}.mp4").write_bytes(clip.content)
        update(job["name"], state="done", detail=None)
    elif gen["status"] in ("failed", "cancelled"):
        error = gen.get("error") or {"message": gen["status"]}
        if error.get("retryable"):
            again(job, error.get("retry_after_seconds", 0), error["message"])
        else:
            update(job["name"], state="failed", detail=error["message"])


def run() -> None:
    while db.execute("SELECT 1 FROM jobs WHERE state IN ('waiting', 'running')").fetchone():
        running = db.execute("SELECT * FROM jobs WHERE state = 'running'").fetchall()
        for job in running:
            try:
                follow(job)
            except (requests.RequestException, KeyError) as err:
                print(f"{job['name']}: read again in 5 s ({err})")
        room = AT_ONCE - len(running)
        ready = "SELECT * FROM jobs WHERE state = 'waiting' AND not_before <= ? ORDER BY rowid LIMIT ?"
        for job in db.execute(ready, (time.time(), room)).fetchall():
            submit(job)
        time.sleep(5)
    for job in db.execute("SELECT name, state, detail FROM jobs"):
        print(job["name"], job["state"], job["detail"] or "")


if sys.argv[1] == "add":
    db.execute("INSERT INTO jobs (name, body) VALUES (?, ?)", (sys.argv[2], json.dumps(json.loads(sys.argv[3]))))
else:
    run()
