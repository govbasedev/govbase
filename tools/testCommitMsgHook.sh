#!/bin/sh
set -eu

hook="${1:-tools/git-hooks/commit-msg}"
message_file="$(mktemp "${TMPDIR:-/tmp}/commit-msg.XXXXXX")"
failures=0
trap 'rm -f "$message_file"' EXIT

expect() {
  printf '%b' "$2" >"$message_file"
  if sh "$hook" "$message_file" 2>/dev/null; then
    result=pass
  else
    result=fail
  fi
  if [ "$result" != "$1" ]; then
    printf 'testCommitMsgHook: expected %s, got %s: %s\n' "$1" "$result" "$2" >&2
    failures=$((failures + 1))
  fi
}

expect pass 'add the COINS meeting reader\n'
expect pass 'read ModernGov committees and the meetings of one committee\n'
expect pass 'bump the parser SDK to v0.27.0\n'
expect pass 'minor: v0.27.0\n'
expect pass 'patch: v0.1.2\n'
expect pass 'embed the letter fonts in the image\n'
expect pass 'proceed with the read when the relay answers\n'
expect pass 'bring back the year pages\n'
expect pass 'ping the relay before the list step\n'
expect pass 'pass the dates to list and read\n'
expect pass 'focus the read step on the chosen councils\n'
expect pass 'alias the old reader name\n'
expect pass 'add the reader\n\nThe old reader missed the year pages.\n'
expect pass '\n\nadd the reader   \n'
expect pass '# Please enter the commit message.\nadd the reader\n# Lines starting with # are ignored.\n'
expect pass 'add the reader\n\n# ------------------------ >8 ------------------------\nDiff Line.\n'
expect pass 'fixup! add the reader\n'
expect pass 'add the reader'
expect pass 'add the reader\r\n\r\nThe old reader missed the year pages.\r\n'
expect pass 'add the reader\n   \nThe old reader missed the year pages.\n'
expect pass 'add a subject that is far too long to read in one short line of the logs\n'

expect fail ''
expect fail '# only a comment\n'
expect fail 'Add the COINS meeting reader\n'
expect fail 'add the COINS meeting reader.\n'
expect fail 'wip\n'
expect fail 'wip on the reader\n'
expect fail 'added the reader\n'
expect fail 'adding the reader\n'
expect fail 'adds the reader\n'
expect fail 'fixes the reader\n'
expect fail 'fix: rename the package\n'
expect fail 'feat: add the reader\n'
expect fail 'minor: v0.27\n'
expect fail 'add the reader\nThe old reader missed the year pages.\n'
expect fail 'add the reader\n# a comment\nThe old reader missed the year pages.\n'
expect fail 'add a subject that is far too long to read in one short line of the log x\n'
expect fail '`make check` runs the hook tests\n'
expect fail 'Merge branch '"'"'period'"'"' into main\n'

if [ "$failures" -gt 0 ]; then
  printf 'testCommitMsgHook: %s case(s) failed\n' "$failures" >&2
  exit 1
fi
printf 'testCommitMsgHook: ok\n'
