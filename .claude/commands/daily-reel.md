---
description: Run the Laynorth daily reel pipeline (drafts only, owner approves)
---
Run the daily reel pipeline for The Laynorth Studios. You are the orchestrator; use the specialist subagents in this order and keep the owner in the loop at each gate.

1. Run `.venv/bin/python -m unittest tests.test_safety` (all must pass).
2. trend-researcher: 5 ideas. competitor-analyst: update docs/style_bible.md if new data exists. Show the owner the top idea. GATE 1: owner picks or changes the idea.
3. scriptwriter: write the script JSON and storyboard. GATE 2: owner says OK to the script. Never render before this.
4. reel-producer: render. qa-editor: review. If FIX, send fixes back to reel-producer and re-check (max 2 rounds), then show the owner the exact fixes made.
5. publisher: BrightBean DRAFT only, then show the approval card. GATE 3: the owner must reply exactly "approve", "change: ..." or "skip".
6. Only after "approve" for that exact draft: the orchestrator (not a subagent) schedules it in BrightBean. The permission prompt for social_schedule_post must also be accepted by the owner.
7. After posting, log it with socialagent.safety.log_post and add a line to data/run_log.md. If any step fails: stop, save state, show the exact error, likely cause and how to retry from that step. Never auto-retry posting.

Argument (optional topic hint): $ARGUMENTS
