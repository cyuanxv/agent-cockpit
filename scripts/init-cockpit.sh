#!/usr/bin/env bash
set -eo pipefail

usage() {
  cat <<'HELP'
Usage:
  bash scripts/init-cockpit.sh [options] <target-dir>

Creates a private Agent Cockpit workspace from the public template.

Options:
  --runtime codex|claude|gemini|kimi|generic
                              Root instruction file to create (default: generic)
  --skill NAME                Install one public skill; repeatable
  --no-skills                 Do not install a skill
  --dry-run                   Report changes without writing files
  -h, --help                  Show this help

By default, only clarify-question is installed. Existing files are never
overwritten. A different existing file is reported as a conflict.
HELP
}

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNTIME="generic"
DRY_RUN=0
SKILL_MODE="default"
SKILL_COUNT=0
SELECTED_SKILLS=()
TARGET_DIR=""
CONFLICT_COUNT=0

fail() {
  echo "error: $*" >&2
  echo >&2
  usage >&2
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --runtime)
      [[ $# -ge 2 ]] || fail "--runtime requires a value"
      RUNTIME="$2"
      shift 2
      ;;
    --skill)
      [[ $# -ge 2 ]] || fail "--skill requires a name"
      [[ "$SKILL_MODE" != "none" ]] || fail "--skill cannot be combined with --no-skills"
      SKILL_MODE="explicit"
      SELECTED_SKILLS[$SKILL_COUNT]="$2"
      SKILL_COUNT=$((SKILL_COUNT + 1))
      shift 2
      ;;
    --no-skills)
      [[ "$SKILL_MODE" != "explicit" ]] || fail "--no-skills cannot be combined with --skill"
      SKILL_MODE="none"
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      fail "unknown option: $1"
      ;;
    *)
      [[ -z "$TARGET_DIR" ]] || fail "only one target directory is allowed"
      TARGET_DIR="$1"
      shift
      ;;
  esac
done

[[ -n "$TARGET_DIR" ]] || fail "target directory is required"
[[ ! -e "$TARGET_DIR" || -d "$TARGET_DIR" ]] || fail "target exists and is not a directory: $TARGET_DIR"

case "$RUNTIME" in
  codex|kimi)
    RUNTIME_TEMPLATE="$SOURCE_DIR/examples/runtime/AGENTS.md.template"
    RUNTIME_DEST="AGENTS.md"
    ;;
  claude)
    RUNTIME_TEMPLATE="$SOURCE_DIR/examples/runtime/CLAUDE.md.template"
    RUNTIME_DEST="CLAUDE.md"
    ;;
  gemini)
    RUNTIME_TEMPLATE="$SOURCE_DIR/examples/runtime/GEMINI.md.template"
    RUNTIME_DEST="GEMINI.md"
    ;;
  generic)
    RUNTIME_TEMPLATE="$SOURCE_DIR/examples/runtime/AGENT_INSTRUCTIONS.md.template"
    RUNTIME_DEST="AGENT_INSTRUCTIONS.md"
    ;;
  *)
    fail "unsupported runtime: $RUNTIME"
    ;;
esac

if [[ "$SKILL_MODE" == "default" ]]; then
  SELECTED_SKILLS[0]="clarify-question"
  SKILL_COUNT=1
fi

skill_index=0
while [[ $skill_index -lt $SKILL_COUNT ]]; do
  skill_name="${SELECTED_SKILLS[$skill_index]}"
  [[ "$skill_name" =~ ^[a-z0-9][a-z0-9-]*$ ]] || fail "invalid skill name: $skill_name"
  [[ -d "$SOURCE_DIR/skills/$skill_name" ]] || fail "public skill not found: $skill_name"
  skill_index=$((skill_index + 1))
done

ensure_dir() {
  local path="$1"
  if [[ $DRY_RUN -eq 0 ]]; then
    mkdir -p "$path"
  fi
}

copy_file() {
  local src="$1"
  local dest="$2"
  if [[ -e "$dest" ]]; then
    if cmp -s "$src" "$dest"; then
      echo "unchanged: $dest"
    else
      echo "conflict: $dest"
      echo "  inspect: diff -u \"$dest\" \"$src\""
      CONFLICT_COUNT=$((CONFLICT_COUNT + 1))
    fi
    return 0
  fi

  if [[ $DRY_RUN -eq 1 ]]; then
    echo "would create: $dest"
  else
    ensure_dir "$(dirname "$dest")"
    cp -p "$src" "$dest"
    echo "created: $dest"
  fi
}

copy_dir_contents() {
  local src_dir="$1"
  local dest_dir="$2"
  local src
  local rel
  while IFS= read -r -d '' src; do
    rel="${src#$src_dir/}"
    copy_file "$src" "$dest_dir/$rel"
  done < <(find "$src_dir" -type f -print0)
}

copy_file "$RUNTIME_TEMPLATE" "$TARGET_DIR/$RUNTIME_DEST"
copy_dir_contents "$SOURCE_DIR/method" "$TARGET_DIR/method"
copy_dir_contents "$SOURCE_DIR/profiles" "$TARGET_DIR/profiles"
copy_dir_contents "$SOURCE_DIR/adapters" "$TARGET_DIR/adapters"

copy_file "$SOURCE_DIR/examples/user-profile.example.md" "$TARGET_DIR/user-profile.md"
copy_file "$SOURCE_DIR/examples/project-state.example.md" "$TARGET_DIR/project-state.md"
copy_file "$SOURCE_DIR/examples/repo-config/profile-sources.example.md" "$TARGET_DIR/repo-config/profile-sources.md"
copy_file "$SOURCE_DIR/examples/repo-config/clarification-policy.example.md" "$TARGET_DIR/repo-config/clarification-policy.md"
copy_file "$SOURCE_DIR/examples/repo-config/kb-registry.example.md" "$TARGET_DIR/repo-config/kb-registry.md"
copy_file "$SOURCE_DIR/examples/repo-config/projects-registry.example.md" "$TARGET_DIR/repo-config/projects-registry.md"
copy_file "$SOURCE_DIR/examples/journal.example.md" "$TARGET_DIR/journal/example.md"
copy_file "$SOURCE_DIR/examples/decision-record.example.md" "$TARGET_DIR/decision-records/example.md"
copy_dir_contents "$SOURCE_DIR/examples/tasks" "$TARGET_DIR/tasks"
copy_dir_contents "$SOURCE_DIR/examples/kbs/personal-kb-example" "$TARGET_DIR/kbs/personal-kb"

skill_index=0
while [[ $skill_index -lt $SKILL_COUNT ]]; do
  skill_name="${SELECTED_SKILLS[$skill_index]}"
  copy_dir_contents "$SOURCE_DIR/skills/$skill_name" "$TARGET_DIR/skills/$skill_name"
  skill_index=$((skill_index + 1))
done

cat <<HELP

Summary:
- runtime: $RUNTIME ($RUNTIME_DEST)
- skills: $SKILL_COUNT
- dry-run: $DRY_RUN
- conflicts: $CONFLICT_COUNT

Next steps:
1. Edit $TARGET_DIR/user-profile.md.
2. Review $TARGET_DIR/repo-config/profile-sources.md.
3. Review $TARGET_DIR/repo-config/clarification-policy.md.
4. Run one example task from $TARGET_DIR/tasks.
HELP

if [[ $CONFLICT_COUNT -gt 0 ]]; then
  exit 3
fi
