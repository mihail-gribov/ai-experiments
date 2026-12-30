"""Relate the answers to comments, count asks, prices and AI tools; write results/launches.csv.

Input: data/launches.jsonl, results/resolver.jsonl, results/manual.json.
"""
import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean, median

from run import launch_id

HERE = Path(__file__).parent
YES, NO = 0.7, 0.3


def avg(xs: list[int]) -> str:
    return f"{mean(xs):.2f}" if xs else "-"


def main() -> None:
    meta = {launch_id(r): r for r in map(json.loads, (HERE / "data" / "launches.jsonl").read_text().splitlines())}
    res = {r["id"]: r for r in map(json.loads, (HERE / "results" / "resolver.jsonl").read_text().splitlines())}
    manual = json.loads((HERE / "results" / "manual.json").read_text())
    rows = []
    for i, m in meta.items():
        a = res[i]
        rows.append({
            "id": i, "title": m["title"], "post": m["post"], "launched": m["launched"],
            "comments": m["comments"], "upvotes": m["upvotes"],
            "first_person": int(i in manual["labels"]["first_person"]),
            "concrete": int(i in manual["labels"]["concrete"]),
            "problem": a["problem"], "ask": a["ask_yes"],
            "ask_quote": " | ".join(a["ask"]), "price_quote": " | ".join(a["price"]), "free": int(i in manual["free"]),
            "tools": ", ".join(manual["tools"].get(i, [])),
        })
    with (HERE / "results" / "launches.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    c = [r["comments"] for r in rows]
    print(f"{len(rows)} launches, {min(r['launched'] for r in rows)} to {max(r['launched'] for r in rows)}")
    print(f"comments: mean {mean(c):.2f}, median {median(c)}, max {max(c)}, zero: {sum(x == 0 for x in c)}\n")
    print("| feature | launches with | comments with | comments without |\n|---|---|---|---|")
    for name in ("first_person", "problem", "concrete", "ask"):
        yes = [r for r in rows if r[name] >= YES]
        no = [r for r in rows if r[name] <= NO]
        print(f"| {name} | {len(yes)} | {avg([r['comments'] for r in yes])} | {avg([r['comments'] for r in no])} |")
    print(f"\nlaunches with a price quote from the model: {sum(bool(r['price_quote']) for r in rows)}; saying free, checked by hand: {sum(r['free'] for r in rows)}")
    tools = {i: set(t) for i, t in manual["tools"].items()}
    count = Counter(t for s in tools.values() for t in s)
    print(f"AI tools named: {len(count)}; launches per tool: {dict(count.most_common())}")
    pairs = Counter(p for s in tools.values() for p in combinations(sorted(s), 2))
    print(f"tools named together: {dict(pairs.most_common())}")


if __name__ == "__main__":
    main()
