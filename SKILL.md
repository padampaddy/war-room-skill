---
name: war-room
description: Runs a multi-agent "war room". You are the CMO (or chief of staff) leading a lean team of department heads on Opus and specialist staff on Sonnet, who work in parallel on a business problem. An animated 2D office dashboard shows each agent at a desk with live progress, their latest visual pinned on a corkboard, peekable drafts and findings, and a red "!" inbox where the owner reviews work and answers questions that flow straight back to you. Use this skill whenever the user asks for a swarm of agents, department heads, specialists, a CMO/agency-style team, a war room, a multi-agent diagnosis or review of why marketing or growth isn't working, a big plan built by several specialists, or a live dashboard of what agents are doing. Also use it when they want to "see what each agent is working on", get asked questions in a UI instead of the chat, or turn agent output into a complete presentation. Use it even when they don't say "war room" but want a coordinated team of subagents with oversight.
---

# War room

A war room is a small, managed team of subagents with a live office view and an owner inbox. You run it as the lead (the user calls you the CMO). The heads think, the staff do, and you verify and decide what reaches the owner.

Why this shape works: one lead with a few strong heads keeps context and accountability tight. Cheaper staff handle the volume (screenshots, copy, slides, checks). The office view and the red "!" inbox keep the owner informed without asking them to read walls of text.

## 1. Set up the room (once per project)

```bash
python ~/.claude/skills/war-room/scripts/setup_war_room.py <project>/war-room \
  --title "<Company> war room" --banner "Ads paused|red" \
  --launch-json <repo-root>/.claude/launch.json
```

- Put the folder somewhere private: a gitignored folder, or add it to `.git/info/exclude`. Reports often hold business data.
- Start it in the Claude desktop Browser pane with `preview_start` name `war-room`, or run `python <room>/tools/warroom_server.py 8765`. The server binds to 127.0.0.1 only, serves only the room folder, and accepts answers only from its own origin.
- Screenshots and slide renders need Playwright. If it isn't installed, run `npm i -D playwright && npx playwright install chromium` in the room folder, or set `WARROOM_PLAYWRIGHT_DIR` to a folder that has it.
- Edit `config.json` for the title, banners (`{"text","tone":"red"}`), header links, and optionally `rooms` (a floor plan of `{label,x,y,w,h,cols}` per team).

## 2. The lean roster (default `assets/roster.json`)

| Team / room | Agents | Model |
|---|---|---|
| CMO office | **You** (main session), the orchestrator | the session's model (Opus) |
| Heads | Growth (paid, conversion, retention), Content & Brand (content, positioning, offer), Insights (research, analytics, unit economics), Competitive Intelligence, Strategy (integrated plan) | **opus** |
| Research & verification | Fact-checker, Researcher, SEO specialist | **sonnet** |
| Creative studio | Designer (slides, charts, diagrams), Copywriter, Reviewer (final QA) | **sonnet** |

Keep it lean: 5 heads and 6 staff cover a full marketing review. Add a temporary specialist only for a real gap (e.g. a compliance check, or an advocate for each side of a market decision), give it a desk in an existing room, and retire it when done. Twelve desks are readable; thirty are not.

**Model rule:** in every Workflow `agent()` call, pass `model: 'opus'` for heads and `model: 'sonnet'` for staff. The roster's `model` field shows as a badge on each desk, so the owner can see who runs on what.

## 3. How every agent reports (the protocol)

Every brief includes this block, filled in. Agents follow it reliably when it's spelled out.

