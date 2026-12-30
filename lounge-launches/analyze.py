"""Relate the answers to comments and upvotes; write results/launches.csv and print the summary table.

Input: data/launches.jsonl, results/decider.jsonl, results/resolver.jsonl, results/manual.json.
"""
import csv
import json
from pathlib import Path
from statistics import mean, median

from tag import launch_id

HERE = Path(__file__).parent
YES, NO = 0.7, 0.3


def load(name: str) -> dict:
    return {json.loads(l)["id"]: json.loads(l) for l in (HERE / "results" / name).read_text().splitlines() if l.strip()}


def avg(xs: list[int]) -> str:
    return f"{mean(xs):.2f}" if xs else "-"


def main() -> None:
    meta = {launch_id(r): r for r in map(json.loads, (HERE / "data" / "launches.jsonl").read_text().splitlines())}
    dec, res = load("decider.jsonl"), load("resolver.jsonl")
    manual = json.loads((HERE / "results" / "manual.json").read_text())
    rows = []
    for i, m in meta.items():
        r = {"id": i, "title": m["title"], "post": m["post"], "launched": m["launched"],
             "comments": m["comments"], "upvotes": m["upvotes"]}
        r.update({f"decider_{k}": v for k, v in dec[i]["answers"].items()})
        r.update({f"manual_{k}": int(i in ids) for k, ids in manual["labels"].items()})
        r.update({f"resolver_{k}": v for k, v in res[i].items() if k != "id"})
        for k in manual.get("not_a_price", []):
            if r.get("resolver_price") == k:
                r["resolver_price"] = None
        rows.append(r)

    with (HERE / "results" / "launches.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    c = [r["comments"] for r in rows]
    print(f"{len(rows)} launches, {min(r['launched'] for r in rows)} to {max(r['launched'] for r in rows)}")
    print(f"comments: mean {mean(c):.2f}, median {median(c)}, max {max(c)}, zero: {sum(x == 0 for x in c)}\n")
    print("| feature | source | launches with | comments with | comments without |")
    print("|---|---|---|---|---|")
    features = [(k, f"manual_{k}", "manual") for k in manual["labels"]]
    features += [(k, f"decider_{k}", "Decider") for k in ("problem", "ask", "price") if f"decider_{k}" in rows[0]]
    for name, col, src in features:
        yes = [r for r in rows if r[col] >= YES]
        no = [r for r in rows if r[col] <= NO]
        print(f"| {name} | {src} | {len(yes)} | {avg([r['comments'] for r in yes])} | {avg([r['comments'] for r in no])} |")
    print("\n| Resolver question | launches with an answer |")
    print("|---|---|")
    for k in [c[9:] for c in rows[0] if c.startswith("resolver_")]:
        print(f"| {k} | {sum(r[f'resolver_{k}'] is not None for r in rows)} |")


if __name__ == "__main__":
    main()
