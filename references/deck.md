# Turning the room's work into one presentation

## Where the deck lives

- **Claude Artifacts Slides type** (if the `claude-artifacts` tools exist): call `guide` with intent "slides", then `create_from_type` with the Slides type. Read `format.md`, `layout.md` and `craft.md` with `describe_type` and save the essentials to `<room>/deck/FORMAT-GUIDE.md`, so builder agents can read them. Upload images with `upload_asset` and replace `src="ASSET:<path>"` placeholders with the returned `/_blob/<id>` URLs before `publish_files`.
- **Otherwise:** a self-contained HTML deck or a `.pptx` via the pptx skill.

## Local build loop (works for either)

- Files live in `<room>/deck/project/`: `deck.json` (order, sections, faces), `deck.css` (shared tokens and classes), and `slides/<id>.html` (one `<section id>` each).
- Preview at `http://localhost:<port>/deck/preview.html` (all slides) or `?slide=<id>`.
- Render PNGs for QA: `node <room>/tools/render-slides.mjs <id> …` writes `visuals/designer/slide-<id>.png`, which builders register as visuals so the owner sees slides appear on the Designer's corkboard.

## Rules that save rework

- **Storyboard first:** ids, one idea per slide, the proof (an exact visual or chart), every number with its source file, and fact status (verified or check).
- **Builders own a slice of slide ids** and never touch `deck.css` or `deck.json`. You set the final order; the Reviewer may edit `deck.css`.
- **Page numbers:** use the CSS counter (`section { counter-increment: page }` plus `.footer-page::after { content: counter(page) }`), never hardcoded numbers, so inserted sections don't break them.
- **Colour roles are fixed and always come with words:** problem, decision, structure, a market accent.
- **Publish in parts** if the plan is still changing: diagnosis first, plan slides after the owner's decisions. Then raise a `review` item in the inbox with the link.
- A complete deck for an owner usually means: opening, diagnosis, one or two slides per department with its data, competitors, economics and the decision, the plan (gates, budget, scorecard, timeline, risks), open decisions, and an appendix of reports.
