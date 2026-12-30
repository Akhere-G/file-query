#!/bin/sh
set -eu

message=$(git stripspace --strip-comments < "$1")
subject=$(printf '%s\n' "$message" | head -n 1)

conventional='^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)\([a-z0-9][a-z0-9-]*\)!?: [^ ]'
exempt='^(Merge |Revert "|fixup! |squash! |amend! )'
tools='claude|anthropic|openai|chatgpt|codex|copilot|cursor|gemini|an? (ai|assistant|llm)\b|ai assistant'
attribution="^co-authored-by:.*($tools)|(generated|written|authored|created) (with|by|using) .*($tools)"

if ! printf '%s\n' "$subject" | grep -Eq "$conventional|$exempt"; then
  echo "Commit subject must be a Conventional Commit with a lowercase scope, e.g. feat(db): add index"
  echo "Got: $subject"
  exit 1
fi

if printf '%s\n' "$message" | grep -Eiq "$attribution"; then
  echo "Commit message credits an AI tool or assistant as an author. Remove that line:"
  printf '%s\n' "$message" | grep -Ei "$attribution"
  exit 1
fi
