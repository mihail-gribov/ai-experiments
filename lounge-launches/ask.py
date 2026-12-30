"""Ask Inola Resolver open questions about every launch in one batch.

Usage:  python ask.py submit | status | fetch
Input:  data/launches.jsonl (see tag.py).
Output: results/resolver.jsonl, one line per launch: id and, per question, the quoted answer or null.
Key:    INOLA_API_KEY in the environment.
"""
import json
import os
import sys
from pathlib import Path

import requests

from tag import launch_id

HERE = Path(__file__).parent
API = "https://api.inola.ai/v1"
STATE = HERE / "batch-state.json"


def head() -> dict:
    return {"Authorization": f"Bearer {os.environ['INOLA_API_KEY']}"}


def submit() -> None:
    questions = json.loads((HERE / "questions-resolver.json").read_text())
    rows = [json.loads(l) for l in (HERE / "data" / "launches.jsonl").read_text().splitlines() if l.strip()]
    lines = [json.dumps({"custom_id": launch_id(r), "url": "/v1/infer", "body": {
        "model": "resolver-mini",
        "input": {"state": f"{r['title']}\n\n{r['what_it_is']}", "questions": questions}}}) for r in rows]
    path = HERE / "batch_input.jsonl"
    path.write_text("\n".join(lines) + "\n")
    with path.open("rb") as f:
        up = requests.post(f"{API}/files", headers=head(), data={"purpose": "batch"}, files={"file": f}, timeout=120)
    up.raise_for_status()
    b = requests.post(f"{API}/batches", headers=head(),
                      json={"input_file_id": up.json()["id"], "completion_window": "24h"}, timeout=60)
    b.raise_for_status()
    STATE.write_text(json.dumps({"batch": b.json()["id"]}))
    print("submitted", b.json()["id"], len(lines), "documents")


def status() -> dict:
    batch = json.loads(STATE.read_text())["batch"]
    b = requests.get(f"{API}/batches/{batch}", headers=head(), timeout=60).json()
    print(b["status"], b.get("request_counts"), b.get("usage"))
    return b


def fetch(unsure_max: float = 0.5) -> None:
    b = status()
    if not b.get("output_file_id"):
        sys.exit("not ready yet")
    r = requests.get(f"{API}/files/{b['output_file_id']}/content", headers=head(), timeout=120)
    r.raise_for_status()
    with (HERE / "results" / "resolver.jsonl").open("w") as out:
        for line in r.text.splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            answers = item["response"]["body"]["output"]["answers"]
            row = {"id": item["custom_id"]}
            for k, a in answers.items():
                found = a["spans"] and a["unsure"] < unsure_max
                row[k] = a["spans"][0]["text"] if found else None
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("saved results/resolver.jsonl")


if __name__ == "__main__":
    {"submit": submit, "status": status, "fetch": fetch}[sys.argv[1]]()
