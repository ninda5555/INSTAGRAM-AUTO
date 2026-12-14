# Laynorth social agent: rules for Claude
Read MASTER_HANDOFF.md (history + hard rules) and brand.md first. Run `python -m unittest tests.test_safety -v` before changing anything.
Hard rules: free only; never post/schedule without the user's exact "approve" for that exact video+caption; DRAFTS ONLY via BrightBean
(never call social_submit_post / social_schedule_post / social_publish_now, never pass "delivery"); keys never in chat/logs/git;
DRY_RUN default; max 1 post/platform/hour, 5/day; >3 videos needs second confirmation; on failure stop, save state, show error.
Cloud note: this sandbox cannot reach graph.facebook.com, so Instagram goes through BrightBean only.

## The team (Claude Code subagents in .claude/agents/)
trend-researcher, competitor-analyst, scriptwriter, reel-producer, qa-editor, publisher (draft-only tools), growth-strategist.
Run the whole pipeline with `/daily-reel`. Scheduling or publishing tools are set to "ask" in .claude/settings.json, so the owner confirms each one.

## Meta API in the cloud (updated 15 Dec 2026)
graph.facebook.com is reachable and the owner's token is injected by the network proxy (no env var, no .env, never print or ask for it).
Do not add an Authorization header yourself. Instagram account id: 17841411859295787 (@laynorthstudios). Read-only use: insights, own media, business_discovery on public competitor accounts. No publishing through this token: posting goes through BrightBean after "approve".
Example: curl -s "https://graph.facebook.com/v21.0/17841411859295787?fields=username,followers_count,media_count"
