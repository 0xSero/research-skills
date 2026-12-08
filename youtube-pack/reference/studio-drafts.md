# YouTube Studio: a ready-to-post Draft, step by step

Written against Studio in December 2026 (en-GB UI). It uses the sitegeist browser tools, with
`run_js` in the `main` world. Studio is built from Polymer/Lit custom elements, so the snippets
find controls by their visible text or `aria-label`, not by class names.

**Hard rule:** never touch Visibility. "Save and close" from any wizard step leaves the video a
**Draft**. Never pick Public, Unlisted or Scheduled unless the user asks in this conversation.

## 0. Files

`input[type=file]` cannot be set from automation. Upload files this way:
1. Run `tabs_show`. A background tab never opens the native picker.
2. Click the button with a real click (sitegeist `click` by ref or coordinates). A JS `.click()`
   is not a user gesture, so the picker will not open.
3. Run `scripts/pick.sh /abs/path`.

On this Omarchy machine the picker is Folio (`folio-chooser`). If `pick.sh` exits 4, the chooser
is wedged: `kill` its pid, `tabs_show`, click the button again, and re-run.

Sitegeist screenshots are scaled. When you click by coordinates, check which page coordinates the
click reports and scale your input to match. Clicking by ref is safer.

## 1. Upload

Open `https://studio.youtube.com/channel/<CHANNEL_ID>/videos/upload?d=ud`. This opens the upload
dialog. Click **Select files**, then run `pick.sh video.mp4`. Read the new id from the dialog's
`youtu.be/` link and record it in `youtube-ids.json`.

## 2. Details

Fill the title and description with `execCommand`, which keeps newlines and fires Studio's input
handlers:

```js
const dlg=document.querySelector('ytcp-uploads-dialog');
const t=dlg.querySelector('[aria-label^="Add a title"]'); t.focus(); document.execCommand('selectAll'); document.execCommand('insertText',false,TITLE);
const d=dlg.querySelector('[aria-label^="Tell viewers"]'); d.focus(); document.execCommand('selectAll'); document.execCommand('insertText',false,DESC);
```

**A/B test (title + thumbnail):**
1. Click the **A/B testing** button next to the title, then choose the **Title and thumbnail** radio.
2. Fill `[aria-label="Add title 2"]` and `[aria-label="Add title 3"]` the same way as the title.
3. For each of **Upload thumbnail 1/2/3**, click it, then run `pick.sh <id>-A|B|C.jpg`.
   Slot 1 becomes the default thumbnail.
4. Wait for "Titles and thumbnails ready", then click **Set test** (a JS click works).

The details pane then shows "Ineligible: your video is not public". That is expected: the test
starts by itself when the video is published.

**Remaining Details fields:**
- **Playlists:** open **Select playlists**, tick the playlist (for example `AI`), then **Done**.
- **Audience:** choose "No, it's not Made for Kids", then **Show advanced settings**.
- **Paid promotion:** No.
- **AI use** (realistic altered or synthetic content): No, unless that is true.
- **Tags:** focus `input[aria-label="Tags"]` and, for each tag, `execCommand('insertText',false,tag+',')`.
- **Video language:** the channel default is usually right.
- **Caption certification:** "This content has never aired on television in the US".
- **Recording date:** click it, click the date textbox, then press Enter. It defaults to today.
- **Category and comments:** keep the channel defaults unless asked.

## 3. Monetisation (YPP channels)

Click `#next-button`, then click **Edit video monetisation status**, choose the **On** radio,
then **Done**. Automatic mid-rolls stay ticked for videos of 8 minutes or more.

## 4. Ad suitability

Rate honestly from the transcript. "None of the above" applies only if the title, thumbnail,
description, audio and captions are all clean.
- Mute profanity in the render and caption it as `s***`.
- Check every translated track with `caption_qa.py` first.

Tick the box, then **Submit rating**. This is final: it cannot be edited afterwards.

## 5. Video elements

**Subtitles:**
1. Click **Add**, then **Upload file**, choose the **With timing** radio, and click **Continue**
   (a real click).
2. Run `pick.sh en.srt`, then click **Done**.

**End screen:**
- The first video: **Add**, then the template "1 video, 1 playlist, 1 subscribe". Edit the
  playlist element and choose the playlist, then **Save**.
- Every later video: **Import from video** and pick the first one. That copies the elements in
  one click.

End-screen elements only render on public videos.

Cards: optional. Skip them for drafts.

## 6. Keep it a Draft

Click `[aria-label="Save and close"]`. Do not click through to Visibility. To verify, open
`/videos/upload` and check that the row's visibility cell reads `Draft`.

## 7. Translated captions (per video)

Open `https://studio.youtube.com/video/<id>/translations`. For each language:
1. Click **Add language** and pick the menu item. Use `Chinese (Simplified)` for zh-Hans and
   `Portuguese` for pt.
2. A per-language dialog opens. In its **Manual subtitles** row, click **Add**. The subtitle editor
   takes a few seconds to load, so poll for the **Upload file** button.
3. Click **Upload file**, choose **With timing**, and click **Continue** (a real click).
4. Run `pick.sh <lang>.srt`.
5. Wait about 3 s, then click **Publish**. The row reads "<Lang> – 1 published".

Put steps 1–3 and 5 in `window.__openLang(L)` and `window.__publish()` helpers. They live until
the page navigates. Per language, the loop is then: helper → real click on Continue → `pick.sh` →
publish.

To replace a track: in the language's row, open the subtitles menu, delete it, and upload again.
You can also open the track's editor and use **Upload file** to replace its content.

## 8. Cross-link the series

Once every part has an id, re-run `metadata.py --ids youtube-ids.json`. Paste each new
description in `/video/<id>/edit` (`execCommand` selectAll + insertText, then **Save**). Studio
shows a "Changes saved" toast.

## 9. Final check (per video)

- `/video/<id>/edit`: title, "A/B testing titles" with 3 entries, playlist, tags.
- `/video/<id>/monetization`: "On" plus mid-rolls.
- `/video/<id>/translations`: 9 rows published.
- Content list: Draft.
