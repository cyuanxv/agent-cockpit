# Output Schema

`analysis.json` is the source of truth. `report.md` is rendered from it.

Required top-level fields:

```json
{
  "video_path": "string",
  "video_basename": "string",
  "run_id": "string",
  "model": "string",
  "duration_seconds": 0,
  "media_resolution": "default",
  "analysis_goal": "string",
  "cost_estimate": {},
  "one_sentence_conclusion": "string",
  "summary": "string",
  "timeline": [],
  "key_moments": [],
  "visual_observations": [],
  "audio_observations": [],
  "text_or_subtitle_observations": [],
  "editing_suggestions": [],
  "follow_up_suggestions": [],
  "uncertainties": []
}
```

Each `timeline` entry must include:

```json
{
  "start_time": "00:00",
  "end_time": "00:12",
  "observed_fact": "Observable visual/audio/text fact.",
  "evidence": "What in the video supports it.",
  "confidence": "high",
  "review_note": "How a human should replay/check this."
}
```

Valid confidence values: `high`, `medium`, `low`.

Uncertain claims must go into `uncertainties` or `review_note`, not `observed_fact`.

