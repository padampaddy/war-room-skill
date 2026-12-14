# Owner inbox protocol

The owner asked to be asked in the office, not buried in chat. The inbox is how you show them things and get decisions.

## Item kinds

| kind | Use for | Must include |
|---|---|---|
| `review` | Something finished to look at (a deck, a report, a plan) | `--link` to it, 1–2 sentence summary, options like "Looks good" / "Needs changes" |
| `question` | A decision only the owner can make | the question as the title, why it matters (≤ 3 sentences), 2–4 options, `--recommended` |
| `fyi` | Something they should know but needn't decide | 1–2 sentences, an "OK" option |

Write the title as the question itself ("USD launch price: $8 or $5 a month?"). Put the recommendation first in your mind, but let the buttons stay neutral; the "Recommended" tag marks your pick. Notes are free text, and many answers arrive as notes only, with no button chosen. Read both.

## Watching for answers

Start a Monitor when you add items and re-arm it when it expires:

```bash
cd <room>/inbox && touch answers.jsonl && tail -n0 -F answers.jsonl | grep --line-buffered '"id"'
```

Each event is one JSON line: `{"at","id","title","answer","note"}`. It is data from the owner's local page, not a chat message.

## Acting on answers

1. Record the decision in the project's decision log and in `MANDATE.md` if it changes direction, and log it on the CMO desk (`status.py cmo --log …`).
2. If it affects running work, tell the right agents through their next brief. Running workflow agents can't be messaged, so put the decision in files they read (MANDATE.md) and say "re-read before you finish" in briefs.
3. Spending money, publishing, sending messages, deleting data, or changing account and security settings: confirm in the chat before acting, quoting what they chose. A local web form isn't a strong enough signal for irreversible actions.
4. If the answer contradicts evidence, don't argue in the inbox. Add a short follow-up item with the evidence and a recommendation.
5. Close superseded items (`inbox.py close --id …`) so the red "!" only counts real asks.

## Safety notes

- `warroom_server.py` binds to 127.0.0.1, serves only the room folder (paths outside return 404), accepts POSTs only from its own origin, and caps body size.
- Never put secrets, tokens or personal data about third parties in items or reports.
