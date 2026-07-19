#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  kimi_video_analyze.sh [--mode direct|frames] [--json] <video_path> [analysis_goal]

Environment:
  KIMI_BIN              Override kimi executable path.
  KIMI_VIDEO_OUT_DIR    Output directory. Defaults to ~/Downloads/kimi-code-video-outputs.

Examples:
  kimi_video_analyze.sh "/path/to/video.mp4" "内容摘要、分镜时间线、剪辑建议"
  kimi_video_analyze.sh --mode frames "/path/to/video.mp4" "分析关键画面和剪辑点"
EOF
}

MODE="direct"
OUTPUT_KIND="markdown"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      MODE="${2:-}"
      shift 2
      ;;
    --json)
      OUTPUT_KIND="json"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "ERROR: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
    *)
      break
      ;;
  esac
done

if [[ "$MODE" != "direct" && "$MODE" != "frames" ]]; then
  echo "ERROR: --mode must be direct or frames" >&2
  exit 2
fi

VIDEO_PATH="${1:-}"
GOAL="${2:-内容摘要、分镜时间线、关键画面、剪辑建议和二次处理建议}"

if [[ -z "$VIDEO_PATH" ]]; then
  usage >&2
  exit 2
fi

if [[ ! -f "$VIDEO_PATH" ]]; then
  echo "ERROR: video not found: $VIDEO_PATH" >&2
  exit 3
fi

KIMI_BIN="${KIMI_BIN:-$(command -v kimi || true)}"

if [[ -z "$KIMI_BIN" || ! -x "$KIMI_BIN" ]]; then
  echo "ERROR: kimi command not found. Set KIMI_BIN or add kimi to PATH." >&2
  exit 4
fi

"$KIMI_BIN" doctor >/dev/null

OUT_DIR="${KIMI_VIDEO_OUT_DIR:-$HOME/Downloads/kimi-code-video-outputs}"
mkdir -p "$OUT_DIR"

STAMP="$(date +%Y%m%d-%H%M%S)"
VIDEO_BASENAME="$(basename "$VIDEO_PATH")"
SAFE_NAME="${VIDEO_BASENAME%.*}"
OUT_EXT="md"
if [[ "$OUTPUT_KIND" == "json" ]]; then
  OUT_EXT="json"
fi
OUT_FILE="$OUT_DIR/${STAMP}-${SAFE_NAME}.${OUT_EXT}"
RAW_OUT_FILE="$OUT_DIR/${STAMP}-${SAFE_NAME}.raw.txt"
META_FILE="$OUT_DIR/${STAMP}-${SAFE_NAME}-metadata.txt"

if command -v ffprobe >/dev/null 2>&1; then
  ffprobe -hide_banner "$VIDEO_PATH" >"$META_FILE" 2>&1 || true
else
  printf 'ffprobe not available\n' >"$META_FILE"
fi

FRAME_CONTEXT=""
TMP_DIR=""
if [[ "$MODE" == "frames" ]]; then
  if ! command -v ffmpeg >/dev/null 2>&1; then
    echo "ERROR: ffmpeg is required for --mode frames" >&2
    exit 5
  fi
  TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/kimi-video-frames.XXXXXX")"
  ffmpeg -hide_banner -loglevel error -i "$VIDEO_PATH" \
    -vf "fps=1/10,scale=1280:-1" -frames:v 12 "$TMP_DIR/frame-%03d.jpg"
  FRAME_CONTEXT=$(find "$TMP_DIR" -type f -name 'frame-*.jpg' | sort | sed 's/^/- /')
fi

if [[ "$OUTPUT_KIND" == "json" ]]; then
  FORMAT_INSTRUCTION='请只输出合法 JSON，不要 Markdown 代码块。字段为：video_path, one_sentence_conclusion, summary, timeline, key_moments, editing_suggestions, follow_up_processing, uncertainties。'
else
  FORMAT_INSTRUCTION='请用中文 Markdown 输出，结构为：1. 一句话结论；2. 内容摘要；3. 分镜/时间线表格；4. 关键画面/人物/动作/字幕/旁白/UI线索；5. 可剪辑点；6. 二次处理建议；7. 不确定点。'
fi

if [[ "$MODE" == "direct" ]]; then
  PROMPT=$(cat <<PROMPT_EOF
请分析这个本地视频文件：
$VIDEO_PATH

视频元数据如下：
$(cat "$META_FILE")

分析目标：
$GOAL

$FORMAT_INSTRUCTION

要求：
- 尽量给出时间线或时间段。
- 区分视频中能观察到的事实和你的推测。
- 如果你无法直接读取视频内容，请明确说“无法直接读取视频”，不要假装看过。
PROMPT_EOF
)
else
  PROMPT=$(cat <<PROMPT_EOF
请基于本地视频的元数据和抽取帧分析视频：

原视频路径：
$VIDEO_PATH

视频元数据：
$(cat "$META_FILE")

抽取帧列表：
$FRAME_CONTEXT

分析目标：
$GOAL

$FORMAT_INSTRUCTION

要求：
- 先说明这是“关键帧降级分析”，不是完整逐帧视频理解。
- 尽量根据帧文件名顺序组织时间线。
- 区分观察事实和推测。
PROMPT_EOF
)
fi

"$KIMI_BIN" -p "$PROMPT" --output-format text > "$RAW_OUT_FILE"

if [[ "$OUTPUT_KIND" == "json" ]]; then
  perl -0777 -pe 's/\A.*?(\{)/$1/s' "$RAW_OUT_FILE" > "$OUT_FILE"
else
  perl -0777 -pe 's/\A.*?(# )/$1/s' "$RAW_OUT_FILE" > "$OUT_FILE"
fi

if [[ -n "$TMP_DIR" ]]; then
  echo "frames_dir=$TMP_DIR" >> "$META_FILE"
fi

printf '%s\n' "$OUT_FILE"
