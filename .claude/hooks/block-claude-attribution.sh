#!/bin/sh

input=$(cat)

case "$input" in
  *commit*|*"gh pr"*) ;;
  *) exit 0 ;;
esac

pattern='co-authored-by: *[^\\"]*(claude|anthropic)|generated with \[?claude|claude-session:|noreply@anthropic\.com|claude\.ai/code/session'

found=$(printf '%s' "$input" | grep -i -o -E "$pattern" | head -n 1)

if [ -z "$found" ]; then
  message_file=$(printf '%s' "$input" | grep -o -E '(-F|--file)[= ]+[^ "\\]+' | head -n 1 | sed -E 's/^(-F|--file)[= ]+//')
  if [ -n "$message_file" ]; then
    work_dir=$(printf '%s' "$input" | sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)
    case "$message_file" in
      /*) message_path=$message_file ;;
      *) message_path=$work_dir/$message_file ;;
    esac
    if [ -f "$message_path" ]; then
      found=$(grep -i -o -E "$pattern" "$message_path" | head -n 1)
    fi
  fi
fi

[ -z "$found" ] && exit 0

cat >&2 <<MSG
Blocked: this command would put Claude attribution in a commit or a pull request: $found
The owner's settings turn attribution off. Remove that line, and run the command again.
MSG
exit 2
