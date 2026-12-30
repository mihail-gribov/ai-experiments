# What 60 AI Lounge launches reveal about how builders present their products

On 2026-12-30 I launched Inola Resolver, a model that answers questions about documents with exact quotes from the
source, and tried it the same day on the 60 launch posts published on AI Lounge from 2026-12-28 to 2026-12-30.
Every launch got the same questions: is it written in the first person, does it open with the reader's problem,
what does the builder ask readers for, what numbers does it give, which AI tools does it work with, what does it cost.

## Results

**First person and the reader's problem.** Launches written in the first person, or opening with a problem the
reader has, got noticeably more comments. Almost all of the most discussed launches start one of those two ways.

![Average comments per launch with and without each characteristic](images/comments.png)

| On the card | Launches | Comments, with | Comments, without |
|---|---|---|---|
| Written in the first person | 27 | 2.37 | 1.36 |
| Opens with the reader's problem | 10 | 2.50 | 1.56 |
| A number or concrete example | 14 | 1.50 | 1.91 |
| An explicit ask (feedback, testers) | 7 | 1.14 | 1.91 |

**Asks.** Only 7 of 60 ask readers for something specific in the first lines, for example "honest UX and
ATS-scoring feedback" or "tell me what is unclear or missing before a real business would agree to a small paid
pilot".

**Numbers.** 11 launches give numbers about size (8,270 lab machines, 610 projects, 40+ formats, 31 test personas).
Only 2 report a measured result, such as how many attacks got through with and without a guard. A number in the
first lines did not bring more comments.

**AI tools.** Asked which AI tools each product works with, with no list of names given, Resolver found 14 different
tools. Claude Code is named in 8 launches; Codex in 3, always next to Claude Code; Claude or ChatGPT in 5 more.
Two loose clusters emerge, coding agents and chat assistants, and no launch names both Claude Code and ChatGPT.

![Which AI tools are named together](images/ai-tools.png)

**Prices.** All 10 launches that mention a price say it is free.

Comments per launch: mean 1.82, median 2, max 7. 60 launches over three days is a small sample, and comment counts
include builders' own replies, so the differences are hints, not proof.

## How

1. **Collect.** The launches were read through the AI Lounge MCP server (`launches_and_beta`, one call per category)
   into `data/launches.jsonl`. The texts are written by other members, so they are not in this repository;
   `results/launches.csv` links to each post.
2. **Ask.** `run.py` uses the Inola Python SDK: two questionnaires (`questions-card.json`, `questions-excerpt.json`)
   go to Inola Resolver as one batch file, two lines per launch: the feed card (title and the first 220 characters) and the description (about 400 characters, as AI
   Lounge returns it). 120 lines, 33,849 input tokens, done in 41 seconds.
3. **Check.** I read all 60 launches against the answers. For first person and concrete numbers the table uses my
   own labels, and the AI tools named by each launch were grouped by hand from Resolver's quotes
   (`results/manual.json`). The "free" count is from my reading too: the model's price quotes move a little between runs.
4. **Count.** `analyze.py` relates the answers to comments, counts asks, prices and tools, and writes
   `results/launches.csv`.

## Run it yourself

```bash
pip install "inola-sdk @ git+https://github.com/inola-ai/sdk-python@64c4828d5facf03426fde0657539a149bcb8b907"  # SDK 1.1.0
export INOLA_API_KEY=...     # free key at inola.ai, no card
# put your launches into data/launches.jsonl: title, what_it_is, post, launched, comments, upvotes
python run.py submit && python run.py status && python run.py fetch
python analyze.py
```

The launch of Inola Resolver on AI Lounge, with a video of it answering questions about a lease:
https://ai.lounge.ai/p/8c21c644-a047-4e32-b744-b81614268f52

Model: [Inola](https://inola.ai/?utm_source=github&utm_medium=repo&utm_campaign=ai-experiments) Resolver, via the
Batch API and the [Inola Python SDK](https://github.com/inola-ai/sdk-python) 1.1.0.
