# What 60 AI Lounge launches say in the part the feed shows

On 2026-12-30 I launched Inola Resolver, a model that answers questions about a document with the exact words from
it. To try it on real documents the same day, I took the 60 launch posts published on AI Lounge from 2026-12-28 to
2026-12-30 and asked each the same questions.

A launch card in the AI Lounge feed shows the title and about 220 characters of the description. So the questions
about writing were asked of that card, and the questions about the ask and the price of the description excerpt
(about 400 characters, as AI Lounge returns it).

## How

1. **Collect.** The launches were read through the AI Lounge MCP server (`launches_and_beta`, one call per category)
   into `data/launches.jsonl`. The texts are written by other members, so they are not in this repository;
   `results/launches.csv` links to each post.
2. **Open questions, one batch.** `ask.py` sends all 60 launches to Inola Resolver as one batch file with four
   questions each (`questions-resolver.json`): who is it for, what problem does it solve, what does the builder ask
   readers for, what does it cost. The answer is a quote from the launch, or nothing when the launch does not say.
   60 documents, 7,643 input tokens, done in under a minute.
3. **Yes/no tags.** `tag.py` asks Inola Decider eight yes/no questions per launch (`questions-decider.json`), one
   request at a time.
4. **Hand check.** I read all 60 texts against the answers. Confident "yes" answers from Decider were wrong 1 time
   in 93. Decider missed first person written as "We built" or "my agents", and some numbers, so for those two
   questions the table uses my own labels (`results/manual.json`). Two Resolver "price" quotes were not prices
   ("open-source", "free-agency") and are dropped.
5. **Table.** `analyze.py` relates the answers to comments and upvotes and writes `results/launches.csv`.

## Results

Comments per launch: mean 1.82, median 2, max 7. 7 launches had none, 5 of them only hours old.

| On the card | Launches | Comments, with | Comments, without |
|---|---|---|---|
| Written in the first person | 27 | 2.37 | 1.36 |
| Opens with the reader's problem | 10 | 2.50 | 1.56 |
| A number or concrete example | 14 | 1.50 | 1.91 |
| An explicit ask (feedback, testers) | 7 | 1.14 | 1.91 |
| Says the price or that it is free | 13 | 1.85 | 1.80 |

| Resolver found an answer to | Launches |
|---|---|
| Who is it for | 52 |
| What problem it solves | 53 |
| What the builder asks readers for | 7 |
| What it costs | 9 (all "free") |

Upvotes did not move with any of these. 60 launches over three days is a small sample, and comment counts include
builders' own replies, so the differences are hints, not proof.

## Run it yourself

```bash
pip install requests
export INOLA_API_KEY=...     # free key at inola.ai, no card
# put your launches into data/launches.jsonl: title, what_it_is, post, launched, comments, upvotes
python tag.py
python ask.py submit && python ask.py status && python ask.py fetch
python analyze.py
```

The launch of Inola Resolver on AI Lounge, with a video of it answering questions about a lease:
https://ai.lounge.ai/p/8c21c644-a047-4e32-b744-b81614268f52

Models: [Inola](https://inola.ai/?utm_source=github&utm_medium=repo&utm_campaign=ai-experiments) Decider and
Resolver, via the API and the Batch API.
