# YouthStack Weekly

A newsletter issue every three days. Each issue is a page under `issues/NN/`, the archive is the root page. Nothing is ever deleted.

- `data/queue/`: items collected one per day (resource, invention, market) with their sources.
- `data/issues/NN.json`: the assembled issue. `scripts/build.py` turns it into `issues/NN/index.html` and rebuilds the archive.
- `.github/workflows/post-discord.yml`: when a new `data/issues/NN.json` appears, posts the issue to Discord through the `DISCORD_WEBHOOK_URL` repository secret.
- `data/drafts/NN.json`: a finished issue waiting for approval. `scripts/build.py` renders it to `drafts/NN/` (not linked, noindex). After approval it is moved to `data/issues/NN.json`, which publishes it and triggers the Discord post.
- `data/used/`: queue items already published.

## Reading list (required in every draft)

Every issue has a "Reading list" section with exactly 3 real books, one per topic, in this order: "How money works", "Managing money", "Brain" (how the human brain handles learning, habits, risk and decisions). This rule applies on top of the draft shape in the scheduled task prompt.

- Add a `reading` array to `data/drafts/NN.json`: `[{"topic","title","author","year","why","level"}, ...]` (3 items). Optional `url` only if you opened and verified it.
- Pick from `data/reading-pool.json` (verified books). Copy the fields and set `topic` to the pool key.
- Never repeat a title already used in any `data/issues`, `data/drafts` or `data/used` json. Mix easy and harder reads, favour accessible ones for ages 14 to 18.
- If a topic runs out, add a new real book to the pool only if title, author and year are confirmed in two independent sources. Never invent a title, author, year or claim. In `why`, say honestly when a book is dated, US centred, hard or debated.
- If you cannot fill all three, include fewer rather than guess.
- When you message the owner about a draft, list the three picks too.
- `scripts/build.py` renders the section and `scripts/post_discord.py` adds it to the Discord post. Published issues are never edited retroactively (issue 01 has no reading list).
