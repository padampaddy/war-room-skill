# Workflow templates

Replace `<ROOM>` with the absolute war-room path (forward slashes). Heads always get `model: 'opus'`, staff `model: 'sonnet'`. Keep each workflow under about 10 agents and chain workflows across turns: read the results, then launch the next phase.

## Shared prompt pieces

```js
const R = '<ROOM>'
const RULES = `HARD RULES: never read .env files or any secret; no outward actions (no posting, sending, ad/account changes, sign-ins, sign-ups, purchases, form submissions); write only ${R}/reports/<your id>.md and ${R}/visuals/<your id>/; cite every number (file or URL + date read); label estimates; quote at most 15 words from any source; facts from the latest code/live product beat plan files.`
const STATUS = (id) => `LIVE STATUS (the owner watches an office view; update at least 6 times): python ${R}/tools/status.py ${id} --status working --current "<doing now>" --progress <n>; findings: --finding "<critical|high|medium|low>|<title>|<evidence>"; visuals: --visual "<png>|<what it proves>" (screenshots: node ${R}/tools/shot.mjs <https-url> ${R}/visuals/${id}/<name>.png [--mobile] [--full]); push drafts: --peek-file ${R}/reports/${id}.md; finish: --status done --progress 100 --current "Report ready" --peek-file ${R}/reports/${id}.md.`
const SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string' },
  top_problems: { type: 'array', items: { type: 'object', properties: { title: { type: 'string' }, evidence: { type: 'string' }, severity: { type: 'string', enum: ['critical', 'high', 'medium', 'low'] } }, required: ['title', 'evidence', 'severity'] } },
  recommendations: { type: 'array', items: { type: 'string' } },
  report_path: { type: 'string' } }, required: ['verdict', 'top_problems', 'recommendations', 'report_path'] }
```

## Heads in parallel (opus)

```js
export const meta = { name: 'war-room-heads', description: 'Department heads diagnose the problem in parallel', phases: [{ title: 'Heads' }] }
// …shared pieces…
const CONTEXT = `Company, product and problem in 5 lines. Read ${R}/data-pack/README.md first.`
const HEADS = [
  { id: 'growth', brief: 'Paid channels, the path from ad to first value to sign-up, activation and retention…' },
  { id: 'brand', brief: 'Organic content and social, positioning, message, offer and price…' },
  { id: 'insights', brief: 'Customer and market, measurement gaps and data quality, unit economics per market…' },
  { id: 'competitors', brief: 'How competitors market: channels, live ads in public ad libraries, first run, pricing; ranked tactics to copy…' },
]
phase('Heads')
const res = await parallel(HEADS.map((h) => () => agent(
  `You are the ${h.id} head (status id "${h.id}"). ${CONTEXT}\nYOUR BRIEF: ${h.brief}\nReport: verdict; what's broken (ranked, with evidence); root causes; what good looks like; recommendations (stop/start/fix, effort, cost, impact, owner); a 30-day plan; data still needed.\n${RULES}\n${STATUS(h.id)}`,
  { label: h.id, phase: 'Heads', model: 'opus', schema: SCHEMA }).then((r) => ({ id: h.id, ...r }))))
return res.filter(Boolean)
```

## Verify pass (sonnet staff; run before you synthesise)

```js
agent(`You are the Fact-checker (status id "factcheck"). Build the current fact sheet from the LATEST code (a read-only worktree of origin/main at <path>) and the live product, then audit every product/code claim in ${R}/reports/*.md. Separately, verify every outside claim (prices, offers, dates, platform rules) with primary sources read today. Output a table: old claim → correct fact → evidence (file:line or URL + date). ${RULES} ${STATUS('factcheck')}`,
  { label: 'Fact-checker', model: 'sonnet' })
```

Use the Researcher (sonnet) for screenshot and source gathering, and the SEO specialist (sonnet) for search questions, so the heads stay on judgment.

## Strategy merge (opus)

Once the department plans exist (`reports/plan-<id>.md`), have the Strategy head write `reports/plan.md` with:
- the mandate in 10 lines;
- gates with owners and dates;
- 30/60/90 days, with weeks 1–4 in detail;
- the budget by line and week, with kill/scale rules;
- a scorecard;
- code tasks;
- risks;
- numbered owner decisions, each with a recommendation.

It should resolve conflicts between heads explicitly and say what it cut.

## Deck build (sonnet studio)

Storyboard by the Designer (or Strategy for the narrative) → Copywriter → 2–4 Designer builders in parallel, each owning a slice of slide ids → Reviewer (fact pass, then design pass, editing files directly). See `deck.md`. Builders must not edit shared files (deck.css, deck.json); only the Reviewer and you do.
