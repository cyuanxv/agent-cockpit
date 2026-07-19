# Output Format

Default Markdown structure:

```markdown
# <video name> - Kimi-Code Video Analysis

## One-Sentence Conclusion

## Content Summary

## Scene Timeline

| Time | What Happens | Evidence | Editing Value |
|---|---|---|---|

## Key Visuals / Audio / Text

## Editing Suggestions

## Follow-Up Processing Ideas

## Uncertainties
```

For JSON handoff, use this shape:

```json
{
  "video_path": "string",
  "one_sentence_conclusion": "string",
  "summary": "string",
  "timeline": [
    {
      "time": "string",
      "event": "string",
      "evidence": "string",
      "editing_value": "string"
    }
  ],
  "key_moments": ["string"],
  "editing_suggestions": ["string"],
  "follow_up_processing": ["string"],
  "uncertainties": ["string"]
}
```
