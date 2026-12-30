"""Tag every launch with yes/no questions using Inola Decider, one request at a time.

Input:  data/launches.jsonl, one launch per line: title, what_it_is, post, launched, comments, upvotes.
Output: results/decider.jsonl, one line per launch: id and the answer to each question (0..1).
Key:    INOLA_API_KEY in the environment.
"""
import json
import os
import time
from pathlib import Path

import requests

HERE = Path(__file__).parent
CARD_CHARS = 220  # the feed card shows the title and about this many characters of the description


def launch_id(row: dict) -> str:
    return row["post"].rstrip("/").rsplit("/", 1)[1][:8]


def texts(row: dict) -> dict[str, str]:
    desc = row["what_it_is"].replace("\r\n", "\n")
    return {"card": f"{row['title']}\n\n{desc[:CARD_CHARS]}", "excerpt": f"{row['title']}\n\n{desc}"}


def infer(text: str, questions: dict) -> dict:
    head = {"Authorization": f"Bearer {os.environ['INOLA_API_KEY']}"}
    body = {"model": "decider-mini", "input": {"state": text, "questions": questions}}
    for _ in range(10):
        r = requests.post("https://api.inola.ai/v1/infer", headers=head, json=body, timeout=60)
        if r.status_code in (429, 503):
            time.sleep(float(r.headers.get("Retry-After", 5)))
            continue
        r.raise_for_status()
        return r.json()["output"]["answers"]
    raise RuntimeError("service busy, try again later")


def main() -> None:
    questions = json.loads((HERE / "questions-decider.json").read_text())
    rows = [json.loads(l) for l in (HERE / "data" / "launches.jsonl").read_text().splitlines() if l.strip()]
    with (HERE / "results" / "decider.jsonl").open("w") as out:
        for row in rows:
            answers = {}
            for part, text in texts(row).items():
                answers.update({k: round(v["noul"], 4) for k, v in infer(text, questions[part]).items()})
            out.write(json.dumps({"id": launch_id(row), "answers": answers}) + "\n")
            print(launch_id(row), row["title"][:50])


if __name__ == "__main__":
    main()
