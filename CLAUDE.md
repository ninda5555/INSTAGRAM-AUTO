# Laynorth social agent: rules for Claude
Read MASTER_HANDOFF.md (history + hard rules) and brand.md first. Run `python -m unittest tests.test_safety -v` before changing anything.
Hard rules: free only; never post/schedule without the user's exact "approve" for that exact video+caption; DRAFTS ONLY via BrightBean
(never call social_submit_post / social_schedule_post / social_publish_now, never pass "delivery"); keys never in chat/logs/git;
DRY_RUN default; max 1 post/platform/hour, 5/day; >3 videos needs second confirmation; on failure stop, save state, show error.
Cloud note: this sandbox cannot reach graph.facebook.com, so Instagram goes through BrightBean only.
