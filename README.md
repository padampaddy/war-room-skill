# War room: a Claude Code skill

Run a managed team of AI agents like a small company. You (Claude, as CMO or chief of staff) lead a lean team of **department heads on Opus** and **specialist staff on Sonnet**. They work in parallel while you watch them in an animated 2D office, and they ask you questions through a red **!** inbox.

![The war-room office: agents at desks in rooms, with Opus and Sonnet badges](docs/office.jpg)

## What you get

- **An office dashboard.** Each agent sits at a desk in their team's room.
  - Working agents type, their laptop glows, and a progress ring fills.
  - Finished agents lean back with a green tick, and a paper flies to the CMO's desk.
  - Their latest visual (a chart, screenshot or slide) is pinned on a corkboard.
  - Click an agent to see their work, findings, draft and log. Arrow keys flip through images in full view.
- **An owner inbox.** When the lead needs a review or a decision, the CMO desk shows a pulsing red **!**. You answer with buttons and a note, and the answer goes straight back to the Claude session, which watches for it.
- **A lean roster.**

  | Team | Agents | Model |
  |---|---|---|
  | CMO | You (main session) | your session's model |
  | Heads | Growth, Content & Brand, Insights, Competitive Intelligence, Strategy | Opus |
  | Staff | Fact-checker, Researcher, SEO, Designer, Copywriter, Reviewer | Sonnet |

- **A verify-first workflow.** Heads diagnose, a fact-checker checks every claim against the latest code and primary sources, and the lead writes the synthesis. Strategy merges the plans and the studio turns everything into one presentation.
- **Tools:**
  - `status.py`: live desk updates.
  - `inbox.py`: owner questions.
  - `warroom_server.py`: localhost-only server with answer capture.
  - `shot.mjs`: public-page screenshots that block analytics.
  - `render-slides.mjs` and `deck/preview.html`: slide QA.
  - `md2html.py`: reports.

## Install

```bash
git clone https://github.com/padampaddy/war-room-skill ~/.claude/skills/war-room
```

Claude Code picks up skills in `~/.claude/skills/` automatically. Then ask for something like *"spin up a war room of department heads to figure out why our signups dropped"*.

Requirements: Python 3.10+, Node 18+, and Playwright for screenshots (`npm i -D playwright && npx playwright install chromium`, or set `WARROOM_PLAYWRIGHT_DIR` to a folder that has it). Multi-agent runs use Claude Code's Workflow tool.

## Set up a room manually

```bash
python ~/.claude/skills/war-room/scripts/setup_war_room.py ./war-room \
  --title "Acme war room" --banner "Ads paused|red" \
  --launch-json ./.claude/launch.json
python ./war-room/tools/warroom_server.py 8765   # then open http://localhost:8765
```

Keep the room folder out of version control (it holds reports about your business): add it to `.gitignore` or `.git/info/exclude`.

## Safety design

- The server binds to `127.0.0.1`, serves only the room folder, and accepts answers only from its own origin.
- Agent briefs forbid reading secrets and taking outward actions: no posting, sending, purchases or account changes.
- Answers from the inbox that would spend money, publish or send are confirmed in the chat before Claude acts on them.

## Files

```
SKILL.md                      instructions Claude follows
references/                   workflow templates, inbox protocol, deck guide
scripts/setup_war_room.py     creates a room
assets/office/index.html      the office dashboard
assets/tools/                 status, inbox, server, screenshot, render, report tools
assets/roster.json            the lean default roster (edit freely)
```

## License

MIT
