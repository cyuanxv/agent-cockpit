# Validation

Run these checks after editing the skill:

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/gemini-video-analyzer
python3 -m py_compile skills/gemini-video-analyzer/scripts/gemini_video_analyze.py
python3 skills/gemini-video-analyzer/scripts/gemini_video_analyze.py models --refresh --probe
python3 skills/gemini-video-analyzer/scripts/gemini_video_analyze.py estimate "/path/to/sample.mp4"
python3 skills/gemini-video-analyzer/scripts/gemini_video_analyze.py analyze "/path/to/sample.mp4" --goal "内容摘要、时间线、关键片段" --yes
python3 skills/gemini-video-analyzer/scripts/gemini_video_analyze.py validate "<run_dir>"
```

Manual review:

1. Open `report.md`.
2. Pick at least three timeline rows.
3. Replay the source video at those timestamps.
4. Confirm the observation is visible or audible.

Failure handling:

- `missing GEMINI_API_KEY`: add `GEMINI_API_KEY` to the environment or workspace root `.env`.
- Model listed but unavailable: run `models --refresh --probe`; the script will skip failed models until the next refresh.
- Invalid JSON: inspect `raw-response.json`; the script attempts one repair pass before failing.
- File API location unsupported: use a <=20 MB sample with default `--transport auto` or force `--transport inline`.
- File stuck in `PROCESSING`: rerun later or use a shorter test video.
