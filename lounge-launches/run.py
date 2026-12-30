"""Ask Inola Resolver every question about every launch in one batch, with the Inola Python SDK.

Usage:  python run.py submit | status | fetch
Input:  data/launches.jsonl, one launch per line: title, what_it_is, post, launched, comments, upvotes.
        Two questionnaires: questions-card.json is asked of the feed card (title + first 220 characters),
        questions-excerpt.json of the title and description. Both go into one batch file.
Output: results/resolver.jsonl: per launch, a score from 0 to 1 for each closed question and the quotes for each open one.
Key:    INOLA_API_KEY in the environment.
"""
import json
import sys
from pathlib import Path

from inola_sdk import InolaClient, Questionnaire

HERE = Path(__file__).parent
STATE = HERE / "batch-state.json"
MODEL = "resolver-mini"
CARD_CHARS = 220
UNSURE_MAX = 0.5  # an open answer counts only when the model is fairly sure the text holds one


def launch_id(row: dict) -> str:
    return row["post"].rstrip("/").rsplit("/", 1)[1][:8]


def questionnaires() -> dict[str, Questionnaire]:
    return {part: Questionnaire.load(HERE / f"questions-{part}.json") for part in ("card", "excerpt")}


def submit(client: InolaClient) -> None:
    cards, excerpts = {}, {}
    for r in map(json.loads, (HERE / "data" / "launches.jsonl").read_text().splitlines()):
        desc = r["what_it_is"].replace("\r\n", "\n")
        cards[f"{launch_id(r)}:card"] = f"{r['title']}\n\n{desc[:CARD_CHARS]}"
        excerpts[f"{launch_id(r)}:excerpt"] = f"{r['title']}\n\n{desc}"
    q = questionnaires()
    lines = client.batches.lines(cards, q["card"], model=MODEL) + client.batches.lines(excerpts, q["excerpt"], model=MODEL)
    batch = client.batches.create(client.files.create(lines).id)
    STATE.write_text(json.dumps({"batch": batch.id}))
    print("submitted", batch.id, len(lines), "lines")


def status(client: InolaClient):
    batch = client.batches.retrieve(json.loads(STATE.read_text())["batch"])
    print(batch.status, batch.request_counts, batch.usage)
    return batch


def fetch(client: InolaClient) -> None:
    batch = status(client)
    if not batch.done:
        sys.exit("not ready yet")
    rows: dict[str, dict] = {}
    for result in client.batches.results(batch):
        lid = result.custom_id.split(":")[0]
        row = rows.setdefault(lid, {"id": lid})
        if result.response is None:
            print("failed:", result.custom_id, result.error)
            continue
        for name, a in result.response.nouls.items():
            row[name] = round(a.noul, 4)
        for name, a in result.response.quotes.items():
            row[name] = [s.text for s in a.spans] if (a.unsure or 0) < UNSURE_MAX else []
    with (HERE / "results" / "resolver.jsonl").open("w") as out:
        for row in rows.values():
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("saved results/resolver.jsonl")


if __name__ == "__main__":
    with InolaClient() as client:
        {"submit": submit, "status": status, "fetch": fetch}[sys.argv[1]](client)
