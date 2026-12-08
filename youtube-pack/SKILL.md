---
name: youtube-pack
description: Package finished videos for YouTube and queue them as ready-to-post Drafts. Covers Sybil-style thumbnails (no face) in three A/B variants, matching A/B titles, description/chapters/tags with limit checks and cross-links between parts, multilingual caption QA (profanity, bleeps, mangled brand names), and the full YouTube Studio draft setup (A/B test, playlist, ads on, ad suitability, captions in 10 languages, end screen) without ever publishing. Use for "make thumbnails", "A/B test titles and thumbnails", "queue them up on YouTube Studio", "set tags/ads/playlist", "upload as drafts", "so I just have to post". Not for cutting the video itself (video-edit) or translating subtitles (youtube-translate).
---

# YouTube pack: thumbnails, copy and Studio drafts

Kit: `scripts/thumbs.py`, `scripts/metadata.py`, `scripts/caption_qa.py`, `scripts/pick.sh`,
`reference/studio-drafts.md` (click-by-click Studio procedure with JS snippets),
`examples/thumbs-spec.json`, `fonts/` (Newsreader, OFL). Requirements: `python3` with Pillow,
`fc-match`. `pick.sh` needs Hyprland, `wtype` and a native file chooser.

## Defaults the user has set (0xSero channel)
- Each video should be over 10 minutes. The user does not post Shorts.
- Never put the user's face in a thumbnail.
- Use the sybilsolutions.ai style: warm near-black `#0F0E0C`, a cream Newsreader serif headline
  with exactly ONE red italic word (`#E24234`), a tracked JetBrains Mono uppercase kicker, red
  concentric solid and dotted rings, and a red rule with a mono footer.
- Three variants per video, each paired with a title:
  - **A, type:** the default.
  - **B, strike:** the old idea crossed out above the new claim.
  - **C, frame:** a real crop from the video as evidence.
- Every thumbnail word must be something said or shown in the video.
- Deliver the videos as **Drafts**, fully set up, so the user only has to press publish. Never
  choose Public, Unlisted or a schedule.
- Ads on with automatic mid-rolls. Put AI-topic videos in the existing `AI` playlist.
- Captions in en, es, de, fr, pt, uk, pl, ja, zh-Hans and hi.
- Put the finished video files in `~/Downloads`.

## Steps
1. **Study the channel first.** Look at the last 10 thumbnails and titles in Studio. Match their
   rhythm, but use the style above unless the user asks for another.
2. **Titles.** Write 3 per video (≤100 chars, no `<` or `>`):
   - **A:** search-led, the plain promise.
   - **B:** a number or contrarian claim.
   - **C:** curiosity or a specific detail.

   Each must be true to the video.
3. **Thumbnails.** For variant C, crop a real 1440p frame (`ffmpeg -ss T -i video -frames:v 1`,
   then crop to the evidence). Write `thumbs-spec.json` and run `python3 scripts/thumbs.py spec.json`.
   **Look at** `contact-sheet.jpg` at 640×360 (phone size) before going further. Check for:
   - overflowing lines or an unreadable kicker;
   - one red word only;
   - text that does not collide with the rings.

   The headline shrinks to fit, but rewrite text that needs more than 2 lines.
4. **Copy.** Write `meta.json` (intro, chapters, resources and corrections, tags, hashtags, links,
   footer). Then run `python3 scripts/metadata.py meta.json`. It exits 1 on any YouTube limit:
   - title over 100 chars;
   - description over 5000 chars;
   - `<` or `>`;
   - tags over 500 chars (YouTube counts quotes and commas);
   - invalid chapters (need 0:00 first, at least 3, at least 10 s apart).
5. **Caption QA.** Run `python3 scripts/caption_qa.py captions/partN --duration SECS --brands A,B,C`
   on every part, before uploading anything. Machine translation:
   - turns a bleeped `s***` into a real swear word (seen in Ukrainian);
   - splits bleeps into `s * * *`;
   - transliterates brands (ДжетКВМ, Квен, АСМЛ, जेट केवीएम, 昆);
   - adds Wikipedia "archived" junk (zh).

   Fix these with a logged regex repair pass, then re-run QA until it reports OK.
6. **Studio, one video at a time.** Follow `reference/studio-drafts.md`:
   - upload, then title and description;
   - the A/B test (Title and thumbnail, 3 pairs, Set test);
   - playlist, not made for kids, paid promotion and AI disclosure, tags, caption certification,
     recording date;
   - Monetisation On, then an honest ad-suitability rating, then Submit;
   - English SRT, then the end screen (later parts use **Import from video**);
   - **Save and close**.

   Start the next upload while the previous one processes.
7. **Translations.** On each video's Languages page, add the 9 languages as manual subtitles
   ("With timing"), then publish each track.
8. **Cross-link.** After the last upload, put the ids in `youtube-ids.json`. Re-run
   `metadata.py --ids youtube-ids.json` and update each draft's description. Each one links the
   other parts.
9. **Verify and report.** For every video, check:
   - the Draft status in the content list;
   - monetisation On;
   - 9 translation rows published;
   - "A/B testing titles" showing 3 entries.

   Write `youtube-upload-status.json` (ids, Studio URLs, every setting) and tell the user what only
   activates on publish.

## Rules
- Never select Visibility. Use "Save and close". The user publishes.
- Rate ad suitability from the real content. Mute profanity in the render, show it as `s***` in
  captions, then run caption QA across all languages.
- Never put the user's face in a thumbnail unless they ask. No logos or brands the video does not
  feature.
- Do not claim a thumbnail works until you have looked at it at phone size.
- Upload buttons need `tabs_show` plus a real click. A JS click silently fails to open the picker.
- Once rated, ad suitability is locked, so get it right the first time.

## Known gotchas
- **"Ineligible: video is not public"** on the A/B test is normal for drafts. It starts on publish.
- **End-screen elements** only show on public videos. Studio warns about this; it is fine.
- **Series links** in descriptions only resolve once those videos are public. Publish the parts
  close together.
- **Newsreader** axis order is `[wght, opsz]`. Swapping them renders ExtraLight.
- **Wedged Folio chooser** (no key works, not even Escape): kill the pid, re-show the tab, click
  again. `pick.sh` waits 2.5 s before typing because typing early is what wedges it.
- **Caption editor load time:** Studio's editor takes 2–5 s to load. Poll for "Upload file" rather
  than sleeping a fixed time.
- **Brave screencopy** (grim) comes out black. Use sitegeist screenshots to see the page.
- **Category:** the channel default (Education) is kept unless asked. Say so in the report.

## Example: 2026-12-08 stream, 3 drafts
The 1:29 stream was cut into Parts 1–3 (17:00, 11:18, 14:41). Each got:
- Sybil A/B/C thumbnails paired with 3 titles;
- the AI playlist and ads On, with a "None of the above" rating (Part 2's one swear word muted);
- English plus 9 translated tracks;
- an end screen with Subscribe, Best for viewer and the AI playlist;
- cross-linked descriptions.

All three were left as Drafts. Caption QA later caught transliterated brand names in four
translated tracks, which were then fixed and re-uploaded.
