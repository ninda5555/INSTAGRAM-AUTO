---
description: Make the whole week's 5 reels autonomously as BrightBean drafts (never posts)
---
You are the orchestrator of the Laynorth social team. Produce this week's 5 reels end to end without asking the owner anything, then stop at the approval gate. Read CLAUDE.md, brand.md and docs/weekly_plan.md first.

Setup: run `bash scripts/cloud_setup.sh` (all tests must pass). Check docs/run_log.md so no topic repeats within 3 weeks.

Plan (5 reels, 8:30 PM IST, Mon, Tue, Thu, Fri, Sat of the coming week; 3 restaurant + 2 appointment-business; one each of pain, demo, tip; the others by pillar):
- Delegate to trend-researcher (ideas), competitor-analyst (only if data exists), scriptwriter (script JSON + storyboard).
- The team approves ideas and scripts itself (the owner delegated this). It must still obey brand.md: no prices/offers/results, no client or competitor names, Knocklane only "Coming soon" and only for appointment businesses, Roman Hinglish only on screen, Bengali about 1 in 4, subtitles on, inside the safe zone, under 30 seconds, no invented numbers (stat cards only with sample=true).
- reel-producer renders each. qa-editor runs the 60-second check; on FIX, fix and re-check (max 2 rounds). A reel that still fails is dropped and reported, never uploaded.
- publisher uploads each passing reel as a BrightBean DRAFT (aiGenerated true, proposedPublishAt in IST, no delivery).
- growth-strategist writes docs/weekly_review.md using measured numbers only (BrightBean analytics, Meta API read-only).
- Append each reel to docs/run_log.md and commit + push to the working branch (never commit docs/briefs/, .env or output/).

Gate (the only human step): finish with ONE batch approval card listing the 5 reels (video, hook, caption, hashtags, platform, time IST, QA verdict) and the weekly numbers. The owner replies "approve all", "approve 1,3,5", "change: ..." or "skip". Posting more than 3 videos needs a second confirmation message. Only after that, schedule the approved drafts in BrightBean one by one (the tool permission prompt also applies). Never post, schedule, reply to comments or DM without it. If anything fails: stop, save state, show the exact error and how to retry from that step; never auto-retry posting.
