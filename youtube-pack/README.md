# youtube-pack

An agent skill that takes finished videos to **ready-to-post YouTube Drafts**. It covers:
- three A/B thumbnail variants paired with three titles;
- descriptions, chapters and tags that pass YouTube's limits, cross-linked across a series;
- caption QA in every language;
- a click-by-click YouTube Studio procedure that sets the A/B test, playlist, ads, ad suitability,
  captions and end screen, then leaves the video unpublished.

| File | What it does |
|---|---|
| `SKILL.md` | The workflow and rules the agent follows |
| `scripts/thumbs.py` | Thumbnails in the sybilsolutions.ai style from a JSON spec: A (type), B (strike), C (real frame), plus a contact sheet |
| `scripts/metadata.py` | Titles, description, chapters and tags, with hard checks against YouTube limits and series cross-links once ids exist |
| `scripts/caption_qa.py` | Gates `.srt` tracks: cue parity, duration, profanity in 10+ languages, split bleeps, transliterated brand names, hallucinated archive notes |
| `scripts/pick.sh` | Answers a native file chooser (Hyprland and Folio) by typing a path, for browser automation that can't set file inputs |
| `reference/studio-drafts.md` | The YouTube Studio procedure with JS snippets |
| `examples/` | Real thumbnail spec and copy for a 3-part series |
| `fonts/` | Newsreader (SIL OFL 1.1, see `fonts/OFL-newsreader.txt`) |

```bash
python3 scripts/thumbs.py examples/thumbs-spec.json          # needs Pillow; crops referenced by the spec
python3 scripts/metadata.py examples/meta.json --ids ids.json
python3 scripts/caption_qa.py captions/part1 --duration 1020 --brands Taalas,JetKVM,Qwen
```

The thumbnail style: warm near-black `#0F0E0C`, a cream Newsreader serif headline with one red
italic word, a tracked JetBrains Mono kicker, red concentric solid and dotted rings, and no faces.

MIT for the code; the fonts keep their own license.