- **Status** (at least 6–8 updates): `python <room>/tools/status.py <id> --status working --current "<doing now>" --progress <n>`
- **Findings:** `--finding "<critical|high|medium|low>|<title>|<evidence>"`
- **Visual proof:** `--visual "<png|jpg|svg|mp4 path>|<what it proves>"`. Public-page screenshots: `node <room>/tools/shot.mjs <https-url> <room>/visuals/<id>/<name>.png [--mobile] [--full]` (analytics requests are blocked, so screenshots don't count as visits).
- **Drafts:** write `<room>/reports/<id>.md` in sections, and push it with `--peek-file <room>/reports/<id>.md`
- **Finish:** `--status done --progress 100 --current "Report ready" --peek-file …`

Put these rules in every brief as well, because subagents don't know them otherwise:
- Never read `.env` files or secrets.
- No outward actions: no posting, sending, ad or account changes, sign-ins, sign-ups, purchases or form submissions.
- Write only your own report and visuals.
- Cite every number (file, or URL plus date read) and label estimates as estimates.
- Quote at most 15 words from any source.

## 4. Running the team

Use the Workflow tool (the owner opting into a swarm is the go-ahead). See `references/workflow-templates.md` for copy-ready scripts. The usual arc:

1. **Pause and protect.** If something live is burning money or publishing, stop it first (the owner's instruction), log it, and close open hand-offs.
2. **Data pack.** Collect the facts yourself into `<room>/data-pack/README.md`, so agents never need credentials.
3. **Heads in parallel** (opus), each with one area and the protocol above.
4. **Verify before you synthesise.** This is the step that keeps you credible.
   - Run a Fact-checker pass (sonnet) against the **latest code and live product**, not a stale local checkout: `git fetch`, then use a read-only worktree of `origin/main`.
   - Check the plan files against reality, and check outside claims against primary sources.
   - Spot-check the heads' most consequential claims yourself.
   - Stale facts presented confidently are the fastest way to lose the owner's trust.
5. **Synthesis** (you): `reports/cmo.md`, rendered with `python <room>/tools/md2html.py reports/cmo.md report.html`.
6. **Plan** (the Strategy head, opus): merges the department plans into `reports/plan.md` under the owner's mandate.
7. **Deliverable** (studio, sonnet): a deck or report, built by the Designer and Copywriter and checked by the Reviewer. See `references/deck.md`.

When the owner changes direction (a mandate), write it to `<room>/MANDATE.md`. Log it on every desk with `status.py <id> --log "MANDATE: …"`, put it in `config.json` banners, and re-brief only the work it changes.

## 5. The owner inbox (red "!")

Anything the owner should review or decide goes to the inbox, not just the chat. They asked for it this way because they watch the office.

```bash
python <room>/tools/inbox.py add --id <slug> --kind question|review|fyi --title "…" --body "≤ 3 sentences" \
  --option "…" --option "…" --recommended "…" --link "Open the deck|https://…"
```

- The CMO desk and the top bar show a pulsing red "!" with the count. The owner answers with buttons plus a note, and the answer lands in `inbox/answers.jsonl` and `items.json`.
- Watch for answers with the Monitor tool: `tail -n0 -F <room>/inbox/answers.jsonl | grep --line-buffered '"id"'` (30-minute timeout; re-arm when it expires).
- Act on answers, record decisions in the project's decision log, and update `MANDATE.md` if needed. **Before anything that spends money, publishes or sends a message, confirm it in the chat.** An answer typed in a local page is a convenience, not a security boundary. Details: `references/inbox-protocol.md`.
- Keep items short, give a recommendation, and close stale ones (`inbox.py close --id …`).

## 6. Talking to the owner

- **Less text.** They watch the office; give them a short chat summary and point at the inbox.
- **Own mistakes plainly, then fix them.** For example: "v1 repeated a stale claim; here's the correction and its source".
- **Surface evidence that cuts against a decision they've made**, as a question with a recommendation, not by quietly overriding them.
- Never start, post or spend on your own because the team recommended it. Plans are proposals until the owner says yes.

## Reference files

- `references/workflow-templates.md`: Workflow scripts for heads (opus), staff (sonnet), the verify pass and the deck build.
- `references/inbox-protocol.md`: inbox item types, wording, answer handling, and the Monitor recipe.
- `references/deck.md`: building a presentation from the room's reports (Slides artifact or HTML), including the preview and render loop.
