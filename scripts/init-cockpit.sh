#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'HELP'
Usage:
  bash scripts/init-cockpit.sh <target-dir>

Creates a private Agent Cockpit workspace from the public template.
The script does not overwrite existing files.
HELP
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" || $# -ne 1 ]]; then
  usage
  exit $([[ $# -eq 1 ]] && [[ "${1:-}" =~ ^(-h|--help)$ ]] && echo 0 || echo 2)
fi

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="$1"

mkdir -p "$TARGET_DIR"

copy_file() {
  local src="$1"
  local dest="$2"
  mkdir -p "$(dirname "$dest")"
  if [[ -e "$dest" ]]; then
    echo "skip existing: $dest"
    return 0
  fi
  cp "$src" "$dest"
  echo "created: $dest"
}

copy_dir_contents() {
  local src_dir="$1"
  local dest_dir="$2"
  mkdir -p "$dest_dir"
  while IFS= read -r -d '' src; do
    local rel="${src#$src_dir/}"
    copy_file "$src" "$dest_dir/$rel"
  done < <(find "$src_dir" -type f -print0)
}

mkdir -p "$TARGET_DIR/tasks" "$TARGET_DIR/journal" "$TARGET_DIR/decision-records" "$TARGET_DIR/repo-config" "$TARGET_DIR/kbs"

copy_dir_contents "$SOURCE_DIR/method" "$TARGET_DIR/method"
copy_dir_contents "$SOURCE_DIR/profiles" "$TARGET_DIR/profiles"
copy_dir_contents "$SOURCE_DIR/adapters" "$TARGET_DIR/adapters"

copy_file "$SOURCE_DIR/examples/user-profile.example.md" "$TARGET_DIR/user-profile.md"
copy_file "$SOURCE_DIR/examples/project-state.example.md" "$TARGET_DIR/project-state.md"
copy_dir_contents "$SOURCE_DIR/examples/repo-config" "$TARGET_DIR/repo-config"
copy_file "$SOURCE_DIR/examples/journal.example.md" "$TARGET_DIR/journal/example.md"
copy_file "$SOURCE_DIR/examples/decision-record.example.md" "$TARGET_DIR/decision-records/example.md"
copy_dir_contents "$SOURCE_DIR/examples/tasks" "$TARGET_DIR/tasks"
copy_dir_contents "$SOURCE_DIR/examples/kbs/personal-kb-example" "$TARGET_DIR/kbs/personal-kb"

cat <<HELP

Done.

Next steps:
1. Edit $TARGET_DIR/user-profile.md.
2. Edit $TARGET_DIR/project-state.md.
3. Run one example task from $TARGET_DIR/tasks.
4. Move reusable output into $TARGET_DIR/kbs/personal-kb/wiki.
HELP
