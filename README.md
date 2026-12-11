# YouthStack Weekly

A newsletter issue every three days. Each issue is a page under `issues/NN/`, the archive is the root page. Nothing is ever deleted.

- `data/queue/`: items collected one per day (resource, invention, market) with their sources.
- `data/issues/NN.json`: the assembled issue. `scripts/build.py` turns it into `issues/NN/index.html` and rebuilds the archive.
- `.github/workflows/post-discord.yml`: when a new `data/issues/NN.json` appears, posts the issue to Discord through the `DISCORD_WEBHOOK_URL` repository secret.
- `data/drafts/NN.json`: a finished issue waiting for approval. `scripts/build.py` renders it to `drafts/NN/` (not linked, noindex). After approval it is moved to `data/issues/NN.json`, which publishes it and triggers the Discord post.
- `data/used/`: queue items already published.
