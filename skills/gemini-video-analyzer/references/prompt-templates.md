# Prompt Templates

The script builds prompts automatically. Use these goal hints when overriding `--goal`.

## General Summary

```text
内容摘要、分段时间线、关键画面、声音/字幕线索、不确定点。
```

## Editing Review

```text
内容摘要、可剪辑点、节奏问题、封面候选、金句/动作点、二次处理建议。
```

## Product/UI Flow

```text
识别 UI 页面、按钮、状态变化、用户路径、关键操作、疑似异常，并给可复查时间戳。
```

## QA

```text
围绕以下问题逐条回答，并为每个回答给时间戳证据：<questions>
```

The model must output JSON only. Observations belong in `observed_fact`; guesses and caveats belong in `uncertainties` or `review_note`.

