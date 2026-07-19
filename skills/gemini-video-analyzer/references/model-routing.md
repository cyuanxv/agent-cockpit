# Model Routing

## Lazy Refresh

Before any model-dependent command, use the local cache unless it is missing or older than 24 hours.

Cache path:

```text
~/.cache/gemini-video-analyzer/models.json
```

Refresh through Gemini `models.list`. Use only `GEMINI_API_KEY`; do not set quota project, billing project, requester project, or similar headers.

## Candidate Selection

Use only models whose `supportedGenerationMethods` includes `generateContent`.

Default buckets:

| Bucket | Candidates |
|---|---|
| lite | `gemini-3.1-flash-lite`, `gemini-3.1-flash-lite-preview`, `gemini-2.5-flash-lite`, older available lite models |
| flash | `gemini-3.5-flash`, `gemini-3-flash-preview`, `gemini-2.5-flash`, older available flash models |
| pro | `gemini-3.1-pro-preview`, `gemini-2.5-pro`, available pro preview models if the user accepts preview |

If a model is listed but probe fails, mark it unavailable until the next model refresh.

## Goal Routing

| Goal | Default bucket |
|---|---|
| Batch screening, rough summary, cheap first pass | lite |
| Normal summary, timeline, editing suggestions | flash |
| Long video, product/UI inspection, complex narrative, high-risk judgment | pro |

If no safe lite model probes successfully, fall back to flash.

## Video Transfer

`--transport auto` is the default:

- Files up to 20 MB use inline video content in the `generateContent` request.
- Larger files use Gemini Files API upload and polling.
- Use `--transport files` when the user explicitly wants to test or reuse File API behavior.
- Use `--transport inline` for small-file smoke tests or when File API is unavailable in the current environment.

## Cost Estimate

The script estimates tokens before upload:

```text
default video tokens ~= 263 * seconds
low media resolution video tokens ~= 66 * seconds
audio tokens ~= 32 * seconds
```

Pricing is stored in the script as a best-effort table. Refresh the constants from the official Gemini pricing page when accuracy matters.
