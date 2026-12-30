"""Ask Inola Resolver every question about every launch in one batch.

Usage:  python run.py submit | status | fetch
Input:  data/launches.jsonl, one launch per line: title, what_it_is, post, launched, comments, upvotes.
        Two batch lines per launch: the feed card (title + first 220 characters) with the "card" questions,
        and the title + description with the "excerpt" questions (questions.json).
Output: results/resolver.jsonl: per launch, a score from 0 to 1 for each closed question and the quotes for each open one.
Key:    INOLA_API_KEY in the environment.
"""
import json
import os
import sys
from pathlib import Path

import requests

HERE = Path(__file__).parent
API = "https://api.inola.ai/v1"
STATE = HERE / "batch-state.json"
CARD_CHARS = 220


def launch_id(row: dict) -> str:
    return row["post"].rstrip("/").rsplit("/", 1)[1][:8]


def head() -> dict:
    return {"Authorization": f"Bearer {os.environ['INOLA_API_KEY']}"}


def submit() -> None:
    questions = json.loads((HERE / "questions.json").read_text())
    lines = []
    for r in map(json.loads, (HERE / "data" / "launches.jsonl").read_text().splitlines()):
        desc = r["what_it_is"].replace("\r\n", "\n")
        texts = {"card": f"{r['title']}\n\n{desc[:CARD_CHARS]}", "excerpt": f"{r['title']}\n\n{desc}"}
        for part, text in texts.items():
            lines.append(json.dumps({"custom_id": f"{launch_id(r)}:{part}", "url": "/v1/infer", "body": {
                "model": "resolver-mini", "input": {"state": text, "questions": questions[part]}}}))
    path = HERE / "batch_input.jsonl"
    path.write_text("\n".join(lines) + "\n")
    with path.open("rb") as f:
        up = requests.post(f"{API}/files", headers=head(), data={"purpose": "batch"}, files={"file": f}, timeout=120)
    up.raise_for_status()
    b = requests.post(f"{API}/batches", headers=head(),
                      json={"input_file_id": up.json()["id"], "completion_window": "24h"}, timeout=60)
    b.raise_for_status()
    STATE.write_text(json.dumps({"batch": b.json()["id"]}))
    print("submitted", b.json()["id"], len(lines), "lines")


def status() -> dict:
    b = requests.get(f"{API}/batches/{json.loads(STATE.read_text())['batch']}", headers=head(), timeout=60).json()
    print(b["status"], b.get("request_counts"), b.get("usage"))
    return b


def fetch(unsure_max: float = 0.5) -> None:
    b = status()
    if not b.get("output_file_id"):
        sys.exit("not ready yet")
    r = requests.get(f"{API}/files/{b['output_file_id']}/content", headers=head(), timeout=120)
    r.raise_for_status()
    rows: dict[str, dict] = {}
    for line in filter(str.strip, r.text.splitlines()):
        item = json.loads(line)
        lid = item["custom_id"].split(":")[0]
        row = rows.setdefault(lid, {"id": lid})
        for k, a in item["response"]["body"]["output"]["answers"].items():
            if a["type"] == "noul":
                row[k] = round(a["noul"], 4)
            else:
                row[k] = [s["text"] for s in a["spans"]] if a["unsure"] < unsure_max else []
    with (HERE / "results" / "resolver.jsonl").open("w") as out:
        for row in rows.values():
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("saved results/resolver.jsonl")


if __name__ == "__main__":
    {"submit": submit, "status": status, "fetch": fetch}[sys.argv[1]]()
