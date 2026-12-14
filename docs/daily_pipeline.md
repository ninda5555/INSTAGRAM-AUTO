# Daily reel run
1. Pick topic (brand.md audience) -> 2. write script JSON in reels/ (hook, beats, cap, CTA) -> user OKs script
3. `python -m socialagent reel reels/X.json` -> output/reels/X.mp4 -> 4. `python -m socialagent check output/reels/X.mp4`
5. Upload to BrightBean as DRAFT (request_media_upload -> PUT -> finalize -> social_create_draft aiGenerated=true, IST time)
6. Show approval card. Wait for "approve" / "change:" / "skip". 7. Log result.
Proposed schedule: Mon, Wed, Fri, Sat; drafts ready 6 PM IST; post 8:30 PM IST.
