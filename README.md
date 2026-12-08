# research-skills

Agent skills for researching an organisation, a channel or a person and keeping what you find in a
markdown knowledge base (a [Finite](https://finite.chat) brain, an Obsidian vault, or any folder), plus
two for turning recordings into YouTube videos.

| Skill | What it does |
|---|---|
| [`youtube-translate/`](youtube-translate/) | YouTube links (videos, channels, playlists) or local folders → original transcript + per-language subtitles (`.srt`) and readable text (`.md`), default en, uk, de, fr, es, pl, with accuracy checks. Translates through any OpenAI-compatible endpoint, or the calling model does it itself. |
| [`third-party-writing/`](third-party-writing/) | Seed links → everything *others* (press, NGOs, state media, analysts) wrote about the subject: found, fetched, classified, double-checked by a second model, written up as a navigable markdown wiki. |
| [`brain-search/`](brain-search/) | Fast multilingual hybrid search (BM25 + bge-m3, optional rerank), SQL over the brain's datasets, and rule- plus model-judged quality validation for a local brain folder. |
| [`video-edit/`](video-edit/) | Raw screen/OBS/talk recording → a tight, verified upload: transcript-driven cuts, dead-air and leak removal, audio master. `scripts/stream/` (Linux) cuts one long live stream into a series of 10+ minute videos from phrase-based ranges, with correction cards and muted swear words. |
| [`youtube-pack/`](youtube-pack/) | Finished videos → ready-to-post YouTube **Drafts**: A/B/C thumbnails (sybilsolutions.ai style, no faces) paired with A/B titles, limit-checked copy with series cross-links, caption QA across languages, and the full Studio setup (A/B test, playlist, ads, end screen, 10 caption tracks) without publishing. |

They fit together: `third-party-writing` and `youtube-translate` fill a brain's `raw/`, `brain-search`
finds things in it and checks its quality. For your own videos: `video-edit` → `youtube-translate` →
`youtube-pack`.

## Install
Each folder is a self-contained skill (a `SKILL.md` plus its scripts). Copy or symlink the ones you want
into your agent's skills directory, for example:

```bash
git clone https://github.com/0xSero/research-skills
cp -R research-skills/youtube-translate ~/.claude/skills/        # Claude Code
cp -R research-skills/third-party-writing ~/.agents/skills/      # omp / generic agents
```
Requirements per skill are in its `SKILL.md`: `python3` + `yt-dlp` (youtube-translate), `uv` + `yt-dlp`
(third-party-writing), `uv` with Python ≥ 3.12 (brain-search).

## Sources
Snapshots of the standalone repos, which stay where they are:
`youtube-translate` ← [0xSero/youtube-translate-skill](https://github.com/0xSero/youtube-translate-skill) @ `51fa937`,
`third-party-writing` ← [0xSero/third-party-writing](https://github.com/0xSero/third-party-writing) @ `3c23202`,
`brain-search` ← 0xSero/brain-search @ `20cc1cd`,
`video-edit` ← [0xSero/video-edit](https://github.com/0xSero/video-edit) (same commit message). `youtube-pack` lives here.

## License
MIT, see [LICENSE](LICENSE).
