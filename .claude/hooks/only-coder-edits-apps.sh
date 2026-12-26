#!/bin/sh
input=$(cat)
path=$(printf '%s' "$input" | sed -n -E 's/.*"(file_path|notebook_path)"[[:space:]]*:[[:space:]]*"([^"]*)".*/\2/p' | head -n 1)
agent=$(printf '%s' "$input" | sed -n -E 's/.*"agent_type"[[:space:]]*:[[:space:]]*"([^"]*)".*/\1/p' | head -n 1)

case "$path" in
  "$CLAUDE_PROJECT_DIR"/apps/*|apps/*) ;;
  *) exit 0 ;;
esac

[ "$agent" = "coder" ] && exit 0

cat >&2 <<MSG
Blocked: $path
Only a coder agent changes files in an app. Hand this change to a coder agent.
MSG
exit 2
