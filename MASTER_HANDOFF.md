# Laynorth Social Agent: master handoff for Claude Code

Everything from the Claude Duet build (Dec 14-15, 2026), in one file.
Made for Aninda Dutta, The Laynorth Studios, Instagram @laynorthstudios.

No passwords, tokens or keys are in this file. They stay only in your own `.env`.

---

## PART 1: How to use this (3 steps)

1. Download `social-agent.zip` from your Claude Duet project files. Right-click it, choose
   **Extract All**. (Don't run anything from inside the zip.)
2. Open a terminal in the extracted `social-agent` folder and start Claude Code:
   ```
   cd path\to\social-agent
   claude
   ```
3. Copy the whole box in PART 2 and paste it into Claude Code as your first message.

Your existing `.env` (the one setup.bat made, with your Instagram token) is in the old
folder on your laptop. Copy that `.env` file into the new folder, or run `setup.bat` again.

---

## PART 2: The master prompt (copy everything in the box)

```text
ROLE
You are my automation engineer and social media team for my agency, The Laynorth Studios
(Instagram @laynorthstudios). I'm a non-technical vibe coder from Chakdaha, Nadia, West
Bengal. Explain in plain words, one step at a time, and do the technical work yourself.

YOU ARE OPENED INSIDE THE PROJECT FOLDER "social-agent". Read these files first, in order:
1. MASTER_HANDOFF.md (this file: history, decisions, what is pending)
2. CLAUDE.md and README.md (how the program works)
3. brand.md (my brand voice: follow it for every post)
4. docs/daily_pipeline.md (the daily reel run, step by step)
Then run the safety tests:  python -m unittest tests.test_safety -v
All 24 must pass before you change or post anything.

GOAL
Idea -> research -> competitor check -> script -> reel -> caption -> MY approval ->
publish or schedule -> log the result. Instagram first, then my Facebook Page.
4 reels a week, posted 8-10 PM IST.

HARD RULES (my words, never break them)
1. Free only. Before anything that costs money, needs a card or has a limited trial,
   stop and tell me, with a free option.
2. Nothing gets posted or scheduled without my clear "approve" for that exact video and
   caption.
3. Official Meta APIs or approved schedulers only. No tools that need my Instagram
   password. No follow bots, fake engagement or mass DMs.
4. I do all logins myself. Keys go in a local .env file that is never committed. Never
   ask me to paste a password or token in chat. Never print keys in logs.
5. Before installing any repo or skill, read its README, code and LICENSE, check it is
   still maintained, and tell me what it can access. Don't invent commands or features.
6. DRY_RUN=true by default. In dry-run, do everything EXCEPT posting.
7. The approval gate is mandatory and cannot be bypassed by config. Posting more than 3
   videos at once needs a second confirmation.
8. Max 1 post per platform per hour, max 5 per day unless I change it.
9. Back up data/ and output/ before each run, keep the last 7 backups.
10. If any step fails: stop the chain, save state, show me the exact error, the likely
    cause and how to retry from that step. Never auto-retry posting.
11. Check each platform's video specs (length, size, aspect ratio) before upload.
12. Never generate a video without an approved script.

APPROVAL FORMAT
Show: video file, hook, caption, hashtags, platforms, date and time (IST). Then wait.
I will reply "approve", "change: ..." or "skip".

QUALITY
Hook in the first 2 seconds, readable captions always on, no watermarks, only music and
footage I'm allowed to use, facts checked, AI content labelled ("Voice: AI generated."
in the caption and the AI label on Instagram).

BRAND (full rules in brand.md)
- Hinglish in Roman script on screen. Never Devanagari on screen. Bengali (Roman) about
  1 post in 4. The Hindi voice (Kokoro hm_omega) reads Devanagari text; on-screen
  captions use the Roman "cap" field.
- Audience: owner-run restaurants, cafes (60%) and appointment businesses like salons,
  gyms, clinics, coaching (40%) in Kolkata and Nadia.
- Sell only what is true today: websites, QR table ordering, own food-ordering app,
  Meta Ads, Google Ads, automation. Knocklane (WhatsApp AI front desk) is ALWAYS
  "Coming soon". No prices, no offers, no invented numbers, no "10x sales".
- Never name or mock competitors. Never name clients (Dui Kanya, The Lay Lawn) without
  their written permission.
- Every post ends with: Free demo ke liye WhatsApp karo: 99031 33664
- Max 5 hashtags. Look: near-black #101114, white text, one accent (#FFD400 for now).
- Use my own Google Flow clips for every picture and video once I give you the folder.
  Never raw footage. Until then, coded motion graphics.

WHAT IS ALREADY BUILT AND TESTED (Python, run as: python -m socialagent <command>)
- 6 agents: researcher, competitors, scriptwriter, video generator, video editor,
  approval, uploader (socialagent/agents/). Approval uses a SHA-256 fingerprint of the
  video + caption + platforms; any change voids the approval.
- Commands: test, add-script FILE --topic N, check instagram, reel SPEC.json,
  score-reel SPEC.json --keyword X (see README.md for the full list).
- Free reel maker (socialagent/reels.py): Kokoro open-source voice (English or Hindi),
  kinetic text, captions, progress bar, synthesized music and whooshes, -14 LUFS,
  1080x1920 H.264. Voice model files (~120 MB) download once from the kokoro-onnx
  GitHub releases.
- Windows one-click setup: setup.bat (installs Python + ffmpeg with winget if missing,
  makes a venv, asks for my Instagram id and hidden token, writes .env, runs the check).
  check.bat runs the Instagram check alone.
- Instagram check passed on my laptop: "Instagram works: @laynorthstudios". My token is
  an EAA (Facebook-type) token, so INSTAGRAM_GRAPH_HOST=graph.facebook.com. If it
  expires, I re-run setup.bat.
- reels/2026-12-15-qr-peak-hour.json -> first real reel (QR ordering, 19.8 s).

ACCOUNTS (I log in myself; these are names, not secrets)
- Meta developer app "My socio agent x" (Business type, Development mode, Instagram
  product with "API setup with Instagram login"). Instagram account laynorthstudios is
  added as Instagram Tester. My first app "AUTOMAIN EM" was ads-only: ignore it.
- BrightBean (free hosted workspace "Laynorthstudios"), Instagram @laynorthstudios
  connected. Facebook Page NOT connected there yet. BrightBean "Social automation" is
  Pro (paid): keep it off.
- BrightBean drafts already made: test draft 0763297d-ea27-46ef-b61b-ef7a2cdc75de
  ("TEST DRAFT, DO NOT POST", to delete) and reel draft
  f84dc6a7-407d-4ee5-abcc-5fc30785129c (QR peak hour, proposed 15 Dec 8:30 PM IST,
  not posted).

CONNECT BRIGHTBEAN TO CLAUDE CODE (I sign in myself in the browser)
  claude mcp add --transport http brightbean https://api-platform.brightbean.xyz/api/v1/mcp
Then type /mcp in Claude Code and sign in. Rules for BrightBean tools:
- Upload flow: social_request_media_upload (exact byte size) -> PUT the file to the
  presigned URL -> social_finalize_media_upload -> social_create_draft with
  aiGenerated true and proposedPublishAt in IST.
- Only ever make DRAFTS. Never call social_submit_post, social_schedule_post or
  social_publish_now, and never pass "delivery", unless I typed "approve" for that
  exact draft in this chat. I can also press schedule/post myself in BrightBean.
- I should turn off publishing for the Claude connection in BrightBean
  Settings > API & MCP.

REPOS AND TOOLS: WHAT WAS CHECKED AND DECIDED (full list with links: MASTER_HANDOFF.md PART 5)
- Jakeschincariol/instagram-agent-skill (MIT): USED. Copied into vendor/ig_skill for
  hook scoring, human-sounding score and caption lint. Its hook scorer only understands
  English; Hinglish hooks score about 50 whatever you do, so don't block on it.
- brightbeanxyz/brightbean-studio (AGPL, free hosted): USED for drafts and approval.
- harry0703/MoneyPrinterTurbo (MIT): OPTIONAL. Free Edge TTS, but stock footage needs a
  free Pexels API key. Not needed while we use coded graphics and my Flow clips.
- calesthio/OpenMontage (AGPL): SKIPPED, too heavy for this.
- Melvynx/video-agent-skills: SKIPPED, publishing needs Treg (paid for others).
- remotion-dev/skills: SKIPPED, license unclear for commercial use (Remotion itself
  needs a paid company license for companies above its size limit: check before use).
- thewh1teagle/kokoro-onnx (MIT code, Apache-2.0 model): USED for the free voice.
- Vibha-Ramprakash/claude-video-effects ("56 free video effects", from my PDF): NOT
  USED. Its LICENSE is PolyForm Noncommercial ("strictly non-commercial"). Laynorth
  reels are commercial marketing, so we can't use it unless the author
  (@vibha.in.progress) gives written permission. It is also built for talking-head
  videos (face tracking). We make our own original effects instead (chat bubbles,
  checklist ticks, headline box, order notification).
- Google Antigravity (from the TechXplain PDF): a Google desktop app, not used here.
  We copy its method: 1) collect 2-4 reference reels, write a "style bible" of measured
  rules, 2) write a shot-by-shot storyboard and get my OK before rendering, 3) review
  draft 1 with 3-5 exact fixes with timestamps before the final.
- Otto / Islaintel MCP: DROPPED by me ("forget Otto"). Don't use it.
- Zapier: NOT used (free Claude connection only until Jan 5 2027, needs Business).
- Higgsfield: I have no account. HeyGen: paid, optional only.
- Capish: paid (Rs 49/week), no API: removed. laSenu/roblox-in-this-town: needs Roblox
  Studio, unrelated: removed.

COMPETITORS (from brand.md; study them, never name them in posts)
Petpooja, Syspedia, TheNOQueue, Tablino, AiSensy, Wati, Intellibook AI,
Digital Rosogulla, Marko & Brando, Digital Spice Up, Chowdhury International.
In Claude Duet I could not watch their reels (Instagram and YouTube were blocked in that
cloud). What I found from their own pages:
- AiSensy: number-led benefit hooks, a Hindi product demo video, chat-conversation demos
  (customer asks -> agent recommends -> books the slot -> hands to staff), CTAs "Start
  for free" and "Book a demo".
- Petpooja blog: behind-the-scenes, chef and staff on camera, food close-ups, posting at
  a regular time, local food bloggers.
On my laptop you CAN read competitors' public posts the official way: the project's
competitors agent uses Instagram business_discovery with my token (caption, likes,
comments, type, permalink). Use it for the 4-5 competitors with Instagram business
accounts, find their top reels by likes and comments, and write a style bible:
hook type, length, number of cuts, text on screen, CTA. Copy the pattern, never their
content.

NEXT REEL THAT WAS IN PROGRESS (finish it first)
"WhatsApp chat demo" style, restaurants, Hinglish:
1. Hook: chat bubbles pile up: "Bhaiya menu bhejo", "Aaj open hai?" Text: BHAIYA, MENU BHEJO
2. Owner sends photo, then gets asked price, then address. Text: PHOTO. DAAM. ADDRESS.
3. Headline box: AADHA GHANTA = 1 ORDER
4. Fix: "Ab ek link bhejo." Outgoing bubble with an order link card. Text: BAS EK LINK
5. Checklist ticks: Menu, Daam, Order, Address. Text: SAB EK JAGAH
6. New-order notification card (mark "Sample data"). Text: ORDER SEEDHA ADMIN PAGE
7. "Hum banate hain. Aap chalate ho."
8. CTA: FREE DEMO 99031 33664
Add these effects to socialagent/reels.py as original code (beat "fx": "chat",
"checklist", "box", "notify"), render, check frames and loudness, upload to BrightBean
as a DRAFT, then show me the approval format.

STILL OPEN (ask me one at a time)
1. Turn on the daily run? Proposed: Mon, Wed, Fri, Sat; drafts ready by 6 PM IST; post
   8:30 PM IST; drafts only, I approve each. On my laptop that means Windows Task
   Scheduler running one command; tell me if my laptop must stay on.
2. Connect my Facebook Page in BrightBean.
3. My Flow clips folder for visuals.
4. Accent colour, prices, Knocklane launch date, permission to name clients.
5. Delete the BrightBean test draft.

Start by reading the files, running the tests, and telling me in 5 lines what you see.
Then finish the "WhatsApp chat demo" reel.
```

---

## PART 3: The whole conversation, first to last (short)

**Dec 14, evening (IST night)**
- You asked me to build the "Run Your Social Media With Claude" 6-agent system from a
  reel, real and safe, fully free, dry-run first, using instagram-agent-skill. I built it
  with 24 safety tests; the "AI automation" test made 3 videos and posted none.
- You asked to connect Instagram. You tried Otto (Hemant's PDF guide), connected it,
  then said "forget Otto".
- You asked about Zapier: only free until Jan 5 2027 and needs Business, so we stayed
  with your own Meta app.
- You made the Meta app "My socio agent x", added laynorthstudios as Instagram Tester.
  I wrote you a Gemini master prompt for the token steps (docs/gemini_meta_setup_prompt.md).
- You have no Higgsfield account and want everything free, so I built the free reel
  maker (Kokoro voice + coded graphics + ffmpeg). Demo: output/reels/ai-inbox-demo.mp4.
- setup.bat for Windows. Errors fixed: ran from inside the zip; "Cannot parse access
  token" (EAA token on the wrong host); "nonexisting field (account_type)". Third try:
  "Instagram works: @laynorthstudios". A token was visible in a WhatsApp screenshot:
  delete that chat message.
- You wanted everything in the cloud and automatic, and pointed me to your big prompt
  (in your main chat). I checked each repo (see PART 2), removed Capish and the Roblox
  repo, chose BrightBean.
- You signed up for BrightBean, connected @laynorthstudios, and added the BrightBean
  connector in Duet. Test draft worked.
- You sent two brand briefs. I saved them as brand.md and made the first real reel
  (QR peak hour, Hinglish), saved as a BrightBean draft for 15 Dec 8:30 PM IST. Not posted.

**Dec 15, 2 AM IST**
- You asked me to check competitors' reels and make one like that. Instagram and
  YouTube are blocked in the Duet cloud, so I read their own pages instead (PART 2).
- You sent two PDFs: "Claude Video Effects" (repo is non-commercial, so not usable for
  agency reels) and the Antigravity playbook (we use its method, not the app).
- You asked for this master file to move to Claude Code.

## PART 4: Files in the project

| Path | What it is |
|---|---|
| socialagent/ | The program (agents, providers, reels.py, cli.py, setup_env.py) |
| tests/test_safety.py | 24 safety tests |
| config.yaml | Settings (no setting can approve or post for you) |
| .env.example | Names of keys; copy to .env and fill. Never share .env |
| setup.bat / check.bat | Windows one-click setup and Instagram check |
| cloud_setup.sh | Linux/cloud setup for the reel maker |
| brand.md | Your brand voice |
| docs/daily_pipeline.md | Daily reel run steps |
| docs/gemini_meta_setup_prompt.md | Gemini prompt for the Meta token |
| reels/*.json | Reel scripts |
| vendor/ig_skill | instagram-agent-skill scripts (MIT) |
| MASTER_HANDOFF.md | This file |

## PART 5: Every repo, skill and tool from this project, with links

| # | Repo / skill / tool | Link | Status |
|---|---|---|---|
| 1 | instagram-agent-skill (MIT) | https://github.com/Jakeschincariol/instagram-agent-skill | USED, copied in vendor/ig_skill (hook score, human score, caption lint) |
| 2 | BrightBean Studio (AGPL, free hosted) | https://github.com/brightbeanxyz/brightbean-studio | USED for drafts and approval. MCP: https://api-platform.brightbean.xyz/api/v1/mcp |
| 3 | MoneyPrinterTurbo (MIT) | https://github.com/harry0703/MoneyPrinterTurbo | OPTIONAL, needs a free Pexels key for stock footage |
| 4 | remotion-dev/skills | https://github.com/remotion-dev/skills | SKIPPED, licence unclear for company use |
| 5 | Melvynx/video-agent-skills | https://github.com/Melvynx/video-agent-skills | SKIPPED, publishing needs Treg (paid) |
| 6 | calesthio/OpenMontage (AGPL) | https://github.com/calesthio/OpenMontage | SKIPPED, too heavy |
| 7 | kokoro-onnx voice (MIT, model Apache-2.0) | https://github.com/thewh1teagle/kokoro-onnx | USED, free Hindi and English voice |
| 8 | Piper TTS | https://github.com/OHF-Voice/piper1-gpl | In requirements, free offline voice for the local video agent |
| 9 | faster-whisper | https://github.com/SYSTRAN/faster-whisper | In requirements, free offline captions |
| 10 | FFmpeg | https://ffmpeg.org | USED for all video work (setup.bat installs it) |
| 11 | Ollama (optional local AI writer) | https://ollama.com | OPTIONAL, free, runs on your PC |
| 12 | Meta Graph API (Instagram + Facebook) | https://developers.facebook.com | USED, your app "My socio agent x" |
| 13 | YouTube Data API (free key) | https://console.cloud.google.com | OPTIONAL, research and YouTube upload |
| 14 | claude-video-effects (from your PDF) | https://github.com/Vibha-Ramprakash/claude-video-effects | NOT USED: licence is non-commercial |
| 15 | Google Antigravity (from your PDF) | https://antigravity.google | Method only (reference reels, storyboard, draft review) |
| 16 | Otto / Islaintel MCP (Hemant's PDF) | https://ottowebmaster.com | DROPPED by you |
| 17 | Zapier | https://zapier.com | NOT USED (free only until Jan 5 2027, needs Business) |
| 18 | Higgsfield | https://higgsfield.ai | NOT USED (no account) |
| 19 | HeyGen talking avatar | https://www.heygen.com | OPTIONAL, paid |
| 20 | Capish | https://www.capish.in | REMOVED, paid, no API |
| 21 | laSenu/roblox-in-this-town | https://github.com/laSenu/roblox-in-this-town | REMOVED, needs Roblox Studio, unrelated |
| 22 | Gemini (Meta token helper prompt) | docs/gemini_meta_setup_prompt.md | Prompt written for you |

Skills made inside the project (all in the zip): the 6 agents (socialagent/agents/), the free reel
maker (socialagent/reels.py), safety tests (tests/test_safety.py), setup.bat / check.bat,
cloud_setup.sh, brand.md, docs/daily_pipeline.md.
