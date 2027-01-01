# Seedance in a queue worker

A worker that keeps 50 clips going, survives a restart and pays for each clip once. One file, SQLite, no broker:

```python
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
```

Use it:

```bash
python worker.py add tram '{"model": "seedance-2.6-flash", "prompt": "A red tram in the rain", "duration": 5}'
python worker.py add harbour '{"model": "seedance-2.6", "prompt": "A night harbour", "resolution": "1080p", "duration": 10}'
python worker.py run
```

Stop it at any moment and run it again: it goes on with the clips already started.

## The three rules in it

1. **The id goes to the database before anything else.** A restart then polls. It does not submit again.
2. **The `Idempotency-Key` changes only after a clip that failed.** It is the job's own name, and after a failure that clip's id beside it. If the answer is lost, or the process dies before the write, the next try sends the same key and gets the same generation back. A new key there could pay for a second clip.
3. **A new attempt only when `retryable` says so.** A refused prompt sent three times is refused three times.

## With Celery, BullMQ, Sidekiq or SQS

The same shape, in two kinds of job. Do not hold a worker for the length of a render.

| Job | What it does |
| --- | --- |
| `submit` | POST with the job's id as the key, or `job id + failed clip's id` after a failure. Store the generation's id, queue a `check` in 5 seconds |
| `check` | GET the id once. Ended: store the clip. Not ended: queue itself again in 5 seconds |

With a [webhook](polling-and-webhooks.md#be-told-webhook_url) there is no `check` at all. Keep one slow sweep over clips with no ending yet, for the day your receiver was down.

- **At most 50 at once** over the account. On `429 concurrency_limit`, put the job back for `Retry-After` seconds and do not count it as an attempt.
- **On `402`, stop the line.** No job can run until the balance or the key's limit is raised.
- **Copy the file if you need it on your own storage.** Otherwise the id is enough: loopling keeps the clip [until you delete it](download.md).
